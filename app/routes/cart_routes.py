"""
Cart Routes Blueprint.
Handles shopping cart interactions, adding pets/products, quantity updates, and cart page.
Supports both standard HTML form post and asynchronous JSON/AJAX requests.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from app.services.cart_service import CartService

cart_bp = Blueprint("cart", __name__, url_prefix="/cart")


@cart_bp.route("")
@cart_bp.route("/")
def view_cart():
    """Displays shopping cart overview."""
    cart_details = CartService.get_cart_details(session)
    return render_template("cart/index.html", cart=cart_details)


@cart_bp.route("/add", methods=["POST"])
def add_to_cart():
    """Adds a pet or product to shopping cart."""
    if request.is_json:
        data = request.get_json() or {}
        item_id = data.get("product_id") or data.get("pet_id") or data.get("item_id")
        quantity = data.get("quantity", 1)
        item_type = data.get("item_type", "product" if data.get("product_id") else "pet")
    else:
        product_id = request.form.get("product_id", type=int)
        pet_id = request.form.get("pet_id", type=int)
        item_id = product_id if product_id else pet_id
        quantity = request.form.get("quantity", 1, type=int)
        item_type = "product" if product_id else request.form.get("item_type", "pet")

    if not item_id:
        if request.is_json:
            return jsonify({"success": False, "message": "ID sản phẩm hoặc thú cưng không hợp lệ."}), 400
        flash("ID không hợp lệ.", "danger")
        return redirect(url_for("pets.list_pets"))

    success, message, total_items = CartService.add_to_cart(session, int(item_id), int(quantity), item_type)
    cart_details = CartService.get_cart_details(session)

    if request.is_json:
        json_summary = {
            "total_items": cart_details.get("total_items", 0),
            "formatted_subtotal": cart_details.get("formatted_subtotal", "0 ₫"),
            "formatted_shipping_fee": cart_details.get("formatted_shipping_fee", "0 ₫"),
            "formatted_total_amount": cart_details.get("formatted_total_amount", "0 ₫"),
        }
        return jsonify({"success": success, "message": message, "cart": json_summary}), (200 if success else 400)

    if success:
        flash(message, "success")
    else:
        flash(message, "danger")

    return redirect(request.referrer or url_for("cart.view_cart"))


@cart_bp.route("/update", methods=["POST"])
def update_cart():
    """Updates item quantity in cart."""
    if request.is_json:
        data = request.get_json() or {}
        item_key = data.get("item_key") or data.get("pet_id") or data.get("product_id")
        quantity = data.get("quantity", 1)
    else:
        item_key = request.form.get("item_key") or request.form.get("pet_id")
        quantity = request.form.get("quantity", 1, type=int)

    if not item_key:
        if request.is_json:
            return jsonify({"success": False, "message": "Dữ liệu không hợp lệ."}), 400
        return redirect(url_for("cart.view_cart"))

    success, message = CartService.update_cart_item(session, item_key, int(quantity))
    cart_details = CartService.get_cart_details(session)

    if request.is_json:
        json_summary = {
            "total_items": cart_details.get("total_items", 0),
            "formatted_subtotal": cart_details.get("formatted_subtotal", "0 ₫"),
            "formatted_shipping_fee": cart_details.get("formatted_shipping_fee", "0 ₫"),
            "formatted_total_amount": cart_details.get("formatted_total_amount", "0 ₫"),
        }
        return jsonify({"success": success, "message": message, "cart": json_summary}), (200 if success else 400)

    if success:
        flash(message, "success")
    else:
        flash(message, "danger")

    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/remove/<item_key>", methods=["POST"])
def remove_from_cart(item_key: str):
    """Removes an item from the shopping cart."""
    success, message = CartService.remove_from_cart(session, item_key)
    cart_details = CartService.get_cart_details(session)

    if request.is_json:
        json_summary = {
            "total_items": cart_details.get("total_items", 0),
            "formatted_subtotal": cart_details.get("formatted_subtotal", "0 ₫"),
            "formatted_shipping_fee": cart_details.get("formatted_shipping_fee", "0 ₫"),
            "formatted_total_amount": cart_details.get("formatted_total_amount", "0 ₫"),
        }
        return jsonify({"success": success, "message": message, "cart": json_summary}), (200 if success else 400)

    if success:
        flash(message, "info")
    else:
        flash(message, "warning")

    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/clear", methods=["POST"])
def clear_cart():
    """Clears all items in the cart."""
    CartService.clear_cart(session)
    flash("Đã làm trống giỏ hàng.", "info")
    return redirect(url_for("cart.view_cart"))
