
from datetime import date, timedelta

from backend.database import get_db
from backend.repositories.task_repository import get_all_tasks
from backend.services.availability_service import get_availability
from backend.services.priority_service import calculate_priority


def generate_schedule(user_id, start_date=None):

    if start_date is None:
        start_date = date.today()

    if isinstance(start_date, str):
        start_date = date.fromisoformat(start_date)

    if not isinstance(start_date, date):
        raise ValueError("Invalid start date.")

    # ---------------------------------
    # 1. FETCH TASKS
    # ---------------------------------

    tasks = get_all_tasks(user_id)

    pending_tasks = [
        task for task in tasks
        if task["status"] in ["Pending", "In Progress"]
    ]

    # ---------------------------------
    # 2. FETCH STUDY AVAILABILITY
    # ---------------------------------

    availability_result = get_availability(user_id)

    availability = {
        item["day_of_week"]: float(item["available_hours"])
        for item in availability_result["availability"]
    }

    if not pending_tasks:
        return {
            "success": True,
            "message": "No pending tasks to schedule.",
            "schedule": [],
            "unscheduled_tasks": [],
            "total_scheduled_hours": 0,
            "total_unscheduled_hours": 0
        }

    # ---------------------------------
    # 3. CALCULATE PRIORITIES
    # ---------------------------------

    for task in pending_tasks:
        task["priority_score"] = calculate_priority(
            task["deadline"],
            task["importance"],
            task["estimated_hours"]
        )

        task["remaining_hours"] = float(
            task["estimated_hours"]
        )

    # Earliest deadline first.
    # Priority score breaks ties.

    pending_tasks.sort(
        key=lambda task: (
            task["deadline"],
            -task["priority_score"]
        )
    )

    # ---------------------------------
    # 4. PREPARE DAILY CAPACITY
    # ---------------------------------

    latest_deadline = max(
        date.fromisoformat(task["deadline"])
        for task in pending_tasks
    )

    last_day = max(start_date, latest_deadline)

    daily_capacity = {}
    current_day = start_date

    while current_day <= last_day:

        daily_capacity[current_day] = availability.get(
            current_day.weekday(), 0.0
        )

        current_day += timedelta(days=1)

    # ---------------------------------
    # 5. GENERATE TIMETABLE
    # ---------------------------------

    schedule = {}

    for task in pending_tasks:

        deadline = date.fromisoformat(task["deadline"])

        # Overdue tasks are considered for today.
        effective_deadline = max(start_date, deadline)

        current_day = start_date

        while (
            current_day <= effective_deadline
            and task["remaining_hours"] > 0
        ):

            available = daily_capacity.get(
                current_day, 0.0
            )

            if available > 0:

                allocated = min(
                    available,
                    task["remaining_hours"]
                )

                if current_day not in schedule:
                    schedule[current_day] = []

                schedule[current_day].append({
                    "task_id": task["id"],
                    "title": task["title"],
                    "course_name": task["course_name"],
                    "deadline": task["deadline"],
                    "priority_score": task["priority_score"],
                    "status": task["status"],
                    "allocated_hours": round(allocated, 2),
                    "overdue": deadline < start_date
                })

                daily_capacity[current_day] -= allocated
                task["remaining_hours"] = round(
                    task["remaining_hours"] - allocated, 2
                )

            current_day += timedelta(days=1)

    # ---------------------------------
    # 6. FORMAT DAILY RESULTS
    # ---------------------------------

    daily_results = []

    for scheduled_day in sorted(schedule):

        allocated_hours = sum(
            item["allocated_hours"]
            for item in schedule[scheduled_day]
        )

        original_hours = availability.get(
            scheduled_day.weekday(), 0.0
        )

        daily_results.append({
            "date": scheduled_day.isoformat(),
            "day": scheduled_day.strftime("%A"),
            "available_hours": original_hours,
            "allocated_hours": round(allocated_hours, 2),
            "remaining_hours": round(
                original_hours - allocated_hours, 2
            ),
            "tasks": schedule[scheduled_day]
        })

    # ---------------------------------
    # 7. IDENTIFY UNSCHEDULED TASKS
    # ---------------------------------

    unscheduled_tasks = []

    for task in pending_tasks:

        if task["remaining_hours"] > 0:

            unscheduled_tasks.append({
                "task_id": task["id"],
                "title": task["title"],
                "deadline": task["deadline"],
                "remaining_hours": task["remaining_hours"],
                "priority_score": task["priority_score"],
                "message": "Insufficient available study hours."
            })

    total_scheduled = sum(
        item["allocated_hours"]
        for day in daily_results
        for item in day["tasks"]
    )

    total_unscheduled = sum(
        item["remaining_hours"]
        for item in unscheduled_tasks
    )

    return {
        "success": True,
        "message": "Study schedule generated successfully.",
        "schedule": daily_results,
        "unscheduled_tasks": unscheduled_tasks,
        "total_scheduled_hours": round(total_scheduled, 2),
        "total_unscheduled_hours": round(total_unscheduled, 2)
    }
