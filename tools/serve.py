#!/usr/bin/env python3
"""Static file server with HTTP Range support (needed for <video> seeking).

Usage: python3 tools/serve.py [--directory DIR] [--bind HOST] [--port N]
"""
import argparse, functools, mimetypes, os
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

class RangeHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        rel = self.path.split('?')[0].split('#')[0].lstrip('/')
        if rel == '':
            rel = 'index.html'
        base = Path(self.directory).resolve()
        docs_real = (base / 'docs').resolve()
        resolved = (base / rel).resolve()
        try:
            ok = resolved.is_relative_to(base) or (docs_real != base and resolved.is_relative_to(docs_real))
        except Exception:
            ok = False
        if not ok:
            self.send_error(404)
            return
        path = resolved
        if not path.is_file():
            self.send_error(404)
            return
        size = path.stat().st_size
        ctype = mimetypes.guess_type(str(path))[0] or 'application/octet-stream'
        rng = self.headers.get('Range')
        if rng:
            try:
                unit, spec = rng.split('=', 1)
                if unit.strip() != 'bytes':
                    raise ValueError('unsupported range unit')
                a, b = spec.split('-', 1)
                a = int(a) if a else 0
                b = int(b) if b else size - 1
                b = min(b, size - 1)
                if a > b:
                    raise ValueError('bad range')
            except Exception:
                self.send_error(416)
                return
            length = b - a + 1
            self.send_response(206)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Range', f'bytes {a}-{b}/{size}')
            self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Content-Length', str(length))
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            with open(path, 'rb') as f:
                f.seek(a)
                remaining = length
                while remaining > 0:
                    chunk = f.read(min(1 << 20, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
            return
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(size))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        with open(path, 'rb') as f:
            while chunk := f.read(1 << 20):
                self.wfile.write(chunk)

    def log_message(self, format, *args):
        pass

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--directory', default='web')
    ap.add_argument('--bind', default='0.0.0.0')
    ap.add_argument('--port', type=int, default=8080)
    args = ap.parse_args()
    directory = os.path.abspath(args.directory)
    handler = functools.partial(RangeHandler, directory=directory)
    server = ThreadingHTTPServer((args.bind, args.port), handler)
    print(f'serving {directory} on {args.bind}:{args.port}')
    server.serve_forever()

if __name__ == '__main__':
    main()
