"""
Application Factory Package.
Initializes Flask app, extensions, blueprints, error handlers, and context processors.
"""

import logging
from flask import Flask, render_template, session
from app.config import config_by_name
from app.database import db, check_database_connection

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s",
)
logger = logging.getLogger(__name__)


def create_app(config_name: str = "default") -> Flask:
    """
    Creates and configures an instance of the Flask application.
    
    Args:
        config_name: String identifying configuration ('development', 'testing', 'production', 'default').
        
    Returns:
        Flask: The configured Flask application instance.
    """
    app = Flask(__name__, template_folder="templates", static_folder="static")
    
    # Load configuration
    config_cls = config_by_name.get(config_name, config_by_name["default"])
    app.config.from_object(config_cls)

    # Initialize SQLAlchemy ORM
    db.init_app(app)

    # Context Processors & Filters for Jinja2 Templates
    @app.context_processor
    def inject_global_data():
        """Injects user, cart summary, and categories globally into templates."""
        from app.services.auth_service import AuthService
        from app.services.pet_service import PetService
        from app.services.cart_service import CartService

        current_user = None
        if "user_id" in session:
            current_user = AuthService.get_user_by_id(session["user_id"])

        cart_details = CartService.get_cart_details(session)
        categories = PetService.get_all_categories()

        return {
            "current_user": current_user,
            "cart_count": cart_details.get("total_items", 0),
            "global_categories": categories,
        }

    @app.template_filter("vnd")
    def format_vnd_filter(value):
        """Custom Jinja2 filter for VND currency display."""
        try:
            val = int(value) if value is not None else 0
            return f"{val:,} ₫".replace(",", ".")
        except (ValueError, TypeError):
            return "0 ₫"

    # Register Blueprints
    from app.routes.main_routes import main_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.pet_routes import pet_bp
    from app.routes.product_routes import product_bp
    from app.routes.cart_routes import cart_bp
    from app.routes.order_routes import order_bp
    from app.routes.ai_routes import ai_bp
    from app.routes.admin_routes import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(pet_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(order_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(admin_bp)

    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template("errors/500.html"), 500

    return app
