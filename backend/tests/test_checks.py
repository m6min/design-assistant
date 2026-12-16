from app.schemas.design import GeneratedDesign
from app.validation.checks import check_no_scripts, check_preserved_content, check_source_ids


def test_detects_script() -> None:
    d = GeneratedDesign(html="<div onclick='x()'></div>", css="")
    assert check_no_scripts(d)


def test_detects_javascript_url() -> None:
    d = GeneratedDesign(html='<a href="javascript:alert(1)">Click</a>', css="")
    assert check_no_scripts(d)


def test_unknown_source_id() -> None:
    d = GeneratedDesign(html="", css="", source_ids=["missing"])
    assert check_source_ids(d, {"known"})


def test_detects_missing_preserved_attrs() -> None:
    original = '<a href="/about" id="nav-about">About</a><img src="x.png" alt="Logo">'
    edited = GeneratedDesign(html='<a href="/about">About</a><img src="x.png">', css="")
    warnings = check_preserved_content(original, edited)
    assert len(warnings) == 1
    assert "nav-about" in warnings[0] and "Logo" in warnings[0]


def test_passes_when_preserved_attrs_kept() -> None:
    original = '<a href="/about" aria-label="About page">About</a>'
    edited = GeneratedDesign(
        html='<nav><a class="link" href="/about" aria-label="About page">About</a></nav>',
        css="",
    )
    assert check_preserved_content(original, edited) == []
