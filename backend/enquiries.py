from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt, jwt_required

from auth import role_required
from db import query
from utils import SALES, body

enquiries = Blueprint("enquiries", __name__, url_prefix="/api/enquiries")


@enquiries.post("")
@jwt_required(optional=True)  # visitors and logged-in clients can both submit
def submit():
    d = body()
    needed = ("service_id", "contact_name", "contact_email", "requirements")
    if not all(d.get(k) for k in needed):
        return jsonify(error=", ".join(needed) + " are required"), 400
    org = get_jwt().get("org")  # None for a visitor
    new_id = query(
        "INSERT INTO enquiries (organisation_id,service_id,contact_name,contact_email,requirements) "
        "VALUES (%s,%s,%s,%s,%s)",
        (org, *(d[k] for k in needed)))
    return jsonify(id=new_id), 201


@enquiries.get("")
@role_required("client", *SALES)
def list_enquiries():
    sql = ("SELECT e.*, s.name AS service FROM enquiries e "
           "JOIN services s ON s.id=e.service_id ")
    if get_jwt()["role"] == "client":
        return jsonify(query(sql + "WHERE e.organisation_id=%s ORDER BY e.id DESC",
                             (get_jwt()["org"],)))
    return jsonify(query(sql + "ORDER BY e.id DESC"))


@enquiries.put("/<int:enquiry_id>/status")
@role_required(*SALES)
def set_status(enquiry_id):
    status = body().get("status")
    if status not in ("new", "in_review", "closed"):
        return jsonify(error="Invalid status"), 400
    query("UPDATE enquiries SET status=%s WHERE id=%s", (status, enquiry_id))
    return jsonify(message="Status updated")
