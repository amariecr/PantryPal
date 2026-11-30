
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import (
    login_required,
    current_user
)

from models import (
    db,
    FoodItem,
    ShoppingListItem
)

from utils import (
    UNITS,
    is_low_stock,
    calculate_needed_quantity
)


shopping_bp = Blueprint("shopping", __name__)


# ========================================
# VIEW SHOPPING LIST
# ========================================

@shopping_bp.route("/shopping-list")
@login_required
def shopping_list():

    items = ShoppingListItem.query.filter_by(
        user_id=current_user.id
    ).order_by(
        ShoppingListItem.completed.asc(),
        ShoppingListItem.name.asc()
    ).all()

    total_count = len(items)

    completed_count = sum(
        1 for item in items
        if item.completed
    )

    pending_count = (
        total_count - completed_count
    )

    return render_template(
        "shopping_list.html",
        items=items,
        units=UNITS,
        total_count=total_count,
        completed_count=completed_count,
        pending_count=pending_count
    )


# ========================================
# MANUALLY ADD GROCERY ITEM
# ========================================

@shopping_bp.route(
    "/shopping-list/add",
    methods=["POST"]
)
@login_required
def add_item():

    name = request.form.get(
        "name", ""
    ).strip()

    unit = request.form.get(
        "unit", ""
    )

    if not name or len(name) > 100:

        flash(
            "Enter a valid grocery item name.",
            "error"
        )

        return redirect(
            url_for("shopping.shopping_list")
        )

    if unit not in UNITS:

        flash(
            "Please select a valid unit.",
            "error"
        )

        return redirect(
            url_for("shopping.shopping_list")
        )

    try:

        quantity = Decimal(
            request.form.get("quantity", "")
        )

        if not quantity.is_finite():

            raise ValueError

        if quantity <= 0:

            raise ValueError

        if quantity > Decimal("99999999.99"):

            raise ValueError

        if quantity != quantity.quantize(
            Decimal("0.01")
        ):

            raise ValueError

    except (InvalidOperation, ValueError):

        flash(
            "Enter a positive quantity with "
            "no more than two decimal places.",
            "error"
        )

        return redirect(
            url_for("shopping.shopping_list")
        )

    item = ShoppingListItem(
        user_id=current_user.id,
        name=name,
        quantity=quantity,
        unit=unit,
        completed=False
    )

    db.session.add(item)
    db.session.commit()

    flash(
        f"{name} added to your shopping list!",
        "success"
    )

    return redirect(
        url_for("shopping.shopping_list")
    )


# ========================================
# GENERATE FROM LOW-STOCK INVENTORY
# ========================================

@shopping_bp.route(
    "/shopping-list/generate",
    methods=["POST"]
)
@login_required
def generate_list():

    food_items = FoodItem.query.filter_by(
        user_id=current_user.id
    ).all()

    added_count = 0
    updated_count = 0
    removed_count = 0

    for food in food_items:

        existing_item = (
            ShoppingListItem.query.filter_by(
                user_id=current_user.id,
                food_item_id=food.id,
                completed=False
            ).first()
        )

        if not is_low_stock(
            food.quantity,
            food.minimum_quantity
        ):

            # Remove outdated automatic entries
            if existing_item:

                db.session.delete(existing_item)

                removed_count += 1

            continue

        needed_quantity = (
            calculate_needed_quantity(
                food.quantity,
                food.minimum_quantity
            )
        )

        if existing_item:

            if (
                existing_item.quantity != needed_quantity
                or existing_item.name != food.name
                or existing_item.unit != food.unit
            ):

                existing_item.quantity = (
                    needed_quantity
                )

                existing_item.name = food.name

                existing_item.unit = food.unit

                updated_count += 1

        else:

            new_item = ShoppingListItem(
                user_id=current_user.id,
                food_item_id=food.id,
                name=food.name,
                quantity=needed_quantity,
                unit=food.unit,
                completed=False
            )

            db.session.add(new_item)

            added_count += 1

    db.session.commit()

    if added_count or updated_count or removed_count:

        flash(
            f"Shopping list updated: "
            f"{added_count} added, "
            f"{updated_count} updated, "
            f"{removed_count} removed.",
            "success"
        )

    else:

        flash(
            "Your shopping list is already up to date.",
            "success"
        )

    return redirect(
        url_for("shopping.shopping_list")
    )


# ========================================
# MARK ITEM PURCHASED OR PENDING
# ========================================

@shopping_bp.route(
    "/shopping-list/complete/<int:item_id>",
    methods=["POST"]
)
@login_required
def complete_item(item_id):

    item = ShoppingListItem.query.filter_by(
        id=item_id,
        user_id=current_user.id
    ).first_or_404()

    # Prevent reopening an older automatic entry
    # when a pending entry already exists.
    if item.completed and item.food_item_id is not None:

        existing = ShoppingListItem.query.filter_by(
            user_id=current_user.id,
            food_item_id=item.food_item_id,
            completed=False
        ).first()

        if existing:

            flash(
                "A pending entry already exists "
                "for this food item.",
                "error"
            )

            return redirect(
                url_for("shopping.shopping_list")
            )

    item.completed = not item.completed

    db.session.commit()

    if item.completed:

        flash(
            f"{item.name} marked as purchased.",
            "success"
        )

    else:

        flash(
            f"{item.name} marked as pending.",
            "success"
        )

    return redirect(
        url_for("shopping.shopping_list")
    )


# ========================================
# DELETE SHOPPING LIST ITEM
# ========================================

@shopping_bp.route(
    "/shopping-list/delete/<int:item_id>",
    methods=["POST"]
)
@login_required
def delete_item(item_id):

    item = ShoppingListItem.query.filter_by(
        id=item_id,
        user_id=current_user.id
    ).first_or_404()

    name = item.name

    db.session.delete(item)
    db.session.commit()

    flash(
        f"{name} removed from your shopping list.",
        "success"
    )

    return redirect(
        url_for("shopping.shopping_list")
    )


# ========================================
# CLEAR PURCHASED ITEMS
# ========================================

@shopping_bp.route(
    "/shopping-list/clear-completed",
    methods=["POST"]
)
@login_required
def clear_completed():

    completed_items = (
        ShoppingListItem.query.filter_by(
            user_id=current_user.id,
            completed=True
        ).all()
    )

    count = len(completed_items)

    for item in completed_items:

        db.session.delete(item)

    db.session.commit()

    flash(
        f"{count} purchased item(s) removed.",
        "success"
    )

    return redirect(
        url_for("shopping.shopping_list")
    )
