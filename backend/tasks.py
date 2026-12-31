from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity

from auth import role_required
from db import query
from utils import ADMINS, body

tasks = Blueprint("tasks", __name__, url_prefix="/api")
MANAGERS = ADMINS + ("project_manager",)


@tasks.get("/projects/<int:project_id>/milestones")
@role_required("client", *MANAGERS)
def list_milestones(project_id):
    project = query("SELECT organisation_id FROM projects WHERE id=%s", (project_id,))
    if not project or (get_jwt()["role"] == "client"
                       and project[0]["organisation_id"] != get_jwt()["org"]):
        return jsonify(error="Project not found"), 404
    return jsonify(query(
        "SELECT m.*, COUNT(t.id) AS total_tasks, "
        "CAST(COALESCE(SUM(t.status='done'),0) AS UNSIGNED) AS done_tasks "
        "FROM milestones m LEFT JOIN tasks t ON t.milestone_id=m.id "
        "WHERE m.project_id=%s GROUP BY m.id", (project_id,)))


@tasks.post("/projects/<int:project_id>/milestones")
@role_required(*MANAGERS)
def add_milestone(project_id):
    d = body()
    if not d.get("title"):
        return jsonify(error="title is required"), 400
    new_id = query("INSERT INTO milestones (project_id,title,due_date) VALUES (%s,%s,%s)",
                   (project_id, d["title"], d.get("due_date")))
    return jsonify(id=new_id), 201


@tasks.get("/tasks")
@role_required("employee", *MANAGERS)
def list_tasks():
    if get_jwt()["role"] == "employee":
        return jsonify(query("SELECT * FROM tasks WHERE assignee_id=%s", (get_jwt_identity(),)))
    return jsonify(query("SELECT * FROM tasks ORDER BY id DESC"))


@tasks.post("/tasks")
@role_required(*MANAGERS)
def add_task():
    d = body()
    if not d.get("milestone_id") or not d.get("title"):
        return jsonify(error="milestone_id and title are required"), 400
    new_id = query(
        "INSERT INTO tasks (milestone_id,assignee_id,title,due_date) VALUES (%s,%s,%s,%s)",
        (d["milestone_id"], d.get("assignee_id"), d["title"], d.get("due_date")))
    return jsonify(id=new_id), 201


@tasks.put("/tasks/<int:task_id>")
@role_required("employee", *MANAGERS)
def update_task(task_id):
    d = body()
    if d.get("status") not in ("todo", "in_progress", "done"):
        return jsonify(error="Invalid status"), 400
    task = query("SELECT assignee_id FROM tasks WHERE id=%s", (task_id,))
    if not task or (get_jwt()["role"] == "employee"
                    and str(task[0]["assignee_id"]) != get_jwt_identity()):
        return jsonify(error="Task not found"), 404
    query("UPDATE tasks SET status=%s, progress_note=%s WHERE id=%s",
          (d["status"], d.get("progress_note"), task_id))
    return jsonify(message="Task updated")
