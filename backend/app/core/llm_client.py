"""Thin LLM client layer. Swap providers without touching the rest of the app."""
from typing import Protocol, TypeVar

from pydantic import BaseModel

from app.core.config import Settings

T = TypeVar("T", bound=BaseModel)


class LLMClient(Protocol):
    def generate_structured(self, system: str, user: str, schema: type[T]) -> T:
        """Return a response parsed and validated against `schema`."""
        ...


class FakeLLMClient:
    """Deterministic stand-in used until a real provider is wired in."""

    def generate_structured(self, system: str, user: str, schema: type[T]) -> T:
        return schema.model_validate(schema.fake_example())  # type: ignore[attr-defined]


def get_llm_client(settings: Settings) -> LLMClient:
    if settings.llm_provider == "fake":
        return FakeLLMClient()
    # TODO(phase-0): wire in the chosen LLM provider here.
    raise NotImplementedError(f"Unknown LLM provider: {settings.llm_provider}")
