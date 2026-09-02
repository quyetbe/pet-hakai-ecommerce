"""
Unit & Integration Tests for Customer Reviews Feature.
Tests ReviewService and API endpoints.
"""

import pytest
from app.models.review import Review
from app.services.review_service import ReviewService


def test_get_all_reviews(app, init_db):
    """Test retrieving reviews list."""
    with app.app_context():
        reviews = ReviewService.get_all_reviews(limit=5)
        assert len(reviews) > 0
        assert reviews[0].rating in [1, 2, 3, 4, 5]
        assert reviews[0].comment != ""


def test_add_review_service(app, init_db):
    """Test creating a review via service."""
    with app.app_context():
        new_rev = ReviewService.add_review(
            user_name="Kiểm Thử Viên",
            pet_name="Corgi Pembroke",
            rating=5,
            comment="Dịch vụ tuyệt vời, bé cún rất ngoan và khỏe mạnh!"
        )
        assert new_rev.id is not None
        assert new_rev.user_name == "Kiểm Thử Viên"
        assert new_rev.rating == 5


def test_add_review_validation(app, init_db):
    """Test validation errors on empty name or comment."""
    with app.app_context():
        with pytest.raises(ValueError):
            ReviewService.add_review(user_name="", comment="Tốt")

        with pytest.raises(ValueError):
            ReviewService.add_review(user_name="Nam", comment="")


def test_submit_review_api_endpoint(client, init_db):
    """Test POST /api/reviews endpoint."""
    response = client.post(
        "/api/reviews",
        json={
            "user_name": "Trần Văn Bình",
            "pet_name": "Mèo Anh Lông Dài",
            "rating": 5,
            "comment": "Trợ lý AI và đội ngũ nhân viên hỗ trợ nhiệt tình 10/10!",
        }
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["success"] is True
    assert "review" in data
    assert data["review"]["user_name"] == "Trần Văn Bình"


def test_get_review_stats(app, init_db):
    """Test review summary statistics calculation."""
    with app.app_context():
        stats = ReviewService.get_review_stats()
        assert "avg_rating" in stats
        assert "total_reviews" in stats
        assert stats["avg_rating"] >= 4.0
        assert stats["stars_5_pct"] >= 0
