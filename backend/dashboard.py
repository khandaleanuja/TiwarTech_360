from flask import Blueprint, jsonify

from auth import role_required
from db import query
from utils import ADMINS

dashboard = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


def counts(table, column):
    # table and column are fixed names from this file, never user input
    rows = query(f"SELECT {column} AS label, COUNT(*) AS total FROM {table} GROUP BY {column}")
    return {r["label"]: r["total"] for r in rows}


@dashboard.get("")
@role_required(*ADMINS)
def summary():
    outstanding = query(
        "SELECT COALESCE(SUM(total),0) - COALESCE(SUM((SELECT SUM(amount) FROM payments "
        "WHERE invoice_id=invoices.id)),0) AS amount FROM invoices WHERE status<>'cancelled'"
    )[0]["amount"]
    return jsonify(
        leads=counts("leads", "stage"),
        projects=counts("projects", "status"),
        tickets=counts("tickets", "status"),
        tasks=counts("tasks", "status"),
        outstanding=float(outstanding),
    )
