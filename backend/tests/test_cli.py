from pathlib import Path

import pytest

from app import cli
from app.core.llm_client import FakeLLMClient
from app.pipeline import DesignPipeline
from app.retrieval.fake import FakeRetriever


def _patch_fake_pipeline(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        cli,
        "get_pipeline",
        lambda: DesignPipeline(FakeLLMClient(), FakeRetriever()),
    )


def test_build_standalone_html_embeds_markup_and_styles() -> None:
    doc = cli.build_standalone_html("<main><h1>Hi</h1></main>", "h1 { color: red; }")
    assert doc.startswith("<!doctype html>")
    assert "<style>\nh1 { color: red; }\n  </style>" in doc
    assert "<body>\n<main><h1>Hi</h1></main>\n</body>" in doc
    assert cli.FONTS_LINK in doc
    assert cli.ICONS_LINK in doc


def test_cli_generate_writes_file_and_prints_summary(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _patch_fake_pipeline(monkeypatch)
    out_file = tmp_path / "out.html"

    cli.main(["generate", "A minimal book review feed", "-o", str(out_file)])

    assert out_file.exists()
    content = out_file.read_text(encoding="utf-8")
    assert "<!doctype html>" in content
    assert "<h1>Book Reviews</h1>" in content
    stdout = capsys.readouterr().out
    assert str(out_file) in stdout
    assert "sources" in stdout and "warnings" in stdout


def test_cli_generate_prints_html_to_stdout_without_output_flag(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _patch_fake_pipeline(monkeypatch)
    cli.main(["generate", "A minimal card"])
    stdout = capsys.readouterr().out
    assert "<!doctype html>" in stdout
    assert "<h1>Book Reviews</h1>" in stdout


def test_cli_edit_reads_html_and_css_files(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    captured: dict[str, str] = {}

    class SpyPipeline:
        def run_edit(self, req):
            captured["prompt"] = req.prompt
            captured["html"] = req.html
            captured["css"] = req.css
            return DesignPipeline(FakeLLMClient(), FakeRetriever()).run_edit(req)

    monkeypatch.setattr(cli, "get_pipeline", lambda: SpyPipeline())

    in_html = tmp_path / "old.html"
    in_css = tmp_path / "old.css"
    out_file = tmp_path / "refined.html"
    in_html.write_text("<section>Old</section>", encoding="utf-8")
    in_css.write_text("section { margin: 0; }", encoding="utf-8")

    cli.main(
        [
            "edit",
            "Improve spacing",
            "--html",
            str(in_html),
            "--css",
            str(in_css),
            "-o",
            str(out_file),
        ]
    )

    assert captured == {
        "prompt": "Improve spacing",
        "html": "<section>Old</section>",
        "css": "section { margin: 0; }",
    }
    assert out_file.exists()


def test_cli_edit_missing_html_raises(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _patch_fake_pipeline(monkeypatch)
    with pytest.raises(FileNotFoundError):
        cli.main(["edit", "Fix layout", "--html", str(tmp_path / "missing.html")])


def test_cli_rejects_invalid_subcommand() -> None:
    with pytest.raises(SystemExit) as exc:
        cli.main(["unknown-cmd"])
    assert exc.value.code != 0
