
from datetime import date, timedelta

from models import db, User, FoodItem


# ========================================
# REUSABLE TEST HELPERS
# ========================================

def register_and_login(client):

    client.post(
        "/register",
        data={
            "username": "InventoryTester",
            "email": "inventory@example.com",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "inventory@example.com",
            "password": "TestPassword123!"
        }
    )


def food_data(**changes):

    data = {
        "name": "Eggs",
        "category": "Protein",
        "quantity": "4",
        "unit": "Count",
        "minimum_quantity": "6",
        "storage_location": "Refrigerator",
        "purchase_date": date.today().isoformat(),
        "expiration_date": (
            date.today() + timedelta(days=10)
        ).isoformat()
    }

    data.update(changes)

    return data


def add_test_food(client, **changes):

    return client.post(
        "/inventory/add",
        data=food_data(**changes),
        follow_redirects=True
    )


# ========================================
# INVENTORY ACCESS TESTS
# ========================================

def test_inventory_requires_login(client):

    response = client.get(
        "/inventory",
        follow_redirects=True
    )

    assert response.request.path == "/login"


def test_inventory_page(client):

    register_and_login(client)

    response = client.get("/inventory")

    assert response.status_code == 200

    assert b"My Food Inventory" in response.data


# ========================================
# CREATE TESTS
# ========================================

def test_add_food(app, client):

    register_and_login(client)

    response = add_test_food(client)

    assert response.status_code == 200

    assert b"Eggs added successfully!" in response.data

    with app.app_context():

        food = FoodItem.query.filter_by(
            name="Eggs"
        ).first()

        assert food is not None

        assert food.quantity == 4

        assert food.minimum_quantity == 6


def test_negative_quantity(app, client):

    register_and_login(client)

    response = add_test_food(
        client,
        quantity="-5"
    )

    assert response.status_code == 400

    assert (
        b"Quantities cannot be negative."
        in response.data
    )

    with app.app_context():

        assert FoodItem.query.count() == 0


def test_missing_food_name(client):

    register_and_login(client)

    response = add_test_food(
        client,
        name=""
    )

    assert response.status_code == 400

    assert (
        b"Enter a valid food name."
        in response.data
    )


def test_invalid_category(client):

    register_and_login(client)

    response = add_test_food(
        client,
        category="Invalid Category"
    )

    assert response.status_code == 400

    assert (
        b"Please select a valid category."
        in response.data
    )


def test_invalid_date_order(client):

    register_and_login(client)

    response = add_test_food(
        client,
        purchase_date="2026-11-20",
        expiration_date="2026-11-10"
    )

    assert response.status_code == 400

    assert (
        b"Expiration date cannot be before"
        in response.data
    )


# ========================================
# UPDATE TESTS
# ========================================

def test_edit_food(app, client):

    register_and_login(client)

    add_test_food(client)

    with app.app_context():

        food_id = FoodItem.query.first().id

    response = client.post(
        f"/inventory/edit/{food_id}",
        data=food_data(quantity="12"),
        follow_redirects=True
    )

    assert response.status_code == 200

    assert (
        b"Eggs updated successfully!"
        in response.data
    )

    with app.app_context():

        food = db.session.get(
            FoodItem,
            food_id
        )

        assert food.quantity == 12


# ========================================
# DELETE TESTS
# ========================================

def test_delete_food(app, client):

    register_and_login(client)

    add_test_food(client)

    with app.app_context():

        food_id = FoodItem.query.first().id

    response = client.post(
        f"/inventory/delete/{food_id}",
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():

        assert db.session.get(
            FoodItem,
            food_id
        ) is None


def test_delete_requires_post(app, client):

    register_and_login(client)

    add_test_food(client)

    with app.app_context():

        food_id = FoodItem.query.first().id

    response = client.get(
        f"/inventory/delete/{food_id}"
    )

    assert response.status_code == 405


# ========================================
# SEARCH AND FILTER TESTS
# ========================================

def test_search_food(client):

    register_and_login(client)

    add_test_food(client)

    add_test_food(
        client,
        name="Apples",
        category="Produce"
    )

    response = client.get(
        "/inventory?search=Eggs"
    )

    assert b"Eggs" in response.data

    assert b"Apples" not in response.data


def test_filter_category(client):

    register_and_login(client)

    add_test_food(client)

    add_test_food(
        client,
        name="Apples",
        category="Produce"
    )

    response = client.get(
        "/inventory?category=Produce"
    )

    assert b"Apples" in response.data

    assert b"Eggs" not in response.data


def test_filter_location(client):

    register_and_login(client)

    add_test_food(client)

    add_test_food(
        client,
        name="Rice",
        category="Grains",
        storage_location="Pantry"
    )

    response = client.get(
        "/inventory?location=Pantry"
    )

    assert b"Rice" in response.data

    assert b"Eggs" not in response.data


def test_low_stock_filter(client):

    register_and_login(client)

    add_test_food(client)

    add_test_food(
        client,
        name="Apples",
        category="Produce",
        quantity="10",
        minimum_quantity="3"
    )

    response = client.get(
        "/inventory?status=low_stock"
    )

    assert b"Eggs" in response.data

    assert b"Apples" not in response.data


def test_expiring_soon_filter(client):

    register_and_login(client)

    add_test_food(client)

    add_test_food(
        client,
        name="Strawberries",
        category="Produce",
        expiration_date=(
            date.today() + timedelta(days=2)
        ).isoformat()
    )

    response = client.get(
        "/inventory?status=expiring_soon"
    )

    assert b"Strawberries" in response.data

    assert b"Eggs" not in response.data


def test_expired_filter(client):

    register_and_login(client)

    add_test_food(client)

    add_test_food(
        client,
        name="Milk",
        category="Dairy",
        purchase_date=(
            date.today() - timedelta(days=5)
        ).isoformat(),
        expiration_date=(
            date.today() - timedelta(days=1)
        ).isoformat()
    )

    response = client.get(
        "/inventory?status=expired"
    )

    assert b"Milk" in response.data

    assert b"Eggs" not in response.data


# ========================================
# SECURITY TESTS
# ========================================

def create_other_users_food(app):

    with app.app_context():

        other_user = User(
            username="OtherUser",
            email="other@example.com"
        )

        other_user.set_password(
            "OtherPassword123!"
        )

        db.session.add(other_user)

        db.session.flush()

        food = FoodItem(
            user_id=other_user.id,
            name="PrivateFood",
            category="Produce",
            quantity=5,
            unit="Count",
            minimum_quantity=2,
            storage_location="Refrigerator"
        )

        db.session.add(food)

        db.session.commit()

        return food.id


def test_inventory_user_isolation(app, client):

    register_and_login(client)

    create_other_users_food(app)

    response = client.get("/inventory")

    assert b"PrivateFood" not in response.data


def test_cannot_edit_another_users_food(
    app, client
):

    register_and_login(client)

    food_id = create_other_users_food(app)

    response = client.post(
        f"/inventory/edit/{food_id}",
        data=food_data(quantity="100")
    )

    assert response.status_code == 404

    with app.app_context():

        food = db.session.get(
            FoodItem,
            food_id
        )

        assert food.quantity == 5


def test_cannot_delete_another_users_food(
    app, client
):

    register_and_login(client)

    food_id = create_other_users_food(app)

    response = client.post(
        f"/inventory/delete/{food_id}"
    )

    assert response.status_code == 404

    with app.app_context():

        assert db.session.get(
            FoodItem,
            food_id
        ) is not None


# ========================================
# DASHBOARD TEST
# ========================================

def test_dashboard_displays_inventory(client):

    register_and_login(client)

    add_test_food(client)

    response = client.get("/dashboard")

    assert response.status_code == 200

    assert b"Eggs" in response.data

    assert b"Low Stock" in response.data
