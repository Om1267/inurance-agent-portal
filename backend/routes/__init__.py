"""Routes package init."""
from .auth import auth_bp
from .policies import policies_bp
from .claims import claims_bp
from .customers import customers_bp
from .reports import reports_bp
from .quotes import quotes_bp
from .users import users_bp
from .notifications import notifications_bp


def register_blueprints(app):
    """Register all route blueprints with the Flask app."""
    app.register_blueprint(auth_bp)
    app.register_blueprint(policies_bp)
    app.register_blueprint(claims_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(quotes_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(notifications_bp)


__all__ = [
    "auth_bp", "policies_bp", "claims_bp", "customers_bp",
    "reports_bp", "quotes_bp", "users_bp", "notifications_bp",
    "register_blueprints",
]
