
from flask import Blueprint, render_template

from flask_login import (
    login_required,
    current_user
)

from models import FoodItem, ShoppingListItem

from utils import (
    get_expiration_status,
    is_low_stock
)


dashboard_bp = Blueprint(
    "dashboard",
    __name__
)


@dashboard_bp.route("/dashboard")
@login_required
def dashboard():

    # Retrieve only the current user's food
    food_items = FoodItem.query.filter_by(
        user_id=current_user.id
    ).all()

    total_items = len(food_items)

    # Exclude depleted items from expiration alerts
    available_items = [
        item for item in food_items
        if item.quantity > 0
    ]

    expiring_soon = [
        item for item in available_items
        if get_expiration_status(
            item.expiration_date
        ) == "Expiring Soon"
    ]

    expired_items = [
        item for item in available_items
        if get_expiration_status(
            item.expiration_date
        ) == "Expired"
    ]

    low_stock_items = [
        item for item in food_items
        if is_low_stock(
            item.quantity,
            item.minimum_quantity
        )
    ]

    shopping_count = ShoppingListItem.query.filter_by(
        user_id=current_user.id,
        completed=False
    ).count()

    return render_template(
        "dashboard.html",
        total_items=total_items,
        expiring_soon_count=len(expiring_soon),
        expired_count=len(expired_items),
        low_stock_count=len(low_stock_items),
        shopping_count=shopping_count,
        expiring_soon=expiring_soon,
        expired_items=expired_items,
        low_stock_items=low_stock_items
    )
