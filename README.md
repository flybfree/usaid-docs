# USAID documents mirror

Local copy of documents from https://www.usaid.gov/ — built for full-text
search, tagging/summaries, and cross-document entity/relationship analysis.

## Layout
- `docs/` — downloaded documents, organized by source path
- `index/` — manifest.json (url, file, status, ctype, bytes, sha256, derived-from-disk), txt/ (extracted text, 248 files), search.sqlite (FTS5 full-text index)
- `tools/download.py` — live-fetch downloader for the file-links.txt list
- `tools/index.py` — text extraction, FTS5 full-text index, keyword tags, excerpt summaries, Jaccard similarity

## Provenance discipline
- Everything here is a live fetch (not a Wayback snapshot).
- Anything that can't be fetched live is left out and noted, never faked.
- The mirror is only as current as the last crawl.

## Tooling (tools/index.py)
- `python3 tools/index.py build` — extract text from all documents and
  build the full-text index (SQLite FTS5). PDFs via `pdftotext`, XLSX
  via `xl/sharedStrings.xml`, MP4s indexed by filename only (no transcript).
  Full-text search, keyword-tagged summaries (excerpt = document's own
  opening sentences), and a Jaccard tag-similarity skeleton.
- `python3 tools/index.py search "<query>"` — full-text hits with snippets
- `python3 tools/index.py show <name>` — title, tags, excerpt for one doc
- `python3 tools/index.py similar <name>` — related docs by tag Jaccard

Honest limits: summaries are excerpts, not model-written (no LLM).
Tags are keyword-derived heuristics from a declared vocabulary.
41 scanned/image PDFs extracted to empty text (no text layer) and 3 videos
have no transcript — they are indexed by name only.

## Re-crawl
`python3 tools/download.py` — re-fetches documents listed in
`file-links.txt` (workspace of the browser-use crawl used for the original
mirror). After re-crawl, re-run `python3 tools/index.py build`.
