import json, os, re, sys
import requests

ws = '/home/rich/.hermes/cache/browser-use/workspace/local-7f981309bc29c03b66e1e475c8a7bbf667389314a0c1c9926961d35fe1ce76e9'
links = [l.strip() for l in open(f'{ws}/file-links.txt') if l.strip()]
jars = {c['name']: c['value'] for c in json.load(open(f'{ws}/cookies.json'))}
base = '/home/rich/usaid-docs/docs'
os.makedirs(base, exist_ok=True)
session = requests.Session()
session.cookies.update(jars)
session.headers['User-Agent'] = 'Mozilla/5.0 (X11; Ubuntu; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36'
manifest = []
for i, url in enumerate(links):
    m = re.search(r'/files/([^/]+)$', url)
    name = m.group(1) if m else f'file-{i:03d}'
    path = os.path.join(base, name)
    try:
        r = session.get(url, timeout=120, stream=True)
        status = r.status_code
        ctype = r.headers.get('Content-Type', '')
        if status == 200 and 'html' not in ctype.lower():
            with open(path, 'wb') as f:
                for chunk in r.iter_content(1 << 16):
                    f.write(chunk)
            manifest.append({'url': url, 'file': f'docs/{name}', 'status': status, 'ctype': ctype, 'bytes': os.path.getsize(path)})
            print(f'[{i+1}/{len(links)}] OK  {name} ({os.path.getsize(path)} bytes)', flush=True)
        else:
            manifest.append({'url': url, 'status': status, 'ctype': ctype, 'error': 'unexpected content type'})
            print(f'[{i+1}/{len(links)}] SKIP status={status} ctype={ctype} {name}', flush=True)
    except Exception as e:
        manifest.append({'url': url, 'status': None, 'error': str(e)})
        print(f'[{i+1}/{len(links)}] FAIL {name}: {e}', flush=True)

os.makedirs('/home/rich/usaid-docs/index', exist_ok=True)
with open('/home/rich/usaid-docs/index/manifest.json', 'w') as f:
    json.dump(manifest, f, indent=2)
print('done.', len(manifest), 'entries')
