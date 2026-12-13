"""Step D: generate or edit HTML/CSS from brief + selected principles."""
from pathlib import Path

from app.core.llm_client import LLMClient
from app.schemas.brief import DesignBrief, TaskType
from app.schemas.design import GeneratedDesign
from app.schemas.principle import RetrievedPrinciple

PROMPTS_DIR = Path(__file__).parent / "prompts"


def _format_principle(item: RetrievedPrinciple) -> str:
    p = item.principle
    parts = [f"[{p.id}] ({p.principle_type.value}) {p.principle_text}"]
    if p.applies_when:
        parts.append(f"Applies when: {p.applies_when}")
    if p.exceptions:
        parts.append(f"Exceptions: {p.exceptions}")
    return " | ".join(parts)


def format_principles(principles: list[RetrievedPrinciple]) -> str:
    return "\n".join(_format_principle(p) for p in principles)


def generate_code(
    llm: LLMClient,
    brief: DesignBrief,
    principles: list[RetrievedPrinciple],
    existing_html: str | None = None,
    existing_css: str | None = None,
) -> GeneratedDesign:
    is_edit = brief.task == TaskType.EDIT_DESIGN
    prompt_file = "generate_edit.md" if is_edit else "generate_new.md"
    system = (PROMPTS_DIR / prompt_file).read_text(encoding="utf-8")

    parts = [
        f"Brief:\n{brief.model_dump_json(indent=2)}",
        f"Principles:\n{format_principles(principles)}",
    ]
    if is_edit:
        parts.append(
            f"Existing HTML:\n{existing_html or ''}\n\nExisting CSS:\n{existing_css or ''}"
        )

    return llm.generate_structured(system, "\n\n".join(parts), GeneratedDesign)
