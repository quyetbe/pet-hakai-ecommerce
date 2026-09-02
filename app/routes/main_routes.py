"""
Main Routes Blueprint.
Serves homepage, about, contact, and global static views.
Features dynamic live counts of pets and products available in the shop.
"""

from flask import Blueprint, render_template, request, jsonify, session
from app.services.pet_service import PetService
from app.services.review_service import ReviewService
from app.models.pet import Pet
from app.models.product import Product

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Homepage showcasing live pet & product statistics, categories, featured pets, reviews, and hero banner."""
    categories = PetService.get_all_categories()
    featured_pets = PetService.get_featured_pets(limit=8)
    reviews = ReviewService.get_all_reviews(limit=6)
    review_stats = ReviewService.get_review_stats()

    # Dynamic real-time count of available pets and products currently in shop
    total_available_pets = Pet.query.filter(Pet.status == "AVAILABLE", Pet.stock_quantity > 0).count()
    total_available_products = Product.query.filter(Product.status == "AVAILABLE", Product.stock_quantity > 0).count()

    return render_template(
        "index.html",
        categories=categories,
        featured_pets=featured_pets,
        total_pets=total_available_pets,
        total_products=total_available_products,
        reviews=reviews,
        review_stats=review_stats,
    )


@main_bp.route("/api/reviews", methods=["POST"])
def submit_review():
    """API endpoint to submit customer review."""
    try:
        data = request.get_json(silent=True) or request.form
        user_name = data.get("user_name")
        comment = data.get("comment")
        rating = data.get("rating", 5)
        pet_name = data.get("pet_name")

        user_id = session.get("user_id")

        new_rev = ReviewService.add_review(
            user_name=user_name,
            comment=comment,
            rating=rating,
            pet_name=pet_name,
            user_id=user_id,
        )

        return jsonify({
            "success": True,
            "message": "Cảm ơn bạn đã gửi đánh giá! Đánh giá của bạn đã được hiển thị.",
            "review": new_rev.to_dict(),
        }), 201
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 400
    except Exception as e:
        return jsonify({"success": False, "message": "Có lỗi xảy ra khi lưu đánh giá. Vui lòng thử lại sau."}), 500


@main_bp.route("/about")
def about():
    """About Pet Hakai store."""
    return render_template("about.html")


@main_bp.route("/contact")
def contact():
    """Contact page."""
    return render_template("contact.html")

