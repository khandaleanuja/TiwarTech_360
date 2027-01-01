from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt

from auth import role_required
from db import query
from utils import ADMINS, body

invoices = Blueprint("invoices", __name__, url_prefix="/api/invoices")


def money(value):
    """Return a positive Decimal, or None if the value is not valid."""
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        return None
    return amount if amount.is_finite() and amount > 0 else None


@invoices.get("")
@role_required("client", *ADMINS)
def list_invoices():
    sql = ("SELECT i.*, p.name AS project, "
           "COALESCE((SELECT SUM(amount) FROM payments WHERE invoice_id=i.id),0) AS paid "
           "FROM invoices i JOIN projects p ON p.id=i.project_id ")
    if get_jwt()["role"] == "client":
        rows = query(sql + "WHERE p.organisation_id=%s ORDER BY i.id DESC", (get_jwt()["org"],))
    else:
        rows = query(sql + "ORDER BY i.id DESC")
    for r in rows:
        r["balance"] = r["total"] - r["paid"]
        r["issue_date"] = r["issue_date"].isoformat()
        r["due_date"] = r["due_date"].isoformat()
    return jsonify(rows)


@invoices.post("")
@role_required(*ADMINS)
def create():
    d = body()
    total = money(d.get("total"))
    if not d.get("project_id") or not d.get("due_date") or total is None:
        return jsonify(error="project_id, due_date and a positive total are required"), 400
    if not query("SELECT id FROM projects WHERE id=%s", (d["project_id"],)):
        return jsonify(error="Project not found"), 404
    last = query("SELECT COALESCE(MAX(id),0) AS n FROM invoices")[0]["n"]
    number = f"INV-{date.today().year}-{last + 1:04d}"
    new_id = query(
        "INSERT INTO invoices (invoice_number,project_id,issue_date,due_date,total) "
        "VALUES (%s,%s,%s,%s,%s)",
        (number, d["project_id"], date.today(), d["due_date"], total))
    return jsonify(id=new_id, invoice_number=number), 201


@invoices.post("/<int:invoice_id>/payments")
@role_required(*ADMINS)
def add_payment(invoice_id):
    d = body()
    amount = money(d.get("amount"))
    if amount is None:
        return jsonify(error="A positive amount is required"), 400
    rows = query("SELECT * FROM invoices WHERE id=%s", (invoice_id,))
    if not rows or rows[0]["status"] == "cancelled":
        return jsonify(error="Invoice not found or cancelled"), 404
    paid = query("SELECT COALESCE(SUM(amount),0) AS paid FROM payments WHERE invoice_id=%s",
                 (invoice_id,))[0]["paid"]
    balance = rows[0]["total"] - paid
    if amount > balance:
        return jsonify(error=f"Amount is more than the balance of {balance}"), 409
    query("INSERT INTO payments (invoice_id,amount,reference,paid_on) VALUES (%s,%s,%s,%s)",
          (invoice_id, amount, d.get("reference"), d.get("paid_on") or date.today()))
    status = "paid" if amount == balance else "partially_paid"
    query("UPDATE invoices SET status=%s WHERE id=%s", (status, invoice_id))
    return jsonify(message="Payment recorded", status=status), 201
