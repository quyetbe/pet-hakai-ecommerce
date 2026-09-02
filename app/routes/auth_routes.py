"""
Authentication Routes Blueprint.
Handles login, registration, logout, and user profile management.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.services.auth_service import AuthService
from app.routes import login_required

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Customer registration endpoint with auto-login and checkout redirect."""
    next_url = request.args.get("next") or request.form.get("next", "")

    if "user_id" in session:
        if next_url and next_url.startswith("/"):
            return redirect(next_url)
        return redirect(url_for("main.index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        if password != confirm_password:
            flash("Mật khẩu xác nhận không khớp.", "danger")
            return render_template(
                "auth/register.html",
                username=username,
                email=email,
                full_name=full_name,
                phone=phone,
                address=address,
                next_url=next_url,
            )

        user, err = AuthService.register_user(
            username=username,
            email=email,
            password=password,
            full_name=full_name,
            phone=phone,
            address=address,
        )

        if err:
            flash(err, "danger")
            return render_template(
                "auth/register.html",
                username=username,
                email=email,
                full_name=full_name,
                phone=phone,
                address=address,
                next_url=next_url,
            )

        # Auto-login newly registered user
        session.clear()
        session["user_id"] = user.id
        session["username"] = user.username
        session["full_name"] = user.full_name
        session["role"] = user.role
        session.permanent = True

        flash(f"Đăng ký tài khoản thành công! Chào mừng {user.full_name} đến với Pet Hakai.", "success")
        if next_url and next_url.startswith("/"):
            return redirect(next_url)
        return redirect(url_for("main.index"))

    return render_template("auth/register.html", next_url=next_url)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """User login endpoint with safe next URL redirection."""
    next_url = request.args.get("next") or request.form.get("next", "")

    if "user_id" in session:
        if next_url and next_url.startswith("/"):
            return redirect(next_url)
        return redirect(url_for("main.index"))

    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")

        user, err = AuthService.authenticate_user(identifier, password)

        if err or not user:
            flash(err or "Tài khoản hoặc mật khẩu không chính xác.", "danger")
            return render_template("auth/login.html", identifier=identifier, next_url=next_url)

        # Set session data
        session.clear()
        session["user_id"] = user.id
        session["username"] = user.username
        session["full_name"] = user.full_name
        session["role"] = user.role
        session.permanent = True

        flash(f"Chào mừng bạn quay trở lại, {user.full_name}!", "success")

        # Prevent Open Redirect Vulnerability
        if next_url and next_url.startswith("/"):
            return redirect(next_url)
        return redirect(url_for("main.index"))

    return render_template("auth/login.html", next_url=next_url)


@auth_bp.route("/logout")
def logout():
    """Logs out current user and resets session."""
    session.clear()
    flash("Bạn đã đăng xuất thành công.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/profile")
@login_required
def profile():
    """Displays user profile details."""
    user = AuthService.get_user_by_id(session["user_id"])
    if not user:
        session.clear()
        return redirect(url_for("auth.login"))
    return render_template("auth/profile.html", user=user)
