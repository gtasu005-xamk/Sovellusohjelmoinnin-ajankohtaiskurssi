from datetime import datetime

from sqlalchemy.orm import Session

from app.models.ai_insight import AiInsight


def get_for_key(db: Session, user_id: int, period_start: datetime, period_end: datetime,
                prompt_version: str, focus: str) -> AiInsight | None:
    return (
        db.query(AiInsight)
        .filter(
            AiInsight.user_id == user_id,
            AiInsight.period_start == period_start,
            AiInsight.period_end == period_end,
            AiInsight.prompt_version == prompt_version,
            AiInsight.focus == focus,
        )
        .first()
    )


def add(db: Session, insight: AiInsight) -> AiInsight:
    db.add(insight)
    db.flush()
    return insight
