"""Scout-only profile of a zip of Transkribus PAGE XML files (e.g. Herne Middle Dutch, Zenodo
10005366). No statistic of the test is computed.

Usage: python -I pagexml_profile.py <zip> [n_example_lines]
Reads the zip in memory (skips __MACOSX resource forks). Per page: TextRegion types, TextLine
count, line text (TextEquiv/Unicode at line level), tokens per line, lines ending in a hyphen-like
mark, characters that look like abbreviation marks (combining marks, private-use, special
brevigraphs), page reading order. Prints totals and example lines.
"""
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

HYPH = ('-', '=', '¬', '⸗', '‐', '‑', '⸚')


def localname(t):
    return t.rsplit('}', 1)[-1]


def page_lines(xml_bytes):
    root = ET.fromstring(xml_bytes)
    out = []
    regions = Counter()
    for el in root.iter():
        if localname(el.tag) == 'TextRegion':
            custom = el.get('custom', '') or ''
            rtype = el.get('type') or (re.search(r'structure \{type:([^;}]+)', custom) or [None, 'none'])[1]
            regions[rtype] += 1
            for tl in el:
                if localname(tl.tag) != 'TextLine':
                    continue
                txt = None
                for c in tl:
                    if localname(c.tag) == 'TextEquiv':
                        for u in c:
                            if localname(u.tag) == 'Unicode':
                                txt = u.text or ''
                out.append((rtype, txt or ''))
    return out, regions


def main(path, n_ex=12):
    z = zipfile.ZipFile(path)
    names = sorted(n for n in z.namelist() if n.endswith('.xml') and '__MACOSX' not in n)
    all_lines, regions = [], Counter()
    pages = 0
    for n in names:
        lines, reg = page_lines(z.read(n))
        if lines:
            pages += 1
        regions.update(reg)
        all_lines.extend((n, r, t) for r, t in lines)
    toks = [len(t.split()) for _, _, t in all_lines]
    n_lines = len(all_lines)
    print('pages with text:', pages, ' lines:', n_lines, ' tokens:', sum(toks),
          ' mean tok/line:', round(sum(toks) / max(n_lines, 1), 2))
    print('region types:', dict(regions))
    hy = sum(1 for _, _, t in all_lines if t.rstrip().endswith(HYPH))
    print('lines ending in hyphen-like mark:', hy, f'({hy / max(n_lines, 1):.3f})')
    chars = Counter(ch for _, _, t in all_lines for ch in t)
    special = {ch: c for ch, c in chars.items()
               if unicodedata.category(ch) in ('Mn', 'Co', 'So', 'Lm') or ord(ch) > 0x2000}
    top = sorted(special.items(), key=lambda kv: -kv[1])[:20]
    print('special/abbreviation-like chars:',
          [(f'U+{ord(ch):04X}', unicodedata.name(ch, '?')[:28], c) for ch, c in top])
    tok_with_special = sum(1 for _, _, t in all_lines for w in t.split() if any(ch in special for ch in w))
    print('tokens containing such chars:', tok_with_special, f'({tok_with_special / max(sum(toks), 1):.3f})')
    for n, r, t in all_lines[40:40 + n_ex]:
        print(f'   [{n.split("/")[-1][:22]} {r[:10]}] {t[:110]}')


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12)
