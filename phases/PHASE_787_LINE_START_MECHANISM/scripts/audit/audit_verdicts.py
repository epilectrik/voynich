#!/usr/bin/env python3
"""PHASE_787 confirmation pass: exercise every branch of run787's verdict block (copied verbatim below) on
constructed results, with the real cal787.json. No data are read."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run787 as RUN  # noqa: E402  (imports only; main() is not called)

cal = json.load(open(HERE.parents[1] / 'results' / 'cal787.json', encoding='utf-8'))['cells']
FS, ALPHA, ALPHA_GUARD, f_of_share = RUN.FS, RUN.ALPHA, RUN.ALPHA_GUARD, RUN.f_of_share


def block(res):
    v = {}
    for lang in 'AB':
        b = res['break'][f'ZL_{lang}']
        curve = [(cal[f'{lang}|made|{f}']['effective_f'], cal[f'{lang}|made|{f}']['Q2_share'][0]) for f in FS]
        half = cal[f'{lang}|made|0.5']['Q2_share'][0]
        q = b['Q2']
        if not b['deficit'] > 0:
            v[f'BREAK_{lang}'] = 'NO DEFICIT'
        elif q['ci_low'] >= half:
            v[f'BREAK_{lang}'] = f'EARLY BREAK ACCOUNTS FOR THE DEFICIT (share {q["share"]:+.2f})'
        elif q['ci_low'] > 0:
            v[f'BREAK_{lang}'] = f'EARLY BREAK ACCOUNTS FOR PART OF THE DEFICIT (share {q["share"]:+.2f}, f about {f_of_share(curve, q["share"]):.2f})'
        else:
            v[f'BREAK_{lang}'] = f'EARLY BREAK: NOT DETECTED (share {q["share"]:+.2f}; upper bound {q["ci_high"]:+.2f}, f at most about {f_of_share(curve, q["ci_high"]):.2f})'
        k1, k3 = res['first_word'][f'ZL_{lang}']['K'], res['third_word'][f'ZL_{lang}']['K']
        if k1['p_two_sided'] >= ALPHA:
            v[f'K_{lang}'] = 'NO LIKENESS OR UNLIKENESS BENEATH THE FIRST GLYPH DETECTED'
        else:
            same = k3['p_two_sided'] < ALPHA_GUARD and np.sign(k3['z']) == np.sign(k1['z'])
            word = 'ALIKE' if k1['z'] > 0 else 'UNLIKE'
            v[f'K_{lang}'] = (f'{word}, NOT SEPARATED FROM ADJACENT-LINE LIKENESS' if same else
                              f'{word} UNDERNEATH THE FIRST GLYPH')
        n = res['first_word'][f'ZL_{lang}']['nesting']
        v[f'NEST_{lang}'] = ('PREFIXED START (partly unblinded)' if n['p_high'] < ALPHA else 'PREFIXED START: NOT DETECTED')
    return v


def fake(deficit, share, lo, hi, p1, z1, p3, z3, pn):
    one = {'deficit': deficit, 'Q2': {'share': share, 'ci_low': lo, 'ci_high': hi}}
    return {'break': {f'ZL_{l}': one for l in 'AB'},
            'first_word': {f'ZL_{l}': {'K': {'p_two_sided': p1, 'z': z1}, 'nesting': {'p_high': pn}} for l in 'AB'},
            'third_word': {f'ZL_{l}': {'K': {'p_two_sided': p3, 'z': z3}} for l in 'AB'}}


for args in ((-1, float('nan'), float('nan'), float('nan'), 0.5, 0, 0.5, 0, 0.5),
             (80, 1.1, 0.95, 1.3, 0.001, 3.5, 0.01, 2.8, 0.001),
             (80, 0.35, 0.12, 0.6, 0.001, -3.5, 0.01, 2.8, 0.2),
             (80, 0.05, -0.15, 0.25, 0.001, -3.5, 0.2, -1.0, 0.2),
             (80, 2.0, 1.5, 3.0, 0.5, 0, 0.5, 0, 0.5)):
    print(args[:4], json.dumps(block(fake(*args))))
