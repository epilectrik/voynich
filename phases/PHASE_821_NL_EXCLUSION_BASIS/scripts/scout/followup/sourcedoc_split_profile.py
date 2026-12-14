"""PHASE_821 follow-up scouting: line inventory and split screening for assembled TEI with a <sourceDoc>
(Gallicorpora HTR-MSS-15e-Siecle: surface / zone[@type] / zone[line] / line). Counts only.

Usage: python -I sourcedoc_split_profile.py <file.xml> [...]

Main-zone lines (outer zone type containing 'Main') in document order. Same screens as
alto_split_profile.py: hyphen-final lines, lexical unmarked-split candidates within a zone, and a
fragment-start screen (short lowercase line-initial word never seen line-internally).
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

TEI = '{http://www.tei-c.org/ns/1.0}'
HY = ('-', '=', '¬', '⸗')


def norm(w):
    return re.sub(r'[^\w]', '', w.lower())


def blocks_of(path):
    root = ET.parse(path).getroot()
    sd = root.find(f'{TEI}sourceDoc')
    out = []
    zones = Counter()
    for surf in sd.iter(f'{TEI}surface'):
        for z in surf.findall(f'{TEI}zone'):
            lines = []
            for lz in z.findall(f'{TEI}zone'):
                for ln in lz.findall(f'{TEI}line'):
                    t = re.sub(r'\s+', ' ', ''.join(ln.itertext())).strip()
                    lines.append((lz.get('type') or '', t))
            zones[z.get('type') or ''] += len(lines)
            out.append((z.get('type') or '', lines))
    return out, zones


def main(paths):
    for p in paths:
        blocks, zones = blocks_of(p)
        main_b = [[l for l in ls if l[1]] for t, ls in blocks if 'Main' in t]
        inner = Counter()
        for ls in main_b:
            for _, t in ls:
                for w in t.split()[1:-1]:
                    inner[norm(w)] += 1
        n = sum(len(ls) for ls in main_b)
        tok = sum(len(t.split()) for ls in main_b for _, t in ls)
        hy = sum(1 for ls in main_b for _, t in ls if t[-1:] in HY)
        lex, frag, ex, fex = 0, 0, [], []
        for ls in main_b:
            for a, b in zip(ls, ls[1:]):
                wb = b[1].split()[0]
                nb = norm(wb)
                if nb and wb[:1].islower() and inner[nb] == 0 and len(nb) <= 4:
                    frag += 1
                    if len(fex) < 10:
                        fex.append(a[1][-25:] + ' || ' + b[1][:25])
                if a[1][-1:] in HY:
                    continue
                p1, p2 = norm(a[1].split()[-1]), nb
                if p1 and p2 and inner[p1 + p2] >= 2 and (inner[p1] == 0 or inner[p2] == 0):
                    lex += 1
                    if len(ex) < 8:
                        ex.append(f'{a[1].split()[-1]}|{wb}')
        lt = Counter(t for ls in main_b for t, _ in ls)
        print(p)
        print(f'  zones={dict(zones)} line types={dict(lt)}')
        print(f'  main lines={n} tokens={tok} tok/line={tok / max(n, 1):.2f} hyphen-final={hy} ({hy / max(n, 1):.4f}) '
              f'lexical={lex} ({lex / max(n, 1):.4f}) fragment-starts={frag} ({frag / max(n, 1):.4f})')
        print('  lexical ex:', ex)
        for e in fex:
            print('   frag:', e)
        for ls in main_b[:1]:
            for _, t in ls[:6]:
                print('   |', t)


if __name__ == '__main__':
    main(sys.argv[1:])
