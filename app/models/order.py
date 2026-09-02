"""
Order and OrderItem Models.
Handles checkout transactions, line items, exact monetary amounts, and order statuses.
"""

from datetime import datetime
from decimal import Decimal
from app.database import db


class Order(db.Model):
    """Order Model representing a customer purchase transaction."""
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_code = db.Column(db.String(32), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    recipient_name = db.Column(db.String(100), nullable=False)
    recipient_phone = db.Column(db.String(20), nullable=False)
    shipping_address = db.Column(db.String(255), nullable=False)
    subtotal = db.Column(db.Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    shipping_fee = db.Column(db.Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)
    payment_method = db.Column(db.Enum("COD", "BANKING", name="payment_methods"), default="COD", nullable=False)
    payment_status = db.Column(db.Enum("PENDING", "PAID", "FAILED", name="payment_statuses"), default="PENDING", nullable=False)
    order_status = db.Column(
        db.Enum("PENDING", "PROCESSING", "SHIPPED", "DELIVERED", "CANCELLED", name="order_statuses"),
        default="PENDING",
        nullable=False,
        index=True
    )
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # Relationships
    user = db.relationship("User", back_populates="orders")
    items = db.relationship("OrderItem", back_populates="order", cascade="all, delete-orphan", lazy="joined")

    @property
    def formatted_total(self) -> str:
        """Formats total amount as Vietnamese Dong."""
        val = int(self.total_amount) if self.total_amount is not None else 0
        return f"{val:,} ₫".replace(",", ".")

    @property
    def bank_info(self) -> dict:
        """Returns official shop banking account details for VietQR transfers."""
        amount_int = int(self.total_amount) if self.total_amount is not None else 0
        memo = f"PETSTORE {self.order_code}"
        return {
            "bank_name": "MB Bank (Ngân hàng Quân Đội)",
            "bank_code": "MB",
            "account_number": "033320012005",
            "account_name": "NGUYEN MANH QUYET",
            "amount": amount_int,
            "formatted_amount": self.formatted_total,
            "memo": memo,
        }

    @property
    def vietqr_url(self) -> str:
        """
        Generates dynamic VietQR image URL for instant mobile banking scanning.
        Uses standard VietQR QuickLink API format.
        """
        amount_int = int(self.total_amount) if self.total_amount is not None else 0
        memo = f"PETSTORE {self.order_code}"
        # URL encode memo and account name
        encoded_memo = memo.replace(" ", "%20")
        encoded_name = "NGUYEN%20MANH%20QUYET"
        return f"https://img.vietqr.io/image/MB-033320012005-compact2.png?amount={amount_int}&addInfo={encoded_memo}&accountName={encoded_name}"

    @property
    def tracking_step(self) -> int:
        """
        Returns numeric tracking progress step (1 to 4):
        1: PENDING (Đã tiếp nhận)
        2: PROCESSING (Đang chuẩn bị & kiểm tra sức khỏe)
        3: SHIPPED (Đang vận chuyển xe chuyên dụng)
        4: DELIVERED (Đã giao hàng thành công)
        -1: CANCELLED (Đã hủy)
        """
        steps = {
            "PENDING": 1,
            "PROCESSING": 2,
            "SHIPPED": 3,
            "DELIVERED": 4,
            "CANCELLED": -1,
        }
        return steps.get(self.order_status, 1)

    @property
    def status_vn(self) -> str:
        mapping = {
            "PENDING": "Chờ xác nhận",
            "PROCESSING": "Đang chuẩn bị & kiểm tra sức khỏe",
            "SHIPPED": "Đang vận chuyển xe lạnh chuyên dụng",
            "DELIVERED": "Đã giao hàng thành công",
            "CANCELLED": "Đã hủy",
        }
        return mapping.get(self.order_status, self.order_status)

    @property
    def payment_status_vn(self) -> str:
        mapping = {
            "PENDING": "Chờ thanh toán",
            "PAID": "Đã nhận tiền (Đã thanh toán)",
            "FAILED": "Thất bại",
        }
        return mapping.get(self.payment_status, self.payment_status)

    @property
    def tracking_step_label(self) -> str:
        mapping = {
            1: "Bước 1/4: Tiếp nhận đơn",
            2: "Bước 2/4: Chuẩn bị & kiểm tra y tế",
            3: "Bước 3/4: Đang vận chuyển xe lạnh",
            4: "Bước 4/4: Đã giao thành công",
            -1: "Đơn hàng đã hủy",
        }
        return mapping.get(self.tracking_step, "")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "order_code": self.order_code,
            "user_id": self.user_id,
            "recipient_name": self.recipient_name,
            "recipient_phone": self.recipient_phone,
            "shipping_address": self.shipping_address,
            "subtotal": float(self.subtotal) if self.subtotal is not None else 0.0,
            "shipping_fee": float(self.shipping_fee) if self.shipping_fee is not None else 0.0,
            "total_amount": float(self.total_amount) if self.total_amount is not None else 0.0,
            "formatted_total": self.formatted_total,
            "payment_method": self.payment_method,
            "payment_status": self.payment_status,
            "order_status": self.order_status,
            "tracking_step": self.tracking_step,
            "vietqr_url": self.vietqr_url,
            "bank_info": self.bank_info,
            "notes": self.notes,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
            "items": [item.to_dict() for item in self.items] if self.items else [],
        }

    def __repr__(self) -> str:
        return f"<Order {self.order_code} - Total: {self.total_amount}>"


class OrderItem(db.Model):
    """OrderItem Model representing an individual pet item within an order."""
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id", ondelete="SET NULL"), nullable=True)
    pet_name = db.Column(db.String(100), nullable=False)
    unit_price = db.Column(db.Numeric(12, 2), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    subtotal = db.Column(db.Numeric(12, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # Relationships
    order = db.relationship("Order", back_populates="items")
    pet = db.relationship("Pet", back_populates="order_items")

    @property
    def formatted_unit_price(self) -> str:
        val = int(self.unit_price) if self.unit_price is not None else 0
        return f"{val:,} ₫".replace(",", ".")

    @property
    def formatted_subtotal(self) -> str:
        val = int(self.subtotal) if self.subtotal is not None else 0
        return f"{val:,} ₫".replace(",", ".")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "order_id": self.order_id,
            "pet_id": self.pet_id,
            "pet_name": self.pet_name,
            "unit_price": float(self.unit_price) if self.unit_price is not None else 0.0,
            "formatted_unit_price": self.formatted_unit_price,
            "quantity": self.quantity,
            "subtotal": float(self.subtotal) if self.subtotal is not None else 0.0,
            "formatted_subtotal": self.formatted_subtotal,
        }

    def __repr__(self) -> str:
        return f"<OrderItem {self.pet_name} x{self.quantity}>"
