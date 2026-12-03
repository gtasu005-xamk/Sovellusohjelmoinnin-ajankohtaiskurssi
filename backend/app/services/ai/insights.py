from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.ai_insight import AiInsight
from app.models.user import User
from app.repositories import ai_insight as ai_insight_repo
from app.services.ai.base import AIProvider, AIProviderError, AIUnavailableError
from app.services.ai.cloud import ProviderNotConfiguredError
from app.services.ai.context import load_context
from app.services.ai.ollama import parse_insight
from app.services.analytics import goal_period_range

## Välimuisti: sama käyttäjä + jakso (alku/loppu) + PROMPT_VERSION + focus -> palautetaan tallennettu insight.
## refresh=True tai uusi jakso -> kutsutaan mallia ja korvataan tallennettu.
## Nosta PROMPT_VERSION kun prompti muuttuu, niin vanhoja vastauksia ei käytetä.
## Mallin nimi on mukana versiossa (esim. "1:qwen3.5:4b"), joten mallin vaihto ei palauta toisen mallin vastausta.
## Virheitä ei tallenneta, vain onnistuneet vastaukset.
PROMPT_VERSION = "1"


async def generate_insights(db: Session, user: User, provider: AIProvider, period: str,
                            focus: str | None = None, refresh: bool = False) -> dict:
    today = datetime.now(timezone.utc).date()
    start, end = goal_period_range(period, today)
    focus_key = focus or ""
    version = f"{PROMPT_VERSION}:{getattr(provider, 'model', '')}"

    cached = ai_insight_repo.get_for_key(db, user.id, start, end, version, focus_key)
    if cached is not None and not refresh:
        return {"period": period, **cached.content_json, "cached": True, "generated_at": cached.created_at}

    context = load_context(db, user, period, today)
    if focus:
        context["focus"] = focus
    insight = await provider.generate_insight(context)

    if cached is None:
        cached = AiInsight(
            user_id=user.id,
            period=period,
            period_start=start,
            period_end=end,
            prompt_version=version,
            focus=focus_key,
            content_json=dict(insight),
        )
        ai_insight_repo.add(db, cached)
    else:
        cached.content_json = dict(insight)
        cached.created_at = datetime.now(timezone.utc)
    db.commit()

    return {"period": period, **insight, "cached": False, "generated_at": cached.created_at}


## Streaming: konteksti kootaan ennen streamia, sitten mallin tekstipalat lähetetään ("token", teksti)
## ja lopuksi koko teksti jäsennetään samaan neljän kentän muotoon ("done", insight).
## Virhe kesken streamin -> ("error", {status, detail}), koska HTTP-statusta ei voi enää vaihtaa.
## Stream ei käytä eikä tallenna välimuistia, se kutsuu aina mallia.
def prepare_context(db: Session, user: User, period: str, focus: str | None = None) -> dict:
    context = load_context(db, user, period)
    if focus:
        context["focus"] = focus
    return context


async def stream_insight_events(provider: AIProvider, context: dict, period: str):
    text = ""
    try:
        async for chunk in provider.stream_insight(context):
            text += chunk
            yield "token", {"text": chunk}
    except (AIUnavailableError, ProviderNotConfiguredError) as e:
        yield "error", {"status": 503, "detail": str(e)}
        return
    except AIProviderError as e:
        yield "error", {"status": 502, "detail": str(e)}
        return

    insight = parse_insight(text)
    yield "done", {
        "period": period,
        **insight,
        "cached": False,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
