import json
from typing import AsyncIterator

import httpx

from app.core.config import settings
from app.services.ai.base import AIProviderError, AIUnavailableError, Insight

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
    def __init__(self, base_url: str = settings.OLLAMA_BASE_URL, model: str = settings.OLLAMA_MODEL,
                 timeout: float = settings.OLLAMA_TIMEOUT_SECONDS):
        self.base_url = base_url
        self.model = model
        self.timeout = timeout

    async def generate_insight(self, context: dict) -> Insight:
        body = {
            "model": self.model,
            "prompt": build_prompt(context),
            "stream": False,
            "think": False,
            "format": "json",
        }
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(self.timeout, connect=5)) as client:
                response = await client.post(f"{self.base_url}/api/generate", json=body)
                response.raise_for_status()
            text = response.json()["response"]
        except httpx.TimeoutException:
            raise AIUnavailableError(f"AI did not answer within {self.timeout:g} seconds")
        except httpx.HTTPStatusError as e:
            raise AIProviderError(f"AI provider returned an error ({e.response.status_code})")
        except httpx.RequestError:
            raise AIUnavailableError("AI service is not reachable, is Ollama running?")
        except (ValueError, KeyError):
            raise AIProviderError("AI provider returned an invalid response")

        return parse_insight(text)

    async def list_models(self) -> list[str]:
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(10, connect=5)) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
            return [model["name"] for model in response.json()["models"]]
        except httpx.HTTPStatusError as e:
            raise AIProviderError(f"AI provider returned an error ({e.response.status_code})")
        except httpx.RequestError:
            raise AIUnavailableError("AI service is not reachable, is Ollama running?")
        except (ValueError, KeyError):
            raise AIProviderError("AI provider returned an invalid response")

    async def stream_insight(self, context: dict) -> AsyncIterator[str]:
        body = {
            "model": self.model,
            "prompt": build_prompt(context),
            "stream": True,
            "think": False,
            "format": "json",
        }
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(self.timeout, connect=5)) as client:
                async with client.stream("POST", f"{self.base_url}/api/generate", json=body) as response:
                    if response.status_code >= 400:
                        raise AIProviderError(f"AI provider returned an error ({response.status_code})")
                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        data = json.loads(line)
                        if data.get("error"):
                            raise AIProviderError("AI provider returned an error")
                        if data.get("response"):
                            yield data["response"]
                        if data.get("done"):
                            break
        except httpx.TimeoutException:
            raise AIUnavailableError(f"AI did not answer within {self.timeout:g} seconds")
        except httpx.RequestError:
            raise AIUnavailableError("AI service is not reachable, is Ollama running?")
        except ValueError:
            raise AIProviderError("AI provider returned an invalid response")
