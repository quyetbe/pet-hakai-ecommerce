"""
Unit and Integration Tests for Cart and Order Services.
Tests shopping cart management, exact financial arithmetic, and transactional checkout.
"""

import pytest
from decimal import Decimal
from app.database import db
from app.services.cart_service import CartService
from app.services.order_service import OrderService
from app.models.pet import Pet


def test_cart_operations(app, init_db):
    """Test adding, updating, and removing items in session cart."""
    with app.app_context():
        session = {}

        # 1. Add Pet 1 (Price 4,500,000)
        success, msg, details = CartService.add_to_cart(session, pet_id=1, quantity=1)
        assert success is True
        assert details["total_items"] == 1
        assert details["subtotal"] == Decimal("4500000.00")
        assert details["shipping_fee"] == Decimal("50000.00")  # under 5M -> 50k fee
        assert details["total_amount"] == Decimal("4550000.00")

        # 2. Update quantity to 2 -> Subtotal = 9,000,000 (Free shipping >= 5M)
        success, msg, details = CartService.update_quantity(session, pet_id=1, quantity=2)
        assert success is True
        assert details["total_items"] == 2
        assert details["subtotal"] == Decimal("9000000.00")
        assert details["shipping_fee"] == Decimal("0.00")
        assert details["total_amount"] == Decimal("9000000.00")

        # 3. Remove item from cart
        success, msg, details = CartService.remove_from_cart(session, pet_id=1)
        assert success is True
        assert details["total_items"] == 0
        assert details["subtotal"] == Decimal("0.00")


def test_checkout_transaction_success(app, init_db):
    """Test successful order checkout with atomic stock deduction."""
    with app.app_context():
        session = {}
        # Add 2 of Pet 1 (Initial stock: 3)
        CartService.add_to_cart(session, pet_id=1, quantity=2)

        order, err = OrderService.checkout(
            session=session,
            user_id=2,
            recipient_name="Nguyễn Văn A",
            recipient_phone="0912345678",
            shipping_address="123 Đường Cầu Giấy, Hà Nội",
            payment_method="COD",
            notes="Giao buổi sáng",
        )

        assert err is None
        assert order is not None
        assert order.order_code.startswith("ORD-")
        assert order.subtotal == Decimal("9000000.00")
        assert order.total_amount == Decimal("9000000.00")
        assert len(order.items) == 1
        assert order.items[0].quantity == 2

        # Verify stock quantity was deducted from 3 to 1
        pet = db.session.get(Pet, 1)
        assert pet.stock_quantity == 1
        assert pet.status == "AVAILABLE"

        # Verify session cart was cleared
        assert session["cart"] == {}


def test_checkout_insufficient_stock_rollback(app, init_db):
    """Test transactional rollback when cart quantity exceeds current stock."""
    with app.app_context():
        session = {}
        # Force add quantity 5 to session (stock is only 3)
        session["cart"] = {"1": 5}

        order, err = OrderService.checkout(
            session=session,
            user_id=2,
            recipient_name="Nguyễn Văn B",
            recipient_phone="0912345678",
            shipping_address="123 Cầu Giấy",
        )

        assert order is None
        assert "không đủ số lượng" in err.lower()

        # Verify stock was NOT deducted (ACID rollback)
        pet = db.session.get(Pet, 1)
        assert pet.stock_quantity == 3


def test_checkout_validation_errors(app, init_db):
    """Test validation errors for empty cart and invalid recipient details."""
    with app.app_context():
        session = {}

        # Empty cart checkout
        order, err = OrderService.checkout(
            session=session,
            user_id=2,
            recipient_name="Nguyễn Văn C",
            recipient_phone="0912345678",
            shipping_address="123 Cầu Giấy",
        )
        assert order is None
        assert "trống" in err.lower()

        # Invalid phone number
        session["cart"] = {"1": 1}
        order2, err2 = OrderService.checkout(
            session=session,
            user_id=2,
            recipient_name="Nguyễn Văn D",
            recipient_phone="123",
            shipping_address="123 Cầu Giấy",
        )
        assert order2 is None
        assert "số điện thoại" in err2.lower()


def test_cart_ajax_endpoints(client, init_db):
    """Test Cart API endpoints via AJAX JSON requests."""
    # 1. Add to cart via JSON
    resp = client.post(
        "/cart/add",
        json={"pet_id": 1, "quantity": 1},
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert data["cart"]["total_items"] == 1

    # 2. View Cart Page
    cart_page = client.get("/cart/")
    assert cart_page.status_code == 200
    assert "Poodle" in cart_page.get_data(as_text=True)


def test_order_vietqr_and_tracking_model_properties(app, init_db):
    """Test Order VietQR URL generation, bank info, and tracking step progress."""
    with app.app_context():
        session = {}
        CartService.add_to_cart(session, pet_id=1, quantity=1)

        order, err = OrderService.checkout(
            session=session,
            user_id=2,
            recipient_name="Phạm Thị QR",
            recipient_phone="0988776655",
            shipping_address="789 Kim Mã, Ba Đình, Hà Nội",
            payment_method="BANKING",
            notes="Quét mã VietQR",
        )
        assert err is None
        assert order.payment_method == "BANKING"
        assert order.payment_status == "PENDING"
        assert order.order_status == "PENDING"
        assert order.tracking_step == 1

        # Test VietQR URL and Bank info
        assert "vietqr.io" in order.vietqr_url
        assert "MB-033320012005" in order.vietqr_url
        assert order.bank_info["bank_code"] == "MB"
        assert order.bank_info["account_number"] == "033320012005"
        assert order.order_code in order.bank_info["memo"]

        # Test tracking step transitions
        OrderService.update_order_status(order.id, "PROCESSING")
        assert order.tracking_step == 2

        OrderService.update_order_status(order.id, "SHIPPED")
        assert order.tracking_step == 3

        OrderService.update_order_status(order.id, "DELIVERED")
        assert order.tracking_step == 4

        OrderService.update_payment_status(order.id, "PAID")
        assert order.payment_status == "PAID"


def test_checkout_requires_login_and_redirects_guest(client, init_db):
    """Test that accessing /checkout without login redirects to /auth/login with warning."""
    # 1. Add item to cart as guest
    client.post("/cart/add", json={"pet_id": 1, "quantity": 1}, headers={"Content-Type": "application/json"})

    # 2. Try GET /checkout as guest
    resp_get = client.get("/checkout", follow_redirects=False)
    assert resp_get.status_code == 302
    assert "/auth/login" in resp_get.location
    assert "next=" in resp_get.location

    # 3. Follow redirect to login page and check notice
    resp_followed = client.get("/checkout", follow_redirects=True)
    assert resp_followed.status_code == 200
    html = resp_followed.get_data(as_text=True)
    assert "Đăng nhập" in html
    assert "bảo hành" in html or "đặt hàng" in html


def test_public_order_tracking_route(client, init_db):
    """Test /orders/track public tracking search page with valid and invalid order codes."""
    # 1. First create an order as logged-in user
    with client.session_transaction() as sess:
        sess["cart"] = {}
        sess["user_id"] = 2

    client.post("/cart/add", json={"pet_id": 1, "quantity": 1}, headers={"Content-Type": "application/json"})

    resp_post = client.post(
        "/checkout",
        data={
            "recipient_name": "Lê Văn Theo Dõi",
            "recipient_phone": "0933445566",
            "shipping_address": "101 Cầu Giấy, Hà Nội",
            "payment_method": "BANKING",
        },
        follow_redirects=True,
    )
    assert resp_post.status_code == 200
    html = resp_post.data.decode("utf-8")
    assert "VietQR" in html or "vietqr" in html

    # Query created order
    order = OrderService.track_order(order_code="", phone="")
    # Fetch latest created order
    latest_order = OrderService.get_user_orders(2)
    if not latest_order:
        from app.models.order import Order
        latest_order = [Order.query.order_by(Order.id.desc()).first()]
    code = latest_order[0].order_code

    # 2. Track with valid code
    resp_track = client.get(f"/orders/track?code={code}")
    assert resp_track.status_code == 200
    track_html = resp_track.data.decode("utf-8")
    assert code in track_html
    assert "Lê Văn Theo Dõi" in track_html
    assert "Tiếp nhận đơn" in track_html

    # 3. Track with invalid code
    resp_invalid = client.get("/orders/track?code=ORD-INVALID-9999")
    assert resp_invalid.status_code == 200
    assert "Không tìm thấy đơn hàng" in resp_invalid.data.decode("utf-8")


def test_admin_orders_management(client, init_db):
    """Test Admin viewing all customer orders and updating status."""
    from app.services.auth_service import AuthService
    from app.models.order import Order

    # Login as admin
    with client.session_transaction() as sess:
        admin = AuthService.get_user_by_username("admin_test")
        sess["user_id"] = admin.id

    # 1. View /admin/orders
    resp = client.get("/admin/orders")
    assert resp.status_code == 200
    assert "Quản Lý Đơn Hàng" in resp.data.decode("utf-8")

    # 2. Update order status via POST /admin/orders/<id>/update-status
    order = Order.query.first()
    if order:
        resp_update = client.post(
            f"/admin/orders/{order.id}/update-status",
            data={"order_status": "SHIPPED"},
            follow_redirects=True,
        )
        assert resp_update.status_code == 200
        assert order.order_status == "SHIPPED"

        # 3. Update payment status via POST /admin/orders/<id>/update-payment
        resp_pay = client.post(
            f"/admin/orders/{order.id}/update-payment",
            data={"payment_status": "PAID"},
            follow_redirects=True,
        )
        assert resp_pay.status_code == 200
        assert order.payment_status == "PAID"


def test_qr_instant_payment_confirmation(client, init_db):
    """Test clicking 'Đã Nhận Tiền / Xác Nhận Thanh Toán' button for a VietQR order."""
    from app.services.order_service import OrderService

    with client.session_transaction() as sess:
        sess["cart"] = {}
        sess["user_id"] = 2

    # 1. Add pet and checkout with BANKING
    client.post("/cart/add", json={"pet_id": 1, "quantity": 1}, headers={"Content-Type": "application/json"})
    resp_co = client.post(
        "/checkout",
        data={
            "recipient_name": "Trần Thị QR Test",
            "recipient_phone": "0911223344",
            "shipping_address": "88 Cầu Giấy, Hà Nội",
            "payment_method": "BANKING",
        },
        follow_redirects=True,
    )
    assert resp_co.status_code == 200
    html = resp_co.get_data(as_text=True)
    assert "Đã Nhận Tiền" in html or "Xác Nhận Thanh Toán" in html

    # Get latest created order
    latest = OrderService.get_user_orders(2)[0]
    assert latest.payment_status == "PENDING"
    assert latest.order_status == "PENDING"

    # 2. Click 'Đã Nhận Tiền' button via POST /orders/<order_code>/confirm-payment
    resp_confirm = client.post(
        f"/orders/{latest.order_code}/confirm-payment",
        data={"next": f"/checkout/success/{latest.order_code}"},
        follow_redirects=True,
    )
    assert resp_confirm.status_code == 200
    confirm_html = resp_confirm.get_data(as_text=True)
    assert "Đã nhận tiền" in confirm_html or "thành công" in confirm_html

    # Check updated status in DB
    reloaded = OrderService.get_order_by_id(latest.id)
    assert reloaded.payment_status == "PAID"
    assert reloaded.order_status == "PROCESSING"
    assert reloaded.tracking_step >= 2

