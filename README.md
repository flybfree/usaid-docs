# USAID documents mirror

Local copy of documents from https://www.usaid.gov/ — built for full-text
search, tagging/summaries, and cross-document entity/relationship analysis.

## Layout
- `docs/` — downloaded documents, organized by source path
- `index/` — manifest.json, txt/ (extracted text, 459 files), search.sqlite (FTS5), summaries.jsonl + summaries_full.jsonl, entities.jsonl + entities_full.jsonl, graph.json
- `tools/download.py` — live-fetch downloader
- `tools/index.py` — extraction, search, tags, graph, entities
- `tools/summarize.py` — model-written summaries + entity extraction

## Web interface
`web/` contains a self-contained interactive explorer (no build step):
- `web/index.html` + `web/style.css` + `web/app.js` + `web/data/app.json`
- Overview — totals, top entities, full scanned-PDFs list (clickable)
- Documents — search/filter over summaries, tags, entities, excerpts
- Graph — force-directed entity graph (drag to pan, wheel to zoom, click to focus,
  filter by edge weight)
- Links: `#documents`, `#graph`, `?doc=<file>`, `?node=<entity>`

Serve it locally (no installs):
`cd web && python3 -m http.server 8080` → http://127.0.0.1:8080/
The data bundle (`web/data/app.json`, ~10 MB) is generated from
`summaries_full.jsonl` + `entities_full.jsonl` + `graph.json` + SQLite FTS5
and is committed to the repo, so the interface can be served from any static
host or opened from `file://` (fetch of `data/app.json` may be blocked by
browsers on `file://` — use the local server).

## Provenance discipline
- Batch 1 (248 files): live fetch from usaid.gov on 2026-12-01.
- Batch 2 (211 files): appeared on usaid.gov ~2026-12-03/04 as the "Transparency and
  Accountability" collection's second batch. The live site is Cloudflare-gated, so these
  came from Internet Archive snapshots of the live site: homepage listing snapshot
  2026-12-05 (459 records: 248 publication-* + 211 batch-2-*), per-file captures
  2026-12-04, and the site's own `usaid-files-batch-2.zip` (captured 2026-12-04,
  211 files). All 211 filenames match the live listing exactly; individually fetched
  copies were hash-compared against the zip (52/53 byte-identical, 1 identical content).
- Anything that can't be fetched is left out and noted, never faked.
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
- Outputs: `index/summaries_full.jsonl` (whole-document, 456 rows),
  `index/entities_full.jsonl` (whole-document)
- Whole-document mode: 456 of 459 docs have a full-document summary.
  The 3 MP4s have no transcript. The 2 PDFs that inkling-2-mini could not
  parse (`consolidated-q-a`, `ddi-drg-power-briefing`) were summarized
  successfully by the 2026-12-05 model pass (qwen4-35b-a3b-balanced).

`tools/ocr_textless.py` — renders scanned/image PDFs with pdftoppm, OCRs with
tesseract, merges results into `index/txt/*.txt`:
- `python3 tools/ocr_textless.py` — OCR all PDFs currently under 200 chars

`tools/make_app_json.py` — rebuilds `web/data/app.json` (docs + graph + stats)
after OCR/summarize changes. Note: `tools/index.py build` will NOT overwrite
non-empty OCR'd `index/txt/*.txt` files with a failed pdftotext re-extraction
(failure preserves prior text instead).

Political-ideology tracking: the tagging heuristic (VOCAB in `tools/index.py` +
`tools/make_app_json.py`) includes a dedicated ideology set — right-wing, extreme
right, far-right, far right, alt-right, radical right, conservative, fundamentalist,
fundamental, far-left, far left, extreme left, radical left. Ideology terms are
always retained alongside the top keyword tags when present (up to 5). A
per-term doc-count + first-context report lives in `IDEOLOGY_TRACE.md`.
Honest caveat: 'fundamental'/'fundamental freedoms' appears in the rights/legal
framework as well as politics, and will tag on every occurrence.

Honest limits:
- Summaries are model-written. Batch 1: inkling-2-mini via
  http://192.168.3.181:8080/v1 (2026-12-01). Batch 2 + the 2 previously
  unparseable PDFs: qwen4-35b-a3b-balanced, same endpoint (2026-12-05) —
  inkling-2-mini is no longer served on area51/prism. The model name and
  endpoint are recorded per row in the jsonl files. NOT verified ground
  truth. Whole-document mode sends the full extracted text; the
  full-document graph and index prefer those.
- Entities are model-extracted, normalized (lowercased, accent-stripped),
  NOT verified; some are noisy (e.g. "google vault"). The 2026-12-05 pass
  produced "usaaid" (typo) in 68 docs; graph building merges it into "usaid"
  via the documented ENTITY_MERGE map in `tools/index.py` (raw jsonl untouched).
- OCR: 46 of the 47 textless scanned PDFs were OCR'd with tesseract (via
  `tools/ocr_textless.py`, pdftoppm at 200 dpi, up to 20 pages per PDF) and are
  now summarized from their OCR'd text. One file (a 1-page survey form that
  OCR'd to 99 chars) is honestly near-empty, and the 3 MP4s have no transcript.
  The 6 email-export PDFs (mostly attachments with no readable body text, e.g.
  "image916687.png") OCR'd to very short content by design — they are
  honestly near-empty.
- The 2 PDFs inkling-2-mini could not parse (`consolidated-q-a-a8cbdb8346b0.pdf`,
  `ddi-drg-power-briefing-e2f0f94cde04.pdf`) were summarized by qwen4 on
  2026-12-05 — no docs lack a summary except the 3 MP4s.
- 3 video files have no transcript — named in the index only.
- Graph edges are co-occurrence >= 2 shared docs, weighted by count
  (1,288 nodes, 24,407 edges from full-document entities; rebuilt
  2026-12-05 over the full 459-doc corpus).
- Summaries and entities are model-extracted, not verified. Batch 1 generated
  2026-12-01; batch 2 summarized, indexed, and rebuilt 2026-12-05.

## MP4 viewer
The web interface also plays the 3 video sources (`.mp4`) via an in-page
<video> player inside the same overlay:
- `web/docs/` symlink serves them at `/docs/<name>.mp4`. Video playback needs
  HTTP Range support for seeking — `python3 -m http.server` does not provide
  it, so use `python3 tools/serve.py --directory web --bind 0.0.0.0 --port 8080`
  instead (proven to serve 206 partial content for MP4).
- Expected to work out of the box once the LFS bytes are pulled (`git lfs pull`,
  ~960 MB). If the bytes are missing, the player shows an honest note and links
  out to the live usaid.gov URL instead of erroring silently.
- As of 2026-12-01 the three MP4s (~372 MB / ~249 MB / ~337 MB) are present
  locally after `git lfs pull`.

## PDF viewer (scanned docs)
The web interface embeds a PDF viewer for any scanned/image PDF in the corpus:
- Open a document from the Overview or Documents view, or click its row in
  the "Scanned PDFs (no text layer)" panel of the Overview — this opens the
  native browser PDF viewer with its toolbar and page navigation (zoom, page
  numbers, prev/next) inside an in-page overlay.
- Viewer URLs serve from `web/docs/` (symlinked to the repo's `docs/`), so
  `python3 tools/serve.py --directory web` from the repo root serves
  PDFs at `http://<host>:8080/docs/<name>.pdf` (Range support for video).
- Exit viewer with ✕, ← Back, Esc, or clicking the dimmed backdrop.
- For PDFs that OCR'd to very short content (attachments-heavy email exports,
  survey forms), the viewer is still the correct path — there is no text layer
  to display.

## Re-crawl
`python3 tools/download.py` — re-fetches documents listed in
`file-links.txt` (workspace of the browser-use crawl used for the original
mirror). After re-crawl, re-run `python3 tools/index.py build`.

For later batches the live site is Cloudflare-gated (curl and headless Chrome
both blocked). Working route, proven 2026-12-05 for batch 2:
1. Enumerate the listing via a Wayback snapshot of https://www.usaid.gov/
   (record ids `publication-*` / `batch-N-*` give batch membership).
2. Prefer the site's own batch zip (`/downloads/usaid-files-batch-N.zip`) if
   Wayback has it; cross-check with per-file `/files/` captures.
3. Verify: filenames match the live listing exactly; hash-compare
   individually fetched copies against the zip; check `%PDF` magic.
Then: `tools/manifest.py` → `tools/index.py build` → `tools/ocr_textless.py`
→ `tools/index.py build` (again, so OCR text enters FTS) →
`tools/summarize.py --full` → `tools/index.py graph` → `tools/make_app_json.py`.

Automated since 2026-12-05: cron job `usaid-batch-watch` (847d5919558e),
twice daily 09:30/21:30 CST, monitor-gated by `tools/watch_new.py` (wrapper
`~/.hermes/scripts/usaid_batch_watch.sh`): quiet ticks are free, the agent is
woken only when the listing diverges from the local manifest. On NEW_FILES,
`tools/fetch_new_batch.py` does the mechanical ingest (zip route first,
per-file Wayback fallback, verification before placement), then the agent
runs the rest of the pipeline above and reports to Rich on Telegram.
