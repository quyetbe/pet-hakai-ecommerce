"""
Routes Package.
Provides authentication decorators and blueprint registration.
"""

from functools import wraps
from flask import session, redirect, url_for, flash, request, g, current_app
from app.services.auth_service import AuthService


def login_required(view_func):
    """Decorator to protect routes requiring user authentication."""
    @wraps(view_func)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Vui lòng đăng nhập để tiếp tục.", "warning")
            return redirect(url_for("auth.login", next=request.url))
        return view_func(*args, **kwargs)
    return decorated_function


def manager_required(view_func):
    """Decorator to protect routes requiring manager or administrator privileges."""
    @wraps(view_func)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Vui lòng đăng nhập quyền quản lý.", "warning")
            return redirect(url_for("auth.login", next=request.url))

        user = AuthService.get_user_by_id(session["user_id"])
        if not user or not user.is_manager:
            flash("Bạn không có quyền truy cập trang quản trị.", "danger")
            return redirect(url_for("main.index"))
        return view_func(*args, **kwargs)
    return decorated_function


def admin_required(view_func):
    """Decorator to protect routes requiring strict administrator privileges."""
    @wraps(view_func)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Vui lòng đăng nhập quyền quản trị.", "warning")
            return redirect(url_for("auth.login", next=request.url))

        user = AuthService.get_user_by_id(session["user_id"])
        if not user or not user.is_admin:
            if user and user.is_manager:
                flash("Chức năng này chỉ dành riêng cho Quản trị viên (Admin).", "warning")
                return redirect(url_for("admin.dashboard"))
            flash("Bạn không có quyền truy cập trang quản trị.", "danger")
            return redirect(url_for("main.index"))
        return view_func(*args, **kwargs)
    return decorated_function
