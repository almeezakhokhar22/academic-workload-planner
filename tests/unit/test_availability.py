import pytest

from backend.database import get_db
from backend.services.availability_service import (
    set_availability,
    get_availability
)


def create_test_user(app):
    with app.app_context():
        db = get_db()

        cursor = db.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            ("Availability Tester", "availability@test.com", "hashed")
        )

        db.commit()
        return cursor.lastrowid


def test_save_availability(app):
    user_id = create_test_user(app)

    with app.app_context():
        result = set_availability(user_id, 0, 3)

        assert result["success"] is True
        assert result["day"] == "Monday"
        assert result["available_hours"] == 3


def test_update_availability(app):
    user_id = create_test_user(app)

    with app.app_context():
        set_availability(user_id, 0, 3)
        result = set_availability(user_id, 0, 5)

        assert result["success"] is True
        assert result["available_hours"] == 5

        saved = get_availability(user_id)
        assert saved["availability"][0]["available_hours"] == 5


def test_get_weekly_availability(app):
    user_id = create_test_user(app)

    with app.app_context():
        set_availability(user_id, 0, 3)
        set_availability(user_id, 1, 4)

        result = get_availability(user_id)

        assert len(result["availability"]) == 7
        assert result["availability"][0]["available_hours"] == 3
        assert result["availability"][1]["available_hours"] == 4


@pytest.mark.parametrize("day,hours", [
    (7, 3),
    (-1, 3),
    (0, -2),
    (0, 25),
    (0, "invalid"),
    (True, 3),
    (0, float("nan")),
])
def test_reject_invalid_availability(app, day, hours):
    user_id = create_test_user(app)

    with app.app_context():
        result = set_availability(user_id, day, hours)

        assert result["success"] is False