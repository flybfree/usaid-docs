# USAID documents mirror

Local copy of documents from https://www.usaid.gov/ — built for full-text
search, tagging/summaries, and cross-document entity/relationship analysis.

## Layout
- `docs/` — downloaded documents, organized by source path
- `index/` — generated metadata (title, url, date, tags, summary, entities)
- `tools/` — crawler, indexer, search, graph builders

## Provenance discipline
- Everything here is a live fetch (not a Wayback snapshot).
- Anything that can't be fetched live is left out and noted, never faked.
- The mirror is only as current as the last crawl.

## Re-crawl
`python3 tools/crawl.py` — fetches current document links from the site.
Run it again when new documents appear.
