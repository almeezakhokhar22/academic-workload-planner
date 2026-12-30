from backend.database import get_db


def create_course(user_id, course_name, course_code=None):
    db = get_db()

    cursor = db.execute(
        """
        INSERT INTO courses (user_id, course_name, course_code)
        VALUES (?, ?, ?)
        """,
        (user_id, course_name, course_code)
    )

    db.commit()

    return cursor.lastrowid


def get_all_courses(user_id):
    db = get_db()

    courses = db.execute(
        """
        SELECT id, course_name, course_code, created_at
        FROM courses
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    ).fetchall()

    return [dict(course) for course in courses]


def get_course_by_id(course_id, user_id):
    db = get_db()

    course = db.execute(
        """
        SELECT id, course_name, course_code, created_at
        FROM courses
        WHERE id = ? AND user_id = ?
        """,
        (course_id, user_id)
    ).fetchone()

    return dict(course) if course else None


def update_course(course_id, user_id, course_name, course_code):
    db = get_db()

    cursor = db.execute(
        """
        UPDATE courses
        SET course_name = ?, course_code = ?
        WHERE id = ? AND user_id = ?
        """,
        (course_name, course_code, course_id, user_id)
    )

    db.commit()

    return cursor.rowcount > 0


def delete_course(course_id, user_id):
    db = get_db()

    cursor = db.execute(
        """
        DELETE FROM courses
        WHERE id = ? AND user_id = ?
        """,
        (course_id, user_id)
    )

    db.commit()

    return cursor.rowcount > 0