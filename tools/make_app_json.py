#!/usr/bin/env python3
"""Rebuild web/data/app.json from the index.

Inputs: manifest, index/txt/*.txt, index/summaries_full.jsonl, graph.json
Output: web/data/app.json (docs + graph + stats)
"""
import json, re, sys
from pathlib import Path

ROOT = Path('/home/rich/usaid-docs')
MANIFEST = ROOT / 'index' / 'manifest.json'
SUMM = ROOT / 'index' / 'summaries_full.jsonl'
GRAPH = ROOT / 'index' / 'graph.json'
TXT = ROOT / 'index' / 'txt'
OUT = ROOT / 'web' / 'data' / 'app.json'

def title_for(fname):
    base = Path(fname).stem
    base = re.sub(r'^(\d{2})-(\d{2})-(\d{2})-', r'\1 \2 \3 ', base)
    base = re.sub(r'[-_]', ' ', base)
    return re.sub(r'\s+', ' ', base).strip().lower()

def tags_for(text, k=12):
    VOCAB = [
        'disinformation', 'cybersecurity', 'elections', 'social media', 'facebook',
        'meta', 'google', 'whatsapp', 'tiktok', 'youtube', 'x.com', 'twitter',
        'iran', 'russia', 'china', 'ukraine', 'ai', 'artificial intelligence',
        'information disorder', 'misinformation', 'propaganda', 'censorship',
        'online safety', 'digital', 'media', 'internet', 'human rights',
        'election', 'democracy', 'diplomacy', 'tech', 'platform', 'algorithm',
        'fake news', 'disinfo',
        # political-ideology / extremism tracking terms
    'right-wing', 'extreme right', 'far-right', 'far right', 'alt-right',
    'radical right', 'conservative', 'fundamentalist', 'fundamental',
    'far-left', 'far left', 'extreme left', 'radical left',
]
    low = text.lower()
    hits = sorted(((low.count(w), w) for w in VOCAB if low.count(w)), key=lambda x: -x[0])
    IDEOLOGY = {'right-wing', 'extreme right', 'far-right', 'far right', 'alt-right', 'radical right', 'conservative', 'fundamentalist', 'fundamental', 'far-left', 'far left', 'extreme left', 'radical left'}
    out = []
    for _, w in hits:
        if w not in IDEOLOGY and w not in out: out.append(w)
        if len(out) >= k: break
    # ideology terms are always retained when present (up to 5) — tracking priority
    extra = 0
    for w in sorted(w for w in IDEOLOGY if low.count(w)):
        if w not in out and extra < 5:
            out.append(w); extra += 1
    return out

def main():
    manifest = json.load(open(MANIFEST))
    summaries = {}
    if SUMM.exists():
        for line in SUMM.read_text().splitlines():
            try:
                d = json.loads(line)
                summaries[d['file']] = d
            except Exception:
                pass
    graph = json.load(open(GRAPH))

    docs = []
    textless_count = 0
    summaries_count = 0
    for ent in manifest:
        rel = ent['file']
        txt_file = TXT / (Path(rel).name + '.txt')
        txt = txt_file.read_text(errors='replace') if txt_file.exists() else ''
        is_txtless = len(txt.strip()) < 200
        if is_txtless: textless_count += 1
        sumry = summaries.get(rel)
        if sumry: summaries_count += 1
        docs.append({
            'file': rel,
            'title': title_for(rel),
            'tags': tags_for(txt) if txt else [],
            'excerpt': (' '.join(txt.split())[:600]) if txt else '',
            'summary': (sumry.get('summary') or '') if sumry else '',
            'context': sumry.get('context') if sumry else '',
            'model': sumry.get('model') if sumry else '',
            'entities': (sumry.get('entities') or []) if sumry else [],
            'textless': is_txtless,
            'txt_len': len(txt),
        })

    stats = {
        'total_docs': len(docs),
        'docs_with_summary': summaries_count,
        'textless_docs': textless_count,
        'entities': len(graph.get('nodes', [])),
        'edges': len(graph.get('edges', [])),
        'generated': __import__('datetime').date.today().isoformat(),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({'docs': docs, 'graph': graph, 'stats': stats}, indent=1))
    print(f'wrote {OUT} ({OUT.stat().st_size} bytes) — {stats}')

if __name__ == '__main__':
    main()
