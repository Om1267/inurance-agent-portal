"""
Auth routes — /api/v1/auth/*
JWT login, register, refresh, logout, OTP password reset, email verification.
"""
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.user import UserModel
from models.customer import AuditModel, NotificationModel
from services.email_service import send_otp_email, send_welcome_email
from middleware.auth_middleware import generate_tokens, get_current_user, get_request_ip
from validators.schemas import (
    LoginSchema, RegisterSchema, ForgotPasswordSchema,
    ResetPasswordSchema, ChangePasswordSchema, validate_schema,
)
from utils.helpers import generate_otp, success_response, error_response, now_ist
from utils.logger import get_logger
from database import get_db

logger = get_logger("insurance.routes.auth")
auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")


# ── Login ─────────────────────────────────────────────────────────────────────

@auth_bp.route("/login", methods=["POST"])
def login():
    data, errors = validate_schema(LoginSchema, request.get_json() or {})
    if errors:
        return error_response("Validation failed", 422, errors)

    raw_user = UserModel.find_by_email_raw(data["email"])
    if not raw_user:
        return error_response("Invalid email or password", 401)

    if not raw_user.get("is_active", True):
        return error_response("Account is deactivated. Contact support.", 403)

    if not UserModel.verify_password(data["password"], raw_user.get("password", "")):
        logger.warning(f"Failed login attempt for {data['email']} from {get_request_ip()}")
        return error_response("Invalid email or password", 401)

    user_id = str(raw_user["_id"])
    role = raw_user.get("role", "agent")
    tokens = generate_tokens(user_id, role)

    UserModel.update_last_login(user_id)

    AuditModel.log(
        action="login", resource="auth", resource_id=user_id,
        user_id=user_id, user_email=raw_user["email"],
        ip=get_request_ip()
    )

    user_data = {
        "id": user_id,
        "name": raw_user.get("name"),
        "email": raw_user.get("email"),
        "role": role,
        "permissions": raw_user.get("permissions", []),
        "is_email_verified": raw_user.get("is_email_verified", False),
    }

    logger.info(f"User logged in: {raw_user['email']} (role: {role})")
    return success_response({"user": user_data, **tokens}, "Login successful")


# ── Register ──────────────────────────────────────────────────────────────────

@auth_bp.route("/register", methods=["POST"])
def register():
    data, errors = validate_schema(RegisterSchema, request.get_json() or {})
    if errors:
        return error_response("Validation failed", 422, errors)

    if UserModel.find_by_email(data["email"]):
        return error_response("Email already registered", 409)

    user = UserModel.create(data)
    send_welcome_email(data["email"], data["name"], data.get("role", "agent"))
    logger.info(f"New user registered: {data['email']}")
    return success_response(user, "Registration successful", 201)


# ── Refresh Token ─────────────────────────────────────────────────────────────

@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    user_id = get_jwt_identity()
    user = UserModel.find_by_id(user_id)
    if not user:
        return error_response("User not found", 404)
    tokens = generate_tokens(user_id, user.get("role", "agent"))
    return success_response(tokens, "Token refreshed")


# ── Logout ────────────────────────────────────────────────────────────────────

@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    user = get_current_user()
    if user:
        AuditModel.log(
            action="logout", resource="auth", resource_id=user.get("id", ""),
            user_id=user.get("id", ""), user_email=user.get("email", ""),
            ip=get_request_ip()
        )
    return success_response(message="Logged out successfully")


# ── Forgot Password ───────────────────────────────────────────────────────────

@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data, errors = validate_schema(ForgotPasswordSchema, request.get_json() or {})
    if errors:
        return error_response("Validation failed", 422, errors)

    user = UserModel.find_by_email(data["email"])
    if not user:
        # Don't reveal if email exists or not
        return success_response(message="If this email is registered, an OTP will be sent.")

    otp = generate_otp(6)
    expires_at = now_ist() + timedelta(minutes=10)

    db = get_db()
    db.otps.delete_many({"email": data["email"]})
    db.otps.insert_one({
        "email": data["email"],
        "otp": otp,
        "expires_at": expires_at,
        "used": False,
    })

    send_otp_email(data["email"], otp, user.get("name", "User"))
    logger.info(f"OTP sent to {data['email']}")
    return success_response(message="OTP sent to your email address.")


# ── Reset Password ────────────────────────────────────────────────────────────

@auth_bp.route("/reset-password", methods=["POST"])
def reset_password():
    data, errors = validate_schema(ResetPasswordSchema, request.get_json() or {})
    if errors:
        return error_response("Validation failed", 422, errors)

    db = get_db()
    otp_record = db.otps.find_one({
        "email": data["email"],
        "otp": data["otp"],
        "used": False,
        "expires_at": {"$gt": now_ist()},
    })

    if not otp_record:
        return error_response("Invalid or expired OTP", 400)

    user = UserModel.find_by_email(data["email"])
    if not user:
        return error_response("User not found", 404)

    UserModel.update_password(user["id"], data["new_password"])
    db.otps.update_one({"_id": otp_record["_id"]}, {"$set": {"used": True}})

    logger.info(f"Password reset for {data['email']}")
    return success_response(message="Password reset successfully.")


# ── Change Password ───────────────────────────────────────────────────────────

@auth_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    data, errors = validate_schema(ChangePasswordSchema, request.get_json() or {})
    if errors:
        return error_response("Validation failed", 422, errors)

    user_id = get_jwt_identity()
    raw_user = UserModel.find_by_id_raw(user_id)
    if not raw_user:
        return error_response("User not found", 404)

    if not UserModel.verify_password(data["current_password"], raw_user.get("password", "")):
        return error_response("Current password is incorrect", 400)

    UserModel.update_password(user_id, data["new_password"])
    return success_response(message="Password changed successfully.")


# ── Get Current User ──────────────────────────────────────────────────────────

@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    user = get_current_user()
    if not user:
        return error_response("User not found", 404)
    # Remove sensitive fields
    user.pop("password", None)
    return success_response(user)


# ── Update Profile ────────────────────────────────────────────────────────────

@auth_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    body = request.get_json() or {}
    allowed = {k: v for k, v in body.items() if k in ["name", "phone", "profile_image"]}
    if not allowed:
        return error_response("No valid fields to update", 400)
    UserModel.update(user_id, allowed)
    return success_response(message="Profile updated.")


# ── Verify Email ──────────────────────────────────────────────────────────────

@auth_bp.route("/verify-email/<token>", methods=["GET"])
def verify_email(token: str):
    # Simple token-based verification (token = user_id for simplicity)
    user = UserModel.find_by_id(token)
    if not user:
        return error_response("Invalid verification link", 400)
    UserModel.verify_email(token)
    return success_response(message="Email verified successfully.")
