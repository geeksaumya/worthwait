"""Same-origin administrator endpoints."""

from flask import Blueprint

from app import auth

admin = Blueprint("admin", __name__)
admin.before_request(auth.check_access)
admin.get("/csrf", endpoint="csrf")(auth.csrf_token)
admin.post("/login")(auth.login)
admin.post("/logout")(auth.logout)
