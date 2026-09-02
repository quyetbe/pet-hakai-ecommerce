"""
End-to-End (E2E) Integration Tests for Complete Pet E-commerce User Flow.
Simulates: Registration -> Login -> Catalog -> AI Consultation -> Add to Cart -> Checkout -> Order History.
"""

import pytest


def test_full_ecommerce_e2e_user_journey(client, init_db):
    """
    Executes a complete E2E scenario:
    1. Register a new user
    2. Login with registered credentials
    3. Browse pet list and view pet details
    4. Consult AI Chatbot
    5. Add pet to cart
    6. Proceed to checkout and place order
    7. View order confirmation and check order history
    """
    # 1. Register
    reg_resp = client.post(
        "/auth/register",
        data={
            "username": "viet_customer",
            "email": "viet.customer@gmail.com",
            "password": "Password@123",
            "confirm_password": "Password@123",
            "full_name": "Nguyen Viet",
            "phone": "0977888999",
            "address": "456 Hoan Kiem, Hanoi",
        },
        follow_redirects=True,
    )
    assert reg_resp.status_code == 200
    reg_html = reg_resp.get_data(as_text=True)
    assert "Đăng nhập" in reg_html or "thành công" in reg_html

    # 2. Login
    login_resp = client.post(
        "/auth/login",
        data={"identifier": "viet_customer", "password": "Password@123"},
        follow_redirects=True,
    )
    assert login_resp.status_code == 200
    login_html = login_resp.get_data(as_text=True)
    assert "Nguyen Viet" in login_html or "Thành công" in login_html or "Pet Hakai" in login_html

    # 3. View Pet List & Detail
    catalog_resp = client.get("/pets")
    assert catalog_resp.status_code == 200
    assert "Poodle" in catalog_resp.get_data(as_text=True)

    detail_resp = client.get("/pets/1")
    assert detail_resp.status_code == 200
    assert "Poodle" in detail_resp.get_data(as_text=True)

    # 4. Chat with AI
    ai_resp = client.post(
        "/api/chat",
        json={"message": "Tư vấn cách chăm sóc Poodle con"},
        headers={"Content-Type": "application/json"},
    )
    assert ai_resp.status_code == 200
    assert ai_resp.get_json()["success"] is True

    # 5. Add Pet to Cart
    add_cart_resp = client.post(
        "/cart/add",
        json={"pet_id": 1, "quantity": 1},
        headers={"Content-Type": "application/json"},
    )
    assert add_cart_resp.status_code == 200
    assert add_cart_resp.get_json()["success"] is True

    # 6. View Cart
    cart_resp = client.get("/cart/")
    assert cart_resp.status_code == 200
    assert "Poodle" in cart_resp.get_data(as_text=True)

    # 7. Checkout & Place Order
    checkout_resp = client.post(
        "/checkout",
        data={
            "recipient_name": "Nguyen Viet",
            "recipient_phone": "0977888999",
            "shipping_address": "456 Hoan Kiem, Hanoi",
            "payment_method": "COD",
            "notes": "Mang lồng vận chuyển sạch sẽ giúp tôi",
        },
        follow_redirects=True,
    )
    assert checkout_resp.status_code == 200
    checkout_html = checkout_resp.get_data(as_text=True)
    assert "Đặt Hàng Thành Công" in checkout_html or "ORD-" in checkout_html

    # 8. View Order History
    history_resp = client.get("/orders")
    assert history_resp.status_code == 200
    assert "ORD-" in history_resp.get_data(as_text=True)
