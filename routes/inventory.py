
from datetime import date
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

from models import db, FoodItem

from utils import (
    CATEGORIES,
    STORAGE_LOCATIONS,
    UNITS,
    get_expiration_status,
    is_low_stock
)


inventory_bp = Blueprint("inventory", __name__)


# ========================================
# FORM VALIDATION
# ========================================

def validate_food_form(form):

    name = form.get("name", "").strip()

    category = form.get("category", "")

    unit = form.get("unit", "")

    storage_location = form.get(
        "storage_location", ""
    )

    if not name or len(name) > 100:
        raise ValueError(
            "Enter a valid food name."
        )

    if category not in CATEGORIES:
        raise ValueError(
            "Please select a valid category."
        )

    if unit not in UNITS:
        raise ValueError(
            "Please select a valid unit."
        )

    if storage_location not in STORAGE_LOCATIONS:
        raise ValueError(
            "Please select a valid storage location."
        )

    try:

        quantity = Decimal(
            form.get("quantity", "0")
        )

        minimum_quantity = Decimal(
            form.get("minimum_quantity", "0")
        )

    except (InvalidOperation, ValueError):

        raise ValueError(
            "Quantities must be valid numbers."
        )

    for amount in (quantity, minimum_quantity):

        if not amount.is_finite():
            raise ValueError(
                "Quantities must be finite numbers."
            )

        if amount < 0:
            raise ValueError(
                "Quantities cannot be negative."
            )

        if amount > Decimal("99999999.99"):
            raise ValueError(
                "Quantity exceeds the allowed limit."
            )

        if amount != amount.quantize(
            Decimal("0.01")
        ):
            raise ValueError(
                "Use no more than two decimal places."
            )

    purchase_date_text = form.get(
        "purchase_date", ""
    )

    expiration_date_text = form.get(
        "expiration_date", ""
    )

    try:

        purchase_date = (
            date.fromisoformat(purchase_date_text)
            if purchase_date_text else None
        )

        expiration_date = (
            date.fromisoformat(expiration_date_text)
            if expiration_date_text else None
        )

    except ValueError:

        raise ValueError(
            "Please enter valid dates."
        )

    if purchase_date and expiration_date:

        if expiration_date < purchase_date:
            raise ValueError(
                "Expiration date cannot be before "
                "the purchase date."
            )

    return {
        "name": name,
        "category": category,
        "quantity": quantity,
        "unit": unit,
        "minimum_quantity": minimum_quantity,
        "storage_location": storage_location,
        "purchase_date": purchase_date,
        "expiration_date": expiration_date
    }


# ========================================
# VIEW INVENTORY
# ========================================

@inventory_bp.route("/inventory")
@login_required
def inventory():

    search = request.args.get(
        "search", ""
    ).strip()

    category = request.args.get(
        "category", ""
    )

    location = request.args.get(
        "location", ""
    )

    status = request.args.get(
        "status", ""
    )

    query = FoodItem.query.filter_by(
        user_id=current_user.id
    )

    if search:
        query = query.filter(
            FoodItem.name.ilike(f"%{search}%")
        )

    if category:
        query = query.filter_by(
            category=category
        )

    if location:
        query = query.filter_by(
            storage_location=location
        )

    food_items = query.order_by(
        FoodItem.name.asc()
    ).all()

    if status == "low_stock":

        food_items = [
            item for item in food_items
            if is_low_stock(
                item.quantity,
                item.minimum_quantity
            )
        ]

    elif status == "expiring_soon":

        food_items = [
            item for item in food_items
            if item.quantity > 0
            and get_expiration_status(
                item.expiration_date
            ) == "Expiring Soon"
        ]

    elif status == "expired":

        food_items = [
            item for item in food_items
            if item.quantity > 0
            and get_expiration_status(
                item.expiration_date
            ) == "Expired"
        ]

    return render_template(
        "inventory.html",
        food_items=food_items,
        categories=CATEGORIES,
        locations=STORAGE_LOCATIONS,
        search=search,
        selected_category=category,
        selected_location=location,
        selected_status=status,
        get_expiration_status=get_expiration_status,
        is_low_stock=is_low_stock
    )


# ========================================
# ADD FOOD
# ========================================

@inventory_bp.route(
    "/inventory/add",
    methods=["GET", "POST"]
)
@login_required
def add_food():

    if request.method == "POST":

        try:

            food_data = validate_food_form(
                request.form
            )

        except ValueError as error:

            flash(str(error), "error")

            return render_template(
                "add_food.html",
                categories=CATEGORIES,
                locations=STORAGE_LOCATIONS,
                units=UNITS,
                form_data=request.form
            ), 400

        food = FoodItem(
            user_id=current_user.id,
            **food_data
        )

        db.session.add(food)
        db.session.commit()

        flash(
            f"{food.name} added successfully!",
            "success"
        )

        return redirect(
            url_for("inventory.inventory")
        )

    return render_template(
        "add_food.html",
        categories=CATEGORIES,
        locations=STORAGE_LOCATIONS,
        units=UNITS,
        form_data={}
    )


# ========================================
# EDIT FOOD
# ========================================

@inventory_bp.route(
    "/inventory/edit/<int:food_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_food(food_id):

    food = FoodItem.query.filter_by(
        id=food_id,
        user_id=current_user.id
    ).first_or_404()

    if request.method == "POST":

        try:

            food_data = validate_food_form(
                request.form
            )

        except ValueError as error:

            flash(str(error), "error")

            return render_template(
                "edit_food.html",
                food=food,
                categories=CATEGORIES,
                locations=STORAGE_LOCATIONS,
                units=UNITS,
                form_data=request.form
            ), 400

        for field, value in food_data.items():

            setattr(food, field, value)

        db.session.commit()

        flash(
            f"{food.name} updated successfully!",
            "success"
        )

        return redirect(
            url_for("inventory.inventory")
        )

    return render_template(
        "edit_food.html",
        food=food,
        categories=CATEGORIES,
        locations=STORAGE_LOCATIONS,
        units=UNITS,
        form_data={}
    )


# ========================================
# DELETE FOOD
# ========================================

@inventory_bp.route(
    "/inventory/delete/<int:food_id>",
    methods=["POST"]
)
@login_required
def delete_food(food_id):

    food = FoodItem.query.filter_by(
        id=food_id,
        user_id=current_user.id
    ).first_or_404()

    food_name = food.name

    db.session.delete(food)
    db.session.commit()

    flash(
        f"{food_name} removed from your inventory.",
        "success"
    )

    return redirect(
        url_for("inventory.inventory")
    )
