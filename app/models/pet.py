"""
Pet and Category Models.
Defines pet inventory, categorization, pricing, and health records.
"""

from datetime import datetime
from decimal import Decimal
from app.database import db


class Category(db.Model):
    """Category Model (Chó cảnh, Mèo cảnh, Chim cảnh, Thú nhỏ, vv)."""
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    icon = db.Column(db.String(50), default="fa-paw", nullable=False)
    image_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # Relationship
    pets = db.relationship("Pet", back_populates="category", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "icon": self.icon,
            "image_url": self.image_url,
        }

    def __repr__(self) -> str:
        return f"<Category {self.name}>"


class Pet(db.Model):
    """Pet Model representing animal items for sale."""
    __tablename__ = "pets"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    breed = db.Column(db.String(100), nullable=False)
    age_months = db.Column(db.Integer, default=1, nullable=False)
    gender = db.Column(db.Enum("MALE", "FEMALE", name="pet_genders"), default="MALE", nullable=False)
    price = db.Column(db.Numeric(12, 2), nullable=False, index=True)
    stock_quantity = db.Column(db.Integer, default=1, nullable=False)
    description = db.Column(db.Text, nullable=True)
    health_status = db.Column(db.String(255), default="Đã tiêm phòng đầy đủ, sức khỏe tốt", nullable=True)
    is_vaccinated = db.Column(db.Boolean, default=True, nullable=False)
    image_url = db.Column(db.String(500), nullable=True)
    status = db.Column(db.Enum("AVAILABLE", "SOLD_OUT", "HIDDEN", name="pet_statuses"), default="AVAILABLE", nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # Relationships
    category = db.relationship("Category", back_populates="pets")
    order_items = db.relationship("OrderItem", back_populates="pet", lazy="dynamic")

    @property
    def is_available(self) -> bool:
        """Returns True if pet is in stock and available for purchase."""
        return self.status == "AVAILABLE" and self.stock_quantity > 0

    @property
    def formatted_price(self) -> str:
        """Formats the price as Vietnamese Dong (e.g., 4,500,000 ₫)."""
        val = int(self.price) if self.price is not None else 0
        return f"{val:,} ₫".replace(",", ".")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else "",
            "name": self.name,
            "breed": self.breed,
            "age_months": self.age_months,
            "gender": self.gender,
            "price": float(self.price) if self.price is not None else 0.0,
            "formatted_price": self.formatted_price,
            "stock_quantity": self.stock_quantity,
            "description": self.description,
            "health_status": self.health_status,
            "is_vaccinated": self.is_vaccinated,
            "image_url": self.image_url,
            "status": self.status,
            "is_available": self.is_available,
        }

    def __repr__(self) -> str:
        return f"<Pet {self.name} ({self.breed}) - Stock: {self.stock_quantity}>"
