"""Pydantic schema for LLM-extracted principles."""
from pydantic import BaseModel, Field

from app.schemas.principle import PrincipleType


class ExtractedPrinciple(BaseModel):
    principle_text: str
    principle_type: PrincipleType
    applies_when: str = ""
    exceptions: str = ""
    tags: list[str] = Field(default_factory=list)


class ExtractionResult(BaseModel):
    principles: list[ExtractedPrinciple] = Field(default_factory=list)
