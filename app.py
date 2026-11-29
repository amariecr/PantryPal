
from flask import Flask, render_template
from config import Config
from models import db


def create_app(test_config=None):

    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)

    # Apply testing configuration when provided
    if test_config:
        app.config.update(test_config)

    # Connect SQLAlchemy to Flask
    db.init_app(app)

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
