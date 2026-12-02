"""Step C: keep only principles applicable to this brief."""
from app.schemas.brief import DesignBrief
from app.schemas.principle import RetrievedPrinciple


def select_principles(
    brief: DesignBrief, candidates: list[RetrievedPrinciple]
) -> list[RetrievedPrinciple]:
    # TODO(phase-3): drop irrelevant / system-specific / conflicting principles.
    return candidates
