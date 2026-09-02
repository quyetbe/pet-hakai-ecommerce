"""
Unit and Route Tests for Pet Catalog and Category Services.
"""

import pytest
from app.services.pet_service import PetService


def test_get_all_categories(app, init_db):
    """Test fetching all categories."""
    with app.app_context():
        categories = PetService.get_all_categories()
        assert len(categories) >= 2
        slugs = [c.slug for c in categories]
        assert "cho-canh" in slugs
        assert "meo-canh" in slugs


def test_get_category_by_slug(app, init_db):
    """Test retrieving category by slug."""
    with app.app_context():
        cat = PetService.get_category_by_slug("cho-canh")
        assert cat is not None
        assert cat.name == "Chó Cảnh"

        invalid_cat = PetService.get_category_by_slug("non-existent-slug")
        assert invalid_cat is None


def test_get_pet_by_id(app, init_db):
    """Test retrieving pet by ID."""
    with app.app_context():
        pet = PetService.get_pet_by_id(1)
        assert pet is not None
        assert pet.name == "Cún Poodle Tiny Test"
        assert pet.is_available is True

        none_pet = PetService.get_pet_by_id(999)
        assert none_pet is None


def test_search_and_filter_pets_keyword(app, init_db):
    """Test searching pets by name or breed keyword."""
    with app.app_context():
        # Search by 'Poodle'
        res = PetService.search_and_filter_pets(query="Poodle")
        assert res["total"] >= 1
        assert any("Poodle" in p.name for p in res["items"])

        # Search nonexistent
        res_empty = PetService.search_and_filter_pets(query="KhongCoPetNay123")
        assert res_empty["total"] == 0


def test_filter_pets_by_price(app, init_db):
    """Test filtering pets by price boundaries."""
    with app.app_context():
        # Min price 10,000,000 should only return Ragdoll (12,000,000)
        res = PetService.search_and_filter_pets(min_price=10000000)
        assert res["total"] == 1
        assert res["items"][0].name == "Mèo Ragdoll Test"


def test_check_pet_stock(app, init_db):
    """Test stock verification logic."""
    with app.app_context():
        # Pet 1 has stock 3
        valid, _ = PetService.check_pet_stock(pet_id=1, requested_qty=2)
        assert valid is True

        # Requesting more than available stock
        invalid, msg = PetService.check_pet_stock(pet_id=1, requested_qty=10)
        assert invalid is False
        assert "không đủ" in msg.lower() or "chỉ còn" in msg.lower()

        # Sold out pet
        sold_out_valid, msg2 = PetService.check_pet_stock(pet_id=3, requested_qty=1)
        assert sold_out_valid is False


def test_pet_routes_views(client, init_db):
    """Test HTTP catalog and product detail pages."""
    # 1. Homepage
    home_resp = client.get("/")
    assert home_resp.status_code == 200
    assert "Pet Hakai" in home_resp.get_data(as_text=True)

    # 2. Pet catalog page
    list_resp = client.get("/pets")
    assert list_resp.status_code == 200
    assert "Poodle" in list_resp.get_data(as_text=True)

    # 3. Pet detail page
    detail_resp = client.get("/pets/1")
    assert detail_resp.status_code == 200
    assert "Poodle" in detail_resp.get_data(as_text=True)

    # 4. Non-existent pet -> 404
    resp_404 = client.get("/pets/9999")
    assert resp_404.status_code == 404
