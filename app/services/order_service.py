"""
Order Service.
Handles checkout transactions, ACID transactional stock deductions,
order code generation, and order history tracking for Pets & Products.
"""

import uuid
import logging
from datetime import datetime
from decimal import Decimal
from typing import Optional, Tuple, List, Dict, Any
from sqlalchemy.exc import SQLAlchemyError
from app.database import db
from app.models.order import Order, OrderItem
from app.models.pet import Pet
from app.models.product import Product
from app.services.cart_service import CartService, STANDARD_SHIPPING_FEE, FREE_SHIPPING_THRESHOLD

logger = logging.getLogger(__name__)


def generate_order_code() -> str:
    """Generates a human-friendly unique order code, e.g., ORD-20260829-AB12."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M")
    random_part = uuid.uuid4().hex[:4].upper()
    return f"ORD-{timestamp}-{random_part}"


class OrderService:
    """Service layer for Order operations and Transactional Checkout."""

    @staticmethod
    def validate_checkout_input(
        recipient_name: str, recipient_phone: str, shipping_address: str
    ) -> Optional[str]:
        """Validates customer checkout information."""
        if not recipient_name or len(recipient_name.strip()) < 2:
            return "Họ và tên người nhận phải có ít nhất 2 ký tự."

        if not recipient_phone or len(recipient_phone.strip()) < 9:
            return "Số điện thoại người nhận không hợp lệ (tối thiểu 9 số)."

        if not shipping_address or len(shipping_address.strip()) < 5:
            return "Địa chỉ giao nhận thú cưng không hợp lệ (tối thiểu 5 ký tự)."

        return None

    @staticmethod
    def checkout(
        session: dict,
        user_id: Optional[int],
        recipient_name: str,
        recipient_phone: str,
        shipping_address: str,
        payment_method: str = "COD",
        notes: Optional[str] = None,
    ) -> Tuple[Optional[Order], Optional[str]]:
        """
        Executes an ACID-compliant transactional checkout for Pets and Products.
        
        Returns:
            Tuple[Optional[Order], Optional[str]]: (Created Order, Error Message)
        """
        # Step 1: Input validation
        val_err = OrderService.validate_checkout_input(
            recipient_name, recipient_phone, shipping_address
        )
        if val_err:
            return None, val_err

        if payment_method not in ("COD", "BANKING"):
            payment_method = "COD"

        # Step 2: Retrieve cart details
        cart_details = CartService.get_cart_details(session)
        cart_items = cart_details.get("item_list", [])

        if not cart_items:
            return None, "Giỏ hàng của bạn đang trống. Vui lòng chọn thú cưng hoặc sản phẩm trước khi thanh toán."

        try:
            # Step 3 & 4: Begin DB Transaction & Deduct Inventory
            order_items_to_create = []
            calculated_subtotal = Decimal("0.00")

            for item in cart_items:
                req_qty = item["quantity"]

                if item.get("item_type") == "product":
                    product_id = item["product_id"]
                    prod = Product.query.with_for_update().filter_by(id=product_id).first()
                    if not prod:
                        db.session.rollback()
                        return None, f"Sản phẩm '{item['name']}' không còn tồn tại trong hệ thống."

                    if prod.status != "AVAILABLE" or prod.stock_quantity < req_qty:
                        db.session.rollback()
                        return None, f"Sản phẩm '{prod.name}' không đủ tồn kho (còn {prod.stock_quantity} món)."

                    # Deduct product stock
                    prod.stock_quantity -= req_qty
                    if prod.stock_quantity <= 0:
                        prod.stock_quantity = 0
                        prod.status = "SOLD_OUT"

                    item_price = Decimal(str(prod.price))
                    item_subtotal = item_price * req_qty
                    calculated_subtotal += item_subtotal

                    order_item = OrderItem(
                        pet_id=None,
                        pet_name=prod.name,
                        unit_price=item_price,
                        quantity=req_qty,
                        subtotal=item_subtotal,
                    )
                    order_items_to_create.append(order_item)

                else:
                    # Live Pet
                    pet_id = item["pet_id"]
                    pet = Pet.query.with_for_update().filter_by(id=pet_id).first()
                    if not pet:
                        db.session.rollback()
                        return None, f"Thú cưng '{item['name']}' không còn tồn tại trong hệ thống."

                    if pet.status != "AVAILABLE" or pet.stock_quantity < req_qty:
                        db.session.rollback()
                        return None, (
                            f"Thú cưng '{pet.name}' không đủ số lượng trong kho. "
                            f"Hiện chỉ còn {pet.stock_quantity} bé."
                        )

                    # Deduct pet inventory
                    pet.stock_quantity -= req_qty
                    if pet.stock_quantity <= 0:
                        pet.stock_quantity = 0
                        pet.status = "SOLD_OUT"

                    item_price = Decimal(str(pet.price))
                    item_subtotal = item_price * req_qty
                    calculated_subtotal += item_subtotal

                    order_item = OrderItem(
                        pet_id=pet.id,
                        pet_name=pet.name,
                        unit_price=item_price,
                        quantity=req_qty,
                        subtotal=item_subtotal,
                    )
                    order_items_to_create.append(order_item)

            # Calculate shipping and total
            if calculated_subtotal >= FREE_SHIPPING_THRESHOLD or calculated_subtotal == Decimal("0.00"):
                shipping_fee = Decimal("0.00")
            else:
                shipping_fee = STANDARD_SHIPPING_FEE

            total_amount = calculated_subtotal + shipping_fee

            # Step 5: Create Order
            order = Order(
                order_code=generate_order_code(),
                user_id=user_id,
                recipient_name=recipient_name.strip(),
                recipient_phone=recipient_phone.strip(),
                shipping_address=shipping_address.strip(),
                subtotal=calculated_subtotal,
                shipping_fee=shipping_fee,
                total_amount=total_amount,
                payment_method=payment_method,
                payment_status="PENDING",
                order_status="PENDING",
                notes=notes.strip() if notes else None,
            )

            for oi in order_items_to_create:
                order.items.append(oi)

            db.session.add(order)
            db.session.commit()

            # Step 6: Clear Cart on successful commit
            CartService.clear_cart(session)
            logger.info("Order %s successfully placed for user %s. Total: %s", order.order_code, user_id, total_amount)

            return order, None

        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("SQLAlchemy error during checkout transaction: %s", str(se))
            return None, "Lỗi cơ sở dữ liệu trong quá trình thanh toán. Đã hoàn tác giao dịch."
        except Exception as e:
            db.session.rollback()
            logger.error("Unexpected error during checkout: %s", str(e))
            return None, "Đã xảy ra lỗi không mong muốn trong khi xử lý đơn hàng."

    @staticmethod
    def get_order_by_code(order_code: str) -> Optional[Order]:
        """Retrieves an order by its unique tracking code."""
        if not order_code:
            return None
        try:
            return Order.query.filter_by(order_code=order_code.strip()).first()
        except SQLAlchemyError as se:
            logger.error("Error retrieving order by code %s: %s", order_code, str(se))
            return None

    @staticmethod
    def get_order_by_id(order_id: int) -> Optional[Order]:
        """Retrieves an order by primary key ID."""
        try:
            return db.session.get(Order, order_id)
        except SQLAlchemyError as se:
            logger.error("Error retrieving order by ID %s: %s", order_id, str(se))
            return None

    @staticmethod
    def get_user_orders(user_id: int) -> List[Order]:
        """Returns all orders placed by a specific user."""
        try:
            return (
                Order.query.filter_by(user_id=user_id)
                .order_by(Order.created_at.desc())
                .all()
            )
        except SQLAlchemyError as se:
            logger.error("Error fetching orders for user %s: %s", user_id, str(se))
            return []

    @staticmethod
    def get_all_orders(page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Returns paginated list of all orders (for Admin)."""
        try:
            pagination = (
                Order.query.order_by(Order.created_at.desc())
                .paginate(page=page, per_page=per_page, error_out=False)
            )
            return {
                "items": pagination.items,
                "total": pagination.total,
                "page": pagination.page,
                "pages": pagination.pages,
                "has_prev": pagination.has_prev,
                "has_next": pagination.has_next,
            }
        except SQLAlchemyError as se:
            logger.error("Error fetching all orders: %s", str(se))
            return {"items": [], "total": 0, "page": 1, "pages": 0, "has_prev": False, "has_next": False}

    @staticmethod
    def track_order(order_code: str, phone: Optional[str] = None) -> Optional[Order]:
        """
        Retrieves order by tracking code and optional customer phone verification.
        """
        if not order_code:
            return None
        try:
            query = Order.query.filter(Order.order_code.ilike(order_code.strip()))
            if phone and phone.strip():
                query = query.filter(Order.recipient_phone.ilike(f"%{phone.strip()}%"))
            return query.first()
        except SQLAlchemyError as se:
            logger.error("Error tracking order code '%s': %s", order_code, str(se))
            return None

    @staticmethod
    def update_order_status(order_id: int, new_status: str) -> Tuple[bool, Optional[str]]:
        """Updates the lifecycle status of an order."""
        valid_statuses = ("PENDING", "PROCESSING", "SHIPPED", "DELIVERED", "CANCELLED")
        if new_status not in valid_statuses:
            return False, f"Trạng thái '{new_status}' không hợp lệ."

        try:
            order = db.session.get(Order, order_id)
            if not order:
                return False, "Không tìm thấy đơn hàng."

            order.order_status = new_status
            db.session.commit()
            logger.info("Order ID %s status updated to %s", order_id, new_status)
            return True, None
        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Error updating order %s status: %s", order_id, str(se))
            return False, "Lỗi cơ sở dữ liệu khi cập nhật trạng thái đơn hàng."

    @staticmethod
    def update_payment_status(order_id: int, new_status: str) -> Tuple[bool, Optional[str]]:
        """Updates the payment status of an order."""
        valid_statuses = ("PENDING", "PAID", "FAILED")
        if new_status not in valid_statuses:
            return False, f"Trạng thái thanh toán '{new_status}' không hợp lệ."

        try:
            order = db.session.get(Order, order_id)
            if not order:
                return False, "Không tìm thấy đơn hàng."

            order.payment_status = new_status
            db.session.commit()
            logger.info("Order ID %s payment status updated to %s", order_id, new_status)
            return True, None
        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Error updating order %s payment status: %s", order_id, str(se))
            return False, "Lỗi cơ sở dữ liệu khi cập nhật trạng thái thanh toán."
