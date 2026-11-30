
from flask import Flask, render_template

from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config
from models import db, User

from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.inventory import inventory_bp
from routes.shopping import shopping_bp


login_manager = LoginManager()

csrf = CSRFProtect()

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="memory://"
)


def create_app(test_config=None):

    app = Flask(__name__)

    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    if app.config.get("PRODUCTION"):

        app.wsgi_app = ProxyFix(
            app.wsgi_app,
            x_for=1,
            x_proto=1
        )

    # Disable rate limiting during existing tests
    if app.config.get("TESTING"):

        app.config["RATELIMIT_ENABLED"] = False

    # Initialize extensions
    db.init_app(app)

    csrf.init_app(app)

    limiter.init_app(app)

    login_manager.init_app(app)

    login_manager.login_view = "auth.login"

    login_manager.login_message = (
        "Please log in to access this page."
    )

    login_manager.login_message_category = "error"

    @login_manager.user_loader
    def load_user(user_id):

        try:

            return db.session.get(
                User,
                int(user_id)
            )

        except (ValueError, TypeError):

            return None

    # Register Blueprints
    app.register_blueprint(auth_bp)

    app.register_blueprint(dashboard_bp)

    app.register_blueprint(inventory_bp)

    app.register_blueprint(shopping_bp)

    # Limit repeated login and registration attempts
    limiter.limit(
        "10 per minute",
        methods=["POST"]
    )(app.view_functions["auth.login"])

    limiter.limit(
        "5 per minute",
        methods=["POST"]
    )(app.view_functions["auth.register"])

    @app.route("/")
    def home():

        return render_template("index.html")

    # Health check endpoint
    @app.route("/health")
    def health():

        return {"status": "healthy"}, 200

    # Initialize database tables
    with app.app_context():

        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":

    app.run(debug=not app.config["PRODUCTION"])
