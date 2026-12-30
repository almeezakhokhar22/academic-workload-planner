from datetime import date, timedelta

from backend.database import get_db


def analyze_daily_workload(user_id, target_date=None):

    if target_date is None:
        target_date = date.today()

    if isinstance(target_date, str):
        try:
            target_date = date.fromisoformat(target_date)
        except ValueError:
            raise ValueError("Date must use YYYY-MM-DD format.")

    db = get_db()

    day_number = target_date.weekday()

    availability = db.execute(
        """
        SELECT available_hours
        FROM availability
        WHERE user_id = ? AND day_of_week = ?
        """,
        (user_id, day_number)
    ).fetchone()

    available_hours = (
        float(availability["available_hours"])
        if availability else 0.0
    )

    result = db.execute(
        """
        SELECT COALESCE(SUM(estimated_hours), 0) AS required_hours
        FROM tasks
        WHERE user_id = ?
          AND deadline = ?
          AND status != 'Completed'
        """,
        (user_id, target_date.isoformat())
    ).fetchone()

    required_hours = float(result["required_hours"])

    workload_percentage = (
        (required_hours / available_hours) * 100
        if available_hours > 0 else 0.0
    )

    return {
        "date": target_date.isoformat(),
        "available_hours": available_hours,
        "required_hours": required_hours,
        "remaining_hours": available_hours - required_hours,
        "workload_percentage": round(workload_percentage, 2),
        "overloaded": required_hours > available_hours,
        "status": (
            "Overloaded" if required_hours > available_hours
            else "No availability set" if available_hours == 0
            else "Normal"
        )
    }


def analyze_weekly_workload(user_id, week_start=None):

    if week_start is None:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

    if isinstance(week_start, str):
        try:
            week_start = date.fromisoformat(week_start)
        except ValueError:
            raise ValueError("Date must use YYYY-MM-DD format.")

    if week_start.weekday() != 0:
        raise ValueError("Week must start on Monday.")

    week_end = week_start + timedelta(days=6)

    db = get_db()

    availability = db.execute(
        """
        SELECT COALESCE(SUM(available_hours), 0) AS total_hours
        FROM availability
        WHERE user_id = ?
        """,
        (user_id,)
    ).fetchone()

    available_hours = float(availability["total_hours"])

    result = db.execute(
        """
        SELECT COALESCE(SUM(estimated_hours), 0) AS required_hours
        FROM tasks
        WHERE user_id = ?
          AND deadline BETWEEN ? AND ?
          AND status != 'Completed'
        """,
        (
            user_id,
            week_start.isoformat(),
            week_end.isoformat()
        )
    ).fetchone()

    required_hours = float(result["required_hours"])

    workload_percentage = (
        (required_hours / available_hours) * 100
        if available_hours > 0 else 0.0
    )

    return {
        "week_start": week_start.isoformat(),
        "week_end": week_end.isoformat(),
        "available_hours": available_hours,
        "required_hours": required_hours,
        "remaining_hours": available_hours - required_hours,
        "workload_percentage": round(workload_percentage, 2),
        "overloaded": required_hours > available_hours,
        "status": (
            "Overloaded" if required_hours > available_hours
            else "No availability set" if available_hours == 0
            else "Normal"
        )
    }
