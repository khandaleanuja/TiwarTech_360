from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt

from auth import role_required
from db import query
from utils import ADMINS, body

clients = Blueprint("clients", __name__, url_prefix="/api/clients")


@clients.get("")
@role_required(*ADMINS)
def list_clients():
    return jsonify(query("SELECT * FROM organisations ORDER BY id DESC"))


@clients.get("/mine")
@role_required("client")
def my_company():
    return jsonify(query("SELECT * FROM organisations WHERE id=%s", (get_jwt()["org"],))[0])


@clients.put("/mine")
@role_required("client")
def update_my_company():
    d = body()
    if not d.get("name"):
        return jsonify(error="name is required"), 400
    query("UPDATE organisations SET name=%s, address=%s, phone=%s WHERE id=%s",
          (d["name"], d.get("address"), d.get("phone"), get_jwt()["org"]))
    return jsonify(message="Profile updated")


@clients.put("/<int:org_id>/status")
@role_required(*ADMINS)
def set_status(org_id):
    status = body().get("status")
    if status not in ("pending", "approved", "suspended"):
        return jsonify(error="Invalid status"), 400
    query("UPDATE organisations SET status=%s WHERE id=%s", (status, org_id))
    return jsonify(message="Status updated")
