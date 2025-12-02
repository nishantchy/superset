"""
Hybrid Authentication Blueprint
Provides form-based login alongside OAuth authentication for Superset
"""

import logging
from flask import Blueprint, request, redirect, flash, g, jsonify
from flask_login import login_user
from flask_appbuilder.security.sqla.models import User
from werkzeug.security import check_password_hash, generate_password_hash
from superset import db
from datetime import datetime

logger = logging.getLogger(__name__)

hybrid_auth_bp = Blueprint("hybrid_auth", __name__)


def hybrid_login():
    """
    Handle form-based login (email/password) alongside OAuth.

    This route is registered separately to work with AUTH_OAUTH,
    which doesn't provide form-based login routes by default.
    """
    try:
        logger.info("hybrid_login handler called at /auth/login")

        # Extract credentials from form
        username = request.form.get("username")
        password = request.form.get("password")
        csrf_token = request.form.get("csrf_token") or request.form.get("CSRF_TOKEN")

        logger.info(
            f"Login attempt - username: {username}, password provided: {bool(password)}"
        )

        if not username or not password:
            logger.warning("Login attempt with missing username or password")
            return redirect("/login/")

        # Query user by username
        user = db.session.query(User).filter_by(username=username).first()
        logger.info(f"User lookup: found={user is not None}, username={username}")

        if user:
            logger.info(
                f"User object details - has_password: {bool(user.password)}, is_active: {user.is_active}"
            )
            logger.info(f"User password field value: {user.password}")
            logger.info(f"User password field type: {type(user.password)}")

            if user.password and user.is_active:
                # Validate password using werkzeug's security functions (Flask-AppBuilder uses this)
                try:
                    pwd_check = check_password_hash(user.password, password)
                    logger.info(f"Password check result: {pwd_check}")
                    if pwd_check:
                        login_user(user)
                        logger.info(f"User {username} logged in via form-based login")
                        next_url = request.args.get("next", "/")
                        return redirect(next_url)
                    else:
                        logger.warning(f"Password check failed for user: {username}")
                except Exception as pwd_err:
                    logger.error(
                        f"Exception during password check: {pwd_err}", exc_info=True
                    )
            else:
                logger.warning(
                    f"User check failed - has_password: {bool(user.password) if user else 'N/A'}, is_active: {user.is_active if user else 'N/A'}"
                )
        else:
            logger.warning(f"User not found: {username}")

        logger.warning(f"Failed login attempt for user: {username}")
        flash("Invalid username or password", "danger")
        next_url = request.args.get("next", "")
        if next_url:
            return redirect(f"/login/?next={next_url}")
        else:
            return redirect("/login/")

    except Exception as e:
        logger.error(f"Error in form-based login: {e}", exc_info=True)
        flash("Login error occurred", "danger")
        return redirect("/login/")


def hybrid_register():
    """
    Handle user registration (email/username/password signup).
    Creates a pending user registration that requires email activation.
    """
    try:
        logger.info("hybrid_register handler called at /register/form")

        # Extract registration form data
        username = request.form.get("username")
        first_name = request.form.get("first_name")
        last_name = request.form.get("last_name")
        email = request.form.get("email")
        password = request.form.get("password")
        conf_password = request.form.get("conf_password")

        logger.info(f"Registration attempt - username: {username}, email: {email}")

        # Validate required fields
        if not all([username, email, password, conf_password]):
            logger.warning("Registration attempt with missing required fields")
            return redirect("/register/?error=missing_fields")

        # Validate password confirmation
        if password != conf_password:
            logger.warning(f"Password mismatch for registration: {username}")
            return redirect("/register/?error=password_mismatch")

        # Check if user already exists
        existing_user = (
            db.session.query(User)
            .filter((User.username == username) | (User.email == email))
            .first()
        )
        if existing_user:
            logger.warning(
                f"User already exists - username: {username}, email: {email}"
            )
            return redirect("/register/?error=user_exists")

        # Get Flask-AppBuilder app context
        from flask import current_app

        app = current_app
        sm = app.appbuilder.sm

        try:
            # Register the user (will create pending registration requiring email activation)
            user = sm.add_user(
                username=username,
                first_name=first_name or "",
                last_name=last_name or "",
                email=email,
                password=password,
                role=sm.find_role(sm.auth_user_registration_role),
            )
            logger.info(f"User registered successfully: {username} - {email}")

            # Return success (user will see activation email message)
            return redirect("/register/activation/")
        except Exception as reg_err:
            logger.error(f"Error during user registration: {reg_err}", exc_info=True)
            return redirect("/register/?error=registration_failed")

    except Exception as e:
        logger.error(f"Error in form-based registration: {e}", exc_info=True)
        return redirect("/register/?error=server_error")


# Register the routes and mark as CSRF exempt
hybrid_auth_bp.add_url_rule(
    "/auth/login", "hybrid_login", hybrid_login, methods=["POST"]
)
hybrid_login.csrf_exempt = True

hybrid_auth_bp.add_url_rule(
    "/register/form", "hybrid_register", hybrid_register, methods=["POST"]
)
hybrid_register.csrf_exempt = True


def register_hybrid_auth_blueprint(app):
    """
    Register the hybrid authentication blueprint with the Flask app.
    Provides form-based login alongside OAuth authentication.
    """
    app.register_blueprint(hybrid_auth_bp)

    # Exempt the login endpoint from CSRF protection
    csrf_protect = app.extensions.get("csrf")
    if csrf_protect:
        original_protect = csrf_protect.protect

        def patched_protect():
            """Protect with exemption for /auth/login."""
            if request.path == "/auth/login" and request.method == "POST":
                return  # Skip CSRF validation for /auth/login
            return original_protect()

        csrf_protect.protect = patched_protect
        logger.info("CSRF protection patched for /auth/login endpoint")

    logger.info("Hybrid authentication blueprint registered")
