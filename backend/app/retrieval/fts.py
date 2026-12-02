"""Phase 2: PostgreSQL full-text search using the `english` text search config."""
from app.schemas.principle import RetrievedPrinciple


class FTSRetriever:
    def search(self, topics: list[str], limit: int = 10) -> list[RetrievedPrinciple]:
        # TODO(phase-2): query tsvector column with websearch_to_tsquery('english', ...).
        raise NotImplementedError
