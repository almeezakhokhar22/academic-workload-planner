from backend.repositories.course_repository import (
    create_course,
    get_all_courses,
    get_course_by_id,
    update_course,
    delete_course
)


def add_course(user_id, course_name, course_code=None):
    if not course_name or not course_name.strip():
        return {
            "success": False,
            "message": "Course name is required."
        }

    course_name = course_name.strip()

    if course_code is not None:
        course_code = course_code.strip() or None

    course_id = create_course(user_id, course_name, course_code)

    return {
        "success": True,
        "message": "Course created successfully.",
        "course_id": course_id
    }


def list_courses(user_id):
    courses = get_all_courses(user_id)

    return {
        "success": True,
        "courses": courses
    }


def edit_course(user_id, course_id, course_name, course_code=None):
    if not course_name or not course_name.strip():
        return {
            "success": False,
            "message": "Course name is required."
        }

    course_name = course_name.strip()

    if course_code is not None:
        course_code = course_code.strip() or None

    updated = update_course(
        course_id, user_id, course_name, course_code
    )

    if not updated:
        return {
            "success": False,
            "message": "Course not found."
        }

    return {
        "success": True,
        "message": "Course updated successfully."
    }


def remove_course(user_id, course_id):
    deleted = delete_course(course_id, user_id)

    if not deleted:
        return {
            "success": False,
            "message": "Course not found."
        }

    return {
        "success": True,
        "message": "Course deleted successfully."
    }
