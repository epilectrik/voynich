# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Andrew Boorde, Compendyous Regyment or Dyetary of Helth (1542), EEBO-TCP A10887.

Spec v2 (CORPUS_SPEC.md). Run: python -I build_byrth_mankynde_1540.py
- Input is untrusted data: parsed with xml.etree only after checking that it declares no DOCTYPE/ENTITY.
- Entry = chapter (TEI div type=chapter inside div type=text). heading_label = "The .x. Chapytre" words;
  heading = the remaining title words. Sub-entry = paragraph-level block; a per-food part (div type=part, e.g.
  "Of wyne") has its head text prefixed to its first block, so a one-paragraph part is one sub-entry.
- Removed: teiHeader, title page, preface, table of chapters, illustration, colophon, the text incipit head,
  notes, figures, gaps (illegible letters), page breaks.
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
RAW = os.path.join(ROOT, 'external', 'phase800_corpora', 'byrth_mankynde_1540', 'A10887.xml')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'byrth_mankynde_1540.json')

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




def blocks(div, subs, prefix=None):
    """Append paragraph-level blocks of div to subs; a part head is prefixed to the part's first block."""
    pending = prefix
    for c in div:
        t = tag(c)
        if t == 'head' or t in ('pb', 'note', 'figure', 'gap', 'fw'):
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


LABEL = re.compile(r'\s*(?:¶\s*)?(Cap\s*\.\s*[ivxlc]+\s*\.?)\s*$')
LEAD = re.compile(r'^(THE FYRSTE)\s*¶\s*')   # chapter 1 head opens with the book's ordinal words


def split_head(h):
    lab = []
    h = h.strip()
    m = LEAD.match(h)
    if m:
        lab.append(m.group(1))
        h = h[m.end():]
    h = re.sub(r'^[¶\s]+', '', h)
    m = LABEL.search(h)
    if m:
        lab.append(m.group(1))
        h = h[:m.start()]
    return ' '.join(lab), h.strip()


def main():
    root = load(RAW)
    body = root.find('.//' + NS + 'body')
    books = [d for d in body if tag(d) == 'div' and d.get('type') == 'book']
    assert len(books) == 3
    entries = []
    for b in books:
        for ch in b:
            if tag(ch) != 'div':
                continue
            assert ch.get('type') in ('chapter', 'illness'), ch.get('type')
            lab, title = split_head(flat(ch.find(NS + 'head')))
            subs = []
            blocks(ch, subs)
            entries.append({'id': 'e%04d' % (len(entries) + 1), 'heading': title, 'heading_label': lab,
                            'heading_verse': '', 'group': 'book' + b.get('n'), 'heading_basis': 'original',
                            'break_attested': True, 'subentries': subs})
    meta = {
        'work_id': 'byrth_mankynde_1540', 'family_id': 'roesslin',
        'title': 'The Byrth of Mankynde', 'author': 'Eucharius Roesslin (tr. Richard Jonas)',
        'language': 'en', 'date': '1540', 'genre': 'REGIMEN', 'subtype': 'womens',
        'genre_basis': "catalogue subject: women's medicine and midwifery (birth, labour, care of the newborn, "
                       "children's diseases, conception)",
        'source': 'external/phase800_corpora/byrth_mankynde_1540/A10887.xml  (EEBO-TCP A10887; STC 21153; '
                  'London, T. Raynald, 1540)',
        'licence_class': 'open', 'entry_level': 'chapter', 'break_basis': 'printer',
        'subentry_basis': 'printer',
        'entries': entries,
        'removed': 'TEI header; title page; admonition to the reader; dedication to Queen Katherine; the table of the '
                   'three books; the author\'s foreword (prologue); book heads and "Thus endeth" trailers; colophon; '
                   'notes; <gap> markers (17: illegible letters/spans, one missing page); page breaks. Abbreviation '
                   'strokes dropped, base letters kept (expand nothing); long s -> s; EOL hyphen and unhyphenated '
                   'line-end splits joined; superscripts and decorated initials rejoined.',
        'notes': 'break check (chapter): 20/20 correct, seed 800 (each sampled start compared with the raw TEI: a '
                 'chapter or illness div with its printed head). Edge residue: validator lists read; the one flag '
                 '("Item" at the start of e0017) is the author\'s paragraph opener ("Item sometymes happeneth ..."), '
                 'not a heading label, kept. 43 entries in the print\'s order: book 1 chapters i-x, the 28 headed '
                 'sections of book 2 (children\'s diseases; printed heads, no chapter numbers, so heading_label ""; '
                 'the first is an introductory chapter listing the diseases), book 3 chapters i-v; group = '
                 'book1..book3. heading_label = "Cap .n." as printed; chapter 1\'s head also opens with "THE '
                 'FYRSTE", kept in the label. Sub-entries = printed paragraphs (mostly opened by a pilcrow); the two '
                 'headed parts (ch. v pills, ch. x the nurse) have their rubric at the start of their first paragraph. '
                 'Damage: one page missing in the TCP source - e0033 (fearful dreams) keeps only its last sentence '
                 '(14 tokens, starting "uers other thinges"); ch. iiii opens "T such" (letters after the decorated '
                 'initial illegible) and its head lacks two letters ("fo them"). Book 1 chapters are long, book 2 '
                 'sections short (several one-paragraph remedies). Family roesslin: Richard Jonas\'s English (1540) '
                 'of the Latin De partu hominis (1532), itself a translation of Roesslin\'s Rosengarten (1513).',
    }
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    print('wrote', OUT, len(entries), 'entries')


if __name__ == '__main__':
    main()
