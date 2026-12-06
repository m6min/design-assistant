"""Step 4: extract principles from each section with the LLM."""
import json
import time
from datetime import date
from pathlib import Path

import yaml

from app.core.config import get_settings
from app.core.llm_client import LLMClient, get_llm_client
from ingest.fetch import SOURCES_FILE, fetch_page, split_sections
from ingest.schemas import ExtractionResult

OUT_FILE = Path(__file__).resolve().parent.parent / "data" / "extracted_principles.json"

EXTRACT_PROMPT = """Extract actionable UI/UX design principles from the given text.

Rules:
- Only extract generalizable design principles (ignore site-specific CSS classes or install steps).
- Do not invent anything that is not in the text.
- If the text has no design principles, return an empty `principles` list.
- `principle_type` must be one of: "requirement", "contextual_recommendation", "style_preference".
"""

NOISE_WORDS = ("help improve", "contribute", "was this page useful")


def extract_principles(llm: LLMClient, section_text: str) -> ExtractionResult:
    return llm.generate_structured(EXTRACT_PROMPT, section_text, ExtractionResult)


def _next_family_counts(records: list[dict]) -> dict[str, int]:
    """Find the highest existing numeric suffix per family (e.g. govuk-027 -> 27)."""
    counts: dict[str, int] = {}
    for rec in records:
        family = rec["source_family"]
        _, _, num_str = rec["id"].rpartition("-")
        if num_str.isdigit():
            counts[family] = max(counts.get(family, 0), int(num_str))
    return counts


def run_extract(max_sections: int = 20) -> None:
    llm = get_llm_client(get_settings())
    data = yaml.safe_load(SOURCES_FILE.read_text(encoding="utf-8"))

    records: list[dict] = (
        json.loads(OUT_FILE.read_text(encoding="utf-8")) if OUT_FILE.exists() else []
    )
    seen: set[tuple[str, str]] = {(rec["url"], rec["section"]) for rec in records}
    family_counts = _next_family_counts(records)

    processed = 0
    today = date.today().isoformat()

    try:
        for source in data.get("sources", []):
            family = source["family"]
            for url in source.get("pages", []):
                html = fetch_page(url)
                for sec in split_sections(html):
                    heading = sec["section"]
                    if len(sec["text"]) < 80 or (url, heading) in seen:
                        continue
                    if any(word in heading.lower() for word in NOISE_WORDS):
                        continue
                    if processed >= max_sections:
                        return

                    processed += 1
                    print(f"[{processed}/{max_sections}] ({family}) {heading}...")
                    result = extract_principles(llm, f"Section: {heading}\n\n{sec['text']}")

                    for p in result.principles:
                        family_counts[family] = family_counts.get(family, 0) + 1
                        records.append(
                            {
                                "id": f"{family}-{family_counts[family]:03d}",
                                "source_title": f"{source['id']} - {heading}",
                                "url": url,
                                "section": heading,
                                "principle_text": p.principle_text,
                                "principle_type": p.principle_type.value,
                                "applies_when": p.applies_when,
                                "exceptions": p.exceptions,
                                "tags": p.tags,
                                "source_family": family,
                                "checked_at": today,
                                "review_status": "auto",
                            }
                        )
                    seen.add((url, heading))
                    time.sleep(1.0)
    finally:
        OUT_FILE.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Saved {len(records)} total principles to {OUT_FILE}")


if __name__ == "__main__":
    run_extract(max_sections=20)
