from __future__ import annotations

from datetime import UTC, datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from src.infrastructure.db.extensions import db, login_manager


class TimestampMixin:
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )


class User(UserMixin, TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=True)
    is_active_account = db.Column(db.Boolean, nullable=False, default=True)

    disposals = db.relationship("Disposal", back_populates="user", lazy=True)
    redemptions = db.relationship("Redemption", back_populates="user", lazy=True)
    company = db.relationship("Company", back_populates="users")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def total_points(self) -> int:
        return sum(disposal.points_awarded for disposal in self.disposals)

    @property
    def redeemed_points(self) -> int:
        return sum(redemption.points_spent for redemption in self.redemptions)

    @property
    def available_points(self) -> int:
        return max(self.total_points - self.redeemed_points, 0)

    @property
    def is_active(self) -> bool:  # Flask-Login hook
        return self.is_active_account


class Item(TimestampMixin, db.Model):
    __tablename__ = "items"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    points = db.Column(db.Integer, nullable=False)
    environmental_impact = db.Column(db.Float, nullable=False, default=0.0)
    image_path = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    disposals = db.relationship("Disposal", back_populates="item", lazy=True)


class CollectionPoint(TimestampMixin, db.Model):
    __tablename__ = "collection_points"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    disposals = db.relationship("Disposal", back_populates="collection_point", lazy=True)


class Company(TimestampMixin, db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    website = db.Column(db.String(255), nullable=True)
    contact = db.Column(db.String(120), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    users = db.relationship("User", back_populates="company", lazy=True)
    rewards = db.relationship("Reward", back_populates="company", lazy=True)


class Reward(TimestampMixin, db.Model):
    __tablename__ = "rewards"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    reward_type = db.Column(db.String(20), nullable=False, default="product")
    points_cost = db.Column(db.Integer, nullable=False)
    coupon_code = db.Column(db.String(120), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    company = db.relationship("Company", back_populates="rewards")
    redemptions = db.relationship("Redemption", back_populates="reward", lazy=True)


class Redemption(TimestampMixin, db.Model):
    __tablename__ = "redemptions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    reward_id = db.Column(db.Integer, db.ForeignKey("rewards.id"), nullable=False)
    points_spent = db.Column(db.Integer, nullable=False)
    redemption_code = db.Column(db.String(120), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="requested")

    user = db.relationship("User", back_populates="redemptions")
    reward = db.relationship("Reward", back_populates="redemptions")


class Disposal(TimestampMixin, db.Model):
    __tablename__ = "disposals"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey("items.id"), nullable=False)
    collection_point_id = db.Column(
        db.Integer,
        db.ForeignKey("collection_points.id"),
        nullable=False,
    )
    quantity = db.Column(db.Integer, nullable=False, default=1)
    points_awarded = db.Column(db.Integer, nullable=False)
    user_latitude = db.Column(db.Float, nullable=True)
    user_longitude = db.Column(db.Float, nullable=True)

    user = db.relationship("User", back_populates="disposals")
    item = db.relationship("Item", back_populates="disposals")
    collection_point = db.relationship("CollectionPoint", back_populates="disposals")


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))
