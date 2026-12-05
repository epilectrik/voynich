# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Tilemann Elhen von Wolfhagen, Limburger Chronik (MGH Dt. Chron. 4,1, ed. A. Wyss 1883;
openMGH TEI, CC BY 4.0).

Usage: python -I build_limburger_chronik.py <bsb00000777.zip> <out.json>

Regex-only TEI reading (no XML parser, no DTD). Main chronicle only (the edition's appendices 1-4 and charters cut).
Entry = the chronicle's dated item as numbered by the editor (1-209; 204 of them open with the author's 'Item').
Sub-entries = the author's further 'Item' parts inside a numbered item (sentence-initial 'Item'; mostly list points:
clothing fashions, questions, songs, heresies). The opening 'Item' of an entry goes to heading_label; the opening
'Item' of a further part is dropped (the part boundary records it). Editor's number kept in 'number_editor'.
"""
import html
import json
import re
import sys
import zipfile

ITEM_SPLIT = re.compile(r'(?<=[.!?:;\'"])\s+(?=Item\b)')
PARA = re.compile(r'^\s*(\d{1,3})\.\s+', re.M)


def load(zpath):
    z = zipfile.ZipFile(zpath)
    t = z.read(z.namelist()[0]).decode('utf-8')
    b = t[t.index('<body>'):t.index('</body>')]
    a = b.index('<div n="Limb. Chron." type="work">')
    e = b.index('<div n="Limb. Chron. App. 1" type="work">')
    b = b[a:e]
    pairs = list(re.finditer(r'<w\s+lemma="[^"]*"\s+xml:id="(w\d+)"\s+corresp="#(w\d+)\s+#(w\d+)">(.*?)</w>', b, re.S))
    byid = {m.group(1): m for m in pairs}
    rep, joined, orphan = [], 0, 0
    for m in pairs:
        wid, a_, c = m.group(1), m.group(2), m.group(3)
        if wid != a_:
            continue
        first = re.sub(r'<[^>]+>', '', m.group(4))
        if c in byid:
            second = re.sub(r'<[^>]+>', '', byid[c].group(4))
            rep.append((m.start(), m.end(), re.sub(r'[-¬]$', '', first) + second))
            rep.append((byid[c].start(), byid[c].end(), '\x02'))
            joined += 1
        else:
            rep.append((m.start(), m.end(), first))
            orphan += 1
    for s, e_, x in sorted(rep, reverse=True):
        b = b[:s] + x + b[e_:]
    b = re.sub(r'<pb[^>]*/>', '', b)
    b = re.sub(r'<lb[^>]*/>', '\n', b)
    b = re.sub(r'<[^>]+>', '', b)
    b = html.unescape(b)
    b = re.sub(r'\s*\x02', '', b)
    b = re.sub(r'(\w)-[ \t]*\n\s*(?=\w)', r'\1', b)
    b = b.replace('β', 'ß')                      # Greek beta used for sharp s in the text layer
    return b, joined, orphan


def norm(s):
    s = re.sub(r'\s+', ' ', s).strip()
    return re.sub(r'\s+([,.;:])', r'\1', s)


def main():
    zpath, out = sys.argv[1], sys.argv[2]
    b, joined, orphan = load(zpath)
    ms = list(PARA.finditer(b))
    nums = [int(m.group(1)) for m in ms]
    assert nums == list(range(1, len(nums) + 1)), 'paragraph numbers not consecutive'
    entries = []
    nsub_item = 0
    for i, m in enumerate(ms):
        txt = norm(b[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(b)])
        segs = ITEM_SPLIT.split(txt)
        lab = 'Item' if re.match(r'Item\b', segs[0]) else ''
        subs = [re.sub(r'^Item\b\s*', '', s) for s in segs]
        nsub_item += len(segs) - 1
        entries.append({'id': '', 'heading': '', 'heading_label': lab, 'heading_verse': '', 'group': '',
                        'heading_basis': 'none', 'break_attested': bool(lab), 'subentries': subs,
                        'number_editor': nums[i]})
    for i, e in enumerate(entries):
        e['id'] = f'e{i + 1:04d}'
    natt = sum(e['break_attested'] for e in entries)
    doc = {
        'work_id': 'limburger_chronik',
        'family_id': 'limburger_chronik',
        'title': 'Die Limburger Chronik',
        'author': 'Tilemann Elhen von Wolfhagen',
        'language': 'gmh',
        'date': 'c. 1378-1402 (events 1336-1398)',
        'genre': 'RECORDS',
        'genre_basis': 'town chronicle of dated items (Limburg an der Lahn), each item opened by Item and dated by year or by reference to the previous item',
        'source': 'external/phase800_corpora/limburger_chronik/bsb00000777.zip  (openMGH TEI of MGH Dt. Chron. 4,1, ed. A. Wyss, Hannover 1883; https://data.mgh.de/openmgh/bsb00000777.zip; TEI annotations CC BY 4.0 by MGH and BSB, text believed public domain)',
        'licence_class': 'open',
        'entry_level': 'item',
        'break_basis': 'author',
        'subentry_basis': 'author',
        'entries': entries,
        'removed': ("edition title; the edition's appendices 1-4 (other Limburg chronicle texts and Latin notes, partly "
                    'later) and the charters (Urkunden); edition introduction, footnotes and apparatus (not in the '
                    "openMGH TEI body); the editor's paragraph numbers (kept only in the extra field "
                    "'number_editor'); the word 'Item' that opens an item (kept in heading_label) or a further part "
                    'inside an item (marked by the sub-entry boundary); page and line numbers'),
        'notes': (
            "Entry = the chronicle's dated item, numbered 1-209 by the editor. 204 items open with the author's "
            "'Item' (heading_label 'Item', break_attested true); 5 (nos. 12, 86, 95, 173, 174) open without it "
            "('In diser zit', 'Darnach zuhant'): editor's breaks, break_attested false. Items are dated by year "
            "('da man schreip ... jar', year in words or numerals) or by reference to the item before ('in der "
            "selben zit', 'in dem selben jare'); the source has no year division, so there is no group level and "
            'this is a chronicle of dated items, not one entry per year. Sub-entries: in 29 items the author has '
            "further sentence-initial 'Item' parts (43 in all), mostly list points (clothing fashions, questions "
            'put to the Schoeffen, songs, heresies); the opening Item of these parts was dropped. The validator WARN '
            "on numerals at entry edges is the author's own dating and amounts (e.g. '1300 unde 52 jar', "
            "'9 gulden oder 10'), not residue. The chronicle quotes popular songs and Latin sentences; both kept. "
            "Text: Wyss's critical text (the autograph is lost; the edition rests on later copies), OCR in the "
            'openMGH TEI; Greek beta used for sharp s was normalised to sharp s; a few OCR errors remain '
            "(Gerlaeh, uncle for unde). Largest entry: no. 15 (1349 flagellants with their songs, about 1.1K tokens). "
            'No dependence on another PHASE_800 work known. '
            'break check (item): 20/20 correct, seed 800.'),
    }
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    print('paragraphs', len(ms), 'entries', len(entries), 'item parts', nsub_item, 'attested', natt, 'joined', joined, 'orphans', orphan)


if __name__ == '__main__':
    main()
