"""PHASE_821 follow-up scouting: line inventory and split screening for ALTO ground-truth pages of one
manuscript (CREMMA / HTRomance / CATMuS-guideline datasets). Counts only.

Usage: python -I alto_split_profile.py <file.xml> [...]

Lines are taken in document order inside each TextBlock. Blocks are grouped by their zone tag
(MainZone, MarginTextZone, ...). For main-zone lines (zone tag containing 'Main', or untagged):
  - tokens = whitespace tokens;
  - hyphen-final lines ('-', '=', not-sign, U+2E17) = scribal split markers (CATMuS: hyphen only if written);
  - lexical screen for unmarked splits between consecutive main-zone lines of the same block: the join of
    the last word and the next line's first word occurs line-internally >= 2 times in the manuscript and one
    of the two parts never does; candidates are printed.
The lexical screen only finds splits whose whole word recurs; it is a lower bound on unmarked splits.
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter


def local(tag):
    return tag.rsplit('}', 1)[-1]


def norm(w):
    return re.sub(r'[^\w]', '', w.lower())


def read(path):
    root = ET.parse(path).getroot()
    tags = {}
    for t in root.iter():
        if local(t.tag) in ('OtherTag', 'LayoutTag'):
            tags[t.get('ID')] = t.get('LABEL')
    blocks = []
    for blk in root.iter():
        if local(blk.tag) != 'TextBlock':
            continue
        btype = ' '.join(tags.get(x, x) for x in (blk.get('TAGREFS') or '').split())
        lines = []
        for ln in blk:
            if local(ln.tag) != 'TextLine':
                continue
            ltype = ' '.join(tags.get(x, x) for x in (ln.get('TAGREFS') or '').split())
            parts = []
            for s in ln:
                if local(s.tag) == 'String':
                    parts.append(s.get('CONTENT') or '')
                elif local(s.tag) == 'SP':
                    parts.append(' ')
            lines.append((ltype, ''.join(parts).strip(), int(float(ln.get('HPOS') or 0))))
        blocks.append((btype, lines))
    return blocks


def main(paths):
    allblocks = []
    zones = Counter()
    for p in paths:
        for btype, lines in read(p):
            allblocks.append((p, btype, lines))
            zones[btype or '(untagged)'] += len(lines)
    main_blocks = [(p, b, [l for l in ls if l[1]]) for p, b, ls in allblocks if (not b) or 'Main' in b]
    inner = Counter()
    for _, _, ls in main_blocks:
        for lt, t, _ in ls:
            ws = t.split()
            for w in ws[1:-1]:
                inner[norm(w)] += 1
    n_lines = sum(len(ls) for _, _, ls in main_blocks)
    n_tok = sum(len(t.split()) for _, _, ls in main_blocks for _, t, _ in ls)
    hy = sum(1 for _, _, ls in main_blocks for _, t, _ in ls if t[-1:] in ('-', '=', '¬', '⸗'))
    ltypes = Counter(lt for _, _, ls in main_blocks for lt, _, _ in ls)
    lex, ex = 0, []
    n_b = 0
    for _, _, ls in main_blocks:
        for a, b in zip(ls, ls[1:]):
            n_b += 1
            if a[1][-1:] in ('-', '=', '¬', '⸗'):
                continue
            wa, wb = a[1].split(), b[1].split()
            if not wa or not wb:
                continue
            p1, p2 = norm(wa[-1]), norm(wb[0])
            if p1 and p2 and inner[p1 + p2] >= 2 and (inner[p1] == 0 or inner[p2] == 0):
                lex += 1
                if len(ex) < 12:
                    ex.append((wa[-1], wb[0], inner[p1 + p2], inner[p1], inner[p2]))
    # fragment-start screen: main-zone lines starting with a lowercase token that never occurs line-internally
    frag = 0
    for _, _, ls in main_blocks:
        for _, t, _ in ls[1:]:
            w = t.split()[0]
            nw = norm(w)
            if nw and w[:1].islower() and inner[nw] == 0 and len(nw) <= 4:
                frag += 1
    print(f'files={len(paths)} zones={dict(zones)}')
    print(f'main-zone lines={n_lines} tokens={n_tok} tok/line={n_tok / max(n_lines, 1):.2f} line types={dict(ltypes)}')
    print(f'hyphen-final lines={hy} ({hy / max(n_lines, 1):.4f})  lexical unmarked-split candidates={lex} '
          f'({lex / max(n_b, 1):.4f} of {n_b} within-block boundaries)  short lowercase never-internal line '
          f'starts={frag} ({frag / max(n_lines, 1):.4f})')
    for e in ex:
        print('   lexical cand: %r | %r join=%d parts=%d,%d' % e)
    for p, b, ls in main_blocks[:2]:
        for lt, t, _ in ls[:8]:
            print('   |', t)


if __name__ == '__main__':
    main(sys.argv[1:])
