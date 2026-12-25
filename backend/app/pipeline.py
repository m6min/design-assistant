"""Orchestrates: request -> brief -> retrieval -> selection -> codegen -> validation with logging"""
import logging
import time
from functools import lru_cache

from app.core.config import get_settings
from app.core.llm_client import LLMClient, get_llm_client
from app.generation.brief import extract_brief
from app.generation.codegen import generate_code
from app.generation.selector import select_principles
from app.retrieval.base import Retriever
from app.retrieval.factory import get_retriever
from app.schemas.brief import TaskType
from app.schemas.design import EditRequest, GenerateRequest, GenerateResponse, SourceRef
from app.validation.checks import run_checks

logger = logging.getLogger(__name__)

class DesignPipeline:
    def __init__(self, llm: LLMClient, retriever: Retriever) -> None:
        self.llm = llm
        self.retriever = retriever

    def run_generate(self, request: GenerateRequest) -> GenerateResponse:
        return self._run(TaskType.NEW_DESIGN, request.prompt)

    def run_edit(self, request: EditRequest) -> GenerateResponse:
        return self._run(TaskType.EDIT_DESIGN, request.prompt, request.html, request.css)

    def _run(
        self,
        task: TaskType,
        prompt: str,
        existing_html: str | None = None,
        existing_css: str | None = None,
    ) -> GenerateResponse:
        t0 = time.perf_counter()
        try:
            brief = extract_brief(self.llm, task, prompt)
            brief.task = task
            candidates = self.retriever.search(brief.search_topics, limit=18)
            principles = select_principles(brief, candidates)
            design = generate_code(self.llm, brief, principles, existing_html, existing_css)

            by_id = {p.principle.id: p.principle for p in principles}
            warnings = run_checks(design, set(by_id), existing_html)
            sources = [
                SourceRef(id=pid, title=by_id[pid].source_title, url=by_id[pid].url)
                for pid in design.source_ids
                if pid in by_id
            ]
        except Exception:
            elapsed_ms = (time.perf_counter() - t0) * 1000
            logger.exception("Pipeline failed: task=%s elapsed=%.1fms", task.value, elapsed_ms)
            raise

        elapsed_ms = (time.perf_counter() - t0) * 1000
        logger.info(
            "Pipeline ok: task=%s elapsed=%.1fms principles=%d sources=%d warnings=%d",
            task.value,
            elapsed_ms,
            len(principles),
            len(sources),
            len(warnings),
        )
        return GenerateResponse(
            html=design.html,
            css=design.css,
            decisions=design.decisions,
            assumptions=design.assumptions,
            sources=sources,
            warnings=warnings,
        )


@lru_cache
def get_pipeline() -> DesignPipeline:
    settings = get_settings()
    return DesignPipeline(get_llm_client(settings), get_retriever(settings))
