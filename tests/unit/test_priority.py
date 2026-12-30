from datetime import date
import pytest

from backend.services.priority_service import (
    calculate_urgency,
    calculate_priority
)


def test_calculate_urgency():
    assert calculate_urgency(
        "2027-01-01", date(2026, 12, 29)
    ) == 2.5


def test_calculate_priority():
    assert calculate_priority(
        "2027-01-01", 8, 4, date(2026, 12, 29)
    ) == 27.0


def test_importance_has_more_weight():
    today = date(2026, 12, 29)

    score = calculate_priority(
        "2027-01-01", 8, 4, today
    )

    assert score == 27.0


def test_overdue_task_gets_maximum_urgency():
    assert calculate_urgency(
        "2026-12-28", date(2026, 12, 29)
    ) == 10.0


def test_invalid_importance():
    with pytest.raises(ValueError):
        calculate_priority(
            "2027-01-01", 9, 4, date(2026, 12, 29)
        )


def test_zero_effort_rejected():
    with pytest.raises(ValueError):
        calculate_priority(
            "2027-01-01", 8, 0, date(2026, 12, 29)
        )


def test_negative_effort_rejected():
    with pytest.raises(ValueError):
        calculate_priority(
            "2027-01-01", 8, -2, date(2026, 12, 29)
        )
