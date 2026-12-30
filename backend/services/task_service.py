from datetime import date
import math

from backend.repositories.task_repository import (
    create_task,
    get_all_tasks,
    get_task_by_id,
    update_task,
    update_task_status,
    delete_task
)

from backend.repositories.course_repository import get_course_by_id
from backend.services.priority_service import calculate_priority
from backend.services.dependency_service import (
    get_uncompleted_prerequisites
)



VALID_STATUSES = ["Pending", "In Progress", "Completed"]


def validate_task(title, deadline, importance, estimated_hours):

    if not isinstance(title, str) or not title.strip():
        return "Task title is required."

    try:
        date.fromisoformat(deadline)
    except (ValueError, TypeError):
        return "Deadline must use YYYY-MM-DD format."

    if isinstance(importance, bool) or not isinstance(importance, int):
        return "Importance must be an integer from 1 to 8."

    if not 1 <= importance <= 8:
        return "Importance must be between 1 and 8."

    if isinstance(estimated_hours, bool):
        return "Estimated hours must be a positive number."

    try:
        estimated_hours = float(estimated_hours)
    except (ValueError, TypeError):
        return "Estimated hours must be a positive number."

    if not math.isfinite(estimated_hours) or estimated_hours <= 0:
        return "Estimated hours must be greater than zero."

    return None


def add_task(user_id, course_id, title, description,
             deadline, importance, estimated_hours):

    course = get_course_by_id(course_id, user_id)

    if course is None:
        return {
            "success": False,
            "message": "Course not found."
        }

    error = validate_task(
        title, deadline, importance, estimated_hours
    )

    if error:
        return {
            "success": False,
            "message": error
        }

    task_id = create_task(
        user_id,
        course_id,
        title.strip(),
        description,
        deadline,
        importance,
        float(estimated_hours)
    )

    return {
        "success": True,
        "message": "Task created successfully.",
        "task_id": task_id
    }


def list_tasks(user_id):

    tasks = get_all_tasks(user_id)

    for task in tasks:
        task["priority_score"] = calculate_priority(
            task["deadline"],
            task["importance"],
            task["estimated_hours"]
        )

    tasks.sort(
        key=lambda task: task["priority_score"],
        reverse=True
    )

    return {
        "success": True,
        "tasks": tasks
    }


def edit_task(user_id, task_id, title, description,
              deadline, importance, estimated_hours):

    task = get_task_by_id(task_id, user_id)

    if task is None:
        return {
            "success": False,
            "message": "Task not found."
        }

    error = validate_task(
        title, deadline, importance, estimated_hours
    )

    if error:
        return {
            "success": False,
            "message": error
        }

    updated = update_task(
        task_id,
        user_id,
        title.strip(),
        description,
        deadline,
        importance,
        float(estimated_hours)
    )

    if not updated:
        return {
            "success": False,
            "message": "Task could not be updated."
        }

    return {
        "success": True,
        "message": "Task updated successfully."
    }


def change_task_status(user_id, task_id, status):

    if status not in VALID_STATUSES:
        return {
            "success": False,
            "message": "Invalid task status."
        }

    task = get_task_by_id(task_id, user_id)

    if task is None:
        return {
            "success": False,
            "message": "Task not found."
        }

    if status == "Completed":
        incomplete = get_uncompleted_prerequisites(user_id, task_id)

        if incomplete:
            return {
                "success": False,
                "message": "Complete prerequisite tasks first.",
                "prerequisites": incomplete
            }

    updated = update_task_status(task_id, user_id, status)

    return {
        "success": updated,
        "message": (
            "Task status updated successfully."
            if updated else "Task status could not be updated."
        )
    }


def remove_task(user_id, task_id):

    deleted = delete_task(task_id, user_id)

    if not deleted:
        return {
            "success": False,
            "message": "Task not found."
        }

    return {
        "success": True,
        "message": "Task deleted successfully."
    }
