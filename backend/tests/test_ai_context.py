import json
from datetime import date, datetime, timezone

import pytest

from app.services.ai.context import MAX_SESSIONS, ContextGoal, ContextSession, build_context
from app.services.analytics import MeasurementInput, SessionInput, goal_period_range

WEEK_START, WEEK_END = goal_period_range("week", date(2026, 10, 21))


def at(year, month, day):
    return datetime(year, month, day, 17, 0, tzinfo=timezone.utc)


def run(session_id, session_at, duration, distance, notes=None):
    measurements = [
        MeasurementInput("running", "duration_min", planned_value=30, actual_value=duration),
        MeasurementInput("running", "distance_km", planned_value=5, actual_value=distance),
    ]
    return ContextSession("Juoksu", notes, SessionInput(session_id, session_at, "completed", 6, measurements))


@pytest.fixture
def sessions():
    return [
        run(1, at(2026, 10, 19), 30, 5.0),
        run(2, at(2026, 10, 21), 40, 7.5),
        run(3, at(2026, 10, 14), 50, 10.0),
        run(4, None, 30, 5.0),
    ]


@pytest.fixture
def goals():
    return [
        ContextGoal(2, "distance_km", None, 25, "week"),
        ContextGoal(1, "duration_min", "running", 300, "month"),
    ]


def test_only_sessions_in_period(sessions, goals):
    context = build_context("week", WEEK_START, WEEK_END, sessions, goals)
    assert context["period_start"] == "2026-10-19"
    assert context["period_end"] == "2026-10-25"
    assert [s["date"] for s in context["sessions"]] == ["2026-10-19", "2026-10-21"]
    assert context["stats"]["session_count"] == 2
    assert context["stats"]["total_distance_km"] == 12.5


def test_session_uses_actual_values(sessions, goals):
    context = build_context("week", WEEK_START, WEEK_END, sessions, goals)
    assert context["sessions"][0]["activities"] == {"running": {"duration_min": 30, "distance_km": 5.0}}


def test_goals_match_period(sessions, goals):
    context = build_context("week", WEEK_START, WEEK_END, sessions, goals)
    assert context["goals"] == [{
        "unit_type_id": 2,
        "unit": "distance_km",
        "activity": None,
        "target_value": 25,
        "total": 12.5,
        "percent": 50.0,
    }]


def test_long_notes_are_truncated(goals):
    sessions = [run(1, at(2026, 10, 20), 30, 5.0, notes="a" * 1000)]
    context = build_context("week", WEEK_START, WEEK_END, sessions, goals)
    assert len(context["sessions"][0]["notes"]) == 203


def test_session_list_is_limited(goals):
    sessions = [run(i, at(2026, 10, 20), 30, 5.0) for i in range(MAX_SESSIONS + 5)]
    context = build_context("week", WEEK_START, WEEK_END, sessions, goals)
    assert len(context["sessions"]) == MAX_SESSIONS
    assert context["sessions_omitted"] == 5
    assert context["stats"]["session_count"] == MAX_SESSIONS + 5


def test_empty_context_is_json(goals):
    context = build_context("month", *goal_period_range("month", date(2026, 10, 21)), [], goals)
    assert context["sessions"] == []
    assert context["stats"]["session_count"] == 0
    assert context["goals"][0]["percent"] == 0.0
    json.dumps(context)
