"""
Review model for customer testimonials and ratings.
"""

from datetime import datetime
from app.database import db


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    user_name = db.Column(db.String(100), nullable=False)
    user_avatar = db.Column(db.String(255), nullable=True)
    pet_name = db.Column(db.String(100), nullable=True)
    rating = db.Column(db.Integer, default=5, nullable=False)
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_verified = db.Column(db.Boolean, default=True)

    user = db.relationship("User", backref="reviews", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_name": self.user_name,
            "user_avatar": self.user_avatar or "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?auto=format&fit=crop&w=150&q=80",
            "pet_name": self.pet_name or "Bé cưng Pet Hakai",
            "rating": self.rating,
            "comment": self.comment,
            "created_at": self.created_at.strftime("%d/%m/%Y"),
            "is_verified": self.is_verified,
        }
