#!/usr/bin/env python3
"""PHASE_786 controls: real texts that keep their line breaks, and the project's rival generators.

Every loader returns (paragraphs, unit_function). Words that are excluded (blockers, words continued from the line
above) are the empty string, which gives no start label. Nothing is run at import; the generator modules are imported
inside the functions because some of them set process priority and cache folders when imported.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

import ls786 as L

ROOT = L.ROOT
PH = ROOT / 'phases'
WORD = re.compile(r"[a-zäöüßſæœ]+")


def _add(path):
    p = str(path)
    if p not in sys.path:
        sys.path.insert(0, p)


# ---------------------------------------------------------------- real texts
def aberdeen():
    """Aberdeen Bestiary (Latin manuscript, c. 1200), manuscript line ends marked. Block = folio page."""
    _add(PH / 'PHASE_782_SERAPHINIANUS_LINE_POSITION' / 'scripts')
    import anchor782
    paras, cur, unit = [], None, None
    for ln in anchor782.load_aberdeen():
        if ln.unit != unit:
            cur, unit = {'page': ln.unit, 'lines': []}, ln.unit
            paras.append(cur)
        cur['lines'].append([''.join(t) if t else '' for t in ln.toks])
    return paras, L.char_units


def brunschwig1500():
    """Brunschwig, Kleines Destillierbuch 1500 (print). Paragraph = run of lines between blank lines on a page.
    Pages with any line over 150 characters are dropped (reflowed OCR); woodcut lines are dropped. A line that
    follows a line ending in a hyphen begins inside a word and gets no label."""
    f = ROOT / 'sources' / 'brunschwig_1500' / 'brunschwig_1500_corrected.txt'
    pages, cur = [], []
    for ln in open(f, encoding='utf-8'):
        if ln.startswith('--- Page'):
            cur = []
            pages.append(cur)
        else:
            cur.append(ln.rstrip('\n'))
    paras = []
    for k, pg in enumerate(pages):
        if any(len(x) > 150 for x in pg):
            continue
        block, carry = [], False
        for x in pg + ['']:
            words = WORD.findall(x.lower()) if not x.lstrip().startswith('[') else []
            if words:
                if carry:
                    words[0] = ''
                block.append(words)
                carry = x.rstrip().endswith(('-', '=', '⸗'))
            else:
                carry = False
                if len(block) >= 4:
                    paras.append({'page': k, 'lines': block})
                block = []
    return paras, L.char_units


def gibberish():
    """Gaskell & Bowern 2022: 38 handwritten samples of invented 'gibberish'. Block = run of lines between separators."""
    d = ROOT / 'external' / 'gaskell-bowern' / 'unz' / 'gib'
    paras = []
    for f in sorted(d.glob('*.txt')):
        block = []
        for x in open(f, encoding='utf-8', errors='replace').read().split('\n') + ['____']:
            words = re.findall(r'[a-z]+', x.lower())
            if words and not x.strip().startswith('___'):
                block.append(words)
            else:
                if len(block) >= 4:
                    paras.append({'page': f.stem, 'lines': block})
                block = []
    return paras, L.char_units


def seraphinianus():
    """Codex Seraphinianus (Ponzi's OCR, stroke-level alphabet). Paragraph = PHASE_782's paragraph-first analogue."""
    _add(PH / 'PHASE_782_SERAPHINIANUS_LINE_POSITION' / 'scripts')
    import core782
    paras, cur, unit = [], None, None
    for ln in core782._load_cs_raw():
        if ln.first or ln.unit != unit or cur is None:
            cur, unit = {'page': ln.unit, 'lines': []}, ln.unit
            paras.append(cur)
        cur['lines'].append([''.join(t) if t else '' for t in ln.toks])
    return paras, L.char_units


# ---------------------------------------------------------------- Currier B skeleton and the generators
def skeleton():
    _add(ROOT)
    _add(PH / 'PHASE_757_NAIBBE_RIVAL_PANEL' / 'scripts')
    _add(PH / 'PHASE_778_GRILLE_RIVAL_PANEL' / 'scripts')
    import grille778
    return grille778.skeleton()


def on_skeleton(sk, lines):
    """Lines in the skeleton's order -> paragraphs (a paragraph starts at the paragraph-first flag or a new folio)."""
    paras, cur, fol = [], None, None
    for i, ws in enumerate(lines[:len(sk['lines'])]):
        if sk['par_initial'][i] or sk['folio'][i] != fol or cur is None:
            cur, fol = {'page': sk['folio'][i], 'lines': []}, sk['folio'][i]
            paras.append(cur)
        cur['lines'].append([w if w else '' for w in ws])
    return paras


def b_real(sk):
    return on_skeleton(sk, sk['lines'])


def shifted(sk, k):
    """Currier B's own words with every line break moved k words along the paragraph (same line lengths)."""
    out = []
    for p in b_real(sk):
        stream = [w for ws in p['lines'] for w in ws]
        stream = stream[k:] + stream[:k]
        lines, i = [], 0
        for ws in p['lines']:
            lines.append(stream[i:i + len(ws)])
            i += len(ws)
        out.append({'page': p['page'], 'lines': lines})
    return out


def timm(sk, seed):
    import naibbe_harness as H
    g = H.Timm(sk['lines'], sk['folio'])
    return on_skeleton(sk, g.generate(sk['lines'], np.random.default_rng(seed)))


def naibbe(sk, seed, state={}):
    import naibbe_harness as H
    if 'm' not in state:
        state['m'] = H.load_version('GV1')
        state['pt'] = H.plaintext('P-REC', state['m'])
    toks, _ = H.gen_stream(state['m'], state['pt'], seed, sk['n_certain'], False)
    return on_skeleton(sk, H.pour(toks, sk['lines']))


GRILLE = ('EXTENDED/random/d2/continue/keep/noredraw/full/V0',      # not excluded in PHASE_778 (C2096)
          'STEELMAN/chain/d2/continue/keep/noredraw/full/V0',       # not excluded in PHASE_778 (C2096)
          'PUBLISHED/random/d2/reset/keep/noredraw/restricted/V0',  # the published form, each line restarts
          'EXTENDED/random/d2/reset/keep/noredraw/full/V0')         # the same walk as the first, with line restart


def grille_variants():
    """Four named variants: the two that PHASE_778 did not exclude, and two with the 'reset' line-start rule (each
    line starts in the first column a few rows down)."""
    import run778
    by = {v['name']: v for v in run778.variants()}
    return [by[n] for n in GRILLE]


def scramble(paras, rng):
    """Smoke runs only: line order shuffled inside each paragraph, so that no real statistic of a control is seen."""
    return [dict(p, lines=[p['lines'][i] for i in rng.permutation(len(p['lines']))]) for p in paras]


def scramble_starts(paras, rng):
    """Smoke runs only: the first words of a paragraph's lines are exchanged among those lines, which breaks any
    link between a line's start and its body."""
    out = []
    for p in paras:
        idx = rng.permutation(len(p['lines']))
        out.append(dict(p, lines=[[p['lines'][j][0]] + ws[1:] for ws, j in zip(p['lines'], idx)]))
    return out


def grille(sk, v, seed, state={}):
    import grille778 as X
    parser = v['cfg']['parser']
    if parser not in state:
        state[parser] = X.inventory(sk, parser)
    lines, _ = X.generate(sk, state[parser], {**v['family'], **v['cfg']}, np.random.default_rng(seed))
    return on_skeleton(sk, lines)


def minimal_device(sk, seed, state={}):
    _add(PH / 'PHASE_779_MINIMAL_DEVICE' / 'scripts')
    import mind779 as M
    if 'T' not in state:
        fid = json.load(open(PH / 'PHASE_779_MINIMAL_DEVICE' / 'results' / 'fidelity779.json', encoding='utf-8'))
        state['sk'] = M.skeleton()
        state['T'] = M.spec_tables(state['sk'], kappa=fid.get('kappa_selected', 0.5), kz=M.KZ)
    lines = M.generate_mh(state['sk'], state['T'], rung='R2', stock='L', rng=np.random.default_rng(seed), sweeps=10,
                          init='seq')
    lines = lines[0] if isinstance(lines, tuple) else lines
    return on_skeleton(sk, lines)
