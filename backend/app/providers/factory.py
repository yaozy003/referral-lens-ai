from app.config import get_settings
from app.providers.azure_foundry import AzureFoundryProvider
from app.providers.bedrock import BedrockProvider
from app.providers.local import LocalHeuristicProvider
from app.providers.base import AIProvider


def get_ai_provider() -> AIProvider:
    settings = get_settings()
    provider = settings.ai_provider.lower()
    if provider == "azure":
        return AzureFoundryProvider(settings)
    if provider == "bedrock":
        return BedrockProvider(settings)
    return LocalHeuristicProvider()
