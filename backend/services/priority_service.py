from datetime import date
import math


def calculate_urgency(deadline, today=None):
    if today is None:
        today = date.today()

    try:
        deadline_date = date.fromisoformat(deadline)
    except (ValueError, TypeError):
        raise ValueError("Deadline must use YYYY-MM-DD format.")

    days_remaining = (deadline_date - today).days

    if days_remaining <= 0:
        return 10.0

    return min(10.0, 10 / (days_remaining + 1))


def calculate_priority(deadline, importance, estimated_hours, today=None):

    if isinstance(importance, bool) or not isinstance(importance, int):
        raise ValueError("Importance must be an integer from 1 to 8.")

    if not 1 <= importance <= 8:
        raise ValueError("Importance must be between 1 and 8.")

    if isinstance(estimated_hours, bool):
        raise ValueError("Estimated hours must be positive.")

    try:
        estimated_hours = float(estimated_hours)
    except (ValueError, TypeError):
        raise ValueError("Estimated hours must be positive.")

    if not math.isfinite(estimated_hours) or estimated_hours <= 0:
        raise ValueError("Estimated hours must be positive.")

    urgency = calculate_urgency(deadline, today)

    priority_score = (
        (urgency * 2)
        + (importance * 3)
        - (estimated_hours * 0.5)
    )

    return round(priority_score, 2)
