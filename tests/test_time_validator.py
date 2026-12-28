from datetime import datetime

from core.models import AllowedHours
from core.time_validator import TimeValidator


def test_standard_daytime_hours():
    hours = AllowedHours(start_time="09:00", end_time="18:00")
    assert TimeValidator.is_within_allowed_hours(datetime(2026, 5, 1, 9, 0), hours)[0] is True
    assert TimeValidator.is_within_allowed_hours(datetime(2026, 5, 1, 13, 30), hours)[0] is True
    assert TimeValidator.is_within_allowed_hours(datetime(2026, 5, 1, 18, 0), hours)[0] is True
    assert TimeValidator.is_within_allowed_hours(datetime(2026, 5, 1, 8, 59), hours)[0] is False
    assert TimeValidator.is_within_allowed_hours(datetime(2026, 5, 1, 18, 1), hours)[0] is False


def test_overnight_shift_hours():
    hours = {"start_time": "22:00", "end_time": "06:00"}
    assert TimeValidator.is_within_allowed_hours(datetime(2026, 5, 1, 23, 0), hours)[0] is True
    assert TimeValidator.is_within_allowed_hours(datetime(2026, 5, 2, 2, 30), hours)[0] is True
    assert TimeValidator.is_within_allowed_hours(datetime(2026, 5, 2, 12, 0), hours)[0] is False


def test_no_restrictions():
    allowed, _ = TimeValidator.is_within_allowed_hours(datetime(2026, 5, 1, 3, 0), None)
    assert allowed is True


def test_format_countdown():
    assert TimeValidator.format_countdown(125) == "02:05"
    assert TimeValidator.format_countdown(0) == "00:00"
    assert TimeValidator.format_countdown(-10) == "00:00"
