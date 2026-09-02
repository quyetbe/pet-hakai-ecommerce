"""
Unit and Integration Tests for Admin Pet CRUD Management.
Tests Create, Read, Update, Delete, Status Toggle, and Access Control.
"""

import pytest
from app.database import db
from app.models.pet import Pet
from app.services.pet_service import PetService
from app.services.auth_service import AuthService


def test_admin_access_control(client, init_db):
    """Test that non-admin and guests cannot access admin routes."""
    # 1. Guest user
    resp_guest = client.get("/admin/pets", follow_redirects=True)
    assert "Đăng Nhập" in resp_guest.data.decode("utf-8")

    # 2. Customer user (Non-admin)
    with client.session_transaction() as sess:
        customer = AuthService.get_user_by_username("customer_test")
        sess["user_id"] = customer.id

    resp_customer = client.get("/admin/pets", follow_redirects=True)
    assert "Bạn không có quyền truy cập trang quản trị." in resp_customer.data.decode("utf-8")


def test_admin_list_pets_page(client, init_db):
    """Test admin accessing the pet dashboard."""
    with client.session_transaction() as sess:
        admin = AuthService.get_user_by_username("admin_test")
        sess["user_id"] = admin.id

    resp = client.get("/admin/pets")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    assert "Quản Lý Danh Mục" in html or "Quản Trị" in html
    assert "Thêm Thú Cưng Mới" in html
    assert "Poodle" in html


def test_pet_service_create_pet(app, init_db):
    """Test PetService.create_pet with valid and invalid inputs."""
    with app.app_context():
        # Valid creation
        pet, err = PetService.create_pet(
            name="Cún Shiba Inu Vàng",
            category_id=1,
            breed="Shiba Inu",
            price=15000000,
            stock_quantity=2,
            age_months=3,
            gender="MALE",
            description="Bé Shiba siêu đáng yêu, thuần chủng Nhật Bản",
            health_status="Đã tiêm 2 mũi 7 bệnh",
            is_vaccinated=True,
            image_url="https://images.unsplash.com/photo-shiba",
            status="AVAILABLE",
        )
        assert err is None
        assert pet is not None
        assert pet.id is not None
        assert pet.name == "Cún Shiba Inu Vàng"
        assert pet.price == 15000000

        # Invalid creation: Negative price
        _, err_price = PetService.create_pet(
            name="Test Pet",
            category_id=1,
            breed="Test",
            price=-100,
        )
        assert "không thể âm" in err_price

        # Invalid creation: Non-existent category
        _, err_cat = PetService.create_pet(
            name="Test Pet",
            category_id=9999,
            breed="Test",
            price=1000000,
        )
        assert "không hợp lệ" in err_cat


def test_pet_service_update_pet(app, init_db):
    """Test PetService.update_pet modifications."""
    with app.app_context():
        # Update existing pet 1
        updated, err = PetService.update_pet(
            pet_id=1,
            name="Cún Poodle Tiny Đỏ Cực Đẹp",
            category_id=1,
            breed="Poodle Tiny",
            price=5000000,
            stock_quantity=5,
            age_months=3,
            gender="FEMALE",
            description="Mô tả mới đã chỉnh sửa",
            health_status="Khỏe mạnh tuyệt đối",
            is_vaccinated=True,
            image_url="https://images.unsplash.com/new-poodle",
            status="AVAILABLE",
        )
        assert err is None
        assert updated.name == "Cún Poodle Tiny Đỏ Cực Đẹp"
        assert updated.stock_quantity == 5
        assert updated.gender == "FEMALE"

        # Update non-existent pet
        _, err_404 = PetService.update_pet(pet_id=9999, name="Fake", category_id=1, breed="B", price=100, stock_quantity=1)
        assert "Không tìm thấy" in err_404


def test_pet_service_toggle_and_delete(app, init_db):
    """Test toggling status and deleting a pet."""
    with app.app_context():
        # Create a temp pet with category_id=1
        temp_pet, err = PetService.create_pet(
            name="Cún Corgi Test Temp",
            category_id=1,
            breed="Corgi",
            price=2000000,
            stock_quantity=1,
        )
        assert err is None
        temp_id = temp_pet.id

        # Toggle status to HIDDEN
        ok, msg = PetService.toggle_pet_status(temp_id)
        assert ok is True
        pet = PetService.get_pet_by_id(temp_id)
        assert pet.status == "HIDDEN"

        # Delete pet
        del_ok, del_msg = PetService.delete_pet(temp_id)
        assert del_ok is True
        assert PetService.get_pet_by_id(temp_id) is None


def test_admin_http_crud_flow(client, init_db):
    """Test full HTTP flow for Admin Creating, Editing, and Deleting a Pet."""
    # Login as admin
    with client.session_transaction() as sess:
        admin = AuthService.get_user_by_username("admin_test")
        sess["user_id"] = admin.id

    # 1. GET create page
    resp_get_create = client.get("/admin/pets/create")
    assert resp_get_create.status_code == 200
    assert "Thêm Thú Cưng Mới" in resp_get_create.data.decode("utf-8")

    # 2. POST create pet
    resp_post_create = client.post(
        "/admin/pets/create",
        data={
            "name": "Mèo Sphynx Không Lông",
            "category_id": 2,
            "breed": "Sphynx",
            "price": "20000000",
            "stock_quantity": "1",
            "age_months": "4",
            "gender": "MALE",
            "description": "Bé Sphynx thuần chủng cực hiếm",
            "health_status": "Khỏe mạnh, tiêm đủ 3 mũi",
            "is_vaccinated": "on",
            "image_url": "https://images.unsplash.com/sphynx",
            "status": "AVAILABLE",
        },
        follow_redirects=True,
    )
    assert resp_post_create.status_code == 200
    html = resp_post_create.data.decode("utf-8")
    assert "Mèo Sphynx Không Lông" in html

    # Query created pet id
    sphynx = Pet.query.filter_by(name="Mèo Sphynx Không Lông").first()
    assert sphynx is not None

    # 3. GET edit page
    resp_get_edit = client.get(f"/admin/pets/{sphynx.id}/edit")
    assert resp_get_edit.status_code == 200
    assert "Chỉnh Sửa Thông Tin Thú Cưng" in resp_get_edit.data.decode("utf-8")

    # 4. POST edit pet
    resp_post_edit = client.post(
        f"/admin/pets/{sphynx.id}/edit",
        data={
            "name": "Mèo Sphynx Không Lông VIP",
            "category_id": 2,
            "breed": "Sphynx Canadian",
            "price": "22000000",
            "stock_quantity": "2",
            "age_months": "4",
            "gender": "MALE",
            "description": "Bé Sphynx VIP",
            "health_status": "Khỏe mạnh",
            "is_vaccinated": "on",
            "image_url": "https://images.unsplash.com/sphynx-vip",
            "status": "AVAILABLE",
        },
        follow_redirects=True,
    )
    assert resp_post_edit.status_code == 200
    assert "Mèo Sphynx Không Lông VIP" in resp_post_edit.data.decode("utf-8")

    # 5. POST toggle status
    resp_toggle = client.post(f"/admin/pets/{sphynx.id}/toggle-status", follow_redirects=True)
    assert resp_toggle.status_code == 200

    # 6. POST delete pet
    resp_delete = client.post(f"/admin/pets/{sphynx.id}/delete", follow_redirects=True)
    assert resp_delete.status_code == 200
    assert db.session.get(Pet, sphynx.id) is None


def test_admin_dashboard_metrics(client, init_db):
    """Test Admin Dashboard rendering business metrics and stats."""
    with client.session_transaction() as sess:
        admin = AuthService.get_user_by_username("admin_test")
        sess["user_id"] = admin.id

    resp = client.get("/admin/dashboard")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    assert "Trung Tâm Quản Trị" in html
    assert "Tổng Thú Cưng" in html
    assert "Tổng Phụ Kiện" in html
    assert "Tổng Đơn Hàng" in html


def test_admin_product_crud_service_and_http_flow(client, app, init_db):
    """Test Product CRUD service and HTTP routes for Admin."""
    from app.models.product import Product
    from app.services.product_service import ProductService

    # 1. Test ProductService Create & Update
    with app.app_context():
        prod, err = ProductService.create_product(
            name="Cát Vệ Sinh Đậu Nành Cature 6L",
            category_id=1,
            price=160000,
            stock_quantity=30,
            brand="Cature",
            description="Cát hữu cơ tan trong nước",
            image_url="https://images.unsplash.com/cature-cat",
        )
        assert err is None
        assert prod is not None
        prod_id = prod.id

        # Update product
        updated, err_up = ProductService.update_product(
            product_id=prod_id,
            name="Cát Vệ Sinh Đậu Nành Cature 6L Hương Trà Xanh",
            category_id=1,
            price=175000,
            stock_quantity=25,
            brand="Cature Clean",
        )
        assert err_up is None
        assert updated.price == 175000
        assert updated.brand == "Cature Clean"

        # Toggle status
        ok, _ = ProductService.toggle_product_status(prod_id)
        assert ok is True
        assert ProductService.get_product_by_id(prod_id).status == "HIDDEN"

    # 2. Test HTTP Routes for Product CRUD
    with client.session_transaction() as sess:
        admin = AuthService.get_user_by_username("admin_test")
        sess["user_id"] = admin.id

    # GET /admin/products
    resp_list = client.get("/admin/products")
    assert resp_list.status_code == 200
    assert "Quản Lý Sản Phẩm" in resp_list.data.decode("utf-8")

    # POST create product
    resp_create = client.post(
        "/admin/products/create",
        data={
            "name": "Bình Nước Treo Chuồng Tự Động 500ml",
            "category_id": 3,
            "brand": "Marukan",
            "price": "85000",
            "stock_quantity": "50",
            "description": "Bình nước bi inox không rỉ",
            "image_url": "https://images.unsplash.com/water-bottle",
            "status": "AVAILABLE",
        },
        follow_redirects=True,
    )
    assert resp_create.status_code == 200
    assert "Bình Nước Treo Chuồng" in resp_create.data.decode("utf-8")

    new_prod = Product.query.filter_by(name="Bình Nước Treo Chuồng Tự Động 500ml").first()
    assert new_prod is not None

    # POST edit product
    resp_edit = client.post(
        f"/admin/products/{new_prod.id}/edit",
        data={
            "name": "Bình Nước Treo Chuồng Tự Động 500ml Cao Cấp",
            "category_id": 3,
            "brand": "Marukan Japan",
            "price": "90000",
            "stock_quantity": "40",
            "status": "AVAILABLE",
        },
        follow_redirects=True,
    )
    assert resp_edit.status_code == 200
    assert "Bình Nước Treo Chuồng Tự Động 500ml Cao Cấp" in resp_edit.data.decode("utf-8")

    # POST delete product
    resp_del = client.post(f"/admin/products/{new_prod.id}/delete", follow_redirects=True)
    assert resp_del.status_code == 200
    assert ProductService.get_product_by_id(new_prod.id) is None

