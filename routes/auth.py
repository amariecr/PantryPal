
import re

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from sqlalchemy.exc import IntegrityError

from models import db, User


auth_bp = Blueprint("auth", __name__)


# ========================================
# USER REGISTRATION
# ========================================

@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        # Required fields
        if not all([
            username,
            email,
            password,
            confirm_password
        ]):
            flash(
                "All fields are required.",
                "error"
            )

            return redirect(url_for("auth.register"))

        # Validate username
        if len(username) < 3 or len(username) > 80:
            flash(
                "Username must contain 3 to 80 characters.",
                "error"
            )

            return redirect(url_for("auth.register"))

        # Validate email format
        if len(email) > 120 or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        ):
            flash(
                "Please enter a valid email address.",
                "error"
            )

            return redirect(url_for("auth.register"))

        # Validate password length
        if len(password) < 8 or len(password) > 128:
            flash(
                "Password must contain 8 to 128 characters.",
                "error"
            )

            return redirect(url_for("auth.register"))

        # Confirm matching passwords
        if password != confirm_password:
            flash(
                "Passwords do not match.",
                "error"
            )

            return redirect(url_for("auth.register"))

        # Check existing username
        existing_username = User.query.filter_by(
            username=username
        ).first()

        if existing_username:
            flash(
                "This username is already in use.",
                "error"
            )

            return redirect(url_for("auth.register"))

        # Check existing email
        existing_email = User.query.filter_by(
            email=email
        ).first()

        if existing_email:
            flash(
                "This email is already registered.",
                "error"
            )

            return redirect(url_for("auth.register"))

        # Create a new user
        user = User(
            username=username,
            email=email
        )

        user.set_password(password)

        try:
            db.session.add(user)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()

            flash(
                "Username or email is already in use.",
                "error"
            )

            return redirect(url_for("auth.register"))

        flash(
            "Account created successfully! Please log in.",
            "success"
        )

        return redirect(url_for("auth.login"))

    return render_template("register.html")


# ========================================
# USER LOGIN
# ========================================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        remember = (
            request.form.get("remember") == "on"
        )

        if not email or not password:

            flash(
                "Please enter your email and password.",
                "error"
            )

            return redirect(url_for("auth.login"))

        user = User.query.filter_by(
            email=email
        ).first()

        if not user or not user.check_password(password):

            flash(
                "Invalid email or password.",
                "error"
            )

            return redirect(url_for("auth.login"))

        # Create authenticated session
        login_user(user, remember=remember)

        flash(
            f"Welcome back, {user.username}!",
            "success"
        )

        return redirect(
            url_for("dashboard.dashboard")
        )

    return render_template("login.html")


# ========================================
# USER LOGOUT
# ========================================

@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("auth.login"))
