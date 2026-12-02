"""Phase 2: pgvector cosine similarity search."""
from app.schemas.principle import RetrievedPrinciple


class VectorRetriever:
    def search(self, topics: list[str], limit: int = 10) -> list[RetrievedPrinciple]:
        # TODO(phase-2): embed topics, ORDER BY embedding <=> :query LIMIT :limit.
        raise NotImplementedError
