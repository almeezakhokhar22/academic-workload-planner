from flask import Blueprint, request, jsonify, g

from backend.utils.auth_middleware import token_required
from backend.services.course_service import (
    add_course,
    list_courses,
    edit_course,
    remove_course
)

course_bp = Blueprint("courses", __name__, url_prefix="/api/courses")


@course_bp.route("/", methods=["POST"])
@token_required
def create():
    data = request.get_json(silent=True) or {}

    result = add_course(
        g.current_user_id,
        data.get("course_name"),
        data.get("course_code")
    )

    status_code = 201 if result["success"] else 400

    return jsonify(result), status_code


@course_bp.route("/", methods=["GET"])
@token_required
def get_all():
    result = list_courses(g.current_user_id)
    return jsonify(result), 200


@course_bp.route("/<int:course_id>", methods=["PUT"])
@token_required
def update(course_id):
    data = request.get_json(silent=True) or {}

    result = edit_course(
        g.current_user_id,
        course_id,
        data.get("course_name"),
        data.get("course_code")
    )

    status_code = 200 if result["success"] else 404

    return jsonify(result), status_code


@course_bp.route("/<int:course_id>", methods=["DELETE"])
@token_required
def delete(course_id):
    result = remove_course(g.current_user_id, course_id)

    status_code = 200 if result["success"] else 404

    return jsonify(result), status_code
