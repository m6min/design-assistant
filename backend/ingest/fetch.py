"""Step 2-3: download pages, store raw HTML, split into heading-based sections."""
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def fetch_page(url: str) -> str:
    # TODO(phase-1): httpx GET, save raw HTML to RAW_DIR, return HTML.
    raise NotImplementedError


def split_sections(html: str) -> list[dict[str, str]]:
    # TODO(phase-1): split by h2/h3 -> [{"section": ..., "text": ...}].
    raise NotImplementedError


if __name__ == "__main__":
    print("fetch: not implemented yet")
