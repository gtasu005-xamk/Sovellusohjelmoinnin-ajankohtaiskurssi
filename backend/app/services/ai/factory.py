from app.core.config import settings
from app.services.ai.base import AIProvider
from app.services.ai.cloud import CloudProvider
from app.services.ai.ollama import OllamaProvider


def create_provider(name: str) -> AIProvider:
    if name == "ollama":
        return OllamaProvider(settings.OLLAMA_BASE_URL, settings.OLLAMA_MODEL, settings.OLLAMA_TIMEOUT_SECONDS)
    if name == "cloud":
        return CloudProvider()
    raise ValueError(f"Unknown AI_PROVIDER '{name}', use 'ollama' or 'cloud'")


def get_ai_provider() -> AIProvider:
    return create_provider(settings.AI_PROVIDER)
