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
- Only extract generalizable design principles 
    (ignore GOV.UK-specific CSS class names or install steps).
- Do not invent anything that is not in the text.
- If the text has no design principles, return an empty `principles` list.
- `principle_type` must be one of: "requirement", "contextual_recommendation", "style_preference".
"""


def extract_principles(llm: LLMClient, section_text: str) -> ExtractionResult:
    return llm.generate_structured(EXTRACT_PROMPT, section_text, ExtractionResult)


def run_extract(max_sections: int = 20) -> None:
    llm = get_llm_client(get_settings())
    data = yaml.safe_load(SOURCES_FILE.read_text(encoding="utf-8"))

    records: list[dict] = []
    processed = 0
    today = date.today().isoformat()

    for source in data.get("sources", []):
        family = source["family"]
        for url in source.get("pages", []):
            html = fetch_page(url)
            for sec in split_sections(html):
                if len(sec["text"]) < 80:
                    continue
                if processed >= max_sections:
                    break

                processed += 1
                print(f"[{processed}/{max_sections}] {sec['section']}...")
                result = extract_principles(llm, f"Section: {sec['section']}\n\n{sec['text']}")

                for p in result.principles:
                    idx = len(records) + 1
                    records.append(
                        {
                            "id": f"{family}-{idx:03d}",
                            "source_title": f"{source['id']} - {sec['section']}",
                            "url": url,
                            "section": sec["section"],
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
                time.sleep(1.0)

    OUT_FILE.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(records)} principles to {OUT_FILE}")


if __name__ == "__main__":
    run_extract(max_sections=15)
