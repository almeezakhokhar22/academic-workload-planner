from flask import Blueprint, request, jsonify, g

from backend.utils.auth_middleware import token_required
from backend.services.availability_service import (
    set_availability,
    get_availability
)

availability_bp = Blueprint(
    "availability",
    __name__,
    url_prefix="/api/availability"
)


@availability_bp.route("/", methods=["GET"])
@token_required
def get_user_availability():
    return jsonify(get_availability(g.current_user_id)), 200


@availability_bp.route("/", methods=["PUT"])
@token_required
def update_user_availability():
    data = request.get_json(silent=True) or {}

    result = set_availability(
        g.current_user_id,
        data.get("day_of_week"),
        data.get("available_hours")
    )

    status_code = 200 if result["success"] else 400

    return jsonify(result), status_code
