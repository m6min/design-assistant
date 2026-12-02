"""Step A + B: turn user request into a structured design brief with search topics."""
from pathlib import Path

from app.core.llm_client import LLMClient
from app.schemas.brief import DesignBrief, TaskType

PROMPT_PATH = Path(__file__).parent / "prompts" / "brief.md"


def extract_brief(llm: LLMClient, task: TaskType, prompt: str) -> DesignBrief:
    system = PROMPT_PATH.read_text(encoding="utf-8")
    user = f"Task: {task}\nRequest: {prompt}"
    return llm.generate_structured(system, user, DesignBrief)
