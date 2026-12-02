"""Phase 1: fake retriever backed by a small hand-written list of principles."""
import json
from pathlib import Path

from app.schemas.principle import Principle, RetrievedPrinciple

SEED_FILE = Path(__file__).resolve().parents[2] / "data" / "seed_principles.json"


class FakeRetriever:
    def __init__(self, seed_file: Path = SEED_FILE) -> None:
        raw = json.loads(seed_file.read_text(encoding="utf-8")) if seed_file.exists() else []
        self._principles = [Principle.model_validate(p) for p in raw]

    def search(self, topics: list[str], limit: int = 10) -> list[RetrievedPrinciple]:
        return [RetrievedPrinciple(principle=p, score=1.0) for p in self._principles[:limit]]
