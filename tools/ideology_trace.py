#!/usr/bin/env python3
"""Regenerate IDEOLOGY_TRACE.md over the whole corpus.

Methodology (validated 2026-12-02 and re-validated 2026-12-05 by reproducing
the batch-1 numbers exactly): case-insensitive SUBSTRING counts over
index/txt/*.txt, first-occurrence context window (120 chars before, 180 after).
Deliberately substring, not word-boundary — inflections like "fundamentally"
count toward "fundamental", and that is the methodology the trace history was
built with; changing it would break comparability.

Term list mirrors VOCAB in tools/index.py and tools/make_app_json.py — keep
all three in sync when adding terms.

Usage:
  python3 tools/ideology_trace.py > IDEOLOGY_TRACE.md
  python3 tools/ideology_trace.py --batch1   # self-check: batch-1 docs only
"""
import datetime, re, sys
from pathlib import Path

TERMS = ['right-wing', 'extreme right', 'conservative', 'fundamentalist',
         'fundamental', 'far-right', 'far right', 'alt-right', 'radical right',
         'far-left', 'far left', 'extreme left', 'radical left']

TXT = Path('/home/rich/usaid-docs/index/txt')

files = sorted(TXT.glob('*.txt'))
if '--batch1' in sys.argv:
    # batch-1 names carry a 12-hex hash suffix; batch-2 are human-named
    files = [f for f in files if re.search(r'-[0-9a-f]{12}\.pdf\.txt$', f.name)]


def scan(term):
    """(doc name, count, snippet) for every doc containing the term."""
    hits = []
    t = term.lower()
    for f in files:
        text = f.read_text(errors='replace')
        cnt = text.lower().count(t)
        if cnt:
            i = text.lower().find(t)
            s, e = max(0, i - 120), min(len(text), i + len(term) + 180)
            hits.append((f.name, cnt, re.sub(r'\s+', ' ', text[s:e]).strip()))
    return hits


def main():
    results = {term: scan(term) for term in TERMS}
    out = ['# Political-ideology & extremism term trace\n',
           'Terms tracked via the doc tagging heuristic (VOCAB in `tools/index.py` + `tools/make_app_json.py`).',
           'Tags rank by keyword count and are always appended (up to 5) alongside the top tags.',
           f'Corpus: {len(files)} docs; regenerated {datetime.date.today().isoformat()}.',
           '',
           '| Term | Docs | Occurrences |',
           '|---|---|---|']
    for term in TERMS:
        hits = results[term]
        out.append(f'| {term} | {len(hits)} | {sum(c for _, c, _ in hits)} |')
    out.append('')
    out.append('## Per-doc trace')
    for term in TERMS:
        hits = results[term]
        if not hits:
            continue
        out.append('')
        out.append(f'### {term} ({len(hits)} docs, {sum(c for _, c, _ in hits)} occurrences)')
        for name, cnt, snip in hits:
            out.append(f'- `{name}` ({cnt}x): …{snip}…')
    out.append('')
    print('\n'.join(out))


if __name__ == '__main__':
    main()