"""
Unit and Integration Tests for Authentication System.
Tests registration validation, secure password hashing, and user authentication.
"""

import pytest
from app.services.auth_service import AuthService
from app.models.user import User


def test_register_user_success(app, init_db):
    """Test successful user registration with valid credentials."""
    with app.app_context():
        user, err = AuthService.register_user(
            username="newuser",
            email="newuser@test.com",
            password="SecurePassword123",
            full_name="New Test User",
            phone="0912345678",
            address="Hanoi",
        )
        assert err is None
        assert user is not None
        assert user.username == "newuser"
        assert user.email == "newuser@test.com"
        assert user.role == "CUSTOMER"
        assert user.check_password("SecurePassword123") is True
        assert user.check_password("WrongPassword") is False


def test_register_user_invalid_email(app, init_db):
    """Test registration with invalid email format."""
    with app.app_context():
        user, err = AuthService.register_user(
            username="invalidemail",
            email="not-an-email",
            password="SecurePassword123",
            full_name="Invalid Email User",
        )
        assert user is None
        assert "email không hợp lệ" in err.lower()


def test_register_user_short_password(app, init_db):
    """Test registration with password under 6 characters."""
    with app.app_context():
        user, err = AuthService.register_user(
            username="shortpass",
            email="shortpass@test.com",
            password="123",
            full_name="Short Pass User",
        )
        assert user is None
        assert "tối thiểu 6 ký tự" in err.lower()


def test_register_user_duplicate_username(app, init_db):
    """Test registration with an existing username."""
    with app.app_context():
        user, err = AuthService.register_user(
            username="customer_test",
            email="another_email@test.com",
            password="SecurePassword123",
            full_name="Duplicate User",
        )
        assert user is None
        assert "đã tồn tại" in err.lower()


def test_register_user_duplicate_email(app, init_db):
    """Test registration with an existing email."""
    with app.app_context():
        user, err = AuthService.register_user(
            username="unique_username",
            email="customer@test.com",
            password="SecurePassword123",
            full_name="Duplicate Email User",
        )
        assert user is None
        assert "đã được sử dụng" in err.lower()


def test_authenticate_user_success(app, init_db):
    """Test authentication with correct username/email and password."""
    with app.app_context():
        # Authenticate by username
        user, err = AuthService.authenticate_user("customer_test", "Customer@123")
        assert err is None
        assert user is not None
        assert user.username == "customer_test"

        # Authenticate by email
        user2, err2 = AuthService.authenticate_user("customer@test.com", "Customer@123")
        assert err2 is None
        assert user2 is not None
        assert user2.id == user.id


def test_authenticate_user_wrong_password(app, init_db):
    """Test authentication failure on incorrect password ([Login-5])."""
    with app.app_context():
        user, err = AuthService.authenticate_user("customer_test", "WrongPassword!")
        assert user is None
        assert "sai tên đăng nhập hoặc mật khẩu" in err.lower()


def test_authenticate_user_nonexistent(app, init_db):
    """Test authentication failure on nonexistent user ([Login-4])."""
    with app.app_context():
        user, err = AuthService.authenticate_user("ghost_user", "AnyPassword")
        assert user is None
        assert "sai tên đăng nhập hoặc mật khẩu" in err.lower()


def test_authenticate_empty_email(app, init_db):
    """Test [Login-1]: Empty email validation."""
    with app.app_context():
        user, err = AuthService.authenticate_user("", "123456")
        assert user is None
        assert err == "Email không được để trống"


def test_authenticate_empty_password(app, init_db):
    """Test [Login-2]: Empty password validation."""
    with app.app_context():
        user, err = AuthService.authenticate_user("customer@test.com", "")
        assert user is None
        assert err == "Mật khẩu không được để trống."


def test_authenticate_linhdtt_account(app, init_db):
    """Test [Login-3]: Successful authentication with linhdtt account."""
    with app.app_context():
        user, err = AuthService.authenticate_user("linhdtt@gmail.com", "123456")
        assert err is None
        assert user is not None
        assert user.username == "linhdtt"
        assert user.email == "linhdtt@gmail.com"


def test_auth_routes_e2e(client, init_db):
    """Test HTTP routes for login, profile access, and logout."""
    # 1. Login via POST
    response = client.post(
        "/auth/login",
        data={"identifier": "customer_test", "password": "Customer@123"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Customer Tester" in html or "Chào mừng" in html

    # 2. Access protected profile page
    profile_resp = client.get("/auth/profile")
    assert profile_resp.status_code == 200
    assert "customer_test" in profile_resp.get_data(as_text=True)

    # 3. Logout
    logout_resp = client.get("/auth/logout", follow_redirects=True)
    assert logout_resp.status_code == 200
    assert "đăng xuất thành công" in logout_resp.get_data(as_text=True).lower()
