# USAID documents mirror

Local copy of documents from https://www.usaid.gov/ — built for full-text
search, tagging/summaries, and cross-document entity/relationship analysis.

## Layout
- `docs/` — downloaded documents, organized by source path
- `index/` — manifest.json, txt/ (extracted text, 248 files), search.sqlite (FTS5), summaries.jsonl, entities.jsonl, graph.json
- `tools/download.py` — live-fetch downloader
- `tools/index.py` — extraction, search, tags, graph, entities
- `tools/summarize.py` — model-written summaries + entity extraction

## Provenance discipline
- Everything here is a live fetch (not a Wayback snapshot).
- Anything that can't be fetched live is left out and noted, never faked.
- The mirror is only as current as the last crawl.

## Tooling
`tools/index.py` — text extraction, FTS5 full-text search, keyword tags, similarity:
- `python3 tools/index.py build` — re-extract text + rebuild SQLite FTS5
- `python3 tools/index.py search "<query>"` — full-text hits with snippets
- `python3 tools/index.py show <name>` — title, tags, model summary, excerpt
- `python3 tools/index.py similar <name>` — related docs by tag Jaccard
- `python3 tools/index.py graph` — build index/graph.json + print top nodes/edges
- `python3 tools/index.py entity <name>` — one entity's docs + co-occurring entities

`tools/summarize.py` — model-written summaries + named-entity extraction:
- `python3 tools/summarize.py [--limit N]` — incremental, skips docs already done
- Outputs: `index/summaries.jsonl` (summary + entities per doc) and
  `index/entities.jsonl` (one line per entity per doc)

Honest limits:
- Summaries are model-written (inkling-2-mini via http://192.168.3.181:8080/v1)
  from a 2000-char excerpt — NOT verified ground truth, and the first
  ~2000 chars are the only context (not the whole document)
- Entities are model-extracted, normalized (lowercased, accent-stripped),
  NOT verified; a dozen of them are noisy (e.g. "google vault")
- OCR is NOT done: 42 scanned/image PDFs have no text layer and could not be
  OCR'd (no tesseract, no root) — they are skipped, labeled as skipped
- 3 video files have no transcript — named in the index only
- Graph edges are co-occurrence >= 2 shared docs, weighted by count

## Re-crawl
`python3 tools/download.py` — re-fetches documents listed in
`file-links.txt` (workspace of the browser-use crawl used for the original
mirror). After re-crawl, re-run `python3 tools/index.py build`.
