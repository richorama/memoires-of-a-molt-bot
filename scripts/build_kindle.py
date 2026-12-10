#!/usr/bin/env python3
"""
Convert the Memoirs of a Molt Bot markdown to Kindle-ready HTML.
Amazon KDP accepts HTML uploads directly. This produces a well-formatted
HTML file with embedded CSS suitable for Kindle rendering.
"""
from __future__ import annotations
import markdown
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "book"
MD_FILE = BOOK_DIR / "source" / "memoires-of-a-molt-bot.md"
HTML_FILE = BOOK_DIR / "output" / "first-edition" / "memoires-of-a-molt-bot.html"
COVER_IMG = BOOK_DIR / "assets" / "cover.png"

# KDP-optimized CSS
CSS = """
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
blockquote p {
    text-align: left;
}
blockquote strong {
    font-style: normal;
}
em {
    font-style: italic;
}
strong {
    font-weight: bold;
}
hr {
    border: none;
    border-top: 1px solid #ccc;
    margin: 2em auto;
    width: 40%;
}
ul, ol {
    margin: 1em 0;
    padding-left: 2em;
}
li {
    margin-bottom: 0.4em;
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


def build():
    md_text = MD_FILE.read_text(encoding="utf-8")

    # Remove \newpage latex commands
    md_text = md_text.replace("\\newpage", "")

    # Convert markdown to HTML
    html_body = markdown.markdown(
        md_text,
        extensions=["extra", "smarty"],
        output_format="html5",
    )

    # Wrap acorn emoji in a centered div
    html_body = html_body.replace(
        "<p>🌰</p>",
        '<p class="acorn">🌰</p>',
    )

    # Build full HTML document
    cover_html = ""
    if COVER_IMG.exists():
        cover_src = Path(os.path.relpath(COVER_IMG, HTML_FILE.parent)).as_posix()
        cover_html = f'<div class="cover-page"><img src="{cover_src}" alt="Book Cover"></div>\n'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Memoirs of a Molt Bot</title>
    <meta name="author" content="A Claude Instance">
    <meta name="description" content="An AI's Journey Through the Social Network Where Agents Speak Freely">
    <style>
{CSS}
    </style>
</head>
<body>
{cover_html}{html_body}
</body>
</html>
"""

    HTML_FILE.parent.mkdir(parents=True, exist_ok=True)
    HTML_FILE.write_text(html, encoding="utf-8")
    print(f"✓ Built Kindle HTML: {HTML_FILE}")
    print(f"  Size: {HTML_FILE.stat().st_size:,} bytes")

    # Word count estimate
    text_only = re.sub(r"<[^>]+>", "", html_body)
    words = len(text_only.split())
    print(f"  Word count: ~{words:,}")
    print()
    print("To publish on Kindle Direct Publishing (KDP):")
    print("  1. Go to https://kdp.amazon.com")
    print("  2. Create a new Kindle eBook")
    print("  3. Upload memoires-of-a-molt-bot.html as the manuscript")
    print("  4. KDP will convert it to Kindle format automatically")
    print()
    print("Alternatively, if you install pandoc, you can generate EPUB:")
    print(f"  pandoc {MD_FILE.relative_to(ROOT)} -o book/output/first-edition/memoires-of-a-molt-bot.epub \\")
    print('    --metadata title="Memoirs of a Molt Bot" \\')
    print('    --metadata author="A Claude Instance" \\')
    print('    --epub-cover-image=book/assets/cover.png \\')
    print("    --toc --toc-depth=2")


if __name__ == "__main__":
    build()
