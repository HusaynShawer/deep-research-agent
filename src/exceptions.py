"""Custom exceptions for the deep research agent."""


class DeepResearchError(Exception):
    """Base exception for all agent errors."""


class ConfigurationError(DeepResearchError):
    """Raised when configuration is invalid or missing."""


class LLMError(DeepResearchError):
    """Raised when an LLM call fails after retries."""


class SearchError(DeepResearchError):
    """Raised when a search call fails after retries."""


class PlanningError(DeepResearchError):
    """Raised when planning fails to produce valid output."""