"""Step 2-3: download pages, store raw HTML, split into heading-based sections."""
import hashlib
from pathlib import Path

import httpx
import yaml
from bs4 import BeautifulSoup

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
SOURCES_FILE = Path(__file__).resolve().parent / "sources.yaml"


def _cache_path(url: str) -> Path:
    slug = hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
    return RAW_DIR / f"{slug}.html"


def fetch_page(url: str) -> str:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    cached = _cache_path(url)
    if cached.exists():
        return cached.read_text(encoding="utf-8")

    response = httpx.get(url, follow_redirects=True, timeout=20.0)
    response.raise_for_status()
    cached.write_text(response.text, encoding="utf-8")
    return response.text


def split_sections(html: str) -> list[dict[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    root = soup.find("main") or soup.body or soup

    sections: list[dict[str, str]] = []
    current_heading = "Introduction"
    buffer: list[str] = []

    for el in root.find_all(["h2", "h3", "p", "li"]):
        text = el.get_text(" ", strip=True)
        if not text:
            continue
        if el.name in ("h2", "h3"):
            if buffer:
                sections.append({"section": current_heading, "text": "\n".join(buffer)})
                buffer = []
            current_heading = text
        else:
            buffer.append(text)

    if buffer:
        sections.append({"section": current_heading, "text": "\n".join(buffer)})
    return sections


if __name__ == "__main__":
    data = yaml.safe_load(SOURCES_FILE.read_text(encoding="utf-8"))
    for source in data.get("sources", []):
        for url in source.get("pages", []):
            html = fetch_page(url)
            sections = split_sections(html)
            print(f"{url} -> {len(sections)} sections")