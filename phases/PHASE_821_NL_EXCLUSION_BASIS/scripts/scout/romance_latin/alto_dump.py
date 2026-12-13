"""Dump ALTO or PAGE XML text lines in document order, with region/line tags.

Usage: python -I alto_dump.py <file.xml> [<file.xml> ...]
Scouting only (PHASE_821): inspection of transcription conventions. Computes no statistic.
Prints per line: region-type | line-type | text. Then a short summary of line-final characters.
"""
import sys
from collections import Counter
from lxml import etree


def local(tag):
    return tag.rsplit('}', 1)[-1]


def dump_alto(root):
    tags = {}
    for t in root.iter():
        if local(t.tag) == 'OtherTag' or local(t.tag) == 'LayoutTag':
            tags[t.get('ID')] = t.get('LABEL')
    out = []
    for blk in root.iter():
        if local(blk.tag) != 'TextBlock':
            continue
        btype = ' '.join(tags.get(x, x) for x in (blk.get('TAGREFS') or '').split())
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
            txt = ''.join(parts) if parts else ''
            out.append((btype, ltype, txt))
    return out


def dump_page(root):
    out = []
    for reg in root.iter():
        if local(reg.tag) != 'TextRegion':
            continue
        rtype = reg.get('type') or reg.get('custom') or ''
        for ln in reg:
            if local(ln.tag) != 'TextLine':
                continue
            txt = ''
            for te in ln:
                if local(te.tag) == 'TextEquiv':
                    for u in te:
                        if local(u.tag) == 'Unicode':
                            txt = u.text or ''
            out.append((rtype[:30], (ln.get('custom') or '')[:40], txt))
    return out


def main(paths):
    for p in paths:
        root = etree.parse(p, etree.XMLParser(resolve_entities=False, no_network=True)).getroot()
        rows = dump_alto(root) if 'alto' in (root.tag or '').lower() else dump_page(root)
        print('=====', p, len(rows), 'lines')
        ends = Counter()
        for b, l, t in rows:
            print(f'{b[:22]:22s} | {l[:22]:22s} | {t}')
            t2 = t.rstrip()
            if t2:
                ends[t2[-1]] += 1
        print('-- line-final characters:', ends.most_common(12))


if __name__ == '__main__':
    main(sys.argv[1:])
