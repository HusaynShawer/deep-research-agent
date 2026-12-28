from functools import lru_cache

from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel

from src.config import get_settings
from src.exceptions import ConfigurationError

@lru_cache(maxsize=4)
def get_llm(temperature: float | None = None) -> BaseChatModel:
    """Return a cached, configured chat model."""

    s = get_settings()

    if s.llm_provider == "openai" and not s.openai_api_key:
        raise ConfigurationError("OPENAI_API_KEY is required for provider 'openai'")
    if s.llm_provider == "anthropic" and not s.anthropic_api_key:
        raise ConfigurationError("ANTHROPIC_API_KEY is required for provider 'anthropic'")
    if s.llm_provider == "google_genai" and not s.google_api_key:
        raise ConfigurationError("GOOGLE_API_KEY is required for provider 'google_genai'")

    return init_chat_model(
        model=s.llm_model,
        model_provider=s.llm_provider,
        temperature=s.llm_temperature if temperature is None else temperature,
    )