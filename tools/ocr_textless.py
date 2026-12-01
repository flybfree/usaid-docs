#!/usr/bin/env python3
"""OCR the textless PDFs (no text layer) into index/txt/<name>.pdf.txt."""
import os, re, subprocess, sys
from pathlib import Path

ROOT = Path('/home/rich/usaid-docs')
TXT = ROOT / 'index' / 'txt'
DOCS = ROOT / 'docs'

def textless_pdfs():
    out = []
    for f in sorted(TXT.glob('*.pdf.txt')):
        txt = f.read_text(errors='replace')
        if len(txt.strip()) < 200:
            out.append(f.name[:-4])
    return out

def ocr_pdf(pdf_name, dpi=200, limit_pages=20):
    pdf = DOCS / pdf_name
    if not pdf.exists():
        print(f'MISSING: {pdf_name}'); return None
    tmp_prefix = '/home/rich/.hermes/cache/scratch/ocr-tmp'
    # page count
    try:
        info = subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True, timeout=60)
        pages_match = re.search(r'Pages:\s*(\d+)', info.stdout)
        pages = int(pages_match.group(1)) if pages_match else 1
    except Exception:
        pages = 1
    pages = min(pages, limit_pages)
    texts = []
    for p in range(1, pages + 1):
        img = f'{tmp_prefix}-{p}.png'
        r = subprocess.run(['pdftoppm', '-png', '-r', str(dpi), '-f', str(p), '-l', str(p), str(pdf), f'{tmp_prefix}-{p}'],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            print(f'  pdftoppm failed p{p}: {r.stderr.strip()[:120]}'); continue
        # find the actual image produced (pdftoppm adds numeric suffix)
        import glob
        imgs = glob.glob(f'{tmp_prefix}-{p}*.png')
        if not imgs:
            print(f'  no image produced p{p}'); continue
        img = imgs[0]
        out = subprocess.run(['tesseract', img, 'stdout', '--dpi', str(dpi)],
                             capture_output=True, text=True, timeout=300)
        texts.append(out.stdout)
        os.remove(img)
    return '\n'.join(texts).strip()

if __name__ == '__main__':
    targets = sys.argv[1:] or textless_pdfs()
    for name in targets:
        print(f'--- {name}')
        text = ocr_pdf(name)
        if text:
            out = TXT / (name + '.txt')
            out.write_text(text)
            print(f'   wrote {out} ({len(text)} chars)')
        else:
            print('   no text produced')
