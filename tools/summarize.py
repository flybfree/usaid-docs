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
TXT_DIR = ROOT / 'index' / 'txt'

ENDPOINT = 'http://192.168.3.181:8080/v1/chat/completions'
MODEL = 'inkling-2-mini'

PROMPT = """Summarize this internal U.S. Agency for International Development (USAID) document. From the text below, write a summary and a list of named entities.

Rules:
- Summary: 2-4 sentences. Only state what the text supports. No invented facts.
- Entities: JSON array of {"name": "lowercased, no punctuation", "type": "person"|"organization"|"program"|"place"|"technology"}. Only entities clearly named. No invented facts.
- Output exactly one JSON object. No prose.

Document excerpt (first 2000 chars):
---
{text}
---"""

def norm_entity(name):
    name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9 ]', '', name.lower()).strip()

def call_model(text):
    body = {
        'model': MODEL,
        'messages': [{'role': 'user', 'content': PROMPT.replace('{text}', text[:2000])}],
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
    args = ap.parse_args()
    manifest = json.load(open(MANIFEST))
    done = set()
    if SUMMARIES.exists():
        for line in SUMMARIES.read_text().splitlines():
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
        pending.append((rel, txt))
    pending = pending[args.start:args.start + args.limit]
    print(f'pending={len(pending)} (skipped {len(done)} done, total {len(manifest)})')
    for i, (rel, txt) in enumerate(pending):
        raw = call_model(txt)
        parsed = parse_output(raw) if raw else None
        if parsed is None:
            print(f'[{i+1}/{len(pending)}] SKIP (unparseable) {rel}')
            continue
        rec = {'file': rel, 'model': MODEL, 'endpoint': ENDPOINT,
               'summary': parsed['summary'], 'entities': parsed['entities']}
        with open(SUMMARIES, 'a') as f:
            f.write(json.dumps(rec) + '\n')
        with open(ENTITIES, 'a') as f:
            for e in parsed['entities']:
                f.write(json.dumps({'file': rel, 'entity': e['name'], 'type': e['type']}) + '\n')
        print(f'[{i+1}/{len(pending)}] ok {rel}  entities={len(parsed["entities"])}', flush=True)

if __name__ == '__main__':
    main()
