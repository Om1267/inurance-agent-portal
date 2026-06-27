"""
Enterprise Insurance Management System — Flask Application Factory
"""
import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

load_dotenv()

from config.settings import get_config
from database import get_db, create_indexes
from services.email_service import mail
from middleware.auth_middleware import jwt
from middleware.audit_middleware import register_audit_middleware
from routes import register_blueprints
from utils.logger import setup_logger, get_logger

logger = get_logger("insurance.app")


def create_app(config_name: str = None) -> Flask:
    """Flask application factory."""
    app = Flask(__name__)

    # ── Load Config ────────────────────────────────────────────────────────────
    config_class = get_config()
    app.config.from_object(config_class)
    if config_name:
        app.config["FLASK_ENV"] = config_name

    # ── Setup Logging ──────────────────────────────────────────────────────────
    setup_logger(
        log_dir=app.config.get("LOG_DIR", "logs"),
        log_level=app.config.get("LOG_LEVEL", "DEBUG"),
    )

    # ── CORS ───────────────────────────────────────────────────────────────────
    CORS(
        app,
        origins=app.config.get("CORS_ORIGINS", ["http://localhost:5173"]),
        supports_credentials=True,
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    )

    # ── Flask Extensions ───────────────────────────────────────────────────────
    mail.init_app(app)
    jwt.init_app(app)

    # ── Rate Limiter ───────────────────────────────────────────────────────────
    limiter = Limiter(
        get_remote_address,
        app=app,
        default_limits=["200 per day", "50 per hour"],
        storage_uri=app.config.get("RATELIMIT_STORAGE_URL", "memory://"),
    )

    # ── Security Headers ───────────────────────────────────────────────────────
    @app.after_request
    def add_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        if not app.debug:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

    # ── Audit Middleware ───────────────────────────────────────────────────────
    register_audit_middleware(app)

    # ── Register Blueprints ────────────────────────────────────────────────────
    register_blueprints(app)

    # ── Swagger / Flasgger ─────────────────────────────────────────────────────
    try:
        from flasgger import Swagger
        Swagger(app, template={
            "swagger": "2.0",
            "info": {
                "title": "Enterprise Insurance Management API",
                "version": app.config.get("APP_VERSION", "1.0.0"),
                "description": "RESTful API for the Enterprise Insurance Management System",
            },
            "basePath": "/api/v1",
            "schemes": ["http", "https"],
            "securityDefinitions": {
                "Bearer": {
                    "type": "apiKey",
                    "name": "Authorization",
                    "in": "header",
                    "description": "JWT token: Bearer <token>",
                }
            },
        })
    except ImportError:
        logger.warning("Flasgger not installed, Swagger UI disabled")

    # ── Health Check ───────────────────────────────────────────────────────────
    @app.route("/health")
    def health():
        return jsonify({
            "status": "healthy",
            "app": app.config.get("APP_NAME"),
            "version": app.config.get("APP_VERSION"),
        })

    @app.route("/api/v1/health")
    def api_health():
        try:
            db = get_db()
            db.command("ping")
            db_status = "connected"
        except Exception as e:
            db_status = f"error: {str(e)}"

        return jsonify({
            "status": "healthy" if db_status == "connected" else "degraded",
            "database": db_status,
            "app": app.config.get("APP_NAME"),
            "version": app.config.get("APP_VERSION"),
        })

    # ── Global Error Handlers ──────────────────────────────────────────────────
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"success": False, "message": "Bad request"}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"success": False, "message": "Unauthorized"}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"success": False, "message": "Forbidden"}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "message": "Resource not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"success": False, "message": "Method not allowed"}), 405

    @app.errorhandler(429)
    def rate_limit_exceeded(e):
        return jsonify({"success": False, "message": "Rate limit exceeded. Please slow down."}), 429

    @app.errorhandler(500)
    def internal_error(e):
        logger.error(f"Internal server error: {e}", exc_info=True)
        return jsonify({"success": False, "message": "Internal server error"}), 500

    # ── Initialize DB on first request ─────────────────────────────────────────
    with app.app_context():
        try:
            get_db()
            create_indexes()
            
            # Auto-create super admin per architecture requirements
            from models.user import UserModel
            if not UserModel.find_by_email('superadmin@teamhub.com'):
                UserModel.create({
                    'name': 'Super Admin',
                    'email': 'superadmin@teamhub.com',
                    'password': 'admin',
                    'role': 'admin',
                    'phone': '+91-0000000000'
                })
                logger.info("Default Super Admin created: superadmin@teamhub.com")

            logger.info(f"Application started: {app.config.get('APP_NAME')} v{app.config.get('APP_VERSION')}")
        except Exception as e:
            logger.error(f"Startup error: {e}")

    return app


# ── APScheduler — Renewal Reminders ───────────────────────────────────────────

def start_scheduler(app: Flask):
    """Start background scheduler for renewal reminders."""
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        from apscheduler.triggers.cron import CronTrigger
        import pytz

        scheduler = BackgroundScheduler(timezone=pytz.timezone("Asia/Kolkata"))

        def send_renewal_reminders():
            with app.app_context():
                from models.policy import PolicyModel
                from services.email_service import send_renewal_reminder_email
                logger.info("Running renewal reminder job...")
                expiring = PolicyModel.find_expiring_soon(days=7)
                for policy in expiring:
                    proposer = policy.get("proposer", {})
                    email = proposer.get("contact", {}).get("email", "")
                    if email:
                        send_renewal_reminder_email(
                            to=email,
                            proposer_name=proposer.get("name", ""),
                            policy_no=policy.get("policy_no", ""),
                            company=policy.get("company", ""),
                            expiry_date=str(policy.get("end_date", ""))[:10],
                            sum_insured=policy.get("sum_insured", 0),
                            premium=policy.get("premium", 0),
                        )
                logger.info(f"Renewal reminders sent for {len(expiring)} policies")

        # Run every day at 9 AM IST
        scheduler.add_job(
            send_renewal_reminders,
            CronTrigger(hour=9, minute=0),
            id="renewal_reminders",
            replace_existing=True,
        )
        scheduler.start()
        logger.info("Background scheduler started (renewal reminders @ 9 AM IST)")
        return scheduler
    except Exception as e:
        logger.warning(f"Scheduler could not start: {e}")
        return None


if __name__ == "__main__":
    app = create_app()
    start_scheduler(app)
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=os.getenv("FLASK_DEBUG", "True") == "True",
    )
