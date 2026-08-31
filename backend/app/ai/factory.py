import logging
from app.config import settings
from app.ai.base import AIProvider
from app.ai.mock import MockAIProvider
from app.ai.cloudflare import CloudflareWorkersAIProvider
from app.ai.openai import OpenAIProvider
from app.ai.xai import XAIProvider

logger = logging.getLogger("razorrecover.ai.factory")

def get_ai_provider(provider_name: str = None) -> AIProvider:
    """
    Factory function returning an AIProvider instance.
    Defaults to settings.AI_PROVIDER ('mock', 'cloudflare', 'openai', 'xai').
    """
    target = (provider_name or settings.AI_PROVIDER or "mock").strip().lower()

    if target == "mock":
        return MockAIProvider()
    elif target == "cloudflare":
        return CloudflareWorkersAIProvider()
    elif target == "openai":
        return OpenAIProvider()
    elif target == "xai":
        return XAIProvider()
    else:
        logger.warning(f"Unknown AI_PROVIDER '{target}'. Defaulting to MockAIProvider.")
        return MockAIProvider()

# Singleton provider instance for convenience
ai_provider = get_ai_provider()
