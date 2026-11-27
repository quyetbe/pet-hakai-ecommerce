"""
Pytest Test Configuration and Fixtures.
Provides in-memory SQLite test database and client fixtures for isolated test runs.
"""

import pytest
from decimal import Decimal
from app import create_app
from app.database import db
from app.models.user import User
from app.models.pet import Category, Pet


@pytest.fixture
def app():
    """Creates a Flask application instance configured for testing."""
    app = create_app("testing")

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """A test client for sending HTTP requests."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test CLI runner."""
    return app.test_cli_runner()


@pytest.fixture
def init_db(app):
    """Populates test database with standard fixture data."""
    with app.app_context():
        # Add Categories
        cat_dog = Category(id=1, name="Chó Cảnh", slug="cho-canh", description="Chó cảnh thuần chủng", icon="fa-dog")
        cat_cat = Category(id=2, name="Mèo Cảnh", slug="meo-canh", description="Mèo cảnh đáng yêu", icon="fa-cat")
        db.session.add_all([cat_dog, cat_cat])

        # Add Users
        admin = User(
            username="admin_test",
            email="admin@test.com",
            full_name="Admin Tester",
            phone="0901112233",
            address="Hanoi",
            role="ADMIN"
        )
        admin.set_password("Admin@123")

        customer = User(
            username="customer_test",
            email="customer@test.com",
            full_name="Customer Tester",
            phone="0988776655",
            address="123 Test Street, Hanoi",
            role="CUSTOMER"
        )
        customer.set_password("Customer@123")

        manager = User(
            username="manager_test",
            email="manager@test.com",
            full_name="Manager Tester",
            phone="0862140010",
            address="456 Test Ave, Hanoi",
            role="MANAGER"
        )
        manager.set_password("Manager@123")

        linhdtt = User(
            username="linhdtt",
            email="linhdtt@gmail.com",
            full_name="Đỗ Thị Thùy Linh",
            phone="0912345678",
            address="Hanoi",
            role="CUSTOMER"
        )
        linhdtt.set_password("123456")

        db.session.add_all([admin, manager, customer, linhdtt])

        # Add Pets
        pet1 = Pet(
            id=1,
            category_id=1,
            name="Cún Poodle Tiny Test",
            breed="Poodle Tiny",
            age_months=3,
            gender="MALE",
            price=Decimal("4500000.00"),
            stock_quantity=3,
            description="Poodle xinh xắn",
            health_status="Đã tiêm phòng",
            is_vaccinated=True,
            image_url="https://example.com/poodle.jpg",
            status="AVAILABLE",
        )
        pet2 = Pet(
            id=2,
            category_id=2,
            name="Mèo Ragdoll Test",
            breed="Ragdoll",
            age_months=4,
            gender="FEMALE",
            price=Decimal("12000000.00"),
            stock_quantity=1,
            description="Ragdoll mắt xanh",
            health_status="Đã tiêm 3 mũi",
            is_vaccinated=True,
            image_url="https://example.com/ragdoll.jpg",
            status="AVAILABLE",
        )
        pet3 = Pet(
            id=3,
            category_id=1,
            name="Corgi Hết Hàng",
            breed="Corgi",
            age_months=2,
            gender="MALE",
            price=Decimal("8000000.00"),
            stock_quantity=0,
            description="Corgi đã bán",
            health_status="Tốt",
            is_vaccinated=True,
            image_url="https://example.com/corgi.jpg",
            status="SOLD_OUT",
        )
        db.session.add_all([pet1, pet2, pet3])

        # Add Product Categories & Products
        from app.models.product import ProductCategory, Product
        prod_cat = ProductCategory(id=1, name="Thức Ăn & Hạt Dinh Dưỡng", slug="thuc-an-hat", description="Hạt khô", icon="fa-bowl-food")
        db.session.add(prod_cat)

        prod1 = Product(
            id=1,
            category_id=1,
            name="Hạt Royal Canin Test 2kg",
            brand="Royal Canin",
            price=Decimal("380000.00"),
            stock_quantity=10,
            description="Hạt dinh dưỡng cao cấp",
            image_url="https://example.com/rc.jpg",
            status="AVAILABLE",
        )
        db.session.add(prod1)

        db.session.commit()

        yield
