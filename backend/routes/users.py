"""
Users routes — /api/v1/users/* (admin only)
"""
from flask import Blueprint, request
from models.user import UserModel
from models.customer import AuditModel
from middleware.auth_middleware import admin_required, manager_or_admin_required, get_current_user
from validators.schemas import RegisterSchema, UpdateUserSchema, validate_schema
from utils.helpers import success_response, error_response, created_response
from utils.logger import get_logger

logger = get_logger("insurance.routes.users")
users_bp = Blueprint("users", __name__, url_prefix="/api/v1/users")


@users_bp.route("", methods=["GET"])
@manager_or_admin_required
def list_users():
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 20))
    role = request.args.get("role", "")
    query = {}
    if role:
        query["role"] = role
    result = UserModel.find_all(query, page, limit)
    return success_response(result)


@users_bp.route("/roles", methods=["GET"])
@manager_or_admin_required
def get_roles():
    """Get all user roles."""
    return success_response({"roles": UserModel.ROLES})


@users_bp.route("", methods=["POST"])
@admin_required
def create_user():
    body = request.get_json() or {}
    data, errors = validate_schema(RegisterSchema, body)
    if errors:
        return error_response("Validation failed", 422, errors)

    if UserModel.find_by_email(data["email"]):
        return error_response("Email already registered", 409)

    from services.email_service import send_welcome_email
    user = UserModel.create(data)
    send_welcome_email(data["email"], data["name"], data.get("role", "agent"))

    current = get_current_user()
    AuditModel.log("create", "user", user.get("id", ""),
                   current.get("id"), current.get("email"))
    return created_response(user, "User created")


@users_bp.route("/<user_id>", methods=["GET"])
@manager_or_admin_required
def get_user(user_id: str):
    user = UserModel.find_by_id(user_id)
    if not user:
        return error_response("User not found", 404)
    user.pop("password", None)
    return success_response(user)


@users_bp.route("/<user_id>", methods=["PUT"])
@admin_required
def update_user(user_id: str):
    body = request.get_json() or {}
    data, errors = validate_schema(UpdateUserSchema, body)
    if errors:
        return error_response("Validation failed", 422, errors)

    UserModel.update(user_id, data)
    current = get_current_user()
    AuditModel.log("update", "user", user_id, current.get("id"), current.get("email"))
    return success_response(message="User updated")


@users_bp.route("/<user_id>", methods=["DELETE"])
@admin_required
def delete_user(user_id: str):
    if not UserModel.soft_delete(user_id):
        return error_response("User not found", 404)
    current = get_current_user()
    AuditModel.log("delete", "user", user_id, current.get("id"), current.get("email"))
    return success_response(message="User deleted")

