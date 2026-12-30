from flask import Blueprint, request, jsonify, g

from backend.utils.auth_middleware import token_required
from backend.services.workload_service import (
    analyze_daily_workload,
    analyze_weekly_workload
)

workload_bp = Blueprint(
    "workload",
    __name__,
    url_prefix="/api/workload"
)


@workload_bp.route("/daily", methods=["GET"])
@token_required
def daily_workload():
    target_date = request.args.get("date")

    try:
        result = analyze_daily_workload(
            g.current_user_id,
            target_date
        )
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400


@workload_bp.route("/weekly", methods=["GET"])
@token_required
def weekly_workload():
    week_start = request.args.get("week_start")

    try:
        result = analyze_weekly_workload(
            g.current_user_id,
            week_start
        )
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400