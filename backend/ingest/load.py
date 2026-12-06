"""Step 7: compute hashes, search vectors, and upsert into PostgreSQL (idempotent)."""
import hashlib
import json
from datetime import date
from pathlib import Path

from sqlalchemy import func

from app.core.db import SessionLocal
from app.models.principle import PrincipleRecord
from app.retrieval.embeddings import embed_text

IN_FILE = Path(__file__).resolve().parent.parent / "data" / "extracted_principles.json"
EDITORIAL_IN_FILE = Path(__file__).resolve().parent.parent / "data" / "editorial_principles.json"

def principle_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def load(principles: list[dict]) -> None:
    upserted = 0
    skipped = 0

    with SessionLocal() as db:
        for row in principles:
            h = principle_hash(row["principle_text"])
            existing = db.get(PrincipleRecord, row["id"])

            if existing and existing.hash == h and existing.embedding is not None:
                skipped += 1
                continue

            searchable = " ".join(
                [row.get("section", ""), row["principle_text"], *row.get("tags", [])]
            )
            checked = date.fromisoformat(row["checked_at"]) if row.get("checked_at") else None

            record = PrincipleRecord(
                id=row["id"],
                source_title=row["source_title"],
                url=row["url"],
                section=row.get("section", ""),
                principle_text=row["principle_text"],
                principle_type=row["principle_type"],
                applies_when=row.get("applies_when", ""),
                exceptions=row.get("exceptions", ""),
                tags=row.get("tags", []),
                source_family=row["source_family"],
                checked_at=checked,
                hash=h,
                review_status=row.get("review_status", "auto"),
                search_vector=func.to_tsvector("english", searchable),
                embedding=embed_text(searchable),
            )
            db.merge(record)
            upserted += 1

        db.commit()

    print(f"Done. Upserted: {upserted}, Skipped (unchanged): {skipped}")


if __name__ == "__main__":
    rows: list[dict] = []
    for path in (IN_FILE, EDITORIAL_IN_FILE):
        if path.exists():
            rows.extend(json.loads(path.read_text(encoding="utf-8")))
    load(rows)
