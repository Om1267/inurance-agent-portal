"""
Audit logging middleware — logs every API request/response.
"""
import time
from flask import request, g
from models.customer import AuditModel
from utils.logger import get_logger

logger = get_logger("insurance.middleware.audit")


def log_request():
    """Before-request hook: record start time."""
    g.start_time = time.time()


def log_response(response):
    """After-request hook: write access log entry."""
    duration_ms = round((time.time() - getattr(g, "start_time", time.time())) * 1000, 2)
    user_id = ""
    user_email = ""

    # Try to extract user from g
    user = getattr(g, "user", None)
    if user:
        user_id = user.get("id", "")
        user_email = user.get("email", "")

    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "unknown")

    # Write to access.log file
    access_logger = get_logger("insurance.access")
    access_logger.info(
        f"{request.method} {request.path} | "
        f"Status: {response.status_code} | "
        f"Duration: {duration_ms}ms | "
        f"IP: {ip} | "
        f"User: {user_email or 'anonymous'}"
    )

    return response


def register_audit_middleware(app):
    """Register request/response audit hooks with the Flask app."""
    app.before_request(log_request)
    app.after_request(log_response)
