from flask import Blueprint, jsonify
from werkzeug.security import generate_password_hash

from auth import role_required
from db import query
from utils import ADMINS, body

staff = Blueprint("staff", __name__, url_prefix="/api/staff")
ROLES = ("business_admin", "project_manager", "sales", "employee")


@staff.get("")
@role_required("project_manager", *ADMINS)
def list_staff():
    return jsonify(query("SELECT id,name,email,role FROM users WHERE role<>'client'"))


@staff.post("")
@role_required("super_admin")
def add():
    d = body()
    if not all(d.get(k) for k in ("name", "email", "password")) or d.get("role") not in ROLES:
        return jsonify(error="name, email, password and a valid role are required"), 400
    if query("SELECT id FROM users WHERE email=%s", (d["email"],)):
        return jsonify(error="Email already registered"), 409
    new_id = query("INSERT INTO users (name,email,password_hash,role) VALUES (%s,%s,%s,%s)",
                   (d["name"], d["email"], generate_password_hash(d["password"]), d["role"]))
    return jsonify(id=new_id), 201
