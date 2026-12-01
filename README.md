# USAID documents mirror

Local copy of documents from https://www.usaid.gov/ — built for full-text
search, tagging/summaries, and cross-document entity/relationship analysis.

## Layout
- `docs/` — downloaded documents, organized by source path
- `index/` — manifest.json, txt/ (extracted text, 248 files), search.sqlite (FTS5), summaries.jsonl + summaries_full.jsonl, entities.jsonl + entities_full.jsonl, graph.json
- `tools/download.py` — live-fetch downloader
- `tools/index.py` — extraction, search, tags, graph, entities
- `tools/summarize.py` — model-written summaries + entity extraction

## Web interface
`web/` contains a self-contained interactive explorer (no build step):
- `web/index.html` + `web/style.css` + `web/app.js` + `web/data/app.json`
- Overview — totals, top entities, full textless (OCR-skipped) list
- Documents — search/filter over summaries, tags, entities, excerpts
- Graph — force-directed entity graph (drag to pan, wheel to zoom, click to focus,
  filter by edge weight)
- Links: `#documents`, `#graph`, `?doc=<file>`, `?node=<entity>`

Serve it locally (no installs):
`cd web && python3 -m http.server 8080` → http://127.0.0.1:8080/
The data bundle (`web/data/app.json`, ~1 MB) is generated from
`summaries_full.jsonl` + `entities_full.jsonl` + `graph.json` + SQLite FTS5
and is committed to the repo, so the interface can be served from any static
host or opened from `file://` (fetch of `data/app.json` may be blocked by
browsers on `file://` — use the local server).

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
- `python3 tools/summarize.py [--limit N]` — excerpt mode (2000-char context)
- `python3 tools/summarize.py --full [--limit N]` — whole-document mode
  (writes summaries_full.jsonl / entities_full.jsonl, context='full-document')
- Outputs: `index/summaries.jsonl` (excerpt-2000, 204 rows),
  `index/entities.jsonl` (excerpt-2000, ~2,462 mentions),
  `index/summaries_full.jsonl` (whole-document, 204 rows),
  `index/entities_full.jsonl` (whole-document, ~4,837 mentions)
- Whole-document mode: 201 docs are fully summarized from whole text.
  Three large files could not be summarized in one call (the model loops on them);
  they were chunked (30,000-char chunks, merged) and are labeled
  context='full-document-chunked' — they are not pristine whole-document summaries
  (chunks 1, 5, 12, 14, 15 of the 15 for the biggest file failed to parse).

Honest limits:
- Summaries are model-written (inkling-2-mini via http://192.168.3.181:8080/v1).
  NOT verified ground truth. Whole-document mode sends the full extracted text;
  the full-document graph and index prefer those.
- Entities are model-extracted, normalized (lowercased, accent-stripped),
  NOT verified; some are noisy (e.g. "google vault").
- OCR is NOT done: 42 scanned/image PDFs have no text layer and could not be
  OCR'd (no tesseract, no root) — they are skipped, labeled as skipped.
- 3 video files have no transcript — named in the index only.
- Graph edges are co-occurrence >= 2 shared docs, weighted by count
  (668 nodes, 8,332 edges from full-document entities).
- Summaries and entities are model-extracted, not verified. Generated and
  rebuilt 2026-12-01.

## Re-crawl
`python3 tools/download.py` — re-fetches documents listed in
`file-links.txt` (workspace of the browser-use crawl used for the original
mirror). After re-crawl, re-run `python3 tools/index.py build`.
