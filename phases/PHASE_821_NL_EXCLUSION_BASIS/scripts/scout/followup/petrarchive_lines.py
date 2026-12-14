"""PHASE_821 follow-up scouting: manuscript-line inventory of the Petrarchive TEI (Vat. lat. 3195,
github Petrarchive/The-Petrarchive, content/c*.xml). Counts only.

Usage: python -I petrarchive_lines.py <content_dir>

Manuscript line model (from the encoding: Petrarch's 31-line ruled canvas):
  - each <lg type="dblvrs|trplvrs|single"> is one manuscript line (2, 3 or 1 verses on that line);
  - each <l> that is not inside such a group is one manuscript line (sestine, columns);
  - each <lb/>-delimited segment of a <p> is one line; <space> is not a text line.
Written layer: <abbr> and <orig> kept; <expan>, <reg>, <supplied>, <note>, <del> dropped; DOCTYPE entities
expanded by the parser (they wrap abbreviations in <choice><abbr>/<expan>).
Split check: a word could straddle two manuscript lines only if a verse were encoded across two line units;
the script counts <l> elements carrying @part, <lb/> inside <l>, and lines whose last character is '-' / '='.
Files whose name contains '_' (test / alternative files) are skipped.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

TEI = '{http://www.tei-c.org/ns/1.0}'
DROP = {'expan', 'reg', 'supplied', 'note', 'del', 'teiHeader', 'gap'}
GROUPS = {'dblvrs', 'trplvrs', 'single'}


def local(tag):
    return tag.split('}')[-1] if isinstance(tag, str) else ''


def text_of(el):
    out = []

    def rec(e):
        if local(e.tag) in DROP:
            if e.tail:
                out.append(e.tail)
            return
        if e.text:
            out.append(e.text)
        for ch in e:
            rec(ch)
        if e.tail:
            out.append(e.tail)
    if el.text:
        out.append(el.text)
    for ch in el:
        rec(ch)
    return ''.join(out)


def main(d):
    stats = Counter()
    per_group = Counter()
    files = sorted(f for f in os.listdir(d) if re.match(r'c\d{3}[rv].*\.xml$', f) and '_' not in f)
    seen_lines = []
    for f in files:
        try:
            root = ET.parse(os.path.join(d, f)).getroot()
        except ET.ParseError as e:
            print('PARSE ERROR', f, e)
            stats['parse_errors'] += 1
            continue
        body = root.find(f'.//{TEI}body')
        if body is None:
            continue
        stats['files'] += 1

        def walk(e, in_group):
            nm = local(e.tag)
            if nm in DROP:
                return
            if nm == 'lg' and e.get('type') in GROUPS:
                txt = ' '.join(text_of(l) for l in e.iter(f'{TEI}l'))
                seen_lines.append((f, e.get('type'), txt))
                per_group[e.get('type')] += 1
                for l in e.iter(f'{TEI}l'):
                    if l.get('part'):
                        stats['l_with_part'] += 1
                    if l.find(f'.//{TEI}lb') is not None:
                        stats['lb_inside_l'] += 1
                return
            if nm == 'l':
                seen_lines.append((f, 'l_alone', text_of(e)))
                per_group['l_alone'] += 1
                if e.get('part'):
                    stats['l_with_part'] += 1
                if e.find(f'.//{TEI}lb') is not None:
                    stats['lb_inside_l'] += 1
                return
            if nm == 'p':
                segs = [[]]
                # split p at lb
                def prec(x):
                    if local(x.tag) in DROP:
                        if x.tail:
                            segs[-1].append(x.tail)
                        return
                    if local(x.tag) == 'lb':
                        segs.append([])
                    if x.text:
                        segs[-1].append(x.text)
                    for ch in x:
                        prec(ch)
                    if x.tail:
                        segs[-1].append(x.tail)
                if e.text:
                    segs[-1].append(e.text)
                for ch in e:
                    prec(ch)
                for s in segs:
                    seen_lines.append((f, 'p_line', ''.join(s)))
                    per_group['p_line'] += 1
                return
            for ch in e:
                walk(ch, in_group)
        walk(body, False)
    lines = [(f, g, re.sub(r'\s+', ' ', t).strip()) for f, g, t in seen_lines]
    lines = [x for x in lines if x[2]]
    toks = [len(t.split()) for _, _, t in lines]
    hy = sum(1 for _, _, t in lines if t[-1:] in '-=¬')
    print(f'files parsed={stats["files"]} parse_errors={stats["parse_errors"]}')
    print(f'ms lines with text={len(lines)}  by unit={dict(per_group)}')
    print(f'tokens (whitespace, punctuation tokens included)={sum(toks)}  tok/line={sum(toks) / max(len(lines), 1):.2f}')
    word_toks = sum(1 for _, _, t in lines for w in t.split() if re.search(r'\w', w))
    print(f'tokens containing a letter={word_toks}')
    print(f'split evidence: l@part={stats["l_with_part"]} lb inside l={stats["lb_inside_l"]} '
          f'lines ending in hyphen={hy}  -> split rate by encoding={(stats["l_with_part"] + stats["lb_inside_l"] + hy) / max(len(lines), 1):.4f}')
    abbr = sum(1 for _, _, t in lines for w in t.split() if re.search(r'[̄̃̅̇̍̾Ꝑ-ꝟ⁊ⲕāēīōūẽõãĩ]', w))
    print(f'tokens with a visible abbreviation sign (macron/tilde/MUFI)~{abbr}')
    for x in lines[1000:1006]:
        print('   |', x[1], '|', x[2][:120])


if __name__ == '__main__':
    main(sys.argv[1])
