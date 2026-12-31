from functools import wraps

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt, get_jwt_identity, jwt_required
from pymysql.err import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from db import query

auth = Blueprint("auth", __name__, url_prefix="/api/auth")


def role_required(*roles):
    """Use on any route: @role_required("sales", "business_admin")"""
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            if get_jwt()["role"] not in roles:
                return jsonify(error="Not allowed"), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


@auth.post("/register")
def register():
    """Public registration always creates a client, never staff."""
    d = request.get_json(silent=True) or {}
    if not all(d.get(k) for k in ("company", "name", "email", "password")):
        return jsonify(error="company, name, email and password are required"), 400
    if query("SELECT id FROM users WHERE email=%s", (d["email"],)):
        return jsonify(error="Email already registered"), 409
    org_id = query("INSERT INTO organisations (name) VALUES (%s)", (d["company"],))
    try:
        query("INSERT INTO users (organisation_id,name,email,password_hash,role) "
              "VALUES (%s,%s,%s,%s,'client')",
              (org_id, d["name"], d["email"], generate_password_hash(d["password"])))
    except IntegrityError:
        query("DELETE FROM organisations WHERE id=%s", (org_id,))
        return jsonify(error="Email already registered"), 409
    return jsonify(message="Registered"), 201


@auth.post("/login")
def login():
    d = request.get_json(silent=True) or {}
    rows = query("SELECT * FROM users WHERE email=%s", (d.get("email"),))
    if not rows or not check_password_hash(rows[0]["password_hash"], d.get("password", "")):
        return jsonify(error="Wrong email or password"), 401
    u = rows[0]
    token = create_access_token(
        identity=str(u["id"]),
        additional_claims={"role": u["role"], "org": u["organisation_id"]},
    )
    return jsonify(token=token, role=u["role"], name=u["name"])


@auth.get("/me")
@jwt_required()
def me():
    rows = query("SELECT id,name,email,role,organisation_id FROM users WHERE id=%s",
                 (get_jwt_identity(),))
    return jsonify(rows[0])
