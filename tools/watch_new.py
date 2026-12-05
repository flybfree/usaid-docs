#!/usr/bin/env python3
"""Monitor gate for the usaid-docs mirror: has usaid.gov added files we lack?

Cheap and read-only — this is the cron *monitor* script, run every tick; the
agent is only woken when the output changes. Uses the latest Wayback snapshot
of the usaid.gov homepage listing (the live site is Cloudflare-gated).

Deterministic output (no timestamps), one of:
  NO_NEW <records> records / <local> local
  NEW_FILES <count> :: <name> ; <name> ; ...   (up to 40 names, then +N more)
  CHECK_FAILED <short reason>
"""
import gzip, json, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path('/home/rich/usaid-docs')
MANIFEST = ROOT / 'index' / 'manifest.json'
HOME = 'https://www.usaid.gov/'

def http_get(url, timeout=90):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def latest_homepage_html():
    """Return (html, snapshot_ts) of the closest Wayback snapshot of the homepage."""
    q = urllib.parse.quote(HOME, safe='')
    avail = json.loads(http_get(f'https://archive.org/wayback/available?url={q}'))
    snap = (avail.get('archived_snapshots') or {}).get('closest') or {}
    if not snap.get('available') or not snap.get('timestamp'):
        raise RuntimeError('no_wayback_snapshot')
    ts = snap['timestamp']
    raw = http_get(f'https://web.archive.org/web/{ts}id_/{HOME}', timeout=150)
    if raw[:2] == b'\x1f\x8b':
        raw = gzip.decompress(raw)
    return raw.decode('utf-8', 'replace'), ts

def listing_files(html):
    """File names linked from the listing page (relative or absolute hrefs)."""
    pats = [r'href="files/([^"]+)"', r'href="https?://www\.usaid\.gov/files/([^"]+)"']
    names = []
    for p in pats:
        names += re.findall(p, html)
    out = []
    for n in names:
        n = urllib.parse.unquote(n.split('?')[0])
        if n not in out:
            out.append(n)
    return out

def main():
    local = {e['fname'] for e in json.load(open(MANIFEST))}
    try:
        html, ts = latest_homepage_html()
    except Exception as e:
        print(f'CHECK_FAILED {type(e).__name__}: {str(e)[:80]}')
        return
    names = listing_files(html)
    if not names:
        print('CHECK_FAILED empty_listing')
        return
    new = [n for n in names if n not in local]
    if not new:
        print(f'NO_NEW {len(names)} records / {len(local)} local')
    else:
        shown = ' ; '.join(new[:40])
        more = f' ; ...+{len(new) - 40} more' if len(new) > 40 else ''
        print(f'NEW_FILES {len(new)} :: {shown}{more}')

if __name__ == '__main__':
    main()