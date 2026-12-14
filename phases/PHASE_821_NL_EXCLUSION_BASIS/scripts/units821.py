"""PHASE_821: Currier B (ZL) in the common built schema, with the section 3 unit flags.

Tokens come from PHASE_782's core782.load_b, unchanged (ZL 3b, Currier B, P placement, uncertain spaces merged,
unreadable tokens None, words beside '<->' flagged). This wrapper re-reads the same ZL lines only to recover the unit
markers that load_b discards: a unit starts at '<%>' and ends at a '=' locus or '<$>'. A '<%>' not preceded by a unit
end makes the preceding line a unit end as well; mismatches are counted.

It computes no line-position statistic. run821.py refuses to compute G on B before phase821-lock.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CORE = ROOT / 'phases/PHASE_782_SERAPHINIANUS_LINE_POSITION/scripts/core782.py'
ZL = ROOT / 'data/transcriptions/reference/ZL_official.txt'


def _core():
    spec = importlib.util.spec_from_file_location('core782', CORE)
    m = importlib.util.module_from_spec(spec)
    sys.modules['core782'] = m
    spec.loader.exec_module(m)
    return m


def _zl_markers():
    """Same selection as core782.load_b: (folio, locus char, has '<%>', has '<$>') per kept ZL line, in order, before
    the token filter; the token filter (non-empty toks) is re-applied by alignment below."""
    lang = None
    out = []
    for raw in open(ZL, encoding='utf-8', errors='replace'):
        m = re.match(r'^<(f\w+)>\s+<!(.*)>', raw)
        if m:
            L = re.search(r'\$L=(\w)', m.group(2))
            lang = L.group(1) if L else None
            continue
        m = re.match(r'^<(f\w+)\.(\d+),([@+=*&~])(\w+)>\s+(.*)$', raw.rstrip('\n'))
        if not m or lang != 'B' or not m.group(4).startswith('P'):
            continue
        body = re.sub(r'<![^>]*>', '', m.group(5))
        out.append({'folio': m.group(1), 'locus': m.group(3), 'para': body.startswith('<%>'),
                    'end': '<$>' in body, 'body': m.group(5)})
    return out


ALT = re.compile(r'\[[^\]]*:[^\]]*\]')


def _alt_edge(body):
    """True if the line's first or last word holds a ZL alternative reading [a:b] (an uncertain edge reading; audit
    B3). Words are split on '.', so a ',' (uncertain space) stays inside the merged word, as in load_b."""
    b = re.sub(r'<![^>]*>', '', body).replace('<%>', '').replace('<$>', '')
    segs = [re.sub(r'<[^>]*>', '', x).strip() for x in b.split('<->')]
    words = [w for w in '.'.join(segs).split('.') if w.strip()]
    if not words:
        return False
    return bool(ALT.search(words[0]) or ALT.search(words[-1]))


def build_b():
    core = _core()
    lines = core.load_b()
    marks = _zl_markers()
    # load_b drops lines whose token list is empty; align by re-deriving its keep decision
    kept = []
    for mk in marks:
        text, para = core._clean_zl(mk['body'])
        segs = [re.sub(r'<[^>]*>', '', s).strip() for s in text.split('<->')]
        has_tok = any(p for s in segs for p in re.split(r'[.,]', s))
        if has_tok:
            kept.append(mk)
    assert len(kept) == len(lines), (len(kept), len(lines))
    for mk, ln in zip(kept, lines):
        assert mk['folio'] == ln.unit and mk['para'] == ln.first
    n = len(lines)
    first = [mk['para'] for mk in kept]
    alt_edge = [_alt_edge(mk['body']) for mk in kept]
    last = [mk['locus'] == '=' or mk['end'] for mk in kept]
    mismatch = 0
    for i in range(1, n):
        if first[i] and not last[i - 1]:
            last[i - 1] = True
            mismatch += 1
    pages, cur = [], None
    for i, ln in enumerate(lines):
        toks = [None if t is None else ''.join(t) for t in ln.toks]
        rec = {'n': i, 'tokens': toks, 'section': ln.group, 'alt_edge': bool(alt_edge[i]),
               'flags': {'unit_first': bool(first[i]), 'unit_last': bool(last[i]),
                         'interrupted': bool(any(ln.brk)),
                         'unreadable_edge': toks[0] is None or toks[-1] is None or alt_edge[i],
                         'interior_gap': False, 'excluded': False}}
        if cur is None or cur['page'] != ln.unit:
            cur = {'page': ln.unit, 'lines': []}
            pages.append(cur)
        cur['lines'].append(rec)
    return {'text_id': 'B_ZL', 'title': 'Currier B (ZL, P placement)', 'language': 'Voynich', 'class': None,
            'source': 'ZL_official.txt via core782.load_b', 'layer': 'ZL 3b', 'pages': pages,
            'unit_marker_mismatches': mismatch}


if __name__ == '__main__':
    b = build_b()
    out = ROOT / 'phases/PHASE_821_NL_EXCLUSION_BASIS/data/built/B_ZL.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(b, ensure_ascii=False))
    nl = sum(len(p['lines']) for p in b['pages'])
    print('pages', len(b['pages']), 'lines', nl, 'unit-marker mismatches', b['unit_marker_mismatches'])
