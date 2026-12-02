"""Basic automated output checks (Phase 4). They catch errors, not design quality."""
import re

from app.schemas.design import GeneratedDesign

SCRIPT_PATTERN = re.compile(r"<script\b|\son\w+\s*=", re.IGNORECASE)


def check_no_scripts(design: GeneratedDesign) -> list[str]:
    if SCRIPT_PATTERN.search(design.html):
        return ["Output contains scripts or inline event handlers."]
    return []


def check_source_ids(design: GeneratedDesign, retrieved_ids: set[str]) -> list[str]:
    unknown = set(design.source_ids) - retrieved_ids
    for decision in design.decisions:
        unknown |= set(decision.source_ids) - retrieved_ids
    return [f"Unknown source ids: {sorted(unknown)}"] if unknown else []


def check_preserved_content(original_html: str | None, design: GeneratedDesign) -> list[str]:
    # TODO(phase-4): compare text, links, form fields, alt, aria-*, name, id.
    return []


def run_checks(
    design: GeneratedDesign, retrieved_ids: set[str], original_html: str | None = None
) -> list[str]:
    return [
        *check_no_scripts(design),
        *check_source_ids(design, retrieved_ids),
        *check_preserved_content(original_html, design),
    ]
