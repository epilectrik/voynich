# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Thomas Elyot, The Castel of Helthe (1539), EEBO-TCP A21293.

Spec v2 (CORPUS_SPEC.md). Run: python -I build_elyot_castel_1539.py
- Input is untrusted data: parsed with xml.etree only after checking that it declares no DOCTYPE/ENTITY.
- Entry = chapter (TEI div type=chapter, in the four div type=book; book 1 chapters sit inside div type=section).
  group = "book1".."book4". heading_label = the trailing "Cap. n." words; heading = the title words.
  Book 1 chapters without a head get heading "" (basis none).
- Sub-entry = paragraph-level block (p or list); a per-food part (div type=part/subpart, e.g. "Of Gourdes") has its
  head text prefixed to its first block, so a one-paragraph part is one sub-entry.
- Removed: teiHeader, title page, dedication, alphabetical table (index), book 1 opening outline and the
  introductory paragraph of the 'seconde Table' section (not chapters), book heads, the urine table (TEI table),
  colophon, notes, figures, gaps, page breaks.
No PHASE_800 feature is computed here.
"""
import json
import os
import re
import unicodedata
import xml.etree.ElementTree as ET

NS = '{http://www.tei-c.org/ns/1.0}'
JOIN = '\x01'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
RAW = os.path.join(ROOT, 'external', 'phase800_corpora', 'elyot_castel_1539', 'A21293.xml')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'elyot_castel_1539.json')

SKIP = {'note', 'figure', 'fw', 'gap', 'desc', 'figDesc', 'ex', 'table', 'trailer'}
BLOCK = {'p', 'lg', 'list', 'q', 'closer', 'opener', 'quote', 'epigraph'}
SPACED = {'l', 'item', 'label', 'cell', 'row', 'head', 'list', 'lg', 'p', 'q'}
GMAP = {'char:abque': 'q', 'char:abquam': 'q', 'char:abrum': 'r'}


def load(path):
    raw = open(path, encoding='utf-8').read()
    if '<!DOCTYPE' in raw or '<!ENTITY' in raw:
        raise SystemExit('refusing: DOCTYPE or ENTITY declared')
    return ET.fromstring(raw)


def tag(e):
    return e.tag.replace(NS, '') if isinstance(e.tag, str) else ''


def _emit(e, out):
    t = tag(e)
    if t in SKIP:
        pass
    elif t == 'g':
        r = e.get('ref', '')
        if r in ('char:EOLhyphen', 'char:EOLunhyphen'):
            out.append(JOIN)
        elif r == 'char:cmbAbbrStroke':
            pass
        elif r in GMAP:
            out.append(GMAP[r])
        else:
            out.append(''.join(e.itertext()))
    elif t in ('pb', 'lb', 'cb', 'milestone'):
        pass
    elif t in ('expan', 'am'):
        sub = []
        sub.append(e.text or '')
        for c in e:
            _emit(c, sub)
        out.append(re.sub(r'\s+', '', ''.join(sub)))
    else:
        out.append(e.text or '')
        for c in e:
            _emit(c, out)
        if t in SPACED:
            out.append(' ')
    out.append(e.tail or '')


def flat(e):
    out = [e.text or '']
    for c in e:
        _emit(c, out)
    return clean(''.join(out))


def clean(s):
    s = re.sub(r'\s*' + JOIN + r'\s*', '', s)
    s = s.replace(chr(0x17f), 's').replace(chr(0x304), '').replace(chr(0x303), '').replace(chr(0x2022), '')  # U+2022: TCP placeholder for an illegible letter
    s = unicodedata.normalize('NFC', s)
    return re.sub(r'\s+', ' ', s).strip()


# "Cap. 2.", "Capit. 3.", "Capitu. 5.", "Ca. ix.", "Cap viii.", "Capitulo primo.", and "Cp. xxvi." (letter illegible)
LABEL = re.compile(r'(?:^|\s)(C(?:a(?:p(?:i(?:t(?:u(?:lo)?)?)?)?)?|p)\.?(?:\s*(?:[ivxlc]+|\d+|primo)\.?)?)\s*$')


def split_head(h):
    h = re.sub(r'^[¶\s]+', '', h).strip()
    m = LABEL.search(h)
    if not m:
        return '', h
    return m.group(1).strip(), h[:m.start(1)].strip()


def blocks(div, subs, prefix=None):
    """Append paragraph-level blocks of div to subs; a part head is prefixed to the part's first block."""
    pending = prefix
    for c in div:
        t = tag(c)
        if t == 'head' or t in ('pb', 'note', 'figure', 'gap', 'fw', 'table'):
            continue
        if t == 'div':
            h = c.find(NS + 'head')
            blocks(c, subs, flat(h) if h is not None else None)
            continue
        if t in BLOCK:
            txt = flat(c)
            if not txt:
                continue
            if pending:
                txt = pending + ' ' + txt
                pending = None
            subs.append(txt)
        else:
            raise SystemExit('unexpected element in chapter: ' + t)
    if pending:
        subs.append(pending)


def main():
    root = load(RAW)
    body = root.find('.//' + NS + 'body')
    books = [d for d in body if tag(d) == 'div' and d.get('type') == 'book']
    assert len(books) == 4
    chapters = []
    for b in books:
        for c in b:
            if tag(c) == 'div' and c.get('type') == 'chapter':
                chapters.append((b.get('n'), c))
            elif tag(c) == 'div' and c.get('type') == 'section':
                for cc in c:
                    if tag(cc) == 'div' and cc.get('type') == 'chapter':
                        chapters.append((b.get('n'), cc))
    entries = []
    epilogue = None
    for bn, ch in chapters:
        head = ch.find(NS + 'head')
        if head is not None:
            lab, title = split_head(flat(head))
        else:
            lab, title = '', ''
        subs = []
        blocks(ch, subs)
        if ch is chapters[-1][1] and re.match(r'^¶?\s*THVS make I an ende', subs[-1]):
            epilogue = subs.pop()   # the author's closing address, encoded inside the last chapter
        entries.append({'id': 'e%04d' % (len(entries) + 1), 'heading': title, 'heading_label': lab,
                        'heading_verse': '', 'group': 'book' + bn,
                        'heading_basis': 'original' if title else 'none',
                        'break_attested': True, 'subentries': subs})
    meta = {
        'work_id': 'elyot_castel_1539', 'family_id': 'elyot_castel_1539',
        'title': 'The Castel of Helthe', 'author': 'Thomas Elyot',
        'language': 'en', 'date': '1539', 'genre': 'REGIMEN', 'subtype': 'regimen',
        'genre_basis': 'catalogue subject: regimen of health (things natural and not natural, foods, '
                       'evacuations, passions, diets, signs of sickness)',
        'source': 'external/phase800_corpora/elyot_castel_1539/A21293.xml  (EEBO-TCP A21293; STC 7642.7; '
                  'London, Thomas Berthelet, 1539)',
        'licence_class': 'open', 'entry_level': 'chapter', 'break_basis': 'printer',
        'subentry_basis': 'printer',
        'entries': entries,
        'removed': 'TEI header; title page; dedication to Thomas Cromwell; the alphabetical table (index) with its '
                   'trailer; book 1 opening outline (6 paragraphs of synoptic lists: things natural, not natural, '
                   'against nature) and the one-paragraph introduction of the "seconde Table" section (neither is a '
                   'chapter); book and section heads; the braced urine table in book 4 ch. viii (TEI table); the '
                   'author\'s closing address to the reader encoded inside the last chapter; colophon; 112 marginal '
                   'notes (source references); 234 <gap> markers; page breaks. Abbreviation strokes dropped, base '
                   'letters kept (expand nothing); long s -> s; EOL hyphen and unhyphenated line-end splits joined; '
                   'superscripts and decorated initials rejoined.',
        'notes': 'break check (chapter): 20/20 correct, seed 800 (each sampled start compared with the raw TEI; the 2 '
                 'sampled headless book-1 chapters start at a section head or a pilcrow-marked first item). Edge '
                 'residue: validator lists read; none found (entry-final "chapiter"/"Tables" are the author\'s cross-'
                 'references). group = book1..book4 (books are not entries). heading_label = the printed "Cap. n." '
                 'words, kept as printed: book 3 prints two "Cap. vi."; book 2 ch. 21 (ale, biere, cyder) has no '
                 'label; "Capi 18." and "Cp. xxvi." have an illegible letter. BOOK 1 CAVEAT (e0001-e0009, group '
                 'book1): the author calls book 1 "tables" - it is set as synoptic outlines; TCP encodes it as '
                 'paragraphs and lists, and its 9 chapter divs are kept as entries with list items run together as '
                 'text; 3 of them have no printed head (heading "", basis none). Run a sensitivity without group '
                 'book1. Lists elsewhere (food catalogues in book 2/3) are kept as text. Sub-entries: chapter-level '
                 'paragraphs/lists; per-food parts (TEI part/subpart, "Of Gourdes", "Capons, Hennes") have their '
                 'rubric at the start of the part\'s first paragraph. Gaps: mostly single illegible letters, dropped, '
                 'so some words lack a letter ("humors", "bsolutely"); a few illegible words/spans lost. Family: own '
                 'work (family_id = work_id); a compilation from Galen and others, no shared text with the other '
                 'REGIMEN works found.',
    }
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    print('wrote', OUT, len(entries), 'entries')


if __name__ == '__main__':
    main()
