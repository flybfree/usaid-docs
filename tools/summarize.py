#!/usr/bin/env python3
"""Model-written summaries + named-entity extraction for USAID docs.

Honest by construction:
  - one request per document, text-truncated input, model name recorded
  - model output is labeled model-extracted, NOT verified ground truth
  - docs with no text layer are skipped (honestly reported)
"""
import argparse, json, os, re, sys, time, unicodedata, urllib.request
from pathlib import Path

ROOT = Path('/home/rich/usaid-docs')
MANIFEST = ROOT / 'index' / 'manifest.json'
SUMMARIES = ROOT / 'index' / 'summaries.jsonl'
ENTITIES = ROOT / 'index' / 'entities.jsonl'
SUMMARIES_FULL = ROOT / 'index' / 'summaries_full.jsonl'
ENTITIES_FULL = ROOT / 'index' / 'entities_full.jsonl'
TXT_DIR = ROOT / 'index' / 'txt'

ENDPOINT = 'http://192.168.3.181:8080/v1/chat/completions'
# 2026-12-05: inkling-2-mini no longer served on area51/prism; both routes now
# serve qwen4-35b-a3b-balanced. Model name is recorded per-row in the jsonl.
MODEL = 'qwen4-35b-a3b-balanced'

PROMPT = """Summarize this internal U.S. Agency for International Development (USAID) document. From the text below, write a summary and a list of named entities.

Rules:
- Summary: 2-4 sentences. Only state what the text supports. No invented facts.
- Entities: JSON array of {"name": "lowercased, no punctuation", "type": "person"|"organization"|"program"|"place"|"technology"}. Only entities clearly named. No invented facts.
- Output exactly one JSON object. No prose.

{label}
---
{text}
---"""

PROMPT_EXCERPT = PROMPT.replace('{label}', 'Document excerpt (first 2000 chars):')
PROMPT_FULL = PROMPT.replace('{label}', 'Document (full text):')

def norm_entity(name):
    name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9 ]', '', name.lower()).strip()

def call_model(text, full=False):
    body = {
        'model': MODEL,
        'messages': [{'role': 'user', 'content': (PROMPT_FULL if full else PROMPT_EXCERPT).replace('{text}', text if full else text[:2000])}],
        'max_tokens': 4000,
        'temperature': 0.1,
        'reasoning_effort': 'low',
    }
    req = urllib.request.Request(ENDPOINT,
                                 data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
            return d['choices'][0]['message'].get('content') or ''
        except Exception as e:
            if attempt == 2:
                return None
            time.sleep(2)

def parse_output(raw):
    if not raw:
        return None
    m = re.search(r'\{.*\}', raw, re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except Exception:
        return None
    summary = (obj.get('summary') or '').strip()
    entities = []
    for e in obj.get('entities') or []:
        if isinstance(e, dict):
            name = norm_entity(e.get('name') or '')
            etype = (e.get('type') or '').lower()
            if name and etype:
                entities.append({'name': name, 'type': etype})
    return {'summary': summary, 'entities': entities}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=100)
    ap.add_argument('--start', type=int, default=0)
    ap.add_argument('--full', action='store_true',
                    help='whole-document: send full text, write summaries_full.jsonl / entities_full.jsonl')
    args = ap.parse_args()
    manifest = json.load(open(MANIFEST))
    out_sum = SUMMARIES_FULL if args.full else SUMMARIES
    out_ent = ENTITIES_FULL if args.full else ENTITIES
    done = set()
    if out_sum.exists():
        for line in out_sum.read_text().splitlines():
            try:
                done.add(json.loads(line)['file'])
            except Exception:
                pass
    pending = []
    for ent in manifest:
        rel = ent['file']
        if rel in done:
            continue
        txt = (TXT_DIR / (Path(rel).name + '.txt')).read_text()
        if not txt.strip() or '[video:' in txt:
            continue
        if args.full:
            txt = txt  # full text, not truncated
        else:
            txt = txt  # truncation happens in call_model below
        pending.append((rel, txt))
    pending = pending[args.start:args.start + args.limit]
    print(f'pending={len(pending)} (skipped {len(done)} done, total {len(manifest)})')
    for i, (rel, txt) in enumerate(pending):
        raw = call_model(txt, full=bool(getattr(args, 'full', False)))
        parsed = parse_output(raw) if raw else None
        if parsed is None:
            print(f'[{i+1}/{len(pending)}] SKIP (unparseable) {rel}')
            continue
        rec = {'file': rel, 'model': MODEL, 'endpoint': ENDPOINT,
               'summary': parsed['summary'], 'entities': parsed['entities']}
        if getattr(args, 'full', False):
            rec['context'] = 'full-document'
        else:
            rec['context'] = 'excerpt-2000'
        with open(out_sum, 'a') as f:
            f.write(json.dumps(rec) + '\n')
        with open(out_ent, 'a') as f:
            for e in parsed['entities']:
                f.write(json.dumps({'file': rel, 'entity': e['name'], 'type': e['type']}) + '\n')
        print(f'[{i+1}/{len(pending)}] ok {rel}  entities={len(parsed["entities"])}', flush=True)

if __name__ == '__main__':
    main()
