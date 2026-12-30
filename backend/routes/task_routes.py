from flask import Blueprint, request, jsonify, g

from backend.utils.auth_middleware import token_required

from backend.services.task_service import (
    add_task,
    list_tasks,
    edit_task,
    change_task_status,
    remove_task
)

from backend.services.dependency_service import (
    add_dependency,
    get_dependencies,
    remove_dependency
)

task_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")


@task_bp.route("/", methods=["POST"])
@token_required
def create():
    data = request.get_json(silent=True) or {}

    result = add_task(
        g.current_user_id,
        data.get("course_id"),
        data.get("title"),
        data.get("description"),
        data.get("deadline"),
        data.get("importance"),
        data.get("estimated_hours")
    )

    status_code = 201 if result["success"] else (
        404 if result["message"] == "Course not found." else 400
    )

    return jsonify(result), status_code


@task_bp.route("/", methods=["GET"])
@token_required
def get_all():
    result = list_tasks(g.current_user_id)
    return jsonify(result), 200


@task_bp.route("/<int:task_id>", methods=["PUT"])
@token_required
def update(task_id):
    data = request.get_json(silent=True) or {}

    result = edit_task(
        g.current_user_id,
        task_id,
        data.get("title"),
        data.get("description"),
        data.get("deadline"),
        data.get("importance"),
        data.get("estimated_hours")
    )

    status_code = 200 if result["success"] else (
        404 if result["message"] == "Task not found." else 400
    )

    return jsonify(result), status_code


@task_bp.route("/<int:task_id>/status", methods=["PATCH"])
@token_required
def update_status(task_id):
    data = request.get_json(silent=True) or {}

    result = change_task_status(
        g.current_user_id,
        task_id,
        data.get("status")
    )

    status_code = 200 if result["success"] else (
        404 if result["message"] == "Task not found." else 400
    )

    return jsonify(result), status_code


@task_bp.route("/<int:task_id>", methods=["DELETE"])
@token_required
def delete(task_id):
    result = remove_task(g.current_user_id, task_id)

    status_code = 200 if result["success"] else 404

    return jsonify(result), status_code


# ADD TASK DEPENDENCY
@task_bp.route("/dependencies", methods=["POST"])
@token_required
def create_dependency():
    data = request.get_json(silent=True) or {}

    result = add_dependency(
        g.current_user_id,
        data.get("task_id"),
        data.get("prerequisite_task_id")
    )

    status_code = 200 if result["success"] else 400

    return jsonify(result), status_code


# VIEW TASK DEPENDENCIES
@task_bp.route("/<int:task_id>/dependencies", methods=["GET"])
@token_required
def view_dependencies(task_id):
    result = get_dependencies(g.current_user_id, task_id)

    status_code = 200 if result["success"] else 404

    return jsonify(result), status_code


# REMOVE TASK DEPENDENCY
@task_bp.route(
    "/<int:task_id>/dependencies/<int:prerequisite_id>",
    methods=["DELETE"]
)
@token_required
def delete_dependency(task_id, prerequisite_id):

    result = remove_dependency(
        g.current_user_id,
        task_id,
        prerequisite_id
    )

    status_code = 200 if result["success"] else 404

    return jsonify(result), status_code
