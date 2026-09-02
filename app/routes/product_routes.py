"""
Pet Supplies & Products Routes Blueprint.
Handles browsing, searching, filtering, and viewing details for pet products.
"""

from flask import Blueprint, render_template, request, abort
from app.services.product_service import ProductService

product_bp = Blueprint("products", __name__, url_prefix="/products")


@product_bp.route("")
def list_products():
    """Renders the pet supplies & products catalog page with multi-criteria filtering."""
    query = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", type=int)
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    sort_by = request.args.get("sort_by", "newest").strip()
    page = request.args.get("page", 1, type=int)

    categories = ProductService.get_all_product_categories()
    result = ProductService.search_and_filter_products(
        category_id=category_id,
        query=query,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        page=page,
        per_page=12,
    )

    selected_category = None
    if category_id:
        selected_category = next((c for c in categories if c.id == category_id), None)

    return render_template(
        "products/list.html",
        products=result["items"],
        pagination=result,
        categories=categories,
        selected_category=selected_category,
        query=query,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
    )


@product_bp.route("/<int:product_id>")
def product_detail(product_id: int):
    """Renders the single pet product detail page."""
    product = ProductService.get_product_by_id(product_id)
    if not product:
        abort(404)

    # Get related products in the same category
    related_products = []
    if product.category_id:
        res = ProductService.search_and_filter_products(
            category_id=product.category_id,
            per_page=4,
        )
        related_products = [p for p in res["items"] if p.id != product.id][:4]

    return render_template(
        "products/detail.html",
        product=product,
        related_products=related_products,
    )


@product_bp.route("/category/<slug>")
def category_view(slug: str):
    """Renders product catalog filtered by category slug."""
    category = ProductService.get_product_category_by_slug(slug)
    if not category:
        abort(404)

    page = request.args.get("page", 1, type=int)
    sort_by = request.args.get("sort_by", "newest").strip()
    categories = ProductService.get_all_product_categories()

    result = ProductService.search_and_filter_products(
        category_id=category.id,
        sort_by=sort_by,
        page=page,
        per_page=12,
    )

    return render_template(
        "products/list.html",
        products=result["items"],
        pagination=result,
        categories=categories,
        selected_category=category,
        category_id=category.id,
        sort_by=sort_by,
        query="",
    )
