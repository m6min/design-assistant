"""Command-line interface for Design Assistant."""
import argparse
from pathlib import Path

from app.pipeline import get_pipeline
from app.schemas.design import EditRequest, GenerateRequest

FONTS_LINK = (
    "https://fonts.googleapis.com/css2?"
    "family=Lora:wght@400;600&"
    "family=Plus+Jakarta+Sans:wght@400;500;600;700&"
    "family=Space+Grotesk:wght@500;700&"
    "family=Syne:wght@700;800&display=swap"
)
ICONS_LINK = "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css"


def build_standalone_html(html: str, css: str) -> str:
    return (
        "<!doctype html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "  <title>Generated Design</title>\n"
        f'  <link rel="stylesheet" href="{FONTS_LINK}">\n'
        f'  <link rel="stylesheet" href="{ICONS_LINK}">\n'
        "  <style>\n"
        f"{css}\n"
        "  </style>\n"
        "</head>\n"
        "<body>\n"
        f"{html}\n"
        "</body>\n"
        "</html>\n"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="design-assistant",
        description="Generate or refine HTML/CSS grounded in design principles.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Generate a new HTML/CSS interface.")
    gen.add_argument("prompt", help="Natural-language description of the interface.")
    gen.add_argument("-o", "--output", help="Write standalone HTML to this file.")

    ed = sub.add_parser("edit", help="Refine an existing HTML/CSS file.")
    ed.add_argument("prompt", help="How to refine the interface.")
    ed.add_argument("--html", required=True, help="Path to existing HTML file.")
    ed.add_argument("--css", help="Optional path to existing CSS file.")
    ed.add_argument("-o", "--output", help="Write refined HTML to this file.")

    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    pipeline = get_pipeline()

    if args.command == "generate":
        result = pipeline.run_generate(GenerateRequest(prompt=args.prompt))
    else:
        html_text = Path(args.html).read_text(encoding="utf-8")
        css_text = Path(args.css).read_text(encoding="utf-8") if args.css else ""
        result = pipeline.run_edit(EditRequest(prompt=args.prompt, html=html_text, css=css_text))

    page = build_standalone_html(result.html, result.css)
    if args.output:
        Path(args.output).write_text(page, encoding="utf-8")
        print(
            f"Saved to {args.output} "
            f"({len(result.sources)} sources, {len(result.warnings)} warnings)"
        )
    else:
        print(page)


if __name__ == "__main__":
    main()