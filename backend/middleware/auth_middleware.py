"""
JWT Authentication Middleware and Role-Based Access Control decorators.
"""
from functools import wraps
from typing import List, Optional
from flask import request, jsonify, g
from flask_jwt_extended import (
    JWTManager, jwt_required, get_jwt_identity, get_jwt,
    create_access_token, create_refresh_token, verify_jwt_in_request,
)
from models.user import UserModel
from utils.logger import get_logger

logger = get_logger("insurance.middleware.auth")

jwt = JWTManager()


# ── JWT Error Handlers ────────────────────────────────────────────────────────

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_data):
    return jsonify({"success": False, "message": "Token has expired", "code": "TOKEN_EXPIRED"}), 401


@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({"success": False, "message": "Invalid token", "code": "INVALID_TOKEN"}), 401


@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({"success": False, "message": "Authorization token required", "code": "NO_TOKEN"}), 401


@jwt.revoked_token_loader
def revoked_token_callback(jwt_header, jwt_data):
    return jsonify({"success": False, "message": "Token has been revoked", "code": "TOKEN_REVOKED"}), 401


# ── Auth Decorators ───────────────────────────────────────────────────────────

def get_current_user() -> Optional[dict]:
    """Load the current user from JWT identity into g.user."""
    try:
        user_id = get_jwt_identity()
        if not user_id:
            return None
        if hasattr(g, "user") and g.user:
            return g.user
        user = UserModel.find_by_id(user_id)
        if user:
            g.user = user
        return user
    except Exception:
        return None


def auth_required(f):
    """Require a valid JWT token."""
    @wraps(f)
    @jwt_required()
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 401
        if not user.get("is_active"):
            return jsonify({"success": False, "message": "Account is deactivated"}), 403
        return f(*args, **kwargs)
    return decorated


def role_required(*roles: str):
    """Require the current user to have one of the specified roles."""
    def decorator(f):
        @wraps(f)
        @jwt_required()
        def decorated(*args, **kwargs):
            user = get_current_user()
            if not user:
                return jsonify({"success": False, "message": "User not found"}), 401
            if not user.get("is_active"):
                return jsonify({"success": False, "message": "Account is deactivated"}), 403
            if user.get("role") not in roles:
                return jsonify({
                    "success": False,
                    "message": f"Access denied. Required role(s): {', '.join(roles)}"
                }), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def permission_required(permission: str):
    """Require the current user to have a specific permission."""
    def decorator(f):
        @wraps(f)
        @jwt_required()
        def decorated(*args, **kwargs):
            user = get_current_user()
            if not user:
                return jsonify({"success": False, "message": "User not found"}), 401
            if not UserModel.has_permission(user, permission):
                return jsonify({
                    "success": False,
                    "message": f"Insufficient permissions. Required: {permission}"
                }), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def admin_required(f):
    """Shortcut — require admin role."""
    return role_required("admin")(f)


def manager_or_admin_required(f):
    """Shortcut — require manager or admin role."""
    return role_required("admin", "manager")(f)


# ── Token Utilities ───────────────────────────────────────────────────────────

def generate_tokens(user_id: str, role: str) -> dict:
    """Generate access + refresh token pair."""
    additional_claims = {"role": role}
    access = create_access_token(identity=user_id, additional_claims=additional_claims)
    refresh = create_refresh_token(identity=user_id, additional_claims=additional_claims)
    return {"access_token": access, "refresh_token": refresh}


def get_request_ip() -> str:
    """Extract client IP from request."""
    return request.headers.get("X-Forwarded-For", request.remote_addr or "unknown")
