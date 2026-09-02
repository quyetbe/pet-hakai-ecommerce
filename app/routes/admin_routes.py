"""
Admin Management Routes Blueprint.
Provides comprehensive CRUD operations for pet inventory, product supplies,
order lifecycle tracking, and an integrated Admin Dashboard.
Protected by @admin_required.
"""

from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app.services.pet_service import PetService
from app.services.product_service import ProductService
from app.services.order_service import OrderService
from app.models.pet import Pet
from app.models.product import Product
from app.models.order import Order
from app.routes import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("")
@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    """Unified Admin Dashboard with business metrics and quick navigation."""
    total_pets = Pet.query.count()
    available_pets = Pet.query.filter_by(status="AVAILABLE").count()
    
    total_products = Product.query.count()
    available_products = Product.query.filter(Product.status == "AVAILABLE", Product.stock_quantity > 0).count()

    total_orders = Order.query.count()
    pending_orders = Order.query.filter_by(order_status="PENDING").count()

    # Calculate total revenue
    orders = Order.query.filter(Order.order_status != "CANCELLED").all()
    total_revenue = sum([o.total_amount for o in orders if o.total_amount]) if orders else Decimal("0.00")
    formatted_revenue = f"{int(total_revenue):,} ₫".replace(",", ".")

    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(6).all()
    recent_pets = Pet.query.order_by(Pet.created_at.desc()).limit(4).all()
    recent_products = Product.query.order_by(Product.created_at.desc()).limit(4).all()

    return render_template(
        "admin/dashboard.html",
        total_pets=total_pets,
        available_pets=available_pets,
        total_products=total_products,
        available_products=available_products,
        total_orders=total_orders,
        pending_orders=pending_orders,
        total_revenue=formatted_revenue,
        recent_orders=recent_orders,
        recent_pets=recent_pets,
        recent_products=recent_products,
    )


# ============================================================================
# PET INVENTORY CRUD
# ============================================================================
@admin_bp.route("/pets")
@admin_required
def list_pets():
    """Admin dashboard for viewing and managing all pets."""
    query = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", type=int)
    status = request.args.get("status", "").strip()
    page = request.args.get("page", 1, type=int)

    categories = PetService.get_all_categories()
    result = PetService.get_all_pets_admin(
        query=query,
        category_id=category_id,
        status=status,
        page=page,
        per_page=15,
    )

    return render_template(
        "admin/pets_list.html",
        pets=result["items"],
        pagination=result,
        categories=categories,
        query=query,
        category_id=category_id,
        status=status,
    )


@admin_bp.route("/pets/create", methods=["GET", "POST"])
@admin_required
def create_pet():
    """Form and action for adding a new pet to inventory."""
    categories = PetService.get_all_categories()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_id = request.form.get("category_id", type=int)
        breed = request.form.get("breed", "").strip()
        price = request.form.get("price", type=float)
        stock_quantity = request.form.get("stock_quantity", 1, type=int)
        age_months = request.form.get("age_months", 1, type=int)
        gender = request.form.get("gender", "MALE").strip()
        description = request.form.get("description", "").strip()
        health_status = request.form.get("health_status", "").strip()
        is_vaccinated = request.form.get("is_vaccinated") == "on"
        image_url = request.form.get("image_url", "").strip()
        image_file = request.files.get("image_file")
        status = request.form.get("status", "AVAILABLE").strip()

        pet, err = PetService.create_pet(
            name=name,
            category_id=category_id,
            breed=breed,
            price=price,
            stock_quantity=stock_quantity,
            age_months=age_months,
            gender=gender,
            description=description,
            health_status=health_status,
            is_vaccinated=is_vaccinated,
            image_url=image_url,
            image_file=image_file,
            status=status,
        )

        if err:
            flash(err, "danger")
            return render_template("admin/pet_form.html", categories=categories, pet=request.form, is_edit=False)

        flash(f"Thêm thú cưng '{pet.name}' vào hệ thống thành công!", "success")
        return redirect(url_for("admin.list_pets"))

    return render_template("admin/pet_form.html", categories=categories, pet=None, is_edit=False)


@admin_bp.route("/pets/<int:pet_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_pet(pet_id: int):
    """Form and action for updating an existing pet."""
    pet = PetService.get_pet_by_id(pet_id)
    if not pet:
        flash("Không tìm thấy thú cưng yêu cầu.", "danger")
        return redirect(url_for("admin.list_pets"))

    categories = PetService.get_all_categories()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_id = request.form.get("category_id", type=int)
        breed = request.form.get("breed", "").strip()
        price = request.form.get("price", type=float)
        stock_quantity = request.form.get("stock_quantity", 1, type=int)
        age_months = request.form.get("age_months", 1, type=int)
        gender = request.form.get("gender", "MALE").strip()
        description = request.form.get("description", "").strip()
        health_status = request.form.get("health_status", "").strip()
        is_vaccinated = request.form.get("is_vaccinated") == "on"
        image_url = request.form.get("image_url", "").strip()
        image_file = request.files.get("image_file")
        status = request.form.get("status", "AVAILABLE").strip()

        updated_pet, err = PetService.update_pet(
            pet_id=pet.id,
            name=name,
            category_id=category_id,
            breed=breed,
            price=price,
            stock_quantity=stock_quantity,
            age_months=age_months,
            gender=gender,
            description=description,
            health_status=health_status,
            is_vaccinated=is_vaccinated,
            image_url=image_url,
            image_file=image_file,
            status=status,
        )

        if err:
            flash(err, "danger")
            return render_template("admin/pet_form.html", categories=categories, pet=pet, is_edit=True)

        flash(f"Cập nhật thông tin bé '{updated_pet.name}' thành công!", "success")
        return redirect(url_for("admin.list_pets"))

    return render_template("admin/pet_form.html", categories=categories, pet=pet, is_edit=True)


@admin_bp.route("/pets/<int:pet_id>/delete", methods=["POST"])
@admin_required
def delete_pet(pet_id: int):
    """Deletes or hides a pet from inventory."""
    success, message = PetService.delete_pet(pet_id)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for("admin.list_pets"))


@admin_bp.route("/pets/<int:pet_id>/toggle-status", methods=["POST"])
@admin_required
def toggle_status(pet_id: int):
    """Quickly toggles pet status between AVAILABLE and HIDDEN."""
    success, message = PetService.toggle_pet_status(pet_id)
    if success:
        flash(message, "info")
    else:
        flash(message, "danger")
    return redirect(url_for("admin.list_pets"))


# ============================================================================
# PRODUCT SUPPLIES & ACCESSORIES CRUD
# ============================================================================
@admin_bp.route("/products")
@admin_required
def list_products():
    """Admin dashboard for viewing and managing pet products & supplies."""
    query = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", type=int)
    status = request.args.get("status", "").strip()
    page = request.args.get("page", 1, type=int)

    categories = ProductService.get_all_product_categories()
    result = ProductService.get_all_products_admin(
        query=query,
        category_id=category_id,
        status=status,
        page=page,
        per_page=15,
    )

    return render_template(
        "admin/products_list.html",
        products=result["items"],
        pagination=result,
        categories=categories,
        query=query,
        category_id=category_id,
        status=status,
    )


@admin_bp.route("/products/create", methods=["GET", "POST"])
@admin_required
def create_product():
    """Form and action for adding a new pet supply or product."""
    categories = ProductService.get_all_product_categories()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_id = request.form.get("category_id", type=int)
        brand = request.form.get("brand", "Pet Hakai").strip()
        price = request.form.get("price", type=float)
        stock_quantity = request.form.get("stock_quantity", 10, type=int)
        description = request.form.get("description", "").strip()
        image_url = request.form.get("image_url", "").strip()
        image_file = request.files.get("image_file")
        status = request.form.get("status", "AVAILABLE").strip()

        prod, err = ProductService.create_product(
            name=name,
            category_id=category_id,
            price=price,
            stock_quantity=stock_quantity,
            brand=brand,
            description=description,
            image_url=image_url,
            image_file=image_file,
            status=status,
        )

        if err:
            flash(err, "danger")
            return render_template("admin/product_form.html", categories=categories, product=request.form, is_edit=False)

        flash(f"Thêm sản phẩm '{prod.name}' thành công!", "success")
        return redirect(url_for("admin.list_products"))

    return render_template("admin/product_form.html", categories=categories, product=None, is_edit=False)


@admin_bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_product(product_id: int):
    """Form and action for updating an existing pet product."""
    product = ProductService.get_product_by_id(product_id)
    if not product:
        flash("Không tìm thấy sản phẩm yêu cầu.", "danger")
        return redirect(url_for("admin.list_products"))

    categories = ProductService.get_all_product_categories()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_id = request.form.get("category_id", type=int)
        brand = request.form.get("brand", "Pet Hakai").strip()
        price = request.form.get("price", type=float)
        stock_quantity = request.form.get("stock_quantity", 10, type=int)
        description = request.form.get("description", "").strip()
        image_url = request.form.get("image_url", "").strip()
        image_file = request.files.get("image_file")
        status = request.form.get("status", "AVAILABLE").strip()

        updated_prod, err = ProductService.update_product(
            product_id=product.id,
            name=name,
            category_id=category_id,
            price=price,
            stock_quantity=stock_quantity,
            brand=brand,
            description=description,
            image_url=image_url,
            image_file=image_file,
            status=status,
        )

        if err:
            flash(err, "danger")
            return render_template("admin/product_form.html", categories=categories, product=product, is_edit=True)

        flash(f"Cập nhật sản phẩm '{updated_prod.name}' thành công!", "success")
        return redirect(url_for("admin.list_products"))

    return render_template("admin/product_form.html", categories=categories, product=product, is_edit=True)


@admin_bp.route("/products/<int:product_id>/delete", methods=["POST"])
@admin_required
def delete_product(product_id: int):
    """Deletes or archives a pet product."""
    success, message = ProductService.delete_product(product_id)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for("admin.list_products"))


@admin_bp.route("/products/<int:product_id>/toggle-status", methods=["POST"])
@admin_required
def toggle_product_status(product_id: int):
    """Quickly toggles product status between AVAILABLE and HIDDEN."""
    success, message = ProductService.toggle_product_status(product_id)
    if success:
        flash(message, "info")
    else:
        flash(message, "danger")
    return redirect(url_for("admin.list_products"))


# ============================================================================
# ORDER MANAGEMENT
# ============================================================================
@admin_bp.route("/orders")
@admin_required
def list_orders():
    """Admin dashboard for viewing and managing all customer orders."""
    page = request.args.get("page", 1, type=int)
    result = OrderService.get_all_orders(page=page, per_page=15)
    return render_template("admin/orders_list.html", orders=result["items"], pagination=result)


@admin_bp.route("/orders/<int:order_id>/update-status", methods=["POST"])
@admin_required
def update_order_status(order_id: int):
    """Updates order fulfillment status."""
    new_status = request.form.get("order_status", "").strip()
    success, err = OrderService.update_order_status(order_id, new_status)
    if success:
        flash(f"Cập nhật trạng thái đơn hàng #{order_id} thành công ({new_status}).", "success")
    else:
        flash(err or "Không thể cập nhật trạng thái đơn hàng.", "danger")
    return redirect(request.referrer or url_for("admin.list_orders"))


@admin_bp.route("/orders/<int:order_id>/update-payment", methods=["POST"])
@admin_required
def update_payment_status(order_id: int):
    """Updates payment status for an order."""
    new_status = request.form.get("payment_status", "").strip()
    success, err = OrderService.update_payment_status(order_id, new_status)
    if success:
        flash(f"Cập nhật trạng thái thanh toán đơn #{order_id} thành công ({new_status}).", "success")
    else:
        flash(err or "Không thể cập nhật trạng thái thanh toán.", "danger")
    return redirect(request.referrer or url_for("admin.list_orders"))
