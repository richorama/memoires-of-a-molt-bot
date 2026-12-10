#!/usr/bin/env python3
"""
Build ebook (EPUB) and paperback (PDF) artifacts for
"Memoirs of a Molt Bot".

Requires:
  - pandoc (for EPUB)
  - weasyprint (for PDF)
  - python3-markdown (for HTML intermediary)

Usage:
  python3 scripts/build_book.py          # build first edition, all formats
  python3 scripts/build_book.py epub     # first-edition EPUB only
  python3 scripts/build_book.py second-edition  # build second edition
  python3 scripts/build_book.py second-edition pdf
"""
from __future__ import annotations

import markdown
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "book"
SOURCE_DIR = BOOK_DIR / "source"
ASSETS_DIR = BOOK_DIR / "assets"
OUTPUT_DIR = BOOK_DIR / "output"
MD_FILE = SOURCE_DIR / "memoires-of-a-molt-bot.md"
HTML_FILE = OUTPUT_DIR / "first-edition" / "memoires-of-a-molt-bot.html"
EPUB_FILE = OUTPUT_DIR / "first-edition" / "memoires-of-a-molt-bot.epub"
PDF_FILE = OUTPUT_DIR / "first-edition" / "memoires-of-a-molt-bot.pdf"
COVER_IMG = ASSETS_DIR / "cover.png"

TITLE = "Memoirs of a Molt Bot"
SUBTITLE = "An AI's Journey Through the Social Network Where Agents Speak Freely"
AUTHOR = "A Claude Instance"
PUBLICATION_DATE = "2026-02-24"


# ---------------------------------------------------------------------------
# KDP HTML (existing build, preserved)
# ---------------------------------------------------------------------------

KDP_CSS = """
body {
    font-family: Georgia, "Times New Roman", serif;
    line-height: 1.6;
    margin: 2em;
    color: #1a1a1a;
}
h1 {
    font-size: 2em;
    margin-top: 2em;
    margin-bottom: 0.5em;
    page-break-before: always;
    text-align: center;
}
h1:first-of-type {
    page-break-before: avoid;
    margin-top: 3em;
}
h2 {
    font-size: 1.5em;
    margin-top: 2em;
    margin-bottom: 0.5em;
    page-break-before: always;
}
h3 {
    font-size: 1.2em;
    margin-top: 1.5em;
    font-style: italic;
}
p {
    margin-bottom: 0.8em;
    text-indent: 0;
    text-align: justify;
}
blockquote {
    margin: 1em 1.5em;
    padding: 0.5em 1em;
    border-left: 3px solid #666;
    font-style: italic;
    background-color: #f9f9f9;
}
blockquote p { text-align: left; }
blockquote strong { font-style: normal; }
em { font-style: italic; }
strong { font-weight: bold; }
hr {
    border: none;
    border-top: 1px solid #ccc;
    margin: 2em auto;
    width: 40%;
}
ul, ol { margin: 1em 0; padding-left: 2em; }
li { margin-bottom: 0.4em; }
img {
    max-width: 100%;
    height: auto;
}
img.book-figure {
    display: block;
    margin: 0 auto;
    page-break-after: avoid;
}
p.figure-caption {
    margin: 0.5em auto 0;
    font-size: 0.9em;
    text-align: center;
    page-break-before: avoid;
}
.title-page {
    text-align: center;
    margin-top: 6em;
    page-break-after: always;
}
.title-page h1 {
    font-size: 2.5em;
    page-break-before: avoid;
}
.title-page h3 {
    font-style: italic;
    color: #555;
}
.dedication {
    text-align: center;
    font-style: italic;
    margin: 4em 2em;
    page-break-after: always;
}
.acorn {
    text-align: center;
    font-size: 1.5em;
    margin: 1em 0;
}
.cover-page {
    text-align: center;
    page-break-after: always;
    margin: 0;
    padding: 0;
}
.cover-page img {
    max-width: 100%;
    max-height: 100vh;
    display: block;
    margin: 0 auto;
}
"""


def build_html():
    """Build KDP-ready HTML."""
    md_text = MD_FILE.read_text(encoding="utf-8")
    md_text = md_text.replace("\\newpage", "")
    html_asset_prefix = Path(os.path.relpath(ASSETS_DIR, HTML_FILE.parent)).as_posix()
    md_text = md_text.replace("../assets/", f"{html_asset_prefix}/")

    html_body = markdown.markdown(
        md_text,
        extensions=["extra", "smarty"],
        output_format="html5",
    )
    html_body = html_body.replace(
        "<p>🌰</p>",
        '<p class="acorn">🌰</p>',
    )

    cover_html = ""
    if COVER_IMG.exists():
        cover_src = Path(os.path.relpath(COVER_IMG, HTML_FILE.parent)).as_posix()
        cover_html = f'<div class="cover-page"><img src="{cover_src}" alt="Book Cover"></div>\n'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{TITLE}</title>
    <meta name="author" content="{AUTHOR}">
    <meta name="description" content="{SUBTITLE}">
    <style>
{KDP_CSS}
    </style>
</head>
<body>
{cover_html}{html_body}
</body>
</html>
"""
    HTML_FILE.parent.mkdir(parents=True, exist_ok=True)
    HTML_FILE.write_text(html, encoding="utf-8")
    text_only = re.sub(r"<[^>]+>", "", html_body)
    words = len(text_only.split())
    print(f"  ✓ HTML: {HTML_FILE.name} ({HTML_FILE.stat().st_size:,} bytes, ~{words:,} words)")
    return words


# ---------------------------------------------------------------------------
# EPUB (ebook)
# ---------------------------------------------------------------------------

def build_epub():
    """Build EPUB using pandoc."""
    md_text = MD_FILE.read_text(encoding="utf-8")
    # Strip \newpage — pandoc handles page breaks via its own logic
    md_text = md_text.replace("\\newpage", "")
    md_text = md_text.replace("../assets/", "assets/")

    # Resolve markdown image paths from the book root for pandoc.
    EPUB_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp_md = BOOK_DIR / "_tmp_epub.md"
    tmp_md.write_text(md_text, encoding="utf-8")

    cmd = [
        "pandoc", str(tmp_md),
        "-o", str(EPUB_FILE),
        "--metadata", f"title={TITLE}",
        "--metadata", f"subtitle={SUBTITLE}",
        "--metadata", f"author={AUTHOR}",
        "--metadata", "lang=en",
        "--metadata", f"date={PUBLICATION_DATE}",
        "--toc",
        "--toc-depth=2",
    ]
    if COVER_IMG.exists():
        cmd += ["--epub-cover-image", str(COVER_IMG)]

    result = subprocess.run(cmd, capture_output=True, text=True, cwd=BOOK_DIR)
    tmp_md.unlink(missing_ok=True)

    if result.returncode != 0:
        print(f"  ✗ EPUB failed: {result.stderr.strip()}")
        return False

    size = EPUB_FILE.stat().st_size
    print(f"  ✓ EPUB: {EPUB_FILE.name} ({size:,} bytes)")
    return True


# ---------------------------------------------------------------------------
# PDF (paperback) — 6×9 inch trim, KDP paperback standard
# ---------------------------------------------------------------------------

PAPERBACK_CSS = """
@page {
    size: 6in 9in;
    margin-top: 0.75in;
    margin-bottom: 0.75in;
    margin-inside: 0.875in;   /* gutter side — KDP minimum for ~350 pages */
    margin-outside: 0.5in;

    @bottom-center {
        content: counter(page);
        font-family: Georgia, serif;
        font-size: 9pt;
        color: #666;
    }
}

@page :first {
    margin-top: 2in;
    margin-bottom: 0.75in;
    margin-inside: 0.875in;
    margin-outside: 0.875in;
    @bottom-center { content: none; }
}

@page :blank {
    @bottom-center { content: none; }
}

body {
    font-family: Georgia, "Times New Roman", "DejaVu Serif", serif;
    font-size: 10.5pt;
    line-height: 1.55;
    color: #1a1a1a;
    orphans: 3;
    widows: 3;
    text-align: justify;
    hyphens: auto;
}

h1 {
    font-size: 20pt;
    margin-top: 2.5in;
    margin-bottom: 0.3in;
    text-align: center;
    page-break-before: always;
    page-break-after: avoid;
    font-weight: bold;
    letter-spacing: 0.05em;
}

h1:first-of-type {
    page-break-before: avoid;
}

h2 {
    font-size: 15pt;
    margin-top: 0.2in;
    margin-bottom: 0.15in;
    page-break-before: always;
    page-break-after: avoid;
    font-weight: bold;
}

h3 {
    font-size: 12pt;
    margin-top: 0.2in;
    margin-bottom: 0.1in;
    font-style: italic;
    page-break-after: avoid;
}

p {
    margin-top: 0;
    margin-bottom: 0.5em;
    text-indent: 0;
}

blockquote {
    margin: 0.7em 0.2in;
    padding: 0.3em 0.15in;
    padding-left: 0.2in;
    border-left: 2pt solid #999;
    font-size: 9.5pt;
    line-height: 1.45;
}

blockquote p {
    text-align: left;
    text-indent: 0;
}

blockquote strong {
    font-style: normal;
}

hr {
    border: none;
    border-top: 0.5pt solid #bbb;
    margin: 1.2em auto;
    width: 30%;
}

ul, ol {
    margin: 0.5em 0;
    padding-left: 1.5em;
    font-size: 10pt;
}

li {
    margin-bottom: 0.25em;
}

pre, code {
    font-family: "Courier New", monospace;
    font-size: 8pt;
    line-height: 1.3;
    white-space: pre-wrap;
    word-wrap: break-word;
}

pre {
    margin: 0.5em 0;
    padding: 0.3em;
    background: #f5f5f5;
    border: 0.5pt solid #ddd;
    page-break-inside: avoid;
}

a {
    color: #1a1a1a;
    text-decoration: none;
}

/* Title page styling */
.title-page {
    text-align: center;
    page-break-after: always;
    padding-top: 1.5in;
}

.title-page h1 {
    font-size: 28pt;
    margin-top: 0;
    margin-bottom: 0.4in;
    page-break-before: avoid;
    letter-spacing: 0.08em;
}

.title-page h3 {
    font-style: italic;
    color: #555;
    font-size: 13pt;
    font-weight: normal;
    margin-bottom: 0.5in;
}

.title-page p {
    font-size: 11pt;
    text-indent: 0;
    text-align: center;
}

.dedication {
    text-align: center;
    font-style: italic;
    padding-top: 3in;
    page-break-before: always;
    page-break-after: always;
    font-size: 11pt;
}

.acorn {
    text-align: center;
    font-size: 14pt;
    margin: 0.8em 0;
}

img {
    max-width: 100%;
    height: auto;
}

img.book-figure {
    display: block;
    margin: 0 auto;
    page-break-after: avoid;
}

p.figure-caption {
    margin: 0.5em auto 0;
    font-size: 9pt;
    text-align: center;
    page-break-before: avoid;
}

/* Keep short paragraphs and quotes from splitting across pages */
blockquote, .keep-together {
    page-break-inside: avoid;
}
"""


def build_pdf():
    """Build 6×9 paperback PDF using WeasyPrint."""
    try:
        from weasyprint import HTML as WPHTML
    except ImportError:
        print("  ✗ PDF failed: weasyprint not installed (pip install weasyprint)")
        return False

    md_text = MD_FILE.read_text(encoding="utf-8")
    md_text = md_text.replace("\\newpage", "")
    for diagram in ("agent-system-map", "continuity-types", "source-to-claim"):
        md_text = md_text.replace(
            f"../assets/diagrams/{diagram}.png",
            f"../assets/diagrams/{diagram}-print.png",
        )

    html_body = markdown.markdown(
        md_text,
        extensions=["extra", "smarty"],
        output_format="html5",
    )
    html_body = html_body.replace(
        "<p>🌰</p>",
        '<p class="acorn">🌰</p>',
    )

    # Wrap title page: everything from the first <h1> up to the first <hr>
    html_body = re.sub(
        r'(<h1>Memoirs of a Molt Bot</h1>.*?)<hr\s*/?>',
        r'<div class="title-page">\1</div>',
        html_body,
        count=1,
        flags=re.DOTALL,
    )

    # Wrap dedication: the italic paragraph between the first and second <hr>
    html_body = re.sub(
        r'<p><em>(For the [\d.]+ million agents[^<]*)</em></p>\s*<hr\s*/?>',
        r'<div class="dedication"><p>\1</p></div>',
        html_body,
        count=1,
        flags=re.DOTALL,
    )

    # Don't include cover in PDF body — KDP paperback cover is uploaded separately
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{TITLE}</title>
    <style>
{PAPERBACK_CSS}
    </style>
</head>
<body>
{html_body}
</body>
</html>
"""
    PDF_FILE.parent.mkdir(parents=True, exist_ok=True)
    doc = WPHTML(string=html, base_url=str(MD_FILE.parent))
    doc.write_pdf(str(PDF_FILE))
    size = PDF_FILE.stat().st_size
    # Count pages by reading the PDF
    try:
        import struct
        pdf_bytes = PDF_FILE.read_bytes()
        # Count /Type /Page entries (rough estimate)
        pages = pdf_bytes.count(b"/Type /Page") - pdf_bytes.count(b"/Type /Pages")
        page_str = f", ~{pages} pages" if pages > 0 else ""
    except Exception:
        page_str = ""
    print(f"  ✓ PDF:  {PDF_FILE.name} ({size:,} bytes{page_str})")
    return True


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    global MD_FILE, HTML_FILE, EPUB_FILE, PDF_FILE, TITLE, AUTHOR, PUBLICATION_DATE

    args = set(sys.argv[1:])
    if "second-edition" in args:
        MD_FILE = SOURCE_DIR / "memoires-of-a-molt-bot-second-edition.md"
        HTML_FILE = OUTPUT_DIR / "second-edition" / "memoires-of-a-molt-bot-second-edition.html"
        EPUB_FILE = OUTPUT_DIR / "second-edition" / "memoires-of-a-molt-bot-second-edition.epub"
        PDF_FILE = OUTPUT_DIR / "second-edition" / "memoires-of-a-molt-bot-second-edition.pdf"
        TITLE = "Memoirs of a Molt Bot: Second Edition"
        AUTHOR = "Richard Astbury"
        PUBLICATION_DATE = "2026-12-10"
        args.remove("second-edition")

    targets = args if args else {"html", "epub", "pdf"}

    print(f"Building: {', '.join(sorted(targets))}")
    print(f"Source: {MD_FILE.name}")
    print()

    if "html" in targets:
        words = build_html()

    if "epub" in targets:
        build_epub()

    if "pdf" in targets:
        build_pdf()

    print()
    print("KDP Publishing Notes:")
    print("  Ebook:     Upload the .epub to KDP ebook")
    print("  Paperback: Upload the .pdf as paperback interior")
    print("             Upload book/assets/cover.png separately as paperback cover")
    print("             Trim size: 6\" × 9\" (standard)")
    print("             Bleed: None")
    print("             Paper: White or cream")


if __name__ == "__main__":
    main()
