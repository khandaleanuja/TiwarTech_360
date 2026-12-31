from datetime import date

from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity

from auth import role_required
from db import query
from utils import ADMINS, SALES, body

quotations = Blueprint("quotations", __name__, url_prefix="/api/quotations")


def find(quotation_id):
    rows = query("SELECT * FROM quotations WHERE id=%s", (quotation_id,))
    return rows[0] if rows else None


@quotations.get("")
@role_required("client", *SALES)
def list_quotations():
    if get_jwt()["role"] == "client":  # own company only, never drafts
        return jsonify(query("SELECT * FROM quotations WHERE organisation_id=%s "
                             "AND status<>'draft' ORDER BY id DESC", (get_jwt()["org"],)))
    return jsonify(query("SELECT * FROM quotations ORDER BY id DESC"))


@quotations.post("")
@role_required(*SALES)
def create():
    d = body()
    if not all(d.get(k) for k in ("lead_id", "scope", "amount")):
        return jsonify(error="lead_id, scope and amount are required"), 400
    lead = query("SELECT e.organisation_id FROM leads l JOIN enquiries e "
                 "ON e.id=l.enquiry_id WHERE l.id=%s", (d["lead_id"],))
    if not lead:
        return jsonify(error="Lead not found"), 404
    # A visitor's enquiry has no company, so sales sends organisation_id
    org = lead[0]["organisation_id"] or d.get("organisation_id")
    if not org:
        return jsonify(error="organisation_id is required for this lead"), 400
    new_id = query(
        "INSERT INTO quotations (lead_id,organisation_id,scope,amount,tax,valid_until) "
        "VALUES (%s,%s,%s,%s,%s,%s)",
        (d["lead_id"], org, d["scope"], d["amount"], d.get("tax", 0), d.get("valid_until")))
    return jsonify(id=new_id), 201


@quotations.put("/<int:quotation_id>/send")
@role_required(*SALES)
def send(quotation_id):
    q = find(quotation_id)
    if not q or q["status"] != "draft":
        return jsonify(error="Only a draft quotation can be sent"), 409
    query("UPDATE quotations SET status='sent' WHERE id=%s", (quotation_id,))
    query("UPDATE leads SET stage='proposal' WHERE id=%s", (q["lead_id"],))
    return jsonify(message="Quotation sent")


@quotations.put("/<int:quotation_id>/decision")
@role_required("client")
def decide(quotation_id):
    d = body()
    if d.get("decision") not in ("approved", "rejected"):
        return jsonify(error="decision must be approved or rejected"), 400
    q = find(quotation_id)
    if not q or q["organisation_id"] != get_jwt()["org"]:
        return jsonify(error="Quotation not found"), 404
    if q["status"] != "sent":
        return jsonify(error="This quotation is not awaiting a decision"), 409
    if q["valid_until"] and q["valid_until"] < date.today():
        return jsonify(error="Quotation has expired"), 409
    query("UPDATE quotations SET status=%s, client_comment=%s, decided_by=%s, "
          "decided_at=NOW() WHERE id=%s",
          (d["decision"], d.get("comment"), get_jwt_identity(), quotation_id))
    return jsonify(message="Quotation " + d["decision"])


@quotations.post("/<int:quotation_id>/project")
@role_required(*ADMINS)
def convert(quotation_id):
    d = body()
    q = find(quotation_id)
    if not q or q["status"] != "approved":
        return jsonify(error="Only an approved quotation can become a project"), 409
    if not d.get("name"):
        return jsonify(error="name is required"), 400
    if query("SELECT id FROM projects WHERE quotation_id=%s", (quotation_id,)):
        return jsonify(error="Project already created"), 409
    new_id = query(
        "INSERT INTO projects (quotation_id,organisation_id,manager_id,name,start_date,target_date) "
        "VALUES (%s,%s,%s,%s,%s,%s)",
        (quotation_id, q["organisation_id"], d.get("manager_id"), d["name"],
         d.get("start_date"), d.get("target_date")))
    query("UPDATE leads SET stage='won' WHERE id=%s", (q["lead_id"],))
    return jsonify(id=new_id), 201
