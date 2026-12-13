"""Step C: keep only principles applicable to this brief."""
from app.schemas.brief import DesignBrief
from app.schemas.principle import PrincipleType, RetrievedPrinciple


def select_principles(
    brief: DesignBrief,
    candidates: list[RetrievedPrinciple],
    max_principles: int = 12,
    max_style_prefs: int = 2,
) -> list[RetrievedPrinciple]:
    """Filter candidates so system-specific style preferences don't crowd out core rules."""
    selected: list[RetrievedPrinciple] = []
    style_pref_count = 0

    for item in candidates:
        is_style_pref = item.principle.principle_type == PrincipleType.STYLE_PREFERENCE
        if len(selected) >= max_principles:
            break
        if is_style_pref and style_pref_count >= max_style_prefs:
            continue
        selected.append(item)
        if is_style_pref:
            style_pref_count += 1

    return selected