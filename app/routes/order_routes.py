"""
Order Routes Blueprint.
Handles checkout processing, order success confirmation, order history,
VietQR payment generation, and public order tracking.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort
from app.services.cart_service import CartService
from app.services.order_service import OrderService
from app.services.auth_service import AuthService
from app.routes import login_required

order_bp = Blueprint("orders", __name__)


@order_bp.route("/checkout", methods=["GET", "POST"])
def checkout():
    """Handles order placement and checkout form. Requires user login."""
    # Enforce login to purchase
    if "user_id" not in session:
        flash("Vui lòng đăng nhập để tiến hành mua hàng và nhận chế độ bảo hành 15 ngày! Nếu chưa có tài khoản, hãy đăng ký nhé.", "warning")
        return redirect(url_for("auth.login", next=url_for("orders.checkout")))

    cart_details = CartService.get_cart_details(session)
    if not cart_details["items"]:
        flash("Giỏ hàng của bạn đang trống. Hãy chọn thêm thú cưng hoặc phụ kiện nhé!", "warning")
        return redirect(url_for("pets.list_pets"))

    current_user = AuthService.get_user_by_id(session["user_id"])

    if request.method == "POST":
        recipient_name = request.form.get("recipient_name", "").strip()
        recipient_phone = request.form.get("recipient_phone", "").strip()
        shipping_address = request.form.get("shipping_address", "").strip()
        payment_method = request.form.get("payment_method", "COD").strip()
        notes = request.form.get("notes", "").strip()

        user_id = session.get("user_id")

        order, err = OrderService.checkout(
            session=session,
            user_id=user_id,
            recipient_name=recipient_name,
            recipient_phone=recipient_phone,
            shipping_address=shipping_address,
            payment_method=payment_method,
            notes=notes,
        )

        if err:
            flash(err, "danger")
            return render_template(
                "checkout/index.html",
                cart=cart_details,
                current_user=current_user,
                recipient_name=recipient_name,
                recipient_phone=recipient_phone,
                shipping_address=shipping_address,
                payment_method=payment_method,
                notes=notes,
            )

        flash("Đặt hàng thành công! Cảm ơn bạn đã tin tưởng Pet Hakai.", "success")
        return redirect(url_for("orders.checkout_success", order_code=order.order_code))

    return render_template(
        "checkout/index.html",
        cart=cart_details,
        current_user=current_user,
        recipient_name=current_user.full_name if current_user else "",
        recipient_phone=current_user.phone if current_user else "",
        shipping_address=current_user.address if current_user else "",
    )


@order_bp.route("/checkout/success/<order_code>")
def checkout_success(order_code: str):
    """Displays order confirmation, VietQR payment card, and initial status."""
    order = OrderService.get_order_by_code(order_code)
    if not order:
        abort(404)
    return render_template("checkout/success.html", order=order)


@order_bp.route("/orders/<order_code>/confirm-payment", methods=["POST"])
def confirm_payment(order_code: str):
    """
    Instantly marks VietQR order payment as PAID and progresses order to PROCESSING.
    Enables quick test/simulation without waiting for external webhook.
    """
    order = OrderService.get_order_by_code(order_code)
    if not order:
        abort(404)

    OrderService.update_payment_status(order.id, "PAID")
    if order.order_status == "PENDING":
        OrderService.update_order_status(order.id, "PROCESSING")

    flash(f"Đã xác nhận nhận tiền thành công cho đơn hàng #{order.order_code}! Shop bắt đầu chuẩn bị đơn hàng.", "success")
    next_url = request.form.get("next") or request.referrer or url_for("orders.checkout_success", order_code=order.order_code)
    return redirect(next_url)


@order_bp.route("/track")
@order_bp.route("/orders/track")
def track_order():
    """
    Public Order Tracking page.
    Allows customers to enter an order code and track live shipping status,
    view ordered items, and scan VietQR if paying via bank transfer.
    """
    order_code = request.args.get("code") or request.args.get("order_code", "").strip()
    phone = request.args.get("phone", "").strip()

    order = None
    searched = False

    if order_code:
        searched = True
        order = OrderService.track_order(order_code, phone)
        if not order:
            flash(f"Không tìm thấy đơn hàng với mã '{order_code}'. Vui lòng kiểm tra lại.", "warning")

    return render_template(
        "orders/track.html",
        order=order,
        order_code=order_code,
        phone=phone,
        searched=searched,
    )


@order_bp.route("/orders")
@login_required
def order_history():
    """Displays customer's personal order history."""
    user_id = session["user_id"]
    orders = OrderService.get_user_orders(user_id)
    return render_template("orders/list.html", orders=orders)


@order_bp.route("/orders/<order_code>")
def order_detail(order_code: str):
    """Displays detailed order information and printable receipt with live tracking stepper."""
    order = OrderService.get_order_by_code(order_code)
    if not order:
        abort(404)

    # Permission check for logged-in non-admin users
    if "user_id" in session:
        user_id = session["user_id"]
        user_role = session.get("role", "CUSTOMER")
        if order.user_id and order.user_id != user_id and user_role not in ("ADMIN", "MANAGER"):
            flash("Bạn không có quyền xem đơn hàng này.", "danger")
            return redirect(url_for("main.index"))

    return render_template("orders/detail.html", order=order)
