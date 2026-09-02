"""
Pet Routes Blueprint.
Handles pet catalog browsing, search, category filtering, and product details.
"""

from flask import Blueprint, render_template, request, abort
from app.services.pet_service import PetService

pet_bp = Blueprint("pets", __name__)


@pet_bp.route("/pets")
def list_pets():
    """Displays pet catalog with filtering, search, and pagination."""
    category_id = request.args.get("category_id", type=int)
    query = request.args.get("q", "").strip()
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    gender = request.args.get("gender", "").strip()
    sort_by = request.args.get("sort", "newest").strip()
    page = request.args.get("page", 1, type=int)

    categories = PetService.get_all_categories()
    result = PetService.search_and_filter_pets(
        category_id=category_id,
        query=query,
        min_price=min_price,
        max_price=max_price,
        gender=gender,
        sort_by=sort_by,
        page=page,
        per_page=10,
    )

    selected_category = PetService.get_category_by_id(category_id) if category_id else None

    return render_template(
        "pets/list.html",
        pets=result["items"],
        pagination=result,
        categories=categories,
        selected_category=selected_category,
        query=query,
        min_price=min_price,
        max_price=max_price,
        gender=gender,
        sort_by=sort_by,
    )


@pet_bp.route("/pets/<int:pet_id>")
def pet_detail(pet_id: int):
    """Displays comprehensive profile for a specific pet."""
    pet = PetService.get_pet_by_id(pet_id)
    if not pet:
        abort(404)

    # Get related pets in the same category
    related_pets = []
    if pet.category_id:
        related_pets = [
            p for p in PetService.get_featured_pets(limit=4)
            if p.id != pet.id
        ][:3]

    return render_template(
        "pets/detail.html",
        pet=pet,
        related_pets=related_pets,
    )


@pet_bp.route("/category/<slug>")
def category_view(slug: str):
    """View pets by category slug."""
    category = PetService.get_category_by_slug(slug)
    if not category:
        abort(404)

    page = request.args.get("page", 1, type=int)
    categories = PetService.get_all_categories()
    result = PetService.search_and_filter_pets(
        category_id=category.id,
        page=page,
        per_page=10,
    )

    return render_template(
        "pets/list.html",
        pets=result["items"],
        pagination=result,
        categories=categories,
        selected_category=category,
        sort_by="newest",
    )
