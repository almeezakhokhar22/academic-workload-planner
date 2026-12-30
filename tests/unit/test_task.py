from backend.services.task_service import validate_task


def test_valid_task():
    assert validate_task(
        "Complete assignment",
        "2027-01-15",
        8,
        5
    ) is None


def test_reject_empty_title():
    result = validate_task("", "2027-01-15", 5, 3)
    assert result == "Task title is required."


def test_reject_invalid_deadline():
    result = validate_task("Assignment", "15-01-2027", 5, 3)
    assert result == "Deadline must use YYYY-MM-DD format."


def test_reject_importance_below_range():
    result = validate_task("Assignment", "2027-01-15", 0, 3)
    assert result == "Importance must be between 1 and 8."


def test_reject_importance_above_range():
    result = validate_task("Assignment", "2027-01-15", 9, 3)
    assert result == "Importance must be between 1 and 8."


def test_accept_importance_boundaries():
    assert validate_task("Task", "2027-01-15", 1, 3) is None
    assert validate_task("Task", "2027-01-15", 8, 3) is None


def test_reject_zero_estimated_hours():
    result = validate_task("Assignment", "2027-01-15", 5, 0)
    assert result == "Estimated hours must be greater than zero."


def test_reject_negative_estimated_hours():
    result = validate_task("Assignment", "2027-01-15", 5, -2)
    assert result == "Estimated hours must be greater than zero."
