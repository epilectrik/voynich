# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Andrew Boorde, Compendyous Regyment or Dyetary of Helth (1542), EEBO-TCP A16467.

Spec v2 (CORPUS_SPEC.md). Run: python -I build_boorde_dyetary_1542.py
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
RAW = os.path.join(ROOT, 'external', 'phase800_corpora', 'boorde_dyetary_1542', 'A16467.xml')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'boorde_dyetary_1542.json')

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


LABEL = re.compile(r'^(The[\s,]+\S+\s+(?:C[hp]|Th)ap[iy]t(?:re|er)\b[,.]?)\s*(.*)$')


def split_head(h):
    h = re.sub(r'^[¶\s]+', '', h).replace('☜', '').strip()
    m = LABEL.match(h)
    if not m:
        raise SystemExit('chapter head without label: ' + h[:60])
    lab = m.group(1).rstrip(',').strip()
    return lab, m.group(2).strip()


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


def main():
    root = load(RAW)
    text = [d for d in root.iter(NS + 'div') if d.get('type') == 'text']
    assert len(text) == 1
    entries = []
    for ch in text[0]:
        if tag(ch) != 'div' or ch.get('type') != 'chapter':
            continue
        head = ch.find(NS + 'head')
        lab, title = split_head(flat(head))
        subs = []
        blocks(ch, subs)
        entries.append({'id': 'e%04d' % (len(entries) + 1), 'heading': title, 'heading_label': lab,
                        'heading_verse': '', 'group': '', 'heading_basis': 'original',
                        'break_attested': True, 'subentries': subs})
    meta = {
        'work_id': 'boorde_dyetary_1542', 'family_id': 'boorde_dyetary_1542',
        'title': 'A Compendyous Regyment or a Dyetary of Helth', 'author': 'Andrew Boorde',
        'language': 'en', 'date': '1542', 'genre': 'REGIMEN', 'subtype': 'regimen',
        'genre_basis': 'catalogue subject: regimen of health (dwelling, diet, drinks, foods, diets for '
                       'complexions and diseases)',
        'source': 'external/phase800_corpora/boorde_dyetary_1542/A16467.xml  (EEBO-TCP A16467; STC 3378.5; '
                  'London, Robert Wyer, [1542])',
        'licence_class': 'open', 'entry_level': 'chapter', 'break_basis': 'printer',
        'subentry_basis': 'printer',
        'entries': entries,
        'removed': 'TEI header; title page; preface (dedication to the Duke of Norfolk); table of chapters; '
                   'woodcut/illustration div and its caption; the incipit head of the text; colophon; '
                   'notes; figures; <gap> markers (illegible letters, one illegible line, two duplicate pages '
                   'omitted by TCP); page breaks; manicule signs in heads. Abbreviation strokes dropped, base '
                   'letters kept (expand nothing); long s -> s; EOL hyphen and unhyphenated line-end splits '
                   'joined; superscripts and decorated initials rejoined.',
        'notes': 'break check (chapter): 20/20 correct, seed 800 (random.Random(800).sample over entries 2-40, each '
                 'start compared with the raw TEI: chapter div + "The .n. Chapytre" head). Edge residue: validator '
                 'initial/final token lists read; no running heads, page or signature marks; entry-final "c" is the '
                 'author\'s "&c.". Entries = the 40 printed chapters, in order. heading_label = "The .n. Chapytre" '
                 'as printed (printer variants kept: "Cpapitre", "Thapytre", "The, xxxi."); heading = the rest of the '
                 'printed head, which begins with its verb ("doth shewe ...", "treateth of ..."). Sub-entries: '
                 'chapter-level paragraphs, and the per-food parts (TEI div type=part, "Of wyne", "Of ale") with their '
                 'rubric kept at the start of the part\'s first paragraph; 69 of 73 parts have one paragraph, 4 have '
                 'two (two sub-entries). Gaps: 3 illegible letters dropped (word left short), one illegible line in '
                 'ch. xix (roots of Alysaunder) leaves a hole; two duplicate pages omitted by TCP (no text lost). '
                 'Abbreviation sign for -es (U+A76D) and the punctuation glyph U+25AA kept as written. Family: own '
                 'work (family_id = work_id); no shared text with the other REGIMEN works found (Boorde refers the '
                 'reader to his own Breuyary of health).',
    }
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    print('wrote', OUT, len(entries), 'entries')


if __name__ == '__main__':
    main()
