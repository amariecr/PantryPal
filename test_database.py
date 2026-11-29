
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import inspect

from app import create_app
from models import (
    db,
    User,
    FoodItem,
    ShoppingListItem,
    InventoryHistory
)

from utils import (
    get_expiration_status,
    is_low_stock,
    calculate_needed_quantity,
    calculate_remaining_quantity
)


# Use a temporary in-memory database
app = create_app({
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
})


def test_database():

    with app.app_context():

        print("\n--- PANTRYPAL DATABASE TEST ---")

        # Verify database tables
        tables = inspect(db.engine).get_table_names()

        expected_tables = {
            "users",
            "food_items",
            "shopping_list_items",
            "inventory_history"
        }

        assert expected_tables.issubset(set(tables))

        print("PASS: All database tables exist.")

        # Create a test user
        suffix = uuid4().hex[:8]

        user = User(
            username=f"testuser_{suffix}",
            email=f"test_{suffix}@example.com"
        )

        user.set_password("TestPassword123!")

        db.session.add(user)
        db.session.commit()

        assert user.id is not None

        print("PASS: User created successfully.")

        # Verify password hashing
        assert user.check_password("TestPassword123!")
        assert not user.check_password("WrongPassword")
        assert user.password_hash != "TestPassword123!"

        print("PASS: Password hashing works.")

        # Create a food item
        food = FoodItem(
            user_id=user.id,
            name="Eggs",
            category="Protein",
            quantity=Decimal("4"),
            unit="Count",
            minimum_quantity=Decimal("6"),
            storage_location="Refrigerator",
            purchase_date=date.today(),
            expiration_date=(
                date.today() + timedelta(days=2)
            )
        )

        db.session.add(food)
        db.session.commit()

        retrieved_food = db.session.get(
            FoodItem,
            food.id
        )

        assert retrieved_food is not None
        assert retrieved_food.name == "Eggs"

        print("PASS: Food item stored and retrieved.")

        # Test expiration tracking
        status = get_expiration_status(
            food.expiration_date
        )

        assert status == "Expiring Soon"

        print("PASS: Expiration tracking works.")

        # Test low-stock calculations
        assert is_low_stock(
            food.quantity,
            food.minimum_quantity
        )

        needed = calculate_needed_quantity(
            food.quantity,
            food.minimum_quantity
        )

        assert needed == Decimal("2")

        print("PASS: Low-stock calculations work.")

        # Create a shopping list item
        shopping_item = ShoppingListItem(
            user_id=user.id,
            food_item_id=food.id,
            name=food.name,
            quantity=needed,
            unit=food.unit
        )

        db.session.add(shopping_item)
        db.session.commit()

        assert shopping_item.id is not None
        assert shopping_item.completed is False

        print("PASS: Shopping list item created.")

        # Record consumption
        food.quantity = calculate_remaining_quantity(
            food.quantity,
            Decimal("1")
        )

        history = InventoryHistory(
            user_id=user.id,
            food_item_id=food.id,
            item_name=food.name,
            category=food.category,
            action="Consumed",
            quantity=Decimal("1"),
            unit=food.unit
        )

        db.session.add(history)
        db.session.commit()

        assert food.quantity == Decimal("3")
        assert history.id is not None

        print("PASS: Inventory history created.")
        print("PASS: Food quantity updated.")

        print("\nAll database tests passed!")


if __name__ == "__main__":
    test_database()
