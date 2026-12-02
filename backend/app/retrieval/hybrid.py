"""Hybrid retriever: FTS + vector, fused with RRF, deduplicated by group_id."""
from app.retrieval.base import Retriever
from app.retrieval.rrf import reciprocal_rank_fusion
from app.schemas.principle import RetrievedPrinciple


class HybridRetriever:
    def __init__(self, fts: Retriever, vector: Retriever, max_per_group: int = 1) -> None:
        self.fts = fts
        self.vector = vector
        self.max_per_group = max_per_group

    def search(self, topics: list[str], limit: int = 10) -> list[RetrievedPrinciple]:
        fused = reciprocal_rank_fusion(
            [self.fts.search(topics, limit * 2), self.vector.search(topics, limit * 2)]
        )
        return dedupe_by_group(fused, self.max_per_group)[:limit]


def dedupe_by_group(
    items: list[RetrievedPrinciple], max_per_group: int
) -> list[RetrievedPrinciple]:
    counts: dict[str, int] = {}
    out: list[RetrievedPrinciple] = []
    for item in items:
        group = item.principle.group_id or item.principle.id
        if counts.get(group, 0) < max_per_group:
            counts[group] = counts.get(group, 0) + 1
            out.append(item)
    return out
