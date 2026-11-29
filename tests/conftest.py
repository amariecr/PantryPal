
import pytest

from app import create_app
from models import db


@pytest.fixture
def app():

    app = create_app({

        "TESTING": True,

        "SECRET_KEY": "testing-secret-key",

        "SQLALCHEMY_DATABASE_URI":
            "sqlite:///:memory:",

        "WTF_CSRF_ENABLED": False

    })

    yield app

    with app.app_context():

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):

    return app.test_client()
