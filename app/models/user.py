"""
User Model.
Handles user profiles, role-based access, and secure password hashing.
"""

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app.database import db


class User(db.Model):
    """User Model for Customers and Admins."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    role = db.Column(db.Enum("CUSTOMER", "MANAGER", "ADMIN", name="user_roles"), default="CUSTOMER", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # Relationships
    orders = db.relationship("Order", back_populates="user", lazy="dynamic")

    def set_password(self, password: str) -> None:
        """Hashes and sets the user's password."""
        if not password or len(password.strip()) < 6:
            raise ValueError("Mật khẩu phải chứa ít nhất 6 ký tự.")
        self.password_hash = generate_password_hash(password.strip())

    def check_password(self, password: str) -> bool:
        """Verifies the plain password against the stored hash."""
        if not password or not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password) or check_password_hash(self.password_hash, password.strip())

    @property
    def is_admin(self) -> bool:
        """Checks if user has admin role."""
        return self.role == "ADMIN"

    @property
    def is_manager(self) -> bool:
        """Checks if user has manager or admin privileges."""
        return self.role in ("MANAGER", "ADMIN")

    @property
    def is_staff(self) -> bool:
        """Checks if user is staff (manager or admin)."""
        return self.role in ("MANAGER", "ADMIN")

    def to_dict(self) -> dict:
        """Serializes user data (excludes sensitive fields)."""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "phone": self.phone,
            "address": self.address,
            "role": self.role,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<User {self.username} (Role: {self.role})>"
