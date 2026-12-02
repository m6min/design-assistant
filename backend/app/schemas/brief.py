"""Structured design brief extracted from the user request (roadmap section 3.A)."""
from enum import StrEnum

from pydantic import BaseModel, Field


class TaskType(StrEnum):
    NEW_DESIGN = "new_design"
    EDIT_DESIGN = "edit_design"


class DesignBrief(BaseModel):
    task: TaskType
    page_type: str
    primary_action: str
    content: list[str] = Field(default_factory=list)
    preferences: list[str] = Field(default_factory=list)
    viewports: list[str] = Field(default_factory=lambda: ["mobile", "desktop"])
    preserve_content: list[str] = Field(default_factory=list)
    ambiguities: list[str] = Field(default_factory=list)
    search_topics: list[str] = Field(default_factory=list)

    @classmethod
    def fake_example(cls) -> dict:
        return {
            "task": "new_design",
            "page_type": "content_feed",
            "primary_action": "read and discover posts",
            "content": ["repeated posts", "author info"],
            "preferences": ["minimal look"],
            "search_topics": ["visual hierarchy in feeds", "mobile navigation"],
        }
