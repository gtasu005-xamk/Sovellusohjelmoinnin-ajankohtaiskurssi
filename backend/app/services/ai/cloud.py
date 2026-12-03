from typing import AsyncIterator

from app.services.ai.base import Insight


class ProviderNotConfiguredError(Exception):
    pass




class CloudProvider:
    """Pilvi-LLM:n paikka. Ei toteutettu, joten generate_insight heittää aina ProviderNotConfiguredError. 
    Ei tee oikeita kutsuja eikä palauta keksittyä tekstiä.

    Tulevat env-muuttujat (arvot .env:iin):
    CLOUD_AI_API_KEY = palvelun API-avain
    CLOUD_AI_MODEL = käytettävä malli
    CLOUD_AI_BASE_URL = palvelun osoite"""

    async def generate_insight(self, context: dict) -> Insight:
        raise ProviderNotConfiguredError("Cloud AI provider is not configured")

    async def stream_insight(self, context: dict) -> AsyncIterator[str]:
        raise ProviderNotConfiguredError("Cloud AI provider is not configured")
        yield ""
