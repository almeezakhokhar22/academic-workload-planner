from backend.database import get_db


def add_dependency(user_id, task_id, prerequisite_task_id):
    db = get_db()

    if task_id == prerequisite_task_id:
        return {"success": False, "message": "A task cannot depend on itself."}

    tasks = db.execute(
        """
        SELECT id FROM tasks
        WHERE id IN (?, ?) AND user_id = ?
        """,
        (task_id, prerequisite_task_id, user_id)
    ).fetchall()

    if len(tasks) != 2:
        return {"success": False, "message": "One or both tasks were not found."}

    existing = db.execute(
        """
        SELECT 1 FROM dependencies
        WHERE task_id = ? AND prerequisite_task_id = ?
        """,
        (task_id, prerequisite_task_id)
    ).fetchone()

    if existing:
        return {"success": False, "message": "Dependency already exists."}

    visited = set()
    stack = [prerequisite_task_id]

    while stack:
        current = stack.pop()

        if current == task_id:
            return {"success": False, "message": "Circular dependency detected."}

        if current in visited:
            continue

        visited.add(current)

        rows = db.execute(
            "SELECT prerequisite_task_id FROM dependencies WHERE task_id = ?",
            (current,)
        ).fetchall()

        stack.extend(row["prerequisite_task_id"] for row in rows)

    db.execute(
        """
        INSERT INTO dependencies (task_id, prerequisite_task_id)
        VALUES (?, ?)
        """,
        (task_id, prerequisite_task_id)
    )
    db.commit()

    return {"success": True, "message": "Dependency added successfully."}


def get_dependencies(user_id, task_id):
    db = get_db()

    task = db.execute(
        "SELECT id FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, user_id)
    ).fetchone()

    if not task:
        return {"success": False, "message": "Task not found."}

    rows = db.execute(
        """
        SELECT t.id, t.title, t.status
        FROM dependencies d
        JOIN tasks t ON d.prerequisite_task_id = t.id
        WHERE d.task_id = ? AND t.user_id = ?
        """,
        (task_id, user_id)
    ).fetchall()

    return {"success": True, "dependencies": [dict(row) for row in rows]}


def remove_dependency(user_id, task_id, prerequisite_task_id):
    db = get_db()

    cursor = db.execute(
        """
        DELETE FROM dependencies
        WHERE task_id = ?
        AND prerequisite_task_id = ?
        AND EXISTS (
            SELECT 1 FROM tasks
            WHERE id = ? AND user_id = ?
        )
        AND EXISTS (
            SELECT 1 FROM tasks
            WHERE id = ? AND user_id = ?
        )
        """,
        (
            task_id, prerequisite_task_id,
            task_id, user_id,
            prerequisite_task_id, user_id
        )
    )

    db.commit()

    if cursor.rowcount == 0:
        return {"success": False, "message": "Dependency not found."}

    return {"success": True, "message": "Dependency removed successfully."}


def get_uncompleted_prerequisites(user_id, task_id):
    db = get_db()

    rows = db.execute(
        """
        SELECT t.id, t.title, t.status
        FROM dependencies d
        JOIN tasks t ON d.prerequisite_task_id = t.id
        WHERE d.task_id = ?
        AND t.user_id = ?
        AND t.status != 'Completed'
        """,
        (task_id, user_id)
    ).fetchall()

    return [dict(row) for row in rows]
