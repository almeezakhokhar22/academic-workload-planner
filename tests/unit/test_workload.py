from datetime import date

from backend.database import get_db
from backend.services.workload_service import (
    analyze_daily_workload,
    analyze_weekly_workload
)


def setup_user_workload(app):
    with app.app_context():
        db = get_db()

        cursor = db.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            ("Workload Tester", "workload@test.com", "hashed")
        )
        user_id = cursor.lastrowid

        db.execute(
            """
            INSERT INTO availability (user_id, day_of_week, available_hours)
            VALUES (?, ?, ?)
            """,
            (user_id, 0, 3)
        )

        db.execute(
            """
            INSERT INTO availability (user_id, day_of_week, available_hours)
            VALUES (?, ?, ?)
            """,
            (user_id, 1, 4)
        )

        course = db.execute(
            """
            INSERT INTO courses (user_id, course_name)
            VALUES (?, ?)
            """,
            (user_id, "Software Engineering")
        )

        course_id = course.lastrowid

        db.execute(
            """
            INSERT INTO tasks (
                user_id, course_id, title, deadline,
                importance, estimated_hours, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, course_id, "Assignment", "2027-01-04", 8, 5, "Pending")
        )

        db.execute(
            """
            INSERT INTO tasks (
                user_id, course_id, title, deadline,
                importance, estimated_hours, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, course_id, "Report", "2027-01-05", 6, 2, "Pending")
        )

        db.commit()

        return user_id


def test_daily_workload_overloaded(app):
    user_id = setup_user_workload(app)

    with app.app_context():
        result = analyze_daily_workload(
            user_id, date(2027, 1, 4)
        )

        assert result["available_hours"] == 3
        assert result["required_hours"] == 5
        assert result["overloaded"] is True
        assert result["status"] == "Overloaded"


def test_weekly_workload(app):
    user_id = setup_user_workload(app)

    with app.app_context():
        result = analyze_weekly_workload(
            user_id, date(2027, 1, 4)
        )

        assert result["available_hours"] == 7
        assert result["required_hours"] == 7
        assert result["overloaded"] is False
        assert result["status"] == "Normal"


def test_daily_workload_without_availability(app):
    user_id = setup_user_workload(app)

    with app.app_context():
        result = analyze_daily_workload(
            user_id, date(2027, 1, 6)
        )

        assert result["available_hours"] == 0
        assert result["status"] == "No availability set"


def test_week_must_start_on_monday(app):
    user_id = setup_user_workload(app)

    with app.app_context():
        try:
            analyze_weekly_workload(
                user_id, date(2027, 1, 5)
            )
            assert False, "Expected ValueError"
        except ValueError:
            assert True
