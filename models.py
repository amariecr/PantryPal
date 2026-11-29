
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from sqlalchemy import event
from sqlalchemy.engine import Engine
import sqlite3


db = SQLAlchemy()


# Enable foreign key enforcement in SQLite
@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(
    dbapi_connection, connection_record
):
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def current_time():
    return datetime.now(timezone.utc)


# ========================================
# USER MODEL
# ========================================

class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time,
        nullable=False
    )

    food_items = db.relationship(
        "FoodItem",
        backref="owner",
        cascade="all, delete-orphan"
    )

    shopping_items = db.relationship(
        "ShoppingListItem",
        backref="owner",
        cascade="all, delete-orphan"
    )

    history = db.relationship(
        "InventoryHistory",
        backref="owner",
        cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(
            password
        )

    def check_password(self, password):
        return check_password_hash(
            self.password_hash,
            password
        )

    def __repr__(self):
        return f"<User {self.username}>"


# ========================================
# FOOD ITEM MODEL
# ========================================

class FoodItem(db.Model):

    __tablename__ = "food_items"

    __table_args__ = (
        db.CheckConstraint(
            "quantity >= 0",
            name="check_food_quantity"
        ),
        db.CheckConstraint(
            "minimum_quantity >= 0",
            name="check_minimum_quantity"
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    category = db.Column(
        db.String(50),
        nullable=False
    )

    quantity = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0
    )

    unit = db.Column(
        db.String(30),
        nullable=False
    )

    minimum_quantity = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0
    )

    storage_location = db.Column(
        db.String(50),
        nullable=False
    )

    purchase_date = db.Column(
        db.Date,
        nullable=True
    )

    expiration_date = db.Column(
        db.Date,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time,
        nullable=False
    )

    def __repr__(self):
        return f"<FoodItem {self.name}>"


# ========================================
# SHOPPING LIST MODEL
# ========================================

class ShoppingListItem(db.Model):

    __tablename__ = "shopping_list_items"

    __table_args__ = (
        db.CheckConstraint(
            "quantity > 0",
            name="check_shopping_quantity"
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    food_item_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "food_items.id",
            ondelete="SET NULL"
        ),
        nullable=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    quantity = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=1
    )

    unit = db.Column(
        db.String(30),
        nullable=False
    )

    completed = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time,
        nullable=False
    )

    def __repr__(self):
        return f"<ShoppingListItem {self.name}>"


# ========================================
# INVENTORY HISTORY MODEL
# ========================================

class InventoryHistory(db.Model):

    __tablename__ = "inventory_history"

    __table_args__ = (
        db.CheckConstraint(
            "quantity > 0",
            name="check_history_quantity"
        ),
        db.CheckConstraint(
            "action IN "
            "('Consumed', 'Discarded', 'Restocked')",
            name="check_history_action"
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    food_item_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "food_items.id",
            ondelete="SET NULL"
        ),
        nullable=True
    )

    item_name = db.Column(
        db.String(100),
        nullable=False
    )

    category = db.Column(
        db.String(50),
        nullable=False
    )

    action = db.Column(
        db.String(20),
        nullable=False
    )

    quantity = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    unit = db.Column(
        db.String(30),
        nullable=False
    )

    recorded_at = db.Column(
        db.DateTime(timezone=True),
        default=current_time,
        nullable=False
    )

    def __repr__(self):
        return (
            f"<InventoryHistory "
            f"{self.item_name}: {self.action}>"
        )
