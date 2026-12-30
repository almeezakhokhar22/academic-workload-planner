
from flask import Blueprint, request, jsonify, g

from backend.utils.auth_middleware import token_required
from backend.services.scheduler_service import generate_schedule


schedule_bp = Blueprint(
    "schedule",
    __name__,
    url_prefix="/api/schedule"
)


@schedule_bp.route("/generate", methods=["POST"])
@token_required
def generate_user_schedule():

    data = request.get_json(silent=True) or {}

    try:
        result = generate_schedule(
            g.current_user_id,
            data.get("start_date")
        )

        return jsonify(result), 200

    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400
