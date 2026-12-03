from dataclasses import dataclass
from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories import goal as goal_repo
from app.repositories import session as session_repo
from app.services.analytics import SessionInput, goal_completion, goal_period_range, summarize_sessions
from app.services.stats import to_session_input

MAX_SESSIONS = 20
MAX_NOTE_LENGTH = 200


@dataclass
class ContextSession:
    name: str
    notes: str | None
    data: SessionInput


@dataclass
class ContextGoal:
    unit_type_id: int
    unit_slug: str
    activity_slug: str | None
    target_value: float
    period: str


def truncate(text: str | None, limit: int = MAX_NOTE_LENGTH) -> str | None:
    if text is None or len(text) <= limit:
        return text
    return text[:limit] + "..."


def pack_session(session: ContextSession) -> dict:
    activities = {}
    for m in session.data.measurements:
        if m.actual_value is None:
            continue
        if m.activity_slug not in activities:
            activities[m.activity_slug] = {}
        totals = activities[m.activity_slug]
        totals[m.unit_slug] = totals.get(m.unit_slug, 0) + m.actual_value

    return {
        "date": session.data.session_at.date().isoformat(),
        "name": session.name,
        "status": session.data.status,
        "intensity": session.data.intensity,
        "notes": truncate(session.notes),
        "activities": activities,
    }


def build_context(period: str, start: datetime, end: datetime,
                  sessions: list[ContextSession], goals: list[ContextGoal]) -> dict:
    in_period = []
    for session in sessions:
        session_at = session.data.session_at
        if session_at is None:
            continue
        if session_at.tzinfo is None:
            session_at = session_at.replace(tzinfo=timezone.utc)
        if start <= session_at <= end:
            in_period.append(session)
    in_period.sort(key=lambda s: s.data.session_at)
    inputs = [s.data for s in in_period]

    goal_rows = []
    for goal in goals:
        if goal.period != period:
            continue
        completion = goal_completion(inputs, goal.unit_slug, goal.target_value, goal.activity_slug)
        goal_rows.append({
            "unit_type_id": goal.unit_type_id,
            "unit": goal.unit_slug,
            "activity": goal.activity_slug,
            "target_value": goal.target_value,
            "total": completion["total"],
            "percent": completion["percent"],
        })

    recent = in_period[-MAX_SESSIONS:]
    return {
        "period": period,
        "period_start": start.date().isoformat(),
        "period_end": end.date().isoformat(),
        "stats": summarize_sessions(inputs),
        "goals": goal_rows,
        "sessions": [pack_session(s) for s in recent],
        "sessions_omitted": len(in_period) - len(recent),
    }


def load_context(db: Session, user: User, period: str, today: date | None = None) -> dict:
    if today is None:
        today = datetime.now(timezone.utc).date()
    start, end = goal_period_range(period, today)

    sessions = []
    for session in session_repo.list_for_calendar(db, user.id, start, end):
        sessions.append(ContextSession(session.name, session.notes, to_session_input(session)))

    goals = []
    for goal in goal_repo.list_by_user(db, user.id, active=True):
        activity_slug = None
        if goal.activity_type is not None:
            activity_slug = goal.activity_type.slug
        goals.append(ContextGoal(goal.unit_type_id, goal.unit_type.slug, activity_slug, goal.target_value, goal.period))

    return build_context(period, start, end, sessions, goals)
