from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt

from auth import role_required
from db import query
from utils import ADMINS, body

projects = Blueprint("projects", __name__, url_prefix="/api/projects")


@projects.get("")
@role_required("client", "project_manager", *ADMINS)
def list_projects():
    if get_jwt()["role"] == "client":
        return jsonify(query("SELECT * FROM projects WHERE organisation_id=%s",
                             (get_jwt()["org"],)))
    return jsonify(query("SELECT * FROM projects ORDER BY id DESC"))


@projects.put("/<int:project_id>/status")
@role_required("project_manager", *ADMINS)
def set_status(project_id):
    status = body().get("status")
    if status not in ("planned", "active", "completed"):
        return jsonify(error="Invalid status"), 400
    query("UPDATE projects SET status=%s WHERE id=%s", (status, project_id))
    return jsonify(message="Status updated")
