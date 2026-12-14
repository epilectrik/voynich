"""PHASE_821 follow-up scouting: per-manuscript line inventory of the 'Faithful Transcriptions' TEI
(Zenodo 5582483; sourceDoc/zone/line/w encoding, abbr/expan choices). Counts only.

Usage: python -I faithful_tei_profile.py <dir_with_one_folder_per_manuscript>

Written layer: <abbr> kept, <expan>, <note> dropped. Lines = <line> elements in zones of type other than
fw (running heads); tokens = <w>. Split screening: lines whose last <w> ends in '-', '=', U+2E17, not-sign;
lexical screen (join of last and next first word recurs line-internally >= 2 times, one part never does).
Also reports a crude Latin share (share of tokens among a small Latin function-word list vs German/Dutch).
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

TEI = '{http://www.tei-c.org/ns/1.0}'
DROP = {TEI + 'expan', TEI + 'note', TEI + 'ex'}
LAT = {'et', 'in', 'est', 'non', 'ad', 'cum', 'quod', 'de', 'ut', 'per', 'qui', 'que', 'sed', 'enim', 'ex', 'eius'}
GER = {'und', 'vnd', 'die', 'der', 'daz', 'das', 'ende', 'ind', 'van', 'von', 'dat', 'ist', 'sy', 'he', 'er', 'mit'}


def wtext(w):
    out = []

    def rec(e):
        if e.tag in DROP:
            return
        if e.text:
            out.append(e.text)
        for c in e:
            rec(c)
            if c.tail:
                out.append(c.tail)
    rec(w)
    return re.sub(r'\s+', '', ''.join(out))


def norm(w):
    return re.sub(r'[^\w]', '', w.lower())


def main(d):
    for ms in sorted(os.listdir(d)):
        p = os.path.join(d, ms)
        if not os.path.isdir(p):
            continue
        lines = []
        for f in sorted(os.listdir(p)):
            if not f.endswith('.xml'):
                continue
            root = ET.parse(os.path.join(p, f)).getroot()
            for zone in root.iter(TEI + 'zone'):
                if zone.get('type') == 'fw':
                    continue
                for ln in zone.findall(TEI + 'line'):
                    ws = [wtext(w) for w in ln.iter(TEI + 'w')]
                    ws = [w for w in ws if w]
                    if ws:
                        lines.append(ws)
        inner = Counter()
        for ws in lines:
            for w in ws[1:-1]:
                inner[norm(w)] += 1
        hy = sum(1 for ws in lines if ws[-1][-1:] in ('-', '=', '⸗', '¬'))
        lex = 0
        ex = []
        for a, b in zip(lines, lines[1:]):
            if a[-1][-1:] in ('-', '=', '⸗', '¬'):
                continue
            p1, p2 = norm(a[-1]), norm(b[0])
            if p1 and p2 and inner[p1 + p2] >= 2 and (inner[p1] == 0 or inner[p2] == 0):
                lex += 1
                if len(ex) < 6:
                    ex.append(f'{a[-1]}|{b[0]}')
        toks = [norm(w) for ws in lines for w in ws]
        lat = sum(1 for t in toks if t in LAT)
        ger = sum(1 for t in toks if t in GER)
        n = max(len(lines), 1)
        print(f'{ms}: lines={len(lines)} tokens={len(toks)} tok/line={len(toks) / n:.2f} hyphen-final={hy} '
              f'({hy / n:.3f}) lexical={lex} ({lex / n:.3f}) latin-fw={lat} germanic-fw={ger} ex={ex}')


if __name__ == '__main__':
    main(sys.argv[1])
