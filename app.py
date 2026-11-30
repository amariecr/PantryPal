
from flask import Flask, render_template

from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from config import Config
from models import db, User

from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.inventory import inventory_bp
from routes.shopping import shopping_bp


login_manager = LoginManager()

csrf = CSRFProtect()


def create_app(test_config=None):

    app = Flask(__name__)

    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    # Initialize extensions
    db.init_app(app)

    csrf.init_app(app)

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

    @app.route("/")
    def home():

        return render_template("index.html")

    # Initialize database
    with app.app_context():

        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":

    app.run(debug=True)
