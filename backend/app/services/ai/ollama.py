import json

import httpx

from app.core.config import settings
from app.services.ai.base import Insight

## Käytetään Ollaman /api/generate-endpointia (yksi prompt sisään, yksi vastaus ulos).
## stream=False -> koko vastaus tulee kerralla, think=False -> ei mallin "ajatteluosaa" vastaukseen.


def build_prompt(context: dict) -> str:
    focus = ""
    if context.get("focus"):
        focus = f"Painota erityisesti aihetta: {context['focus']}.\n"
    return (
        "Olet treenivalmentaja. Alla on käyttäjän treenitilastot JSON-muodossa.\n"
        "Kirjoita suomeksi lyhyt yhteenveto, mikä meni hyvin, suosituksia seuraavalle jaksolle "
        "ja rajoitukset (esim. jos dataa on vähän). Käytä vain annettuja lukuja.\n"
        f"{focus}\n"
        f"Tilastot:\n{json.dumps(context, ensure_ascii=False, default=str)}"
    )


class OllamaProvider:
    def __init__(self, base_url: str = settings.OLLAMA_BASE_URL, model: str = settings.OLLAMA_MODEL):
        self.base_url = base_url
        self.model = model

    async def generate_insight(self, context: dict) -> Insight:
        body = {
            "model": self.model,
            "prompt": build_prompt(context),
            "stream": False,
            "think": False,
        }
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(f"{self.base_url}/api/generate", json=body)
            response.raise_for_status()

        text = response.json()["response"]
        return {
            "summary": text,
            "strengths": [],
            "recommendations": [],
            "caveats": [],
        }
