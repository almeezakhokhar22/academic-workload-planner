from datetime import date

from backend.database import get_db
from backend.utils.security import generate_access_token


def create_user_and_token(app):
    with app.app_context():
        db = get_db()

        cursor = db.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            ("Workload API Tester", "workload_api@test.com", "hashed")
        )

        db.commit()
        user_id = cursor.lastrowid
        token = generate_access_token(user_id)

        return token


def test_daily_workload_api(client, app):
    token = create_user_and_token(app)

    response = client.get(
        "/api/workload/daily?date=2027-01-04",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert "required_hours" in response.get_json()


def test_weekly_workload_api(client, app):
    token = create_user_and_token(app)

    response = client.get(
        "/api/workload/weekly?week_start=2027-01-04",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert "available_hours" in response.get_json()


def test_workload_api_requires_authentication(client):
    response = client.get("/api/workload/daily")

    assert response.status_code == 401


def test_workload_api_rejects_invalid_date(client, app):
    token = create_user_and_token(app)

    response = client.get(
        "/api/workload/daily?date=invalid-date",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 400


def test_workload_api_rejects_week_not_starting_monday(client, app):
    token = create_user_and_token(app)

    response = client.get(
        "/api/workload/weekly?week_start=2027-01-05",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 400