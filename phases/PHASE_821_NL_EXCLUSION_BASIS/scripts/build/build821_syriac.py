"""PHASE_821 build: Syriac HTR Winter School 2024, Vienna, ÖNB Cod. Syr. 1 (Gospels, Serto, 1545, Moses of Mardin),
panel text 22. Optional descriptive text: Jerusalem, St Mark's Monastery 36 (HTR Winter School 2025), if its zip is
present.

Run: python -I build821_syriac.py
Sources (untrusted, parsed only): data_scout/syriac_htr_winterschool/onb_syr1_page.zip (Zenodo 14714089, CC BY 4.0),
extracted to data/raw/syriac/onb_syr1/; smmj36_page.zip (Zenodo 18157525) to data/raw/syriac/smmj36/.
Writes data/built/syr_onb1_gospels.json (and syr_smmj36.json). Counts only; no line-position statistic.

Written form (CORPUS_SPEC): PAGE XML TextEquiv/Unicode of each TextLine, hand-corrected ground truth (Transkribus
correction of a Kraken pre-transcription by the Winter School participants). Letters and the scribe's diacritics as
transcribed (syome, distinguishing dots; vowel dots and qushoyo/rukokho were not transcribed); U+070F (Syriac
abbreviation mark) kept as the sign's shape; punctuation (. : and U+0700-U+070D) removed; ZWNJ/ZWJ removed; numerals
kept. No case in the script. Transkribus "unclear {offset; length}" -> uncertain tokens (an uncertain edge token
drops the line, §3). The source has no filler markup: filler_idx is empty (13 line-final items tagged "abbrev" are
kept as written tokens). No line-end split markup exists (Syriac words are not split; none marked).
Zones (SegmOnto): MainZone = text; MainZone-gold (gold display letters) = 'rubric' (a boundary: the next text line
opens a unit); MarginTextZone (marginal words, catchwords, interlinear glosses) = 'margin'; NumberingZone =
'numbering'. Lines typed NumberingZone / MarginTextZone inside a main region are excluded the same way, and so is a
main-region line holding only a folio number (modern foliation, e.g. '54v'). No other
visual opening is encoded. Regions follow the page's ReadingOrder; lines their readingOrder index. Pages are images in
file order; a page continues the previous one only when its image number is the next one (the set is sampled).
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

ZIPS = {'syr_onb1_gospels': C.SCOUT / 'syriac_htr_winterschool' / 'onb_syr1_page.zip',
        'syr_smmj36': C.SCOUT / 'syriac_htr_winterschool' / 'smmj36_page.zip'}
OUT = {'syr_onb1_gospels': C.RAW / 'syriac' / 'onb_syr1', 'syr_smmj36': C.RAW / 'syriac' / 'smmj36'}
REMOVE = '‌‍﻿'
FOLIO = re.compile(r'^[0-9]+[rv]?$')


def extract(zp, out):
    out.mkdir(parents=True, exist_ok=True)
    names = []
    with zipfile.ZipFile(zp) as z:
        for n in z.namelist():
            base = n.rsplit('/', 1)[-1]
            if not base.endswith('.xml') or '..' in n or base.startswith('.'):
                continue
            if 'METS' in base.upper():
                continue
            p = out / base
            if not p.exists():
                p.write_bytes(z.read(n))
            names.append(p)
    return sorted(set(names))


def custom_get(c, key):
    return [dict(kv.split(':', 1) for kv in (x.strip() for x in m.group(1).split(';')) if ':' in kv)
            for m in re.finditer(key + r' \{([^}]*)\}', c or '')]


def idx_of(el):
    ro = custom_get(el.get('custom'), 'readingOrder')
    return int(ro[0]['index']) if ro and 'index' in ro[0] else None


def read_page(path):
    root = ET.parse(path).getroot()
    ns = root.tag.split('}')[0] + '}'
    pg = root.find(f'{ns}Page')
    order = {}
    for r in pg.iter(f'{ns}RegionRefIndexed'):
        order[r.get('regionRef')] = int(r.get('index'))
    regions = []
    for k, reg in enumerate(pg.iter(f'{ns}TextRegion')):
        st = custom_get(reg.get('custom'), 'structure')
        rtype = st[0].get('type', '') if st else (reg.get('type') or '')
        key = order.get(reg.get('id'), idx_of(reg))
        lines = []
        for j, tl in enumerate(reg.findall(f'{ns}TextLine')):
            lst = custom_get(tl.get('custom'), 'structure')
            ltype = lst[0].get('type', '') if lst else ''
            te = tl.findall(f'{ns}TextEquiv')
            uni = te[0].find(f'{ns}Unicode') if te else None
            txt = (uni.text or '') if uni is not None else ''
            unclear = [(int(u['offset']), int(u['length'])) for u in custom_get(tl.get('custom'), 'unclear')
                       if 'offset' in u and 'length' in u]
            li = idx_of(tl)
            lines.append((li if li is not None else j, j, tl.get('id'), ltype, txt, unclear))
        lines.sort(key=lambda x: (x[0], x[1]))
        regions.append((key if key is not None else 10_000 + k, k, rtype, lines))
    regions.sort(key=lambda x: (x[0], x[1]))
    return regions


def reason_of(rtype, ltype):
    for t in (ltype, rtype):
        if t.startswith('MarginTextZone'):
            return 'margin'
        if t.startswith('NumberingZone'):
            return 'numbering'
    if rtype.startswith('MainZone-gold'):
        return 'rubric'
    if rtype.startswith('MainZone') or rtype == '':
        return None
    return 'margin'


def build(text_id, meta, title):
    files = extract(ZIPS[text_id], OUT[text_id])
    cnt = Counter()
    pages, prev_img = [], None
    for path in files:
        m = re.search(r'_(\d+)\.xml$', path.name)
        img = int(m.group(1)) if m else None
        cont = prev_img is not None and img is not None and img == prev_img + 1
        prev_img = img
        lines = []
        for _, _, rtype, rlines in read_page(path):
            for _, j, lid, ltype, txt, unclear in rlines:
                reason = reason_of(rtype, ltype)
                toks = []
                for mm in re.finditer(r'\S+', txt):
                    a, b = mm.span()
                    unc = any(a < o + ln and o < b for o, ln in unclear)
                    f = C.strip_punct(mm.group(0), remove=REMOVE)
                    if '܏' in f:
                        cnt['tokens_with_U+070F'] += 1
                    toks.append(C.T(f, uncertain=unc))
                    if unc and reason is None:
                        cnt['uncertain_tokens_main'] += 1
                if reason is None and toks and all(t.form and FOLIO.match(t.form) for t in toks):
                    reason = 'numbering'          # modern foliation segmented into a main region
                    cnt['main_line_foliation_excluded'] += 1
                if reason:
                    cnt[f'excluded_{reason}'] += 1
                lines.append(C.make_line(lid, toks, excluded=reason))
        pages.append(C.page(path.stem, lines, continues=cont))
        cnt['pages_continuing'] += int(cont)
    counts = C.finalize(pages)
    build_ = {'script': Path(__file__).name,
              'source_files': [C.rel(ZIPS[text_id])] + [C.rel(p) for p in files],
              'counts': {'splits': counts, **dict(sorted(cnt.items()))}}
    p, h = C.write_text(text_id, title, 'Syriac', meta.pop('_class'), 'Syriac HTR Winter School (Zenodo '
                        + meta.pop('_rec') + ')', 'PAGE XML ground truth (hand-corrected), main zone', False, meta,
                        build_, pages)
    print(C.summary(text_id, pages, counts))
    ex = Counter(ln['flags']['excluded'] for pg in pages for ln in pg['lines'] if ln['flags']['excluded'])
    uf = sum(ln['flags']['unit_first'] for pg in pages for ln in pg['lines'])
    print('  excluded:', dict(ex), 'unit starts:', uf, dict(sorted(cnt.items())))
    print(' ', p.name, h[:16])


INCL = {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
        'hand_corrected': True, 'word_division_not_editorial': True}


def main():
    build('syr_onb1_gospels', {
        '_class': 'N', '_rec': '14714089',
        'status': 'decisive', 'panel_no': 22, 'alt_rank': None, 'work': 'Gospels (Syriac, Peshitta)',
        'hand_cluster': 'Vienna ONB Cod. Syr. 1 (Moses of Mardin)', 'genre': 'scripture (Gospels)',
        'genre_class': 'scripture', 'compilation': False, 'date': '1545 (dated codex)', 'in_period': False,
        'script': 'Syriac, Serto', 'shelfmark': 'Vienna, Österreichische Nationalbibliothek, Cod. Syr. 1',
        'inclusion': dict(INCL),
        'case_policy': 'folded: no case distinction in the script (case_kept False)',
        'abbr_policy': 'sign shape kept: U+070F Syriac abbreviation mark as transcribed (no expansions)',
        'notes': '140 of the codex folios (sampled image set, 13 discontinuities); transcription = Transkribus '
                 'manual correction of a Kraken pre-transcription by HTR Winter School 2024 participants; vowel '
                 'dots and qushoyo/rukokho not transcribed (guidelines); gold display lines excluded as rubric.'},
        'Gospels (ÖNB Cod. Syr. 1)')
    if ZIPS['syr_smmj36'].exists():
        build('syr_smmj36', {
            '_class': 'N', '_rec': '18157525',
            'status': 'descriptive', 'panel_no': None, 'alt_rank': None, 'work': 'Jerusalem SMMJ 36 contents',
            'hand_cluster': "Jerusalem St Mark's 36", 'genre': 'religious (codex contents not catalogued here)',
            'genre_class': 'religious/didactic prose', 'compilation': False, 'date': 'c. 12th-14th c.',
            'in_period': False, 'script': 'Syriac, Estrangelo (with Serto and Eastern features)',
            'shelfmark': "Jerusalem, Saint Mark's Monastery, MS 36",
            'inclusion': dict(INCL),
            'case_policy': 'folded: no case distinction in the script (case_kept False)',
            'abbr_policy': 'sign shape kept: U+070F as transcribed',
            'notes': 'Descriptive only (MANIFEST: median 3 tokens per line; bifolio images). Same guidelines as '
                     'Cod. Syr. 1 (Winter School 2025).'},
            "St Mark's 36 (Jerusalem)")


if __name__ == '__main__':
    main()
