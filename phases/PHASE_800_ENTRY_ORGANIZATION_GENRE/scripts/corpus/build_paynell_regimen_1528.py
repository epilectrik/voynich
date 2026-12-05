# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Regimen sanitatis Salerni, tr. Thomas Paynell (1528), EEBO-TCP A11336.

Spec v2 (CORPUS_SPEC.md). Run: python -I build_paynell_regimen_1528.py
- Input is untrusted data: parsed with xml.etree only after checking that it declares no DOCTYPE/ENTITY.
- Entry = section: a Latin verse lemma (TEI <q>, the first one inside <epigraph>) followed by its English
  commentary paragraphs. The verse goes to heading_verse; heading is "" (no title words), heading_label "".
  Sub-entry = commentary paragraph (<p>).
- A <q> nested inside a <p> is a verse quoted within the commentary and stays inline, except where the text after it
  opens with the commentary formula "Here ..." (one case, a TCP nesting slip): that q starts a new section.
- Removed: teiHeader, title page, dedication, table, the text head, marginal notes, "Finis." trailer, colophon,
  gaps, page breaks; <ex> expansions dropped (abbreviation kept as written).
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
RAW = os.path.join(ROOT, 'external', 'phase800_corpora', 'paynell_regimen_1528', 'A11336.xml')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'paynell_regimen_1528.json')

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




SECTION_OPEN = re.compile(r'^(?:Here|This text|In this text)')
# commentary-opening formulas of a new lemma section (checked on the first paragraph after a verse)
OPENER = re.compile(r'^(?:Here|This text|In this|In the fyrste|In ye|The auct|Two thynges|Thre|The tokens|The signes)')
# a paragraph that ends by announcing the verse that follows
ANNOUNCE = re.compile(r'(?:verses?|sayth?e?)\s*[:.]?\s*$|:\s*$')


def inline_parts(p):
    """Split a <p> at a nested <q> that opens a new section. Returns [(verse_or_None, text), ...]."""
    parts = [[None, [p.text or '']]]
    for c in p:
        if tag(c) == 'q' and SECTION_OPEN.match(clean(c.tail or '')):
            parts.append([flat(c), [c.tail or '']])
            continue
        _emit(c, parts[-1][1])
    return [(v, clean(''.join(out))) for v, out in parts]


def main():
    root = load(RAW)
    text = [d for d in root.iter(NS + 'div') if d.get('type') == 'text']
    assert len(text) == 1
    sections = []   # [verse, [paragraphs], nested_split]
    for c in text[0]:
        t = tag(c)
        if t in ('head', 'pb', 'note', 'trailer', 'gap', 'fw'):
            continue
        if t == 'epigraph':
            q = c.find(NS + 'q')
            sections.append([flat(q), [], False])
        elif t == 'q':
            sections.append([flat(c), [], False])
        elif t == 'p':
            for k, (verse, txt) in enumerate(inline_parts(c)):
                if verse is not None:
                    sections.append([verse, [], True])
                if txt:
                    sections[-1][1].append(txt)
        else:
            raise SystemExit('unexpected element in text: ' + t)
    # A top-level <q> that the commentary itself introduces as a quotation (the preceding paragraph ends by
    # announcing it: "...by these verses:", "...that saythe:", "...in these .ij. verses.") and after which the
    # commentary simply continues (no opening formula) is a verse quoted inside the argument, not a new lemma:
    # it is put back inline at the end of the previous paragraph.
    merged = []
    kept = []
    for verse, paras, nested in sections:
        if kept and not nested and paras and ANNOUNCE.search(kept[-1][1][-1]) and not OPENER.match(paras[0]):
            kept[-1][1][-1] = kept[-1][1][-1] + ' ' + verse
            kept[-1][1].extend(paras)
            merged.append(verse.split('.')[0][:40])
            continue
        kept.append([verse, paras, nested])
    sections = kept
    entries = []
    for verse, paras, nested in sections:
        entries.append({'id': 'e%04d' % (len(entries) + 1), 'heading': '', 'heading_label': '',
                        'heading_verse': verse, 'group': '', 'heading_basis': 'none',
                        'break_attested': True, 'subentries': paras})
    nested_ids = [e['id'] for e, s in zip(entries, sections) if s[2]]
    meta = {
        'work_id': 'paynell_regimen_1528', 'family_id': 'paynell_regimen_1528',
        'title': 'Regimen sanitatis Salerni (English commentary, tr. Thomas Paynell)',
        'author': 'Thomas Paynell (translator); verse text of the Salernitan school; commentary attributed to '
                  'Arnaldus de Villanova',
        'language': 'en', 'date': '1528', 'genre': 'REGIMEN', 'subtype': 'regimen',
        'genre_basis': 'catalogue subject: regimen of health (Regimen sanitatis Salernitanum with commentary: '
                       'diet, foods, drinks, herbs, humours, bloodletting)',
        'source': 'external/phase800_corpora/paynell_regimen_1528/A11336.xml  (EEBO-TCP A11336; STC 21596; '
                  'London, Thomas Berthelet, 1528)',
        'licence_class': 'open', 'entry_level': 'section', 'break_basis': 'printer',
        'subentry_basis': 'printer',
        'entries': entries,
        'removed': 'TEI header; title page; dedication to the Earl of Oxford; the table (by quire); the text head '
                   '"Regimen sanitatis."; 225 marginal notes (side captions such as "Of egges." and source '
                   'references); "Finis." trailer; colophon; 219 <gap> markers (mostly single illegible letters; one '
                   'illegible paragraph; one missing page); page breaks; <ex> expansions (the abbreviation is kept as '
                   'written: the -que sign is rendered by its base letter q, e.g. "atq", "quoq"). Long s -> s; '
                   'abbreviation strokes dropped; EOL hyphen and unhyphenated line-end splits joined; superscripts '
                   'and decorated initials rejoined.',
        'notes': 'Entry = section: a Latin verse lemma set off in the print (TEI <q>; the first is the epigraph '
                 '"Anglorum regi scripsit ...") followed by its English commentary. These are the print\'s own '
                 'verse/commentary units, not numbered chapters (break_basis printer). heading_verse = the lemma; '
                 'heading "" and heading_basis none in every entry: the print gives no title words besides the verse '
                 '(the side captions are marginal notes and are removed). Sub-entries = commentary paragraphs. '
                 'Segmentation: 110 top-level verses + 1 verse that TCP nested inside a paragraph although the '
                 'commentary after it opens a section ("Here the text openeth ...", e%s, Enula campana) = 111; '
                 '4 top-level verses that the commentary itself introduces as quotations ("as appereth by these '
                 'verses:", "a mayster of phisicke that saythe:") and after which the commentary continues without '
                 'an opening formula were put back inline into the preceding section (Si fluit ad pectus; Bis duo '
                 'dat maratrum; Ossa ducenta; Humidus est sanguis) = 107 entries. 6 further verses nested in '
                 'commentary paragraphs stay inline. break check (section): 19/20 on the 111-section draft (Ossa '
                 'ducenta was a quotation, not a lemma), which led to the quotation rule; 20/20 correct on the final '
                 '107 sections, seed 800 (not independent of the rule change); independent re-check on the final '
                 'file: 20/20 correct, seed 801 (e0104 opens mid-sentence after the missing page, but its break is a '
                 'true verse start). Edge residue: validator lists read; the WARNs "chapter number left in text" '
                 '(3 entries) and "cap" at entry edges (2) are the commentator\'s inline citations ("as Auicen sayth '
                 '.ii. can. cap. de menta."), author text, kept. LATIN: the lemma verses are out of the sub-entries, '
                 'but Latin quotations from authorities and the verses quoted inside the commentary remain in the '
                 'English sub-entries. e0095 and e0096 have a one-sentence commentary that announces the next verse '
                 '("The tokens of abundance of fleme are coteyned in these verses folowynge"), as printed. e0104 '
                 'starts mid-sentence after a page missing in the TCP source. Family: own (family_id = work_id); '
                 'dependence to record: the commentary is the Arnaldus de Villanova commentary on the Regimen '
                 'sanitatis Salernitanum - any other edition or translation of the Regimen Salernitanum or this '
                 'commentary must join this family.' % nested_ids[0][1:] if nested_ids else '',
    }
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    print('wrote', OUT, len(entries), 'entries; nested-q splits at', nested_ids, '; merged quotations:', merged)


if __name__ == '__main__':
    main()
