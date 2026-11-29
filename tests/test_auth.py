
from app import create_app
from models import User, FoodItem, db


# ========================================
# REUSABLE TEST HELPERS
# ========================================

def register_user(
    client,
    username="TestUser",
    email="test@example.com",
    password="TestPassword123!"
):

    return client.post(
        "/register",
        data={
            "username": username,
            "email": email,
            "password": password,
            "confirm_password": password
        },
        follow_redirects=True
    )


def login_test_user(
    client,
    email="test@example.com",
    password="TestPassword123!"
):

    return client.post(
        "/login",
        data={
            "email": email,
            "password": password
        },
        follow_redirects=True
    )


# ========================================
# REGISTRATION TESTS
# ========================================

def test_register_page(client):

    response = client.get("/register")

    assert response.status_code == 200

    assert b"Create an account" in response.data


def test_successful_registration(app, client):

    response = register_user(client)

    assert response.status_code == 200

    assert (
        b"Account created successfully"
        in response.data
    )

    with app.app_context():

        user = User.query.filter_by(
            email="test@example.com"
        ).first()

        assert user is not None
        assert user.username == "TestUser"

        assert (
            user.password_hash
            != "TestPassword123!"
        )

        assert user.check_password(
            "TestPassword123!"
        )


def test_duplicate_email(client):

    register_user(client)

    response = register_user(
        client,
        username="AnotherUser"
    )

    assert (
        b"This email is already registered."
        in response.data
    )


def test_duplicate_username(client):

    register_user(client)

    response = register_user(
        client,
        email="another@example.com"
    )

    assert (
        b"This username is already in use."
        in response.data
    )


def test_password_mismatch(client):

    response = client.post(
        "/register",
        data={
            "username": "TestUser",
            "email": "test@example.com",
            "password": "Password123!",
            "confirm_password": "DifferentPassword!"
        },
        follow_redirects=True
    )

    assert (
        b"Passwords do not match."
        in response.data
    )


def test_short_password(client):

    response = register_user(
        client,
        password="short"
    )

    assert (
        b"Password must contain 8 to 128 characters."
        in response.data
    )


def test_invalid_email(client):

    response = register_user(
        client,
        email="not-an-email"
    )

    assert (
        b"Please enter a valid email address."
        in response.data
    )


def test_missing_fields(client):

    response = client.post(
        "/register",
        data={},
        follow_redirects=True
    )

    assert b"All fields are required." in response.data


# ========================================
# LOGIN TESTS
# ========================================

def test_login_page(client):

    response = client.get("/login")

    assert response.status_code == 200

    assert b"Welcome back!" in response.data


def test_successful_login(client):

    register_user(client)

    response = login_test_user(client)

    assert response.status_code == 200

    assert response.request.path == "/dashboard"

    assert b"Welcome, TestUser!" in response.data


def test_invalid_password(client):

    register_user(client)

    response = login_test_user(
        client,
        password="WrongPassword"
    )

    assert (
        b"Invalid email or password."
        in response.data
    )

    assert response.request.path == "/login"


def test_unregistered_email(client):

    response = login_test_user(
        client,
        email="unknown@example.com"
    )

    assert (
        b"Invalid email or password."
        in response.data
    )


# ========================================
# ACCESS CONTROL TESTS
# ========================================

def test_dashboard_requires_login(client):

    response = client.get(
        "/dashboard",
        follow_redirects=True
    )

    assert response.status_code == 200

    assert response.request.path == "/login"

    assert (
        b"Please log in to access this page."
        in response.data
    )


def test_dashboard_after_login(client):

    register_user(client)

    login_test_user(client)

    response = client.get("/dashboard")

    assert response.status_code == 200

    assert b"Total Inventory Items" in response.data


def test_logout(client):

    register_user(client)

    login_test_user(client)

    response = client.post(
        "/logout",
        follow_redirects=True
    )

    assert (
        b"You have been logged out successfully."
        in response.data
    )

    assert response.request.path == "/login"

    # Verify dashboard is protected again
    protected_response = client.get(
        "/dashboard",
        follow_redirects=True
    )

    assert protected_response.request.path == "/login"


def test_logout_requires_post(client):

    register_user(client)

    login_test_user(client)

    response = client.get("/logout")

    assert response.status_code == 405


def test_dashboard_user_isolation(app, client):

    register_user(client)

    register_user(
        client,
        username="OtherUser",
        email="other@example.com"
    )

    with app.app_context():

        other_user = User.query.filter_by(
            email="other@example.com"
        ).first()

        food = FoodItem(
            user_id=other_user.id,
            name="OtherUserPrivateFood",
            category="Produce",
            quantity=1,
            unit="Count",
            minimum_quantity=5,
            storage_location="Refrigerator"
        )

        db.session.add(food)
        db.session.commit()

    login_test_user(client)

    response = client.get("/dashboard")

    assert response.status_code == 200

    assert (
        b"OtherUserPrivateFood"
        not in response.data
    )


# ========================================
# CSRF SECURITY TEST
# ========================================

def test_csrf_protection():

    secure_app = create_app({

        "TESTING": True,

        "SECRET_KEY": "csrf-testing-secret",

        "SQLALCHEMY_DATABASE_URI":
            "sqlite:///:memory:",

        "WTF_CSRF_ENABLED": True

    })

    with secure_app.test_client() as client:

        response = client.post(
            "/login",
            data={
                "email": "test@example.com",
                "password": "TestPassword123!"
            }
        )

        # Missing CSRF token should be rejected
        assert response.status_code == 400
