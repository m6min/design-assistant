from app.retrieval.rrf import reciprocal_rank_fusion
from app.schemas.principle import Principle, RetrievedPrinciple


def make(pid: str) -> RetrievedPrinciple:
    p = Principle(
        id=pid,
        source_title="t",
        url="",
        principle_text="x",
        principle_type="requirement",
        source_family="editorial",
    )
    return RetrievedPrinciple(principle=p, score=0.0)


def test_item_in_both_lists_ranks_first() -> None:
    fused = reciprocal_rank_fusion([[make("a"), make("b")], [make("b"), make("c")]])
    assert fused[0].principle.id == "b"
