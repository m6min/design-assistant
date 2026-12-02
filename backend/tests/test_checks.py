from app.schemas.design import GeneratedDesign
from app.validation.checks import check_no_scripts, check_source_ids


def test_detects_script() -> None:
    d = GeneratedDesign(html="<div onclick='x()'></div>", css="")
    assert check_no_scripts(d)


def test_unknown_source_id() -> None:
    d = GeneratedDesign(html="", css="", source_ids=["missing"])
    assert check_source_ids(d, {"known"})
