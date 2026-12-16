"""Thin LLM client layer. Swap providers without touching the rest of the app."""
import json
from typing import Protocol, TypeVar

from openai import BadRequestError, OpenAI
from pydantic import BaseModel, ValidationError

from app.core.config import Settings

T = TypeVar("T", bound=BaseModel)

GROQ_BASE_URL = "https://api.groq.com/openai/v1"


class LLMClient(Protocol):
    def generate_structured(self, system: str, user: str, schema: type[T]) -> T:
        """Return a response parsed and validated against `schema`."""
        ...


class FakeLLMClient:
    """Deterministic stand-in used until a real provider is wired in."""

    def generate_structured(self, system: str, user: str, schema: type[T]) -> T:
        return schema.model_validate(schema.fake_example())  # type: ignore[attr-defined]


class GroqLLMClient:
    """Groq client using OpenAI-compatible JSON mode + Pydantic validation."""

    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise ValueError("LLM_API_KEY is required when LLM_PROVIDER=groq")
        self._client = OpenAI(api_key=api_key, base_url=GROQ_BASE_URL)
        self._model = model

    def generate_structured(self, system: str, user: str, schema: type[T]) -> T:
        schema_json = json.dumps(schema.model_json_schema(), indent=2)
        system_with_schema = (
            f"{system}\n\n"
            f"Respond ONLY with valid JSON matching this JSON Schema:\n{schema_json}"
        )
        messages: list[dict[str, str]] = [
            {"role": "system", "content": system_with_schema},
            {"role": "user", "content": user},
        ]

        for attempt in range(2):
            try:
                response = self._client.chat.completions.create(
                    model=self._model,
                    messages=messages,  # type: ignore[arg-type]
                    response_format={"type": "json_object"},
                    temperature=0.5,
                    max_tokens=8192,
                )
            except BadRequestError as err:
                if attempt == 1:
                    raise
                messages.append(
                    {
                        "role": "user",
                        "content": (
                            f"Your previous output was not valid JSON ({err.message}). "
                            "Return ONLY a valid, complete JSON object matching the schema."
                        ),
                    }
                )
                continue

            content = response.choices[0].message.content or "{}"
            try:
                return schema.model_validate_json(content)
            except ValidationError as err:
                if attempt == 1:
                    raise
                messages.extend(
                    [
                        {"role": "assistant", "content": content},
                        {
                            "role": "user",
                            "content": f"Validation error: {err}\nFix and return ONLY valid JSON.",
                        },
                    ]
                )

        raise RuntimeError("Unreachable")


def get_llm_client(settings: Settings) -> LLMClient:
    if settings.llm_provider == "fake":
        return FakeLLMClient()
    if settings.llm_provider == "groq":
        return GroqLLMClient(api_key=settings.llm_api_key, model=settings.llm_model)
    raise NotImplementedError(f"Unknown LLM provider: {settings.llm_provider}")
