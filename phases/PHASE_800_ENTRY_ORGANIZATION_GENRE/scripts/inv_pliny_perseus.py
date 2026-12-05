"""PHASE_800 inventory: Pliny NH (Perseus Mayhoff TEI) books 20-27, chapters as candidate per-plant entries.

Regex-based stripping only (no XML parser / DTD processing). Run with python -I.
Usage: python -I inv_pliny_perseus.py PATH_TO_XML [--write OUT_TXT]
"""
import re
import statistics
import sys

W = re.compile(r"[^\W\d_]+", re.UNICODE)
path = sys.argv[1]
out = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
x = open(path, encoding='utf-8').read()
x = re.sub(r"<note\b[^>]*/>", " ", x)
# notes are not nested in Perseus TEI as a rule; strip non-greedy
x = re.sub(r"<note\b.*?</note>", " ", x, flags=re.S)
books = list(re.finditer(r'<div type="textpart" subtype="book" n="(\d+)"', x))
lines_out = []
for bi, b in enumerate(books):
    n = int(b.group(1))
    e = books[bi + 1].start() if bi + 1 < len(books) else len(x)
    if not 20 <= n <= 27:
        continue
    body = x[b.start():e]
    chs = list(re.finditer(r'<div type="textpart" subtype="chapter" n="([^"]+)"', body))
    sizes, secs, opens = [], [], []
    for ci, c in enumerate(chs):
        ce = chs[ci + 1].start() if ci + 1 < len(chs) else len(body)
        seg = body[c.start():ce]
        nsec = len(re.findall(r'<milestone unit="section"', seg))
        txt = re.sub(r"<[^>]+>", " ", seg)
        toks = W.findall(txt)
        sizes.append(len(toks))
        secs.append(nsec)
        opens.append(' '.join(toks[:14]))
        lines_out.append(f"### BOOK {n} CHAPTER {c.group(1)}")
        lines_out.append(' '.join(txt.split()))
    print(f"book {n}: chapters={len(chs)} tokens={sum(sizes)} median_tok/chapter={statistics.median(sizes)} "
          f"q={statistics.quantiles(sizes, n=4)} sections/chapter median={statistics.median(secs)} share>=2 sections={sum(1 for s in secs if s >= 2) / len(secs):.2f}")
    for i in (1, 2, len(chs) // 2):
        print(f"    ch{chs[i].group(1)}: {opens[i]}")
if out:
    open(out, 'w', encoding='utf-8').write('\n'.join(lines_out) + '\n')
    print('wrote', out)
