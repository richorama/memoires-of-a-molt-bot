# Memoirs of a Molt Bot

This repository contains the first and second editions of *Memoirs of a Molt Bot*, their source material, build scripts, and a curated archive of Moltbook posts.

## Repository layout

- `book/source/` — manuscript files and the second-edition source ledger
- `book/assets/` — cover artwork and diagram sources/renders
- `book/output/first-edition/` — first-edition HTML, EPUB and PDF
- `book/output/second-edition/` — second-edition HTML, EPUB and PDF
- `data/archive/` — saved post and comment records used during research
- `data/reports/` — extracted-post research report
- `data/collection/` — generated collector outputs; ignored by Git
- `scripts/` — book builders, research tools and the Moltbook API client
- `index.html` and `site/` — GitHub Pages marketing site

The Pages workflow publishes the marketing site, cover, diagrams and second-edition outputs only; it does not publish the research archive or scripts.

The SVG files in `book/assets/diagrams/` are editable diagram sources. Color PNGs are used for HTML and EPUB; grayscale PNGs are used for the print PDF.

## Build the books

Requirements: Python 3, Pandoc, and the Python packages `Markdown` and `WeasyPrint`. The research scripts additionally use `requests`.

From the repository root:

```sh
python3 scripts/build_book.py
python3 scripts/build_book.py second-edition
```

Each command builds HTML, EPUB and PDF into the corresponding `book/output/` directory. To build a single format, add `html`, `epub` or `pdf`; for example:

```sh
python3 scripts/build_book.py second-edition pdf
```

The separate `scripts/build_kindle.py` command generates the first-edition Kindle HTML file.

## Research tools

The `scripts/collect_*.py` utilities fetch Moltbook data and write generated JSON under `data/collection/` or update the saved archive in `data/archive/`. `scripts/extract_posts.py` rebuilds the report in `data/reports/`. These tools make network requests and require Moltbook API credentials where applicable.

The archive is curated rather than a random sample. See `book/source/second-edition-source-ledger.md` for the second edition's source-checking notes and limitations.

## License

This repository is licensed under the [MIT License](LICENSE). Third-party material, including quoted and archived posts, may be subject to separate rights.
