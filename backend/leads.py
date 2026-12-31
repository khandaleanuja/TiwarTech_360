from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity

from auth import role_required
from db import query
from utils import SALES, body

leads = Blueprint("leads", __name__, url_prefix="/api/leads")
STAGES = ("new", "contacted", "qualified", "proposal", "negotiation", "won", "lost")


@leads.get("")
@role_required(*SALES)
def list_leads():
    return jsonify(query(
        "SELECT l.*, e.contact_name, e.contact_email, e.requirements, u.name AS owner "
        "FROM leads l JOIN enquiries e ON e.id=l.enquiry_id "
        "LEFT JOIN users u ON u.id=l.owner_id ORDER BY l.id DESC"))


@leads.post("")
@role_required(*SALES)
def create():
    enquiry_id = body().get("enquiry_id")
    if not query("SELECT id FROM enquiries WHERE id=%s", (enquiry_id,)):
        return jsonify(error="Enquiry not found"), 404
    if query("SELECT id FROM leads WHERE enquiry_id=%s", (enquiry_id,)):
        return jsonify(error="Lead already exists for this enquiry"), 409
    new_id = query("INSERT INTO leads (enquiry_id,owner_id) VALUES (%s,%s)",
                   (enquiry_id, get_jwt_identity()))
    query("UPDATE enquiries SET status='in_review' WHERE id=%s", (enquiry_id,))
    return jsonify(id=new_id), 201


@leads.put("/<int:lead_id>")
@role_required(*SALES)
def update(lead_id):
    d = body()
    if d.get("stage") not in STAGES:
        return jsonify(error="Invalid stage"), 400
    query("UPDATE leads SET stage=%s, follow_up_date=%s, notes=%s WHERE id=%s",
          (d["stage"], d.get("follow_up_date") or None, d.get("notes"), lead_id))
    return jsonify(message="Lead updated")
