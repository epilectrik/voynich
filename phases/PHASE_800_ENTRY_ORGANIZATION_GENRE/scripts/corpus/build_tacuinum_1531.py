# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Ibn Butlan, Tacuinum sanitatis (Strasbourg: Schott 1531), prose canons only.

Source: Wuerzburg Arabic-Latin corpus TEI (CC BY-SA 4.0), external/phase800_corpora/tacuinum_1531/Butlan_Tacuinum_la.xml
Regex/string parsing only (no DTD, no entity resolution). Run with python -I.

  python -I build_tacuinum_1531.py [--show N ...]

Entry = one CANON (the 'Domus sextadecima' of introductory canons, 41 canons). The tables (TACVINVS I ff.) are
excluded; so are the title/author's preface div and the printer's 'Ordo et explicatio' div before the canons.
Cleaning: <choice><sic>/<corr>: the print's reading (sic) is kept; editorial <note> dropped; line-end hyphen and
<lb break="no"/> (diplomatic split such as 'cor|pus') joined; other <lb/> and <pb/> -> space; <hi> tags removed
without inserting spaces (drop cap rejoined).
"""
import html
import json
import os
import re
import statistics
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'external', 'phase800_corpora', 'tacuinum_1531', 'Butlan_Tacuinum_la.xml')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'tacuinum_1531.json')

# 'CANON' + ordinal: an upper-case block, optionally continued in lower case after a line split
# ('VICESIMVSprimus', 'QVARTVSDEcimus', 'TRICESIMVS quartus'), then an optional comma
CANON_NUM = re.compile(r'^CANON\s+[A-Z]+(?:\s?[a-z]+)?\s*,?\s*')
# trailing cross-reference to the (excluded) tables: 'Ad Tacuinum 1. 2. 3. 4.' / 'Ad Tac. 5.'
TABLE_REF = re.compile(r'\s*Ad\s+Tac(?:\.|uinum)\s*(?:\d+\s*\.?\s*)+$')


def clean_inline(s):
    s = re.sub(r'<note\b[^>]*>.*?</note>', ' ', s, flags=re.S)
    s = re.sub(r'<choice>\s*<sic>(.*?)</sic>\s*<corr>.*?</corr>\s*</choice>', r'\1', s, flags=re.S)
    s = re.sub(r'<choice>\s*<corr>.*?</corr>\s*<sic>(.*?)</sic>\s*</choice>', r'\1', s, flags=re.S)
    # line-end hyphen (with or without break="no"), possibly across a page break: join
    s = re.sub(r'[-­]\s*(?:<pb\b[^>]*/>\s*)?<lb\b[^>]*/>', '', s)
    # diplomatic split without hyphen, marked break="no": join
    s = re.sub(r'\s*(?:<pb\b[^>]*/>\s*)?<lb\b[^>]*break="no"[^>]*/>', '', s)
    s = re.sub(r'<lb\b[^>]*/>|<pb\b[^>]*/>', ' ', s)
    s = re.sub(r'</?hi\b[^>]*>', '', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def heading_words(head):
    m = CANON_NUM.match(head)
    if not m:
        raise ValueError('not a canon head: ' + head[:60])
    rest = head[m.end():]
    ref = TABLE_REF.search(rest)
    words = rest[:ref.start()].strip() if ref else rest.strip()
    label = head[:m.end()].strip().rstrip(',').strip()
    if ref:
        label += '; ' + ref.group(0).strip()
    return words, label


def main():
    raw = open(SRC, encoding='utf-8').read()
    a = raw.index('DOMVS SEXTADE')
    a = raw.rindex('<div>', 0, a)
    b = raw.index('<pb n="38f."')
    body = raw[a:b]
    if '<table' in body or '<cell' in body:
        raise SystemExit('table markup inside canon range')
    entries, removed_heads = [], []
    for k, d in enumerate(re.findall(r'<div>(.*?)</div>', body, flags=re.S)):
        heads = [clean_inline(h) for h in re.findall(r'<head>(.*?)</head>', d, flags=re.S)]
        paras = [clean_inline(p) for p in re.findall(r'<p>(.*?)</p>', d, flags=re.S)]
        canon_heads = [h for h in heads if h.startswith('CANON')]
        removed_heads += [h for h in heads if not h.startswith('CANON')]
        if len(canon_heads) != 1:
            raise SystemExit('div %d: %d canon heads' % (k, len(canon_heads)))
        words, num = heading_words(canon_heads[0])
        paras = [p for p in paras if p]
        if not paras:
            raise SystemExit('div %d: no paragraph' % k)
        entries.append({'id': 'e%04d' % (len(entries) + 1), 'heading': words, 'heading_label': num,
                        'heading_verse': '', 'group': '', 'heading_basis': 'original',
                        'break_attested': True, 'subentries': paras})
    if '--show' in sys.argv:
        for e in entries:
            print(e['id'], '|', e['heading_label'], '|', e['heading'][:90])
    doc = {
        'work_id': 'tacuinum_1531',
        'family_id': 'tacuinum',
        'title': 'Tacuini sanitatis ... (Domus sextadecima: canones introductorii)',
        'author': 'Ibn Butlan (Ellucasem Elimithar), Latin translation (13th c.), ed. Strasbourg: Schott 1531',
        'language': 'la',
        'date': '1531',
        'genre': 'REGIMEN',
        'subtype': 'regimen',
        'genre_basis': 'catalogue subject: regimen of health (the six non-naturals; foods, air, bath, sleep, exercise)',
        'source': 'external/phase800_corpora/tacuinum_1531/Butlan_Tacuinum_la.xml  '
                  '(Arabic-Latin Corpus, Univ. Wuerzburg, TEI transcription of the 1531 print, CC BY-SA 4.0)',
        'licence_class': 'open',
        'entry_level': 'rule',
        'break_basis': 'printer',
        'subentry_basis': 'none',
        'entries': entries,
        'removed': 'title head and author preface (first div, PRIMA SANITATIS CVRA ...); printer\'s ORDO ET EXPLICATIO '
                   'div; the section head of the canons (' + '; '.join(h[:60] for h in removed_heads) + '); all '
                   'tables (TACVINVS I ff., from print p. 38 on) incl. their rubrics and notes; editorial notes; '
                   'editorial corrections (<corr>; the print reading in <sic> kept); canon numbers from the headings; '
                   'page and line markers; facsimile zones',
        'notes': 'Entries are the 41 introductory canons (CANON PRIMVS ... CANON QVADRAGESIMVS primus) as divided in '
                 'the 1531 print (break_basis printer: the canons are the Latin translation\'s units, printed with '
                 'rubricated heads). Each canon is one TEI <p> in the source, so each entry has one sub-entry; any '
                 'paragraphing inside a canon in the print is not encoded and is not reconstructed (subentry_basis '
                 'none). heading = the rubric words after the ordinal; heading_label = \'CANON\' + ordinal as printed '
                 '(e.g. \'CANON TRICESIMVSsextus\'), followed after \'; \' by the rubric\'s trailing cross-reference '
                 'to the excluded tables where printed (\'Ad Tacuinum 35.\'), so that neither the ordinal nor the '
                 'table reference sits in heading. Canons 2-4 open with \'CANON Secundus/Tertius/Quartus ...\' as '
                 'the first words of their own text: that is the author\'s running text, not a repeated heading, and '
                 'is kept. break check (canon): 20/20 correct, seed 800 (each sampled break is a new <div><head>CANON '
                 '... rubric in the TEI; the preceding canon ends with a full sentence). Edge residue: validator flags '
                 'none; entry-initial words are the capitalised opening words of each canon, entry-final words are '
                 'ordinary text. Diplomatic line splits are joined where '
                 'the transcription marks them (line-end hyphen or lb break="no", 949 places); unmarked splits, if '
                 'any, are left. Sic readings kept as printed (e.g. CCTAVVS in the head of canon 8). Lower-case '
                 'word starts after a line split inside headings (\'SAPOrum\') are as printed. Latin translation of '
                 'Ibn Butlan; the Herr 1533 German Regelbuch (herr_schachtafeln_1533) translates these canons: same '
                 'family_id (spec v2 table), hold out together; the German does not count as a second language. '
                 'Both are Strasbourg prints (Latin 1531; German 1533, printed by Schott per the Giessen header).',
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    print('wrote', OUT, len(entries), 'entries')


if __name__ == '__main__':
    main()
