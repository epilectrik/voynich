"""PHASE_800 inventory: read selected Gaskell & Bowern 'meaningful' texts from the zip (no extraction to disk).

Usage: python -I inv_gb_zip.py list
       python -I inv_gb_zip.py head NAME_SUBSTRING [nchars]
       python -I inv_gb_zip.py slice NAME_SUBSTRING start_char nchars
       python -I inv_gb_zip.py stats NAME_SUBSTRING          (chars, lines, blank-line blocks, word tokens, line-length profile)
       python -I inv_gb_zip.py grep NAME_SUBSTRING REGEX [max]
"""
import re
import statistics
import sys
import zipfile

ZIP = 'external/gaskell-bowern/data/meaningful.zip'
W = re.compile(r"[^\W\d_]+", re.UNICODE)


def get(z, sub):
    names = [n for n in z.namelist() if sub.lower() in n.lower()]
    if len(names) != 1:
        print('MATCHES:', names)
        sys.exit(1)
    b = z.read(names[0])
    for enc in ('utf-8', 'utf-16', 'cp1252', 'latin-1'):
        try:
            return names[0], b.decode(enc), enc
        except UnicodeDecodeError:
            continue


def main():
    z = zipfile.ZipFile(ZIP)
    cmd = sys.argv[1]
    if cmd == 'list':
        for i in z.infolist():
            print(f"{i.file_size:>10}  {i.filename}")
        return
    name, t, enc = get(z, sys.argv[2])
    if cmd == 'head':
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
        print(f"== {name} ({enc}) ==")
        print(t[:n])
    elif cmd == 'slice':
        s, n = int(sys.argv[3]), int(sys.argv[4])
        print(t[s:s + n])
    elif cmd == 'stats':
        lines = t.splitlines()
        nonblank = [l for l in lines if l.strip()]
        blocks = [b for b in re.split(r"\n\s*\n", t) if b.strip()]
        lens = [len(l) for l in nonblank]
        print(f"== {name} ({enc}) chars={len(t)} lines={len(lines)} nonblank={len(nonblank)} blank-line blocks={len(blocks)} tokens={len(W.findall(t))}")
        print('line length median', statistics.median(lens) if lens else None, 'max', max(lens) if lens else None)
        bl = [len(W.findall(b)) for b in blocks]
        if bl:
            print('tokens per blank-line block: median', statistics.median(bl), 'quartiles', statistics.quantiles(bl, n=4) if len(bl) > 3 else None)
        ln = [len(W.findall(l)) for l in nonblank]
        print('tokens per nonblank line: median', statistics.median(ln) if ln else None)
    elif cmd == 'grep':
        rx = re.compile(sys.argv[3], re.M)
        mx = int(sys.argv[4]) if len(sys.argv) > 4 else 40
        ms = list(rx.finditer(t))
        print(f"{len(ms)} matches")
        for m in ms[:mx]:
            s = max(0, m.start() - 40)
            print(m.start(), repr(t[s:m.end() + 80]))


if __name__ == '__main__':
    main()
