import json

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.ai import InsightRequest, InsightResponse, ModelList
from app.services.ai.base import AIProvider, AIProviderError, AIUnavailableError
from app.services.ai.cloud import ProviderNotConfiguredError
from app.services.ai.factory import get_ai_provider, list_models, with_model
from app.services.ai.insights import generate_insights, prepare_context, stream_insight_events

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get(
    "/models",
    response_model=ModelList,
    responses={
        502: {"description": "AI provider returned an error"},
        503: {"description": "AI is not reachable"},
    },
)
async def get_models(
    current_user: User = Depends(get_current_user),
    provider: AIProvider = Depends(get_ai_provider),
):
    """Ollaman paikalliset mallit (/api/tags). default_model = OLLAMA_MODEL (.env).
    Cloud-providerilla lista on tyhjä."""
    try:
        return await list_models(provider)
    except AIUnavailableError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except AIProviderError as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))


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
    refresh=true -> kutsutaan mallia uudelleen ja korvataan tallennettu.
    model (valinnainen) = Ollama-malli, jos tyhjä käytetään OLLAMA_MODEL. Cloudissa ei vaikutusta."""
    provider = with_model(provider, data.model)
    try:
        return await generate_insights(db, current_user, provider, data.period, data.focus, data.refresh)
    except AIUnavailableError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except ProviderNotConfiguredError as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e))
    except AIProviderError as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))


@router.post("/insights/stream")
async def stream_insights(
    data: InsightRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    provider: AIProvider = Depends(get_ai_provider),
):
    """Sama kuin POST /ai/insights, mutta vastaus tulee Server-Sent Events -streamina (text/event-stream).
    event: token -> {"text": "..."} mallin tekstipala
    event: done -> sama neljän kentän vastaus kuin /ai/insights
    event: error -> {"status": 503|502, "detail": "..."}
    Ei käytä välimuistia (refresh ohitetaan)."""
    provider = with_model(provider, data.model)
    context = prepare_context(db, current_user, data.period, data.focus)

    async def events():
        async for event, payload in stream_insight_events(provider, context, data.period):
            yield f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})
