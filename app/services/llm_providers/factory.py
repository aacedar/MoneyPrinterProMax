from __future__ import annotations

from typing import Any, Dict

from .base import LLMProvider
from .providers import (
    OpenAIProvider,
    AzureOpenAIProvider,
    OllamaProvider,
    MoonshotProvider,
    DeepSeekProvider,
    G4FProvider,
    PollinationsProvider,
    QwenProvider,
    GeminiProvider,
    CloudflareProvider,
    ErnieProvider,
)


class ProviderFactory:
    @staticmethod
    def create(provider_name: str, settings: Dict[str, Any]) -> LLMProvider:
        name = (provider_name or "").strip().lower()
        mapping = {
            "openai": OpenAIProvider,
            "azure": AzureOpenAIProvider,
            "ollama": OllamaProvider,
            "moonshot": MoonshotProvider,
            "deepseek": DeepSeekProvider,
            "g4f": G4FProvider,
            "pollinations": PollinationsProvider,
            "qwen": QwenProvider,
            "gemini": GeminiProvider,
            "cloudflare": CloudflareProvider,
            "ernie": ErnieProvider,
        }
        if name not in mapping:
            raise ValueError(f"unsupported llm provider: {provider_name}")
        return mapping[name](settings)


