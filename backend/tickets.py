from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity

from auth import role_required
from db import query
from utils import ADMINS, body

tickets = Blueprint("tickets", __name__, url_prefix="/api/tickets")


@tickets.get("")
@role_required("client", "employee", *ADMINS)
def list_tickets():
    role = get_jwt()["role"]
    if role == "client":
        return jsonify(query("SELECT * FROM tickets WHERE organisation_id=%s", (get_jwt()["org"],)))
    if role == "employee":
        return jsonify(query("SELECT * FROM tickets WHERE assignee_id=%s", (get_jwt_identity(),)))
    return jsonify(query("SELECT * FROM tickets ORDER BY id DESC"))


@tickets.post("")
@role_required("client")
def raise_ticket():
    d = body()
    if not d.get("category") or not d.get("description"):
        return jsonify(error="category and description are required"), 400
    new_id = query(
        "INSERT INTO tickets (organisation_id,raised_by,category,priority,description) "
        "VALUES (%s,%s,%s,%s,%s)",
        (get_jwt()["org"], get_jwt_identity(), d["category"],
         d.get("priority", "medium"), d["description"]))
    return jsonify(id=new_id), 201


@tickets.put("/<int:ticket_id>/assign")
@role_required(*ADMINS)
def assign(ticket_id):
    assignee = body().get("assignee_id")
    if not query("SELECT id FROM users WHERE id=%s AND role='employee'", (assignee,)):
        return jsonify(error="Employee not found"), 404
    query("UPDATE tickets SET assignee_id=%s WHERE id=%s", (assignee, ticket_id))
    return jsonify(message="Ticket assigned")


@tickets.put("/<int:ticket_id>")
@role_required("employee", *ADMINS)
def update(ticket_id):
    d = body()
    if d.get("status") not in ("open", "in_progress", "resolved", "closed"):
        return jsonify(error="Invalid status"), 400
    ticket = query("SELECT assignee_id FROM tickets WHERE id=%s", (ticket_id,))
    if not ticket or (get_jwt()["role"] == "employee"
                      and str(ticket[0]["assignee_id"]) != get_jwt_identity()):
        return jsonify(error="Ticket not found"), 404
    query("UPDATE tickets SET status=%s, response=%s WHERE id=%s",
          (d["status"], d.get("response"), ticket_id))
    return jsonify(message="Ticket updated")
