from app.generation.selector import select_principles
from app.schemas.brief import DesignBrief
from app.schemas.principle import Principle, PrincipleType, RetrievedPrinciple


def _make(pid: str, ptype: PrincipleType) -> RetrievedPrinciple:
    p = Principle(
        id=pid,
        source_title="t",
        url="",
        principle_text="x",
        principle_type=ptype,
        source_family="govuk",
    )
    return RetrievedPrinciple(principle=p, score=1.0)


def test_limits_style_preferences_and_total_count() -> None:
    brief = DesignBrief.model_validate(DesignBrief.fake_example())
    candidates = [
        _make("s1", PrincipleType.STYLE_PREFERENCE),
        _make("s2", PrincipleType.STYLE_PREFERENCE),
        _make("r1", PrincipleType.REQUIREMENT),
        _make("r2", PrincipleType.REQUIREMENT),
        _make("c1", PrincipleType.CONTEXTUAL_RECOMMENDATION),
    ]
    selected = select_principles(brief, candidates, max_principles=3, max_style_prefs=1)
    assert [x.principle.id for x in selected] == ["s1", "r1", "r2"]
