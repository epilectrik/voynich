"""Extract text from a PDF and print paragraphs matching keywords (with page numbers).

Usage: python -I pdf_grep.py <file.pdf> <regex> [context_chars]
Scouting only (PHASE_821): reads documentation PDFs. Uses pypdf (text extraction only).
"""
import re
import sys

from pypdf import PdfReader


def main(path, pattern, ctx=400):
    ctx = int(ctx)
    rd = PdfReader(path)
    rx = re.compile(pattern, re.I)
    for i, pg in enumerate(rd.pages, 1):
        try:
            txt = pg.extract_text() or ''
        except Exception as exc:  # noqa: BLE001 - scouting tool, report and continue
            print(f'[page {i}: extraction failed: {exc}]')
            continue
        txt = re.sub(r'\s+', ' ', txt)
        last = -10 ** 9
        for m in rx.finditer(txt):
            if m.start() < last + ctx:
                continue
            last = m.start()
            a, b = max(0, m.start() - ctx), min(len(txt), m.end() + ctx)
            print(f'--- p.{i}: ...{txt[a:b]}...')


if __name__ == '__main__':
    main(*sys.argv[1:4])
