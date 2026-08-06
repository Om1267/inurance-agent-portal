"""
Notifications routes — /api/v1/notifications/*
"""
from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity
from models.customer import NotificationModel, AuditModel
from middleware.auth_middleware import auth_required, get_current_user
from utils.helpers import success_response, error_response
from utils.logger import get_logger

logger = get_logger("insurance.routes.notifications")
notifications_bp = Blueprint("notifications", __name__, url_prefix="/api/v1/notifications")


@notifications_bp.route("", methods=["GET"])
@auth_required
def list_notifications():
    user = get_current_user()
    unread_only = request.args.get("unread", "false").lower() == "true"
    notifs = NotificationModel.find_by_user(user.get("id", ""), unread_only)
    count = NotificationModel.unread_count(user.get("id", ""))
    return success_response({"notifications": notifs, "unread_count": count})


@notifications_bp.route("/<notif_id>/read", methods=["PUT"])
@auth_required
def mark_read(notif_id: str):
    NotificationModel.mark_read(notif_id)
    return success_response(message="Notification marked as read")


@notifications_bp.route("/read-all", methods=["PUT"])
@auth_required
def mark_all_read():
    user = get_current_user()
    count = NotificationModel.mark_all_read(user.get("id", ""))
    return success_response({"marked": count}, f"{count} notifications marked as read")


@notifications_bp.route("/unread-count", methods=["GET"])
@auth_required
def unread_count():
    user = get_current_user()
    count = NotificationModel.unread_count(user.get("id", ""))
    return success_response({"unread_count": count})


@notifications_bp.route("/<notif_id>", methods=["DELETE"])
@auth_required
def delete_notification(notif_id: str):
    success = NotificationModel.delete(notif_id)
    if not success:
        return error_response("Notification not found or could not be deleted", 404)
    return success_response(message="Notification deleted successfully")

