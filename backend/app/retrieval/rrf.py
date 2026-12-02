"""Reciprocal Rank Fusion: score = sum(1 / (k + rank))."""
from collections import defaultdict

from app.schemas.principle import RetrievedPrinciple


def reciprocal_rank_fusion(
    result_lists: list[list[RetrievedPrinciple]], k: int = 60
) -> list[RetrievedPrinciple]:
    scores: dict[str, float] = defaultdict(float)
    items: dict[str, RetrievedPrinciple] = {}
    for results in result_lists:
        for rank, item in enumerate(results, start=1):
            pid = item.principle.id
            scores[pid] += 1.0 / (k + rank)
            items[pid] = item
    ranked = sorted(scores, key=scores.__getitem__, reverse=True)
    return [items[pid].model_copy(update={"score": scores[pid]}) for pid in ranked]
