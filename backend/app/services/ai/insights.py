from sqlalchemy.orm import Session

from app.models.user import User
from app.services.ai.base import AIProvider
from app.services.ai.context import load_context


async def generate_insights(db: Session, user: User, provider: AIProvider, period: str, focus: str | None = None) -> dict:
    context = load_context(db, user, period)
    if focus:
        context["focus"] = focus
    insight = await provider.generate_insight(context)
    return {"period": period, **insight}
