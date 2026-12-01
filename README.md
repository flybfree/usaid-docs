# USAID documents mirror

Local copy of documents from https://www.usaid.gov/ — built for full-text
search, tagging/summaries, and cross-document entity/relationship analysis.

## Layout
- `docs/` — downloaded documents, organized by source path
- `index/manifest.json` — machine-readable manifest (url, file, status, ctype, bytes, sha256), derived from disk; full metadata (title, date, tags, summary, entities) is NOT yet generated
- `tools/download.py` — live-fetch downloader for the file-links.txt list

## Provenance discipline
- Everything here is a live fetch (not a Wayback snapshot).
- Anything that can't be fetched live is left out and noted, never faked.
- The mirror is only as current as the last crawl.

## Re-crawl
`python3 tools/download.py` — re-fetches documents listed in
`file-links.txt` (workspace of the browser-use crawl used for the original
mirror). Full-text search, tagging, summaries, and graph building are
NOT implemented yet.
