
from flask import Flask, render_template

from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from config import Config
from models import db, User

from routes.auth import auth_bp
from routes.dashboard import dashboard_bp


login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(test_config=None):

    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    # Initialize database
    db.init_app(app)

    # Initialize CSRF protection
    csrf.init_app(app)

    # Initialize Flask-Login
    login_manager.init_app(app)

    login_manager.login_view = "auth.login"

    login_manager.login_message = (
        "Please log in to access this page."
    )

    login_manager.login_message_category = "error"

    # Load the authenticated user
    @login_manager.user_loader
    def load_user(user_id):

        try:
            return db.session.get(
                User,
                int(user_id)
            )

        except (ValueError, TypeError):
            return None

    # Register application blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)

    # Homepage route
    @app.route("/")
    def home():

        return render_template("index.html")

    # Initialize database tables
    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
