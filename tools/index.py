#!/usr/bin/env python3
"""USAID docs index — full-text search, keyword tags, excerpt summaries.

Honest by construction:
  - text extraction only; no summaries are invented, only the document's own
    opening excerpt
  - tags are keyword-derived heuristics, not model-assigned labels
  - video files (.mp4) have no transcript; only the filename is indexed
"""
import argparse, json, os, re, sqlite3, subprocess, sys, zipfile
from xml.etree import ElementTree as ET
from pathlib import Path

ROOT = Path('/home/rich/usaid-docs')
MANIFEST = ROOT / 'index' / 'manifest.json'
TXT = ROOT / 'index' / 'txt'
DB = ROOT / 'index' / 'search.sqlite'

CT = {'.pdf': 'application/pdf',
      '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      '.mp4': 'video/mp4'}

# Documented entity normalization (2026-12-05): the qwen4 extraction pass
# produced 'usaaid' (typo of USAID) in 68 batch-2 documents, splitting the
# agency into two graph nodes. Raw model output in entities*.jsonl is left
# untouched; this map is applied only when building the graph/lookup.
ENTITY_MERGE = {'usaaid': 'usaid'}

def merge_entity(name):
    return ENTITY_MERGE.get(name, name)

VOCAB = [
    'disinformation', 'cybersecurity', 'elections', 'social media', 'facebook',
    'meta', 'google', 'google chat', 'whatsapp', 'tiktok', 'youtube', 'x.com',
    'twitter', 'iran', 'russia', 'china', 'ukraine', 'ai', 'artificial intelligence',
    'information disorder', 'misinformation', 'propaganda', 'censorship',
    'online safety', 'digital', 'media', 'internet', 'human rights',
    'election', 'democracy', 'diplomacy', 'tech', 'platform', 'algorithm',
    'misinformation', 'fake news', 'disinfo', 'propaganda',
    # political-ideology / extremism tracking terms
    'right-wing', 'extreme right', 'far-right', 'far right', 'alt-right',
    'radical right', 'conservative', 'fundamentalist', 'fundamental',
    'far-left', 'far left', 'extreme left', 'radical left',
]

def extract_pdf(path, timeout=120):
    try:
        r = subprocess.run(['pdftotext', '-q', str(path), '-'],
                           capture_output=True, text=True, timeout=timeout)
        return r.stdout if r.returncode == 0 else ''
    except Exception:
        return ''

def extract_xlsx(path):
    try:
        with zipfile.ZipFile(path) as z:
            try:
                shared = z.read('xl/sharedStrings.xml')
            except KeyError:
                return ''
            try:
                root = ET.fromstring(shared)
            except ET.ParseError:
                return ''
            texts = []
            for si in root.iter():
                if si.tag.endswith('}t'):
                    texts.append(''.join(t.text or '' for t in si.iter() if t.tag.endswith('}t')))
            return ' '.join(texts)
    except Exception:
        return ''

def extract(path):
    ext = path.suffix.lower()
    if ext == '.pdf':
        return extract_pdf(path)
    if ext == '.xlsx':
        return extract_xlsx(path)
    if ext == '.mp4':
        return f'[video: {path.name} — no transcript extracted]'
    return ''

def tags_for(text, k=12):
    low = text.lower()
    hits = sorted(((low.count(w), w) for w in VOCAB if low.count(w)),
                  key=lambda x: -x[0])
    IDEOLOGY = {'right-wing', 'extreme right', 'far-right', 'far right', 'alt-right', 'radical right', 'conservative', 'fundamentalist', 'fundamental', 'far-left', 'far left', 'extreme left', 'radical left'}
    seen, out = set(), []
    for _, w in hits:
        if w not in IDEOLOGY and w not in seen:
            seen.add(w); out.append(w)
        if len(out) >= k:
            break
    # ideology terms are always retained when present (up to 5) — tracking priority
    extra = 0
    for w in sorted(w for w in IDEOLOGY if low.count(w)):
        if w not in seen and extra < 5:
            seen.add(w); out.append(w); extra += 1
    return out

def excerpt_for(text, sentences=2, max_chars=700):
    sents = re.split(r'(?<=[.!?])\s+', ' '.join(text.split()))
    sents = [s for s in sents if len(s) > 40][:sentences]
    out = ' '.join(sents)
    return out[:max_chars].strip()

def build():
    TXT.mkdir(parents=True, exist_ok=True)
    manifest = json.load(open(MANIFEST))
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.execute('PRAGMA journal_mode=WAL')
    con.execute('CREATE TABLE docs (id INTEGER PRIMARY KEY, file TEXT UNIQUE, ctype TEXT, bytes INTEGER, sha256 TEXT, title TEXT, excerpt TEXT, tags TEXT)')
    con.execute('CREATE VIRTUAL TABLE search USING fts5(text, doc_id UNINDEXED)')
    ok, empty, video = 0, 0, 0
    for i, ent in enumerate(manifest):
        src = ROOT / ent['file']
        rel = ent['file']
        txt = extract(src)
        if not txt or not txt.strip():
            # keep existing OCR/extracted text — a failed re-extraction must never
            # erase prior OCR output
            existing = TXT / (src.name + '.txt')
            if existing.exists():
                prev = existing.read_text()
                if prev.strip():
                    txt = prev
                    print(f'  (kept existing text for {rel})', flush=True)
        if not txt or not txt.strip():
            empty += 1
        out_path = TXT / (src.name + '.txt')
        out_path.write_text(txt)
        if src.suffix.lower() == '.mp4':
            video += 1
        tags = tags_for(txt)
        excerpt = excerpt_for(txt)
        title = src.name.rsplit('.', 1)[0].replace('-', ' ')
        cur = con.execute('INSERT INTO docs (file, ctype, bytes, sha256, title, excerpt, tags) VALUES (?,?,?,?,?,?,?)',
                          (rel, ent['ctype'], ent['bytes'], ent['sha256'], title, excerpt,
                           json.dumps(tags)))
        con.execute('INSERT INTO search (doc_id, text) VALUES (?, ?)', (cur.lastrowid, txt))
        ok += 1
        if (i+1) % 50 == 0:
            print(f'{i+1}/{len(manifest)}', flush=True)
    con.commit()
    cur = con.execute('SELECT count(*) FROM search')
    print(f'docs={ok}  empty_txt={empty}  video={video}  fts_rows={cur.fetchone()[0]}')
    con.close()

def search(q, limit=10):
    con = sqlite3.connect(DB)
    terms = ' OR '.join(f'"{t}"' for t in q.split())
    rows = con.execute('SELECT d.file, d.title, d.tags, snippet(search, 0, "", "", " ... ", 12) '
                       'FROM search s JOIN docs d ON d.id = s.doc_id '
                       'WHERE search MATCH ? ORDER BY rank LIMIT ?',
                       (terms, limit)).fetchall()
    for r in rows:
        tags = json.loads(r[2]) if r[2] else []
        print(f'\n{r[0]}  ({", ".join(tags[:5])})')
        print('  ' + r[3])
    print(f'\n{len(rows)} hits')
    con.close()

def load_summaries():
    import json as _json
    out = {}
    for sp in [Path('/home/rich/usaid-docs/index/summaries.jsonl'),
               Path('/home/rich/usaid-docs/index/summaries_full.jsonl')]:
        if sp.exists():
            for line in sp.read_text().splitlines():
                try:
                    rec = _json.loads(line)
                    out[rec['file']] = rec
                except Exception:
                    pass
    return out

def show(name_substr, limit=5):
    summaries = load_summaries()
    con = sqlite3.connect(DB)
    rows = con.execute('SELECT file, title, tags, excerpt FROM docs WHERE title LIKE ? OR file LIKE ? LIMIT ?',
                       (f'%{name_substr}%', f'%{name_substr}%', limit)).fetchall()
    for f, t, tags, ex in rows:
        seen, tags_out = set(), []
        for x in json.loads(tags):
            if x not in seen:
                seen.add(x); tags_out.append(x)
        sumrec = summaries.get(f)
        print(f'\n{f}\n  title: {t}\n  tags: {", ".join(tags_out)}')
        if sumrec:
            ctx = sumrec.get('context', 'excerpt-2000')
            print(f'  model summary ({ctx}): {sumrec["summary"]}')
        else:
            print(f'  model summary: (not generated — skipped)')
        print(f'  excerpt: {ex[:400]}')
    print(f'\n{len(rows)} matches')
    con.close()

def similar(name_substr, limit=5):
    con = sqlite3.connect(DB)
    row = con.execute('SELECT id, file, title, tags FROM docs WHERE file LIKE ? OR title LIKE ? LIMIT 1',
                      (f'%{name_substr}%', f'%{name_substr}%')).fetchone()
    if not row:
        print('no doc found for', name_substr)
        return
    tags_target = set(json.loads(row[3]))
    print(f'similar to: {row[1]}')
    print(f'tags: {", ".join(sorted(tags_target))}')
    rows = con.execute('SELECT file, tags FROM docs WHERE id != ?', (row[0],)).fetchall()
    row[0]  # keep
    scored = []
    for f, t in rows:
        tags_other = set(json.loads(t))
        inter = tags_target & tags_other
        union = tags_target | tags_other
        jacc = len(inter) / len(union) if union else 0
        scored.append((jacc, f))
    scored.sort(key=lambda x: -x[0])
    for j, f in scored[:limit]:
        if j > 0:
            print(f'  {f}  (jaccard={j:.2f})')
    con.close()

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('build')
    s = sub.add_parser('search'); s.add_argument('query'); s.add_argument('-n', type=int, default=10)
    s = sub.add_parser('show'); s.add_argument('name')
    s = sub.add_parser('similar'); s.add_argument('name'); s.add_argument('-n', type=int, default=5)
    sub.add_parser('graph')
    s = sub.add_parser('entity'); s.add_argument('name'); s.add_argument('-n', type=int, default=20)
    args = ap.parse_args()
    if args.cmd == 'build':
        build()
    elif args.cmd == 'search':
        search(args.query, args.n)
    elif args.cmd == 'show':
        show(args.name)
    elif args.cmd == 'similar':
        similar(args.name, args.n)
    elif args.cmd == 'graph':
        build_graph()
    elif args.cmd == 'entity':
        entity_query(args.name, args.n)


def build_graph():
    """Named-entity graph from index/entities.jsonl."""
    import collections
    from pathlib import Path as P
    # full-document entities win per-file; excerpt entities fill only files lacking full
    full_files = set()
    full_entities_path = Path('/home/rich/usaid-docs/index/entities_full.jsonl')
    excerpt_entities_path = Path('/home/rich/usaid-docs/index/entities.jsonl')
    if full_entities_path.exists():
        for line in full_entities_path.read_text().splitlines():
            try:
                rec = json.loads(line)
            except Exception:
                continue
            full_files.add(rec['file'])
    by_doc = collections.defaultdict(list)
    if full_entities_path.exists():
        for line in full_entities_path.read_text().splitlines():
            try:
                rec = json.loads(line)
            except Exception:
                continue
            name = merge_entity(rec.get('entity'))
            etype = rec.get('type') or ''
            if name:
                by_doc[rec['file']].append((name, etype))
    if excerpt_entities_path.exists():
        for line in excerpt_entities_path.read_text().splitlines():
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec['file'] in full_files:
                continue
            name = merge_entity(rec.get('entity'))
            etype = rec.get('type') or ''
            if name:
                by_doc[rec['file']].append((name, etype))
    entity_types = {}
    entity_docs = collections.defaultdict(list)
    for doc, ents in by_doc.items():
        for name, etype in ents:
            entity_types.setdefault(name, set()).add(etype)
            if doc not in entity_docs[name]:
                entity_docs[name].append(doc)
    entity_docs = {n: d for n, d in entity_docs.items() if len(d) >= 2}
    # edges: co-occurrence across docs (min 2 shared docs)
    edge_count = collections.Counter()
    edge_docs = collections.defaultdict(list)
    for doc, ents in by_doc.items():
        names = sorted(set(n for n, _ in ents))
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                edge_count[(a, b)] += 1
                if doc not in edge_docs[(a, b)]:
                    edge_docs[(a, b)].append(doc)
    edges = [{'a': a, 'b': b, 'weight': edge_count[(a, b)], 'docs': edge_docs[(a, b)]}
             for (a, b) in edge_count if edge_count[(a, b)] >= 2]
    edges.sort(key=lambda e: -e['weight'])
    nodes = [{'name': n, 'type': sorted(entity_types[n])[0],
              'docs': entity_docs[n], 'doc_count': len(entity_docs[n])} for n in entity_docs]
    nodes.sort(key=lambda n: -n['doc_count'])
    out = {'nodes': nodes, 'edges': edges,
           'model': 'inkling-2-mini',
           'source': 'index/entities_full.jsonl (full-document model-extracted, unverified); excerpt entities for files lacking full-document coverage',
           'generated': __import__('datetime').datetime.utcnow().isoformat() + 'Z'}
    json.dump(out, open('/home/rich/usaid-docs/index/graph.json', 'w'), indent=2)
    print(f'entities (>=2 docs): {len(nodes)}, edges: {len(edges)}')
    print('top nodes:')
    for n in nodes[:15]:
        print(f'  {n["name"]}  ({n["type"]})  {n["doc_count"]} docs')
    print('top edges:')
    for e in edges[:10]:
        print(f'  {e["a"]} <-> {e["b"]}  weight={e["weight"]} docs={len(e["docs"])}')

def entity_query(name_substr, limit=20):
    """Show entity node + its top co-occurring entities."""
    import collections
    full_entities_path = Path('/home/rich/usaid-docs/index/entities_full.jsonl')
    excerpt_entities_path = Path('/home/rich/usaid-docs/index/entities.jsonl')
    full_files = set()
    if full_entities_path.exists():
        for line in full_entities_path.read_text().splitlines():
            try:
                full_files.add(json.loads(line)['file'])
            except Exception:
                pass
    by_doc = collections.defaultdict(list)
    if full_entities_path.exists():
        for line in full_entities_path.read_text().splitlines():
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec.get('entity'):
                by_doc[rec['file']].append(merge_entity(rec['entity']))
    if excerpt_entities_path.exists():
        for line in excerpt_entities_path.read_text().splitlines():
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec['file'] in full_files:
                continue
            if rec.get('entity'):
                by_doc[rec['file']].append(merge_entity(rec['entity']))
    target = None
    for doc, ents in by_doc.items():
        for e in ents:
            if name_substr.lower() in e:
                target = e
                break
        if target:
            break
    if not target:
        print('entity not found:', name_substr)
        return
    docs = [d for d, ents in by_doc.items() if target in ents]
    print(f'entity: {target}  docs={len(docs)}')
    co = collections.Counter()
    for doc in docs:
        for e in set(by_doc[doc]):
            if e != target:
                co[e] += 1
    print('top co-occurring:')
    for e, c in co.most_common(limit):
        print(f'  {e}  x{c}')
    print('docs:')
    for d in docs[:30]:
        print(f'  {d}')
    print(f'  ({len(docs)} total)')

if __name__ == '__main__':
    main()
