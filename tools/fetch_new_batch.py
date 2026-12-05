#!/usr/bin/env python3
"""Fetch + place any usaid.gov files the mirror doesn't have yet.

Discovery: latest Wayback snapshot of the usaid.gov homepage listing
(the live site is Cloudflare-gated; see README "Re-crawl").
Fetch strategy (proven 2026-12-05 for batch 2):
  1. If the listing links a batch zip (/downloads/usaid-files-batch-N.zip)
     and Wayback captured it, download the zip via the id_ raw route.
  2. For anything the zip doesn't cover, fetch the per-file /files/ capture
     (closest Wayback snapshot via the available API).
Verification before anything is placed: zip magic + member %PDF check, or
per-file %PDF check; names must come from the listing. Nothing is ever
fabricated — un-archived files are reported and skipped.
After placement: rebuild manifest (tools/manifest.py) + FTS index
(tools/index.py build). Downstream steps (OCR, summaries, graph, bundle)
are run by the cron agent per README "Re-crawl".

Exit 0 on success (incl. NOTHING_NEW), 1 on failure.
"""
import gzip, json, os, re, shutil, subprocess, sys, tempfile, time
import urllib.parse, urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from watch_new import ROOT, http_get, latest_homepage_html, listing_files

MANIFEST = ROOT / 'index' / 'manifest.json'
DOCS = ROOT / 'docs'
CDX = 'https://web.archive.org/cdx/search/cdx?url={}&output=json&limit=-5&filter=statuscode:200'


def cdx_latest(original_url):
    """Latest 200-status Wayback capture timestamp for an original URL."""
    q = urllib.parse.quote(original_url, safe='')
    for attempt in range(2):
        try:
            raw = http_get(CDX.format(q), timeout=120)
            rows = json.loads(raw)
            if isinstance(rows, list) and len(rows) > 1:
                return rows[-1][1]  # ts column
            return None
        except Exception:
            if attempt == 0:
                time.sleep(3)
    return None


def wayback_closest(original_url):
    """Closest-snapshot timestamp for an original URL via the available API."""
    q = urllib.parse.quote(original_url, safe='')
    avail = json.loads(http_get(f'https://archive.org/wayback/available?url={q}'))
    snap = (avail.get('archived_snapshots') or {}).get('closest') or {}
    if snap.get('available') and snap.get('timestamp'):
        return snap['timestamp']
    return None


def fetch_to(url, dest, timeout=600):
    data = http_get(url, timeout=timeout)
    Path(dest).write_bytes(data)
    return data


def main():
    local = {e['fname'] for e in json.load(open(MANIFEST))}
    try:
        html, ts = latest_homepage_html()
    except Exception as e:
        print(f'FETCH_FAILED discovery: {type(e).__name__}: {e}')
        return 1
    names = listing_files(html)
    if not names:
        print('FETCH_FAILED empty listing')
        return 1
    new = [n for n in names if n not in local]
    if not new:
        print(f'NOTHING_NEW {len(names)} records / {len(local)} local')
        return 0

    staging = Path(tempfile.mkdtemp(prefix='usaid-fetch-', dir='/home/rich/.hermes/cache/scratch'))
    placed, skipped = [], []
    try:
        # 1. batch zip route
        zips = list(dict.fromkeys(urllib.parse.unquote(m.split('?')[0])
                                  for m in re.findall(r'href="downloads/([^"]+)"', html)))
        for zpath in zips:
            zurl = f'https://www.usaid.gov/{zpath}'
            zts = cdx_latest(zurl) or wayback_closest(zurl)
            if not zts:
                continue
            zfile = staging / Path(zpath).name
            try:
                fetch_to(f'https://web.archive.org/web/{zts}id_/{zurl}', zfile)
            except Exception as e:
                print(f'  zip {zpath}: download failed ({e})')
                continue
            if not zipfile.is_zipfile(zfile):
                print(f'  zip {zpath}: not a valid zip, skipped')
                continue
            with zipfile.ZipFile(zfile) as zf:
                members = [m for m in zf.namelist() if not m.endswith('/')]
                bad = [m for m in members
                       if zf.read(m[:5]).lstrip()[:4] != b'%PDF' and Path(m).suffix.lower() == '.pdf']
                if bad:
                    print(f'  zip {zpath}: {len(bad)} non-PDF members, aborting zip route')
                    continue
                zextract = staging / 'zipx'
                zextract.mkdir(exist_ok=True)
                zf.extractall(zextract)
                znames = {Path(m).name for m in members}
                covered = znames & set(new)
                for n in sorted(covered):
                    src = zextract / n
                    if not src.exists():
                        # zip may nest in subdirs
                        cand = [p for p in zextract.rglob(n) if p.is_file()]
                        if not cand:
                            continue
                        src = cand[0]
                    dst = DOCS / n
                    if dst.exists():
                        skipped.append((n, 'already in docs/'))
                        continue
                    shutil.move(str(src), str(dst))
                    placed.append(n)
                print(f'  zip {zpath}: placed {len(covered & set(placed))} files')

        # 2. per-file fallback for the rest
        still = [n for n in new if n not in placed and n not in {s[0] for s in skipped}]
        for i, n in enumerate(still, 1):
            furl = 'https://www.usaid.gov/files/' + urllib.parse.quote(n)
            fts = wayback_closest(furl) or cdx_latest(furl)
            if not fts:
                skipped.append((n, 'not in Wayback'))
                continue
            dest = staging / n
            try:
                data = fetch_to(f'https://web.archive.org/web/{fts}id_/{furl}', dest)
            except Exception as e:
                skipped.append((n, f'download failed: {str(e)[:60]}'))
                continue
            if Path(n).suffix.lower() == '.pdf' and not data.startswith(b'%PDF'):
                skipped.append((n, 'not a PDF (bad capture)'))
                continue
            dst = DOCS / n
            if dst.exists():
                skipped.append((n, 'already in docs/'))
                continue
            shutil.move(str(dest), str(dst))
            placed.append(n)
            if i % 25 == 0:
                print(f'  per-file: {i}/{len(still)}')

        if not placed:
            print(f'FETCH_FAILED nothing placeable ({len(skipped)} skipped)')
            for n, why in skipped[:20]:
                print(f'  skip {n}: {why}')
            return 1

        # 3. manifest + first index build
        subprocess.run([sys.executable, str(ROOT / 'tools' / 'manifest.py')], check=True,
                       cwd=ROOT, capture_output=True, text=True)
        r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'index.py'), 'build'],
                           check=True, cwd=ROOT, capture_output=True, text=True)
        tail = [l for l in r.stdout.splitlines() if l.startswith('docs=')]
        print(f'INDEX {tail[-1] if tail else "built"}')
        print(f'PLACED {len(placed)} SKIPPED {len(skipped)}')
        for n, why in skipped:
            print(f'  skip {n}: {why}')
        return 0
    finally:
        shutil.rmtree(staging, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())