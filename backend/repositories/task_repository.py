from backend.database import get_db


def create_task(user_id, course_id, title, description,
                deadline, importance, estimated_hours):
    db = get_db()

    cursor = db.execute(
        """
        INSERT INTO tasks (
            user_id, course_id, title, description,
            deadline, importance, estimated_hours
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, course_id, title, description,
         deadline, importance, estimated_hours)
    )

    db.commit()
    return cursor.lastrowid


def get_all_tasks(user_id):
    db = get_db()

    tasks = db.execute(
        """
        SELECT t.id, t.course_id, c.course_name,
               t.title, t.description, t.deadline,
               t.importance, t.estimated_hours,
               t.status, t.created_at
        FROM tasks t
        JOIN courses c ON t.course_id = c.id
        WHERE t.user_id = ?
        ORDER BY t.deadline ASC
        """,
        (user_id,)
    ).fetchall()

    return [dict(task) for task in tasks]


def get_task_by_id(task_id, user_id):
    db = get_db()

    task = db.execute(
        """
        SELECT *
        FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (task_id, user_id)
    ).fetchone()

    return dict(task) if task else None


def update_task(task_id, user_id, title, description,
                deadline, importance, estimated_hours):
    db = get_db()

    cursor = db.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, deadline = ?,
            importance = ?, estimated_hours = ?
        WHERE id = ? AND user_id = ?
        """,
        (title, description, deadline, importance,
         estimated_hours, task_id, user_id)
    )

    db.commit()
    return cursor.rowcount > 0


def update_task_status(task_id, user_id, status):
    db = get_db()

    cursor = db.execute(
        """
        UPDATE tasks
        SET status = ?
        WHERE id = ? AND user_id = ?
        """,
        (status, task_id, user_id)
    )

    db.commit()
    return cursor.rowcount > 0


def delete_task(task_id, user_id):
    db = get_db()

    cursor = db.execute(
        """
        DELETE FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (task_id, user_id)
    )

    db.commit()
    return cursor.rowcount > 0
