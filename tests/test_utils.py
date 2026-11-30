
from datetime import date, timedelta
from decimal import Decimal

from utils import (
    get_days_until_expiration,
    get_expiration_status,
    is_low_stock,
    calculate_needed_quantity
)


def test_days_until_expiration():

    today = date(2026, 11, 29)

    expiration = today + timedelta(days=5)

    assert get_days_until_expiration(
        expiration,
        today
    ) == 5


def test_expired_food():

    today = date(2026, 11, 29)

    assert get_expiration_status(
        today - timedelta(days=1),
        today
    ) == "Expired"


def test_expires_today():

    today = date(2026, 11, 29)

    assert get_expiration_status(
        today,
        today
    ) == "Expiring Soon"


def test_expiring_soon_boundary():

    today = date(2026, 11, 29)

    assert get_expiration_status(
        today + timedelta(days=3),
        today
    ) == "Expiring Soon"


def test_not_expiring_soon():

    today = date(2026, 11, 29)

    assert get_expiration_status(
        today + timedelta(days=4),
        today
    ) == "Not Expiring Soon"


def test_unknown_expiration():

    assert get_expiration_status(
        None
    ) == "Unknown"


def test_low_stock():

    assert is_low_stock(4, 6) is True


def test_equal_stock():

    assert is_low_stock(6, 6) is False


def test_sufficient_stock():

    assert is_low_stock(10, 6) is False


def test_needed_quantity():

    assert calculate_needed_quantity(
        4,
        6
    ) == Decimal("2")


def test_no_purchase_needed():

    assert calculate_needed_quantity(
        10,
        6
    ) == Decimal("0")


def test_decimal_quantity():

    assert calculate_needed_quantity(
        "1.25",
        "3.50"
    ) == Decimal("2.25")
