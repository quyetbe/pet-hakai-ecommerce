"""
Unit and Integration Tests for Pet Supplies & Products Catalog and Checkout.
Tests ProductService queries, routes, product cart operations, and ACID checkout.
"""

from decimal import Decimal
import pytest
from app.database import db
from app.services.product_service import ProductService
from app.services.cart_service import CartService
from app.services.order_service import OrderService
from app.models.product import Product


def test_get_all_product_categories(app, init_db):
    """Test retrieving all pet product categories."""
    with app.app_context():
        cats = ProductService.get_all_product_categories()
        assert len(cats) >= 1
        assert cats[0].name == "Thức Ăn & Hạt Dinh Dưỡng"


def test_get_product_category_by_slug(app, init_db):
    """Test retrieving product category by slug."""
    with app.app_context():
        cat = ProductService.get_product_category_by_slug("thuc-an-hat")
        assert cat is not None
        assert cat.id == 1

        cat_none = ProductService.get_product_category_by_slug("non-existent")
        assert cat_none is None


def test_get_product_by_id(app, init_db):
    """Test retrieving a single product by ID."""
    with app.app_context():
        prod = ProductService.get_product_by_id(1)
        assert prod is not None
        assert prod.name == "Hạt Royal Canin Test 2kg"
        assert prod.formatted_price == "380.000 ₫"
        assert prod.is_available is True

        prod_none = ProductService.get_product_by_id(9999)
        assert prod_none is None


def test_search_and_filter_products(app, init_db):
    """Test searching and filtering products by keyword and price."""
    with app.app_context():
        # Keyword search
        res = ProductService.search_and_filter_products(query="Royal")
        assert res["total"] >= 1
        assert "Royal Canin" in res["items"][0].name

        # Price range filter
        res_price = ProductService.search_and_filter_products(min_price=300000, max_price=500000)
        assert res_price["total"] >= 1

        # Price out of range
        res_out = ProductService.search_and_filter_products(min_price=1000000)
        assert res_out["total"] == 0


def test_product_routes_views(client, init_db):
    """Test /products catalog and detail HTTP routes."""
    # 1. Product list page
    resp_list = client.get("/products")
    assert resp_list.status_code == 200
    html = resp_list.data.decode("utf-8")
    assert "Sản Phẩm &amp; Phụ Kiện" in html or "Sản Phẩm & Phụ Kiện" in html
    assert "Royal Canin" in html

    # 2. Product detail page
    resp_detail = client.get("/products/1")
    assert resp_detail.status_code == 200
    assert "Hạt Royal Canin Test 2kg" in resp_detail.data.decode("utf-8")

    # 3. Product category view
    resp_cat = client.get("/products/category/thuc-an-hat")
    assert resp_cat.status_code == 200

    # 4. Non-existent product 404
    resp_404 = client.get("/products/9999")
    assert resp_404.status_code == 404


def test_product_cart_and_checkout_e2e(client, init_db):
    """Test adding pet product to cart and completing checkout transaction."""
    with client.session_transaction() as sess:
        sess["cart"] = {}
        sess["user_id"] = 2

    # 1. Add product to cart via POST /cart/add
    resp_add = client.post(
        "/cart/add",
        json={"product_id": 1, "quantity": 2, "item_type": "product"},
        headers={"Content-Type": "application/json"},
    )
    assert resp_add.status_code == 200
    data = resp_add.get_json()
    assert data["success"] is True
    assert data["cart"]["total_items"] == 2

    # 2. View cart page
    resp_cart = client.get("/cart/")
    assert resp_cart.status_code == 200
    cart_html = resp_cart.data.decode("utf-8")
    assert "Hạt Royal Canin Test 2kg" in cart_html
    assert "760.000 ₫" in cart_html

    # 3. Checkout with product in cart
    resp_checkout = client.post(
        "/checkout",
        data={
            "recipient_name": "Trần Thị Khách",
            "recipient_phone": "0912345678",
            "shipping_address": "456 Đường Láng, Đống Đa, Hà Nội",
            "payment_method": "COD",
            "notes": "Giao giờ hành chính",
        },
        follow_redirects=True,
    )
    assert resp_checkout.status_code == 200
    success_html = resp_checkout.data.decode("utf-8")
    assert "Đặt Hàng Thành Công" in success_html
    assert "Trần Thị Khách" in success_html

    # 4. Verify product stock deducted in DB
    prod = db.session.get(Product, 1)
    assert prod.stock_quantity == 8  # 10 - 2 = 8
