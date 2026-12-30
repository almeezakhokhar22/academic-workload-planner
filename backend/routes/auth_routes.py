from flask import Blueprint, request, jsonify, g

from backend.services.auth_service import (
    register_user,
    login_user
)
from backend.database import get_db
from backend.utils.auth_middleware import token_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    result = register_user(
        data.get("name"),
        data.get("email"),
        data.get("password")
    )

    status_code = 201 if result["success"] else 400

    return jsonify(result), status_code


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    result = login_user(
        data.get("email"),
        data.get("password")
    )

    status_code = 200 if result["success"] else 401

    return jsonify(result), status_code


@auth_bp.route("/me", methods=["GET"])
@token_required
def get_current_user():
    db = get_db()

    user = db.execute(
        """
        SELECT id, name, email
        FROM users
        WHERE id = ?
        """,
        (g.current_user_id,)
    ).fetchone()

    if user is None:
        return jsonify({
            "success": False,
            "message": "User not found."
        }), 404

    return jsonify({
        "success": True,
        "user": dict(user)
    }), 200