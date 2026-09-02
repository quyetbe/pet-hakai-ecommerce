"""
Product and ProductCategory Models.
Defines pet supplies, food, accessories, care products, and inventory.
"""

from datetime import datetime
from decimal import Decimal
from app.database import db


class ProductCategory(db.Model):
    """Category Model for Pet Supplies & Products (Thức ăn, Phụ kiện, Vệ sinh...)."""
    __tablename__ = "product_categories"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    icon = db.Column(db.String(50), default="fa-box", nullable=False)
    image_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    # Relationships
    products = db.relationship("Product", back_populates="category", lazy="dynamic", cascade="all, delete-orphan")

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
        return f"<ProductCategory {self.name}>"


class Product(db.Model):
    """Product Model representing pet supplies, food, accessories, toys, etc."""
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    category_id = db.Column(db.Integer, db.ForeignKey("product_categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    name = db.Column(db.String(150), nullable=False)
    brand = db.Column(db.String(100), default="Pet Hakai", nullable=False)
    price = db.Column(db.Numeric(12, 2), nullable=False, index=True)
    stock_quantity = db.Column(db.Integer, default=10, nullable=False)
    description = db.Column(db.Text, nullable=True)
    image_url = db.Column(db.String(500), nullable=True)
    status = db.Column(db.Enum("AVAILABLE", "SOLD_OUT", "HIDDEN", name="product_statuses"), default="AVAILABLE", nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # Relationships
    category = db.relationship("ProductCategory", back_populates="products")

    @property
    def is_available(self) -> bool:
        """Returns True if product is in stock and available for sale."""
        return self.status == "AVAILABLE" and self.stock_quantity > 0

    @property
    def formatted_price(self) -> str:
        """Formats price as Vietnamese Dong."""
        val = int(self.price) if self.price is not None else 0
        return f"{val:,} ₫".replace(",", ".")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else "",
            "name": self.name,
            "brand": self.brand,
            "price": float(self.price) if self.price is not None else 0.0,
            "formatted_price": self.formatted_price,
            "stock_quantity": self.stock_quantity,
            "description": self.description,
            "image_url": self.image_url,
            "status": self.status,
            "is_available": self.is_available,
        }

    def __repr__(self) -> str:
        return f"<Product {self.name} - Stock: {self.stock_quantity}>"
