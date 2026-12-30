import sqlite3

from backend.database import get_db
from backend.utils.security import (
    hash_password,
    verify_password,
    generate_access_token
)


def register_user(name, email, password):
    if not name or not email or not password:
        return {
            "success": False,
            "message": "All fields are required."
        }

    name = name.strip()
    email = email.strip().lower()

    if not name or not email:
        return {
            "success": False,
            "message": "Name and email cannot be empty."
        }

    if len(password) < 8:
        return {
            "success": False,
            "message": "Password must contain at least 8 characters."
        }

    db = get_db()

    try:
        cursor = db.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (name, email, hash_password(password))
        )

        db.commit()

        return {
            "success": True,
            "message": "Registration successful.",
            "user_id": cursor.lastrowid
        }

    except sqlite3.IntegrityError:
        return {
            "success": False,
            "message": "Email is already registered."
        }


def login_user(email, password):
    if not email or not password:
        return {
            "success": False,
            "message": "Email and password are required."
        }

    db = get_db()

    user = db.execute(
        "SELECT * FROM users WHERE email = ?",
        (email.strip().lower(),)
    ).fetchone()

    if user is None or not verify_password(
        password, user["password_hash"]
    ):
        return {
            "success": False,
            "message": "Invalid email or password."
        }

    token = generate_access_token(user["id"])

    return {
        "success": True,
        "message": "Login successful.",
        "access_token": token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }
    }
