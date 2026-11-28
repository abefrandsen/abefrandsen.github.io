#!/usr/bin/env python3
"""Build dist/index.html, dist/resume.md, dist/llms.txt, and dist/resume.pdf from resume.md."""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
RESUME_MD = ROOT / "resume.md"
STYLE_CSS = ROOT / "style.css"


def render_inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(
        r"\[([^\]]+)\]\(((?:https?://|mailto:)[^)\s]+)\)",
        r'<a href="\2" rel="noopener noreferrer">\1</a>',
        escaped,
    )
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    return escaped


def fallback_markdown_to_html(md_text: str) -> str:
    """Minimal Markdown converter used when python-markdown is not installed."""
    lines = md_text.splitlines()
    out: list[str] = []
    in_list = False
    para: list[str] = []

    def flush_para() -> None:
        nonlocal para
        if para:
            joined = "<br>\n".join(render_inline(p.rstrip()) for p in para)
            out.append(f"<p>{joined}</p>")
            para = []

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    for raw in lines:
        stripped = raw.strip()
        if not stripped:
            flush_para()
            close_list()
            continue
        if stripped == "---":
            flush_para()
            close_list()
            out.append("<hr>")
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if heading:
            flush_para()
            close_list()
            level = len(heading.group(1))
            out.append(f"<h{level}>{render_inline(heading.group(2))}</h{level}>")
            continue
        if stripped.startswith("- "):
            flush_para()
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{render_inline(stripped[2:])}</li>")
            continue
        close_list()
        para.append(raw)

    flush_para()
    close_list()
    return "\n".join(out)


def markdown_to_html(md_text: str) -> str:
    try:
        import markdown  # type: ignore

        return markdown.markdown(md_text, extensions=["extra", "sane_lists"])
    except ImportError:
        return fallback_markdown_to_html(md_text)


def extract_title(md_text: str) -> str:
    for line in md_text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return "Resume"


def find_chrome() -> str | None:
    for candidate in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(candidate)
        if found:
            return found
    return None


def inject_email(md_text: str, email: str) -> str:
    """Insert a mailto link into the contact line above the first horizontal rule."""
    email_md = f"[{email}](mailto:{email})"
    lines = md_text.splitlines()
    for i, line in enumerate(lines):
        if line.strip() == "---":
            break
        for sep in (" · ", " • ", " | "):
            if sep in line:
                first, rest = line.split(sep, 1)
                lines[i] = f"{first}{sep}{email_md}{sep}{rest}"
                return "\n".join(lines) + ("\n" if md_text.endswith("\n") else "")
    return md_text


def build(email: str | None = None) -> None:
    DIST.mkdir(parents=True, exist_ok=True)

    md_text = RESUME_MD.read_text(encoding="utf-8")
    if email:
        md_text = inject_email(md_text, email.strip())
    css_text = STYLE_CSS.read_text(encoding="utf-8")
    title = extract_title(md_text)
    body_html = markdown_to_html(md_text)

    page_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} — Resume</title>
  <style>
{css_text}
  </style>
</head>
<body>
  <nav class="toolbar" aria-label="Resume formats">
    <a href="./resume.pdf">Download PDF</a>
    <a href="./resume.md">View Markdown</a>
  </nav>
  <main class="resume">
{body_html}
  </main>
</body>
</html>
"""

    index_path = DIST / "index.html"
    index_path.write_text(page_html, encoding="utf-8")
    (DIST / "resume.md").write_text(md_text, encoding="utf-8")

    llms_txt = (
        f"# {title}\n\n"
        "> Canonical machine-readable resume and portfolio links.\n\n"
        "## Resume\n"
        "- [Markdown Resume](./resume.md): Plain-text, agent-readable resume.\n"
        "- [PDF Resume](./resume.pdf): Print-formatted single-column PDF.\n"
    )
    (DIST / "llms.txt").write_text(llms_txt, encoding="utf-8")

    chrome = find_chrome()
    pdf_path = DIST / "resume.pdf"
    if chrome:
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                index_path.as_uri(),
            ],
            check=True,
        )
        print(f"Built {index_path}, {DIST / 'resume.md'}, {DIST / 'llms.txt'}, and {pdf_path}")
    else:
        print(
            f"Built {index_path}, {DIST / 'resume.md'}, and {DIST / 'llms.txt'}.\n"
            "Skipped PDF generation (Chrome/Chromium not found locally; GitHub Actions will generate resume.pdf)."
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build resume site and PDF from resume.md.")
    parser.add_argument(
        "--email",
        help="Optional email address to insert into the contact header (for local/private builds).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    build(email=args.email)
