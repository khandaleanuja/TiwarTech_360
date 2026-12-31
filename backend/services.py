from flask import Blueprint, jsonify

from auth import role_required
from db import query
from utils import body

services = Blueprint("services", __name__, url_prefix="/api/services")


@services.get("")
def list_visible():
    return jsonify(query("SELECT * FROM services WHERE is_visible=TRUE"))


@services.get("/all")
@role_required("super_admin")
def list_all():
    return jsonify(query("SELECT * FROM services"))


@services.post("")
@role_required("super_admin")
def add():
    d = body()
    if not d.get("name"):
        return jsonify(error="name is required"), 400
    new_id = query("INSERT INTO services (name,description) VALUES (%s,%s)",
                   (d["name"], d.get("description")))
    return jsonify(id=new_id), 201


@services.put("/<int:service_id>")
@role_required("super_admin")
def edit(service_id):
    d = body()
    if not d.get("name"):
        return jsonify(error="name is required"), 400
    query("UPDATE services SET name=%s, description=%s, is_visible=%s WHERE id=%s",
          (d["name"], d.get("description"), bool(d.get("is_visible", True)), service_id))
    return jsonify(message="Service updated")
