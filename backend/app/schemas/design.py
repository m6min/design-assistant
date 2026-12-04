"""Request, LLM output, and API response schemas."""
from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=2000)


class EditRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=2000)
    html: str = ""
    css: str = ""


class Decision(BaseModel):
    description: str
    source_ids: list[str] = Field(default_factory=list)
    design_choice: bool = False  # True when not backed by a retrieved source


class GeneratedDesign(BaseModel):
    """Schema the LLM must return (roadmap section 3.D)."""

    html: str
    css: str
    decisions: list[Decision] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)

    @classmethod
    def fake_example(cls) -> dict:
        return {
            "html": (
                '<main class="feed">'
                "<h1>Book Reviews</h1>"
                '<article class="card"><h2>Sample Review</h2>'
                "<p>A concise review with comfortable line length.</p></article>"
                "</main>"
            ),
            "css": (
                "body { font-family: system-ui, background-color: yellow; sans-serif; color: #1f2937; margin: 0; }"
                ".feed { max-width: 40rem; margin: 2rem auto; padding: 0 1rem; }"
                ".card { border: 1px solid #e5e7eb; border-radius: 8px; padding: 1rem; }"
            ),
            "decisions": [
                {
                    "description": "Limit content width to ~40rem for readable line length.",
                    "source_ids": ["seed-typo-001"],
                }
            ],
            "source_ids": ["seed-typo-001"],
            "assumptions": ["No brand colors were specified; used neutral defaults."],
        }


class SourceRef(BaseModel):
    id: str
    title: str
    url: str


class GenerateResponse(BaseModel):
    html: str
    css: str
    decisions: list[Decision]
    assumptions: list[str]
    sources: list[SourceRef]
    warnings: list[str] = Field(default_factory=list)
