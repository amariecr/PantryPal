
from models import (
    db,
    User,
    FoodItem,
    ShoppingListItem
)


# ========================================
# REUSABLE TEST HELPERS
# ========================================

def register_and_login(client):

    client.post(
        "/register",
        data={
            "username": "ShoppingTester",
            "email": "shopping@example.com",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "shopping@example.com",
            "password": "TestPassword123!"
        }
    )


def add_grocery(
    client,
    name="Apples",
    quantity="5",
    unit="Count"
):

    return client.post(
        "/shopping-list/add",
        data={
            "name": name,
            "quantity": quantity,
            "unit": unit
        },
        follow_redirects=True
    )


def create_food(
    app,
    name="Eggs",
    quantity=4,
    minimum_quantity=6
):

    with app.app_context():

        user = User.query.filter_by(
            email="shopping@example.com"
        ).first()

        food = FoodItem(
            user_id=user.id,
            name=name,
            category="Protein",
            quantity=quantity,
            unit="Count",
            minimum_quantity=minimum_quantity,
            storage_location="Refrigerator"
        )

        db.session.add(food)
        db.session.commit()

        return food.id


# ========================================
# ACCESS TESTS
# ========================================

def test_shopping_requires_login(client):

    response = client.get(
        "/shopping-list",
        follow_redirects=True
    )

    assert response.request.path == "/login"


def test_shopping_page(client):

    register_and_login(client)

    response = client.get("/shopping-list")

    assert response.status_code == 200

    assert (
        b"My Grocery Shopping List"
        in response.data
    )


# ========================================
# MANUAL GROCERY TESTS
# ========================================

def test_add_grocery(app, client):

    register_and_login(client)

    response = add_grocery(client)

    assert response.status_code == 200

    assert (
        b"Apples added to your shopping list!"
        in response.data
    )

    with app.app_context():

        item = ShoppingListItem.query.first()

        assert item.name == "Apples"
        assert item.quantity == 5
        assert item.completed is False


def test_invalid_grocery_quantity(app, client):

    register_and_login(client)

    response = add_grocery(
        client,
        quantity="-2"
    )

    assert (
        b"Enter a positive quantity"
        in response.data
    )

    with app.app_context():

        assert ShoppingListItem.query.count() == 0


def test_missing_grocery_name(client):

    register_and_login(client)

    response = add_grocery(
        client,
        name=""
    )

    assert (
        b"Enter a valid grocery item name."
        in response.data
    )


# ========================================
# AUTOMATIC GENERATION TESTS
# ========================================

def test_generate_low_stock_item(app, client):

    register_and_login(client)

    food_id = create_food(app)

    response = client.post(
        "/shopping-list/generate",
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():

        item = ShoppingListItem.query.first()

        assert item.name == "Eggs"
        assert item.quantity == 2
        assert item.food_item_id == food_id


def test_sufficient_stock_not_added(app, client):

    register_and_login(client)

    create_food(
        app,
        quantity=10,
        minimum_quantity=6
    )

    client.post("/shopping-list/generate")

    with app.app_context():

        assert ShoppingListItem.query.count() == 0


def test_prevent_duplicate_generation(app, client):

    register_and_login(client)

    create_food(app)

    client.post("/shopping-list/generate")

    client.post("/shopping-list/generate")

    with app.app_context():

        assert ShoppingListItem.query.count() == 1


def test_update_generated_quantity(app, client):

    register_and_login(client)

    food_id = create_food(app)

    client.post("/shopping-list/generate")

    with app.app_context():

        food = db.session.get(
            FoodItem,
            food_id
        )

        food.quantity = 2

        db.session.commit()

    client.post("/shopping-list/generate")

    with app.app_context():

        items = ShoppingListItem.query.all()

        assert len(items) == 1

        assert items[0].quantity == 4


def test_remove_replenished_item(app, client):

    register_and_login(client)

    food_id = create_food(app)

    client.post("/shopping-list/generate")

    with app.app_context():

        food = db.session.get(
            FoodItem,
            food_id
        )

        food.quantity = 10

        db.session.commit()

    client.post("/shopping-list/generate")

    with app.app_context():

        assert ShoppingListItem.query.count() == 0


# ========================================
# COMPLETION TESTS
# ========================================

def test_complete_grocery(app, client):

    register_and_login(client)

    add_grocery(client)

    with app.app_context():

        item_id = ShoppingListItem.query.first().id

    response = client.post(
        f"/shopping-list/complete/{item_id}",
        follow_redirects=True
    )

    assert (
        b"marked as purchased"
        in response.data
    )

    with app.app_context():

        item = db.session.get(
            ShoppingListItem,
            item_id
        )

        assert item.completed is True


def test_uncomplete_grocery(app, client):

    register_and_login(client)

    add_grocery(client)

    with app.app_context():

        item_id = ShoppingListItem.query.first().id

    client.post(
        f"/shopping-list/complete/{item_id}"
    )

    client.post(
        f"/shopping-list/complete/{item_id}"
    )

    with app.app_context():

        item = db.session.get(
            ShoppingListItem,
            item_id
        )

        assert item.completed is False


def test_clear_completed_items(app, client):

    register_and_login(client)

    add_grocery(
        client,
        name="Apples"
    )

    add_grocery(
        client,
        name="Bananas"
    )

    with app.app_context():

        item = ShoppingListItem.query.filter_by(
            name="Apples"
        ).first()

        item_id = item.id

    client.post(
        f"/shopping-list/complete/{item_id}"
    )

    client.post(
        "/shopping-list/clear-completed"
    )

    with app.app_context():

        items = ShoppingListItem.query.all()

        assert len(items) == 1

        assert items[0].name == "Bananas"


# ========================================
# DELETE TEST
# ========================================

def test_delete_grocery(app, client):

    register_and_login(client)

    add_grocery(client)

    with app.app_context():

        item_id = ShoppingListItem.query.first().id

    client.post(
        f"/shopping-list/delete/{item_id}"
    )

    with app.app_context():

        assert db.session.get(
            ShoppingListItem,
            item_id
        ) is None


# ========================================
# SECURITY TESTS
# ========================================

def create_other_users_grocery(app):

    with app.app_context():

        other_user = User(
            username="OtherShopper",
            email="other@example.com"
        )

        other_user.set_password(
            "OtherPassword123!"
        )

        db.session.add(other_user)

        db.session.flush()

        item = ShoppingListItem(
            user_id=other_user.id,
            name="PrivateGrocery",
            quantity=3,
            unit="Count",
            completed=False
        )

        db.session.add(item)

        db.session.commit()

        return item.id


def test_shopping_user_isolation(app, client):

    register_and_login(client)

    create_other_users_grocery(app)

    response = client.get("/shopping-list")

    assert b"PrivateGrocery" not in response.data


def test_cannot_delete_other_users_item(
    app, client
):

    register_and_login(client)

    item_id = create_other_users_grocery(app)

    response = client.post(
        f"/shopping-list/delete/{item_id}"
    )

    assert response.status_code == 404

    with app.app_context():

        assert db.session.get(
            ShoppingListItem,
            item_id
        ) is not None


def test_cannot_complete_other_users_item(
    app, client
):

    register_and_login(client)

    item_id = create_other_users_grocery(app)

    response = client.post(
        f"/shopping-list/complete/{item_id}"
    )

    assert response.status_code == 404

    with app.app_context():

        item = db.session.get(
            ShoppingListItem,
            item_id
        )

        assert item.completed is False


# ========================================
# INVENTORY INDEPENDENCE TEST
# ========================================

def test_purchase_does_not_change_inventory(
    app, client
):

    register_and_login(client)

    food_id = create_food(app)

    client.post("/shopping-list/generate")

    with app.app_context():

        item_id = ShoppingListItem.query.first().id

    client.post(
        f"/shopping-list/complete/{item_id}"
    )

    with app.app_context():

        food = db.session.get(
            FoodItem,
            food_id
        )

        assert food.quantity == 4
