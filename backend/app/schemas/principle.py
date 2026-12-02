"""Knowledge-base principle schema used at runtime (roadmap section 4.2)."""
from enum import StrEnum

from pydantic import BaseModel, Field


class PrincipleType(StrEnum):
    REQUIREMENT = "requirement"
    CONTEXTUAL_RECOMMENDATION = "contextual_recommendation"
    STYLE_PREFERENCE = "style_preference"


class Principle(BaseModel):
    id: str
    source_title: str
    url: str
    section: str = ""
    principle_text: str
    principle_type: PrincipleType
    applies_when: str = ""
    exceptions: str = ""
    tags: list[str] = Field(default_factory=list)
    source_family: str
    group_id: str | None = None


class RetrievedPrinciple(BaseModel):
    principle: Principle
    score: float  # RRF score: a rank signal, not a probability
