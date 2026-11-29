
from datetime import date
from decimal import Decimal


CATEGORIES = [
    "Produce",
    "Protein",
    "Dairy",
    "Grains",
    "Canned Goods",
    "Frozen Foods",
    "Snacks",
    "Beverages",
    "Condiments",
    "Other"
]


STORAGE_LOCATIONS = [
    "Pantry",
    "Refrigerator",
    "Freezer",
    "Cabinet",
    "Other"
]


UNITS = [
    "Count",
    "Packages",
    "Bags",
    "Boxes",
    "Bottles",
    "Cans",
    "Pounds",
    "Ounces",
    "Grams",
    "Kilograms",
    "Liters",
    "Milliliters"
]


# ========================================
# EXPIRATION TRACKING
# ========================================

def get_days_until_expiration(
    expiration_date,
    today=None
):

    if expiration_date is None:
        return None

    today = today or date.today()

    return (expiration_date - today).days


def get_expiration_status(
    expiration_date,
    today=None
):

    days_remaining = get_days_until_expiration(
        expiration_date,
        today
    )

    if days_remaining is None:
        return "Unknown"

    if days_remaining < 0:
        return "Expired"

    if days_remaining <= 3:
        return "Expiring Soon"

    return "Not Expiring Soon"


# ========================================
# INVENTORY QUANTITY
# ========================================

def is_low_stock(quantity, minimum_quantity):

    return quantity < minimum_quantity


def calculate_needed_quantity(
    quantity,
    minimum_quantity
):

    return max(
        Decimal("0"),
        Decimal(str(minimum_quantity))
        - Decimal(str(quantity))
    )


def calculate_remaining_quantity(
    current_quantity,
    used_quantity
):

    current = Decimal(str(current_quantity))
    used = Decimal(str(used_quantity))

    if not current.is_finite() or not used.is_finite():
        raise ValueError("Quantities must be finite.")

    if current < 0:
        raise ValueError(
            "Current quantity cannot be negative."
        )

    if used <= 0:
        raise ValueError(
            "Quantity used must be greater than zero."
        )

    if used > current:
        raise ValueError(
            "Quantity used exceeds available inventory."
        )

    return current - used


# ========================================
# REPORT CALCULATIONS
# ========================================

def calculate_waste_percentage(
    consumed_quantity,
    discarded_quantity
):

    consumed = Decimal(str(consumed_quantity))
    discarded = Decimal(str(discarded_quantity))

    if not consumed.is_finite() or not discarded.is_finite():
        raise ValueError("Quantities must be finite.")

    if consumed < 0 or discarded < 0:
        raise ValueError(
            "Quantities cannot be negative."
        )

    total = consumed + discarded

    if total == 0:
        return 0.0

    percentage = (discarded / total) * 100

    return round(float(percentage), 2)
