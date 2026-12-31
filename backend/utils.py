from flask import request

ADMINS = ("super_admin", "business_admin")
SALES = ADMINS + ("sales",)


def body():
    return request.get_json(silent=True) or {}
