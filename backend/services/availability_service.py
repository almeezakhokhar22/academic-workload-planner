import math

from backend.database import get_db


DAYS = {
    0: "Monday",
    1: "Tuesday",
    2: "Wednesday",
    3: "Thursday",
    4: "Friday",
    5: "Saturday",
    6: "Sunday"
}


def set_availability(user_id, day_of_week, available_hours):
    if isinstance(day_of_week, bool) or not isinstance(day_of_week, int):
        return {"success": False, "message": "Invalid day of week."}

    if day_of_week not in DAYS:
        return {"success": False, "message": "Day must be between 0 and 6."}

    if isinstance(available_hours, bool):
        return {"success": False, "message": "Hours must be between 0 and 24."}

    try:
        available_hours = float(available_hours)
    except (ValueError, TypeError):
        return {"success": False, "message": "Hours must be a number."}

    if not math.isfinite(available_hours) or not 0 <= available_hours <= 24:
        return {"success": False, "message": "Hours must be between 0 and 24."}

    db = get_db()

    db.execute(
        """
        INSERT INTO availability (user_id, day_of_week, available_hours)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id, day_of_week)
        DO UPDATE SET available_hours = excluded.available_hours
        """,
        (user_id, day_of_week, available_hours)
    )

    db.commit()

    return {
        "success": True,
        "message": f"{DAYS[day_of_week]} availability saved.",
        "day": DAYS[day_of_week],
        "day_of_week": day_of_week,
        "available_hours": available_hours
    }


def get_availability(user_id):
    db = get_db()

    rows = db.execute(
        """
        SELECT day_of_week, available_hours
        FROM availability
        WHERE user_id = ?
        ORDER BY day_of_week
        """,
        (user_id,)
    ).fetchall()

    saved = {
        row["day_of_week"]: float(row["available_hours"])
        for row in rows
    }

    return {
        "success": True,
        "availability": [
            {
                "day": name,
                "day_of_week": number,
                "available_hours": saved.get(number, 0.0)
            }
            for number, name in DAYS.items()
        ]
    }
