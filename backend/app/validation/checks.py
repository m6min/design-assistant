"""Basic automated output checks (Phase 4). They catch errors, not design quality."""
import re
from html.parser import HTMLParser

from app.schemas.design import GeneratedDesign

SCRIPT_PATTERN = re.compile(r"<script\b|\son\w+\s*=|javascript\s*:", re.IGNORECASE)


def check_no_scripts(design: GeneratedDesign) -> list[str]:
    if SCRIPT_PATTERN.search(design.html):
        return ["Output contains scripts or inline event handlers."]
    return []


def check_source_ids(design: GeneratedDesign, retrieved_ids: set[str]) -> list[str]:
    unknown = set(design.source_ids) - retrieved_ids
    for decision in design.decisions:
        unknown |= set(decision.source_ids) - retrieved_ids
    return [f"Unknown source ids: {sorted(unknown)}"] if unknown else []

PRESERVED_ATTRS = {"href", "name", "id", "alt"}


class _AttrCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.items: set[tuple[str, str]] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for key, value in attrs:
            if value and (key in PRESERVED_ATTRS or key.startswith("aria-")):
                self.items.add((key, value))


def _collect_preserved(html: str) -> set[tuple[str, str]]:
    parser = _AttrCollector()
    parser.feed(html)
    return parser.items


def check_preserved_content(original_html: str | None, design: GeneratedDesign) -> list[str]:
    if not original_html:
        return []
    before = _collect_preserved(original_html)
    after = _collect_preserved(design.html)
    missing = sorted(before - after)
    return [f"Missing preserved attributes: {missing}"] if missing else []


def run_checks(
    design: GeneratedDesign, retrieved_ids: set[str], original_html: str | None = None
) -> list[str]:
    return [
        *check_no_scripts(design),
        *check_source_ids(design, retrieved_ids),
        *check_preserved_content(original_html, design),
    ]
