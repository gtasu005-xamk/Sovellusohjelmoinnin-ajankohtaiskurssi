import json

import httpx

from app.core.config import settings
from app.services.ai.base import Insight

## Käytetään Ollaman /api/generate-endpointia (yksi prompt sisään, yksi vastaus ulos).
## stream=False -> koko vastaus tulee kerralla, think=False -> ei mallin "ajatteluosaa" vastaukseen,
## format=json -> Ollama pakottaa vastauksen JSONiksi.


def build_prompt(context: dict) -> str:
    focus = ""
    if context.get("focus"):
        focus = f"Painota erityisesti aihetta: {context['focus']}.\n"
    return (
        "Olet treenivalmentaja. Alla on käyttäjän treenitilastot JSON-muodossa.\n"
        "Käytä vain annettuja lukuja. Kirjoita suomeksi.\n"
        f"{focus}"
        "Vastaa pelkkänä JSON-objektina, jossa on täsmälleen nämä kentät:\n"
        '{"summary": "2-3 lauseen yhteenveto", '
        '"strengths": ["mikä meni hyvin"], '
        '"recommendations": ["ehdotus seuraavalle jaksolle"], '
        '"caveats": ["rajoitus, esim. jos dataa on vähän"]}\n\n'
        f"Tilastot:\n{json.dumps(context, ensure_ascii=False, default=str)}"
    )


def to_text_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def parse_insight(text: str) -> Insight:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    data = None
    if start != -1 and end > start:
        try:
            data = json.loads(cleaned[start:end + 1])
        except json.JSONDecodeError:
            data = None

    if not isinstance(data, dict):
        return {"summary": text.strip(), "strengths": [], "recommendations": [], "caveats": []}

    summary = data.get("summary")
    return {
        "summary": summary.strip() if isinstance(summary, str) else "",
        "strengths": to_text_list(data.get("strengths")),
        "recommendations": to_text_list(data.get("recommendations")),
        "caveats": to_text_list(data.get("caveats")),
    }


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
            "format": "json",
        }
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(f"{self.base_url}/api/generate", json=body)
            response.raise_for_status()

        return parse_insight(response.json()["response"])
