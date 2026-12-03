from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.ai import InsightRequest, InsightResponse
from app.services.ai.base import AIProvider, AIProviderError, AIUnavailableError
from app.services.ai.cloud import ProviderNotConfiguredError
from app.services.ai.factory import get_ai_provider
from app.services.ai.insights import generate_insights

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post(
    "/insights",
    response_model=InsightResponse,
    responses={
        502: {"description": "AI provider returned an error"},
        503: {"description": "AI is not reachable, timed out or not configured"},
    },
)
async def create_insights(
    data: InsightRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    provider: AIProvider = Depends(get_ai_provider),
):
    """AI-valmennus kirjautuneen käyttäjän kuluvalta viikolta tai kuukaudelta.
    focus (valinnainen) = mitä korostetaan, esim. "running" tai "recovery".
    Provider valitaan AI_PROVIDER-asetuksesta (oletus ollama). Vastaus voi kestää kymmeniä sekunteja.
    Jos Ollama ei ole päällä tai ei vastaa ajoissa (OLLAMA_TIMEOUT_SECONDS) -> 503, muu AI-virhe -> 502.
    Sama jakso + focus uudelleen -> palautetaan tallennettu vastaus (cached=true).
    refresh=true -> kutsutaan mallia uudelleen ja korvataan tallennettu."""
    try:
        return await generate_insights(db, current_user, provider, data.period, data.focus, data.refresh)
    except AIUnavailableError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except ProviderNotConfiguredError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except AIProviderError as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))
