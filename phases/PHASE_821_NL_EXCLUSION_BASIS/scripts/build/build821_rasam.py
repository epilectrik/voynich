"""PHASE_821 build: RASAM 1 (calfa-co/rasam-dataset), BULAC MS.ARA.1977, MS.ARA.609, MS.ARA.417. Descriptive only
(PRE_REGISTRATION §2: word division by the transcribers).

Run: python -I build821_rasam.py
Sources (untrusted, parsed only): data_scout/rasam/by_ms_<ms>/*.xml (copies of page/rasam1/*.xml).
Writes data/built/rasam_ara1977.json, rasam_ara609.json, rasam_ara417.json. Counts only.

Written form (CORPUS_SPEC): PAGE XML line-level TextEquiv/Unicode, collaboratively proofread ground truth (Calfa /
BULAC hackathon). Letters as transcribed (the sparse harakat and shadda kept as written); word spaces are the
transcribers' segmentation of Maghribi script; '#' = an illegible character, so a token containing '#' is unreadable
(null); punctuation removed; bidi controls (U+202A-U+202E, U+200E/F) removed; numerals kept. No case (script).
Regions: text = text; marginalia = 'margin'; catchword = 'catchword'; numbering = 'numbering'; table (cells of the
inheritance tables in MS.ARA.609) = 'label'. No heading, rubric or initial is typed, so no unit opening is encoded:
only text-zone ends (a page that is not the next image of the sampled set) close units. No split or filler markup
(none in the guidelines).
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

MSS = {'rasam_ara1977': ('1977', 'chronicle / cosmogony (MS.ARA.1977)', 'religious/didactic prose', 59660),
       'rasam_ara609': ('609', 'inheritance law (MS.ARA.609)', 'legal/learned compilation', 30003),
       'rasam_ara417': ('417', 'history (MS.ARA.417)', 'documentary', 6634)}
REASON = {'marginalia': 'margin', 'catchword': 'catchword', 'numbering': 'numbering', 'table': 'label'}
REMOVE = '‪‫‬‭‮‎‏‌‍﻿'


def struct_type(el):
    m = re.search(r'structure \{type:([^;}]+)', el.get('custom') or '')
    return m.group(1) if m else (el.get('type') or 'text')


def build(text_id):
    ms, genre, gclass, _ = MSS[text_id]
    files = sorted((C.SCOUT / 'rasam' / f'by_ms_{ms}').glob('*.xml'))
    cnt = Counter()
    pages, prev = [], None
    for path in files:
        num = int(re.search(r'_(\d+)\.xml$', path.name).group(1))
        cont = prev is not None and num == prev + 1
        prev = num
        root = ET.parse(path).getroot()
        ns = root.tag.split('}')[0] + '}'
        lines = []
        for reg in root.iter(f'{ns}TextRegion'):
            rtype = struct_type(reg)
            reason = REASON.get(rtype) if rtype != 'text' else None
            if rtype not in REASON and rtype != 'text':
                reason = 'margin'
                cnt[f'unknown_region_{rtype}'] += 1
            for tl in reg.findall(f'{ns}TextLine'):
                te = tl.find(f'{ns}TextEquiv')
                uni = te.find(f'{ns}Unicode') if te is not None else None
                txt = (uni.text or '') if uni is not None else ''
                toks = []
                for w in txt.split():
                    if '#' in w:
                        toks.append(C.T(None))
                        cnt['null_tokens_hash'] += int(reason is None)
                        continue
                    toks.append(C.T(C.strip_punct(w, remove=REMOVE)))
                if reason:
                    cnt[f'excluded_{reason}'] += 1
                lines.append(C.make_line(tl.get('id'), toks, excluded=reason))
        pages.append(C.page(path.stem, lines, continues=cont))
        cnt['pages_continuing'] += int(cont)
    counts = C.finalize(pages)
    meta = {'status': 'descriptive', 'panel_no': None, 'alt_rank': None, 'work': f'BULAC MS.ARA.{ms}',
            'hand_cluster': f'BULAC MS.ARA.{ms}', 'genre': genre, 'genre_class': gclass, 'compilation': False,
            'date': '18th-19th c.', 'in_period': False, 'script': 'Arabic, Maghribi',
            'shelfmark': f'Paris, BULAC, MS.ARA.{ms}',
            'inclusion': {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
                          'hand_corrected': True, 'word_division_not_editorial': False},
            'case_policy': 'folded: no case distinction in the script (case_kept False)',
            'abbr_policy': 'as transcribed (no abbreviation markup in the guidelines)',
            'notes': "Descriptive only: word spaces are the transcribers' segmentation of Maghribi script (MANIFEST, "
                     "RASAM paper). Sampled page set (RASAM 1). Licence conflict: Apache-2.0 (LICENSE), MIT (HF card), "
                     "CC BY (BnF slides)."}
    build_ = {'script': Path(__file__).name, 'source_files': [C.rel(p) for p in files],
              'counts': {'splits': counts, **dict(sorted(cnt.items()))}}
    p, h = C.write_text(text_id, f'BULAC MS.ARA.{ms} ({genre.split(" (")[0]})', 'Arabic', 'N',
                        'RASAM 1 (calfa-co/rasam-dataset, page/rasam1)', 'PAGE XML ground truth, text regions',
                        False, meta, build_, pages)
    print(C.summary(text_id, pages, counts))
    ex = Counter(ln['flags']['excluded'] for pg in pages for ln in pg['lines'] if ln['flags']['excluded'])
    uf = sum(ln['flags']['unit_first'] for pg in pages for ln in pg['lines'])
    print('  excluded:', dict(ex), 'unit starts:', uf, dict(sorted(cnt.items())), p.name, h[:16])


def main():
    for tid in MSS:
        build(tid)


if __name__ == '__main__':
    main()
