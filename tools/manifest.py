#!/usr/bin/env python3
"""Build index/manifest.json from files on disk.

Honest by construction: values derived from disk, labeled as such.
"""
import hashlib, json, os
from pathlib import Path

ROOT = Path('/home/rich/usaid-docs')
DOCS = ROOT / 'docs'
OUT = ROOT / 'index'

CTYPE = {'.pdf': 'application/pdf',
         '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
         '.mp4': 'video/mp4'}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    rows = []
    for f in sorted(DOCS.iterdir()):
        if not f.is_file():
            continue
        ext = f.suffix.lower()
        rows.append({
            'path': f'docs/{f.name}',
            'file': f'docs/{f.name}',
            'fname': f.name,
            'ext': ext.lstrip('.'),
            'bytes': f.stat().st_size,
            'sha256': sha256_file(f),
            'ctype': CTYPE.get(ext, 'application/octet-stream'),
            # derived from disk, not the downloader's return value
            'status': 'present',
        })
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / 'manifest.json', 'w') as f:
        json.dump(rows, f, indent=2)
    print(f'manifest: {len(rows)} files')
    pdf = sum(1 for r in rows if r['ext'] == 'pdf')
    mp4 = sum(1 for r in rows if r['ext'] == 'mp4')
    xlsx = sum(1 for r in rows if r['ext'] == 'xlsx')
    print(f'pdf={pdf} mp4={mp4} xlsx={xlsx}')

if __name__ == '__main__':
    main()
