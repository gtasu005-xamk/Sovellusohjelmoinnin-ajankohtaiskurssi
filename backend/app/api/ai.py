from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.ai import InsightRequest, InsightResponse
from app.services.ai.base import AIProvider
from app.services.ai.factory import get_ai_provider
from app.services.ai.insights import generate_insights

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/insights", response_model=InsightResponse)
async def create_insights(
    data: InsightRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    provider: AIProvider = Depends(get_ai_provider),
):
    """AI-valmennus kirjautuneen käyttäjän kuluvalta viikolta tai kuukaudelta.
    focus (valinnainen) = mitä korostetaan, esim. "running" tai "recovery".
    Provider valitaan AI_PROVIDER-asetuksesta (oletus ollama). Vastaus voi kestää kymmeniä sekunteja."""
    return await generate_insights(db, current_user, provider, data.period, data.focus)
