"""
Unit and Integration Tests for Manager Role and Authorization.
Tests role properties, manager access permissions, admin-only restrictions,
and user role update mechanisms.
"""

import pytest
from app.services.auth_service import AuthService
from app.models.user import User


def test_user_role_properties(app, init_db):
    """Test is_admin, is_manager, and is_staff properties on User model."""
    with app.app_context():
        customer = AuthService.get_user_by_username("customer_test")
        manager = AuthService.get_user_by_username("manager_test")
        admin = AuthService.get_user_by_username("admin_test")

        # Customer checks
        assert customer.is_admin is False
        assert customer.is_manager is False
        assert customer.is_staff is False

        # Manager checks
        assert manager.is_admin is False
        assert manager.is_manager is True
        assert manager.is_staff is True

        # Admin checks
        assert admin.is_admin is True
        assert admin.is_manager is True
        assert admin.is_staff is True


def test_manager_access_to_management_routes(client, init_db):
    """Test that a Manager can access dashboard, pets list, products list, and orders list."""
    with client.session_transaction() as sess:
        manager = AuthService.get_user_by_username("manager_test")
        sess["user_id"] = manager.id
        sess["role"] = manager.role

    # 1. Dashboard
    resp_dash = client.get("/admin/dashboard")
    assert resp_dash.status_code == 200
    assert "Trung Tâm" in resp_dash.data.decode("utf-8")

    # 2. Pets List
    resp_pets = client.get("/admin/pets")
    assert resp_pets.status_code == 200
    assert "Quản lý Thú Cưng" in resp_pets.data.decode("utf-8") or "Quản Lý Danh Mục" in resp_pets.data.decode("utf-8")

    # 3. Products List
    resp_prods = client.get("/admin/products")
    assert resp_prods.status_code == 200

    # 4. Orders List
    resp_orders = client.get("/admin/orders")
    assert resp_orders.status_code == 200


def test_manager_cannot_delete_pet(client, init_db):
    """Test that a Manager cannot permanently delete a pet (Admin-only)."""
    with client.session_transaction() as sess:
        manager = AuthService.get_user_by_username("manager_test")
        sess["user_id"] = manager.id
        sess["role"] = manager.role

    # Attempt to delete pet 1
    resp = client.post("/admin/pets/1/delete", follow_redirects=True)
    html = resp.data.decode("utf-8")
    assert "Chức năng này chỉ dành riêng cho Quản trị viên" in html


def test_manager_cannot_delete_product(client, init_db):
    """Test that a Manager cannot permanently delete a product (Admin-only)."""
    with client.session_transaction() as sess:
        manager = AuthService.get_user_by_username("manager_test")
        sess["user_id"] = manager.id
        sess["role"] = manager.role

    # Attempt to delete product
    resp = client.post("/admin/products/1/delete", follow_redirects=True)
    html = resp.data.decode("utf-8")
    assert "Chức năng này chỉ dành riêng cho Quản trị viên" in html


def test_manager_cannot_access_user_management(client, init_db):
    """Test that a Manager cannot access user management (/admin/users)."""
    with client.session_transaction() as sess:
        manager = AuthService.get_user_by_username("manager_test")
        sess["user_id"] = manager.id
        sess["role"] = manager.role

    resp = client.get("/admin/users", follow_redirects=True)
    html = resp.data.decode("utf-8")
    assert "Chức năng này chỉ dành riêng cho Quản trị viên" in html


def test_customer_cannot_access_manager_routes(client, init_db):
    """Test that a regular Customer cannot access manager routes."""
    with client.session_transaction() as sess:
        customer = AuthService.get_user_by_username("customer_test")
        sess["user_id"] = customer.id
        sess["role"] = customer.role

    resp = client.get("/admin/dashboard", follow_redirects=True)
    html = resp.data.decode("utf-8")
    assert "Bạn không có quyền truy cập trang quản trị." in html


def test_admin_can_access_user_management(client, init_db):
    """Test that an Admin can access /admin/users and see user list."""
    with client.session_transaction() as sess:
        admin = AuthService.get_user_by_username("admin_test")
        sess["user_id"] = admin.id
        sess["role"] = admin.role

    resp = client.get("/admin/users")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    assert "Quản Lý Tài Khoản &amp; Phân Quyền" in html or "Quản Lý Tài Khoản & Phân Quyền" in html
    assert "customer_test" in html
    assert "manager_test" in html


def test_admin_update_user_role(app, client, init_db):
    """Test that an Admin can promote a Customer to Manager."""
    with client.session_transaction() as sess:
        admin = AuthService.get_user_by_username("admin_test")
        sess["user_id"] = admin.id
        sess["role"] = admin.role

    with app.app_context():
        customer = AuthService.get_user_by_username("customer_test")
        assert customer.role == "CUSTOMER"

        # Update customer to MANAGER
        resp = client.post(
            f"/admin/users/{customer.id}/update-role",
            data={"role": "MANAGER"},
            follow_redirects=True,
        )
        assert resp.status_code == 200

        updated_customer = AuthService.get_user_by_id(customer.id)
        assert updated_customer.role == "MANAGER"
        assert updated_customer.is_manager is True


def test_admin_cannot_demote_self(app, client, init_db):
    """Test that an Admin cannot demote themselves to prevent lockout."""
    with client.session_transaction() as sess:
        admin = AuthService.get_user_by_username("admin_test")
        sess["user_id"] = admin.id
        sess["role"] = admin.role

    with app.app_context():
        resp = client.post(
            f"/admin/users/{admin.id}/update-role",
            data={"role": "CUSTOMER"},
            follow_redirects=True,
        )
        html = resp.data.decode("utf-8")
        assert "Bạn không thể tự hạ quyền Quản trị viên" in html

        current_admin = AuthService.get_user_by_id(admin.id)
        assert current_admin.role == "ADMIN"
