#!/usr/bin/env python3
"""PHASE_818 design count (marginals and eligibility only; no cross-tabulation of line N's lane state against line
N+1's start is computed). ZL and H, Currier B paragraphs as PHASE_786/788/811 load them."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_788_LINE_START_POSITION' / 'scripts'))
import ls788 as L8  # noqa: E402
L6 = L8.L6


def fam(w):
    if not w or '@' in w or '*' in w:
        return None
    u = L6.eva_units(w)
    if not u or '@' in u:
        return None
    return 'q' if w.startswith('qo') else ('c' if u[0] in ('ch', 'sh') else None)


def last_lane(ws):
    for w in reversed(ws[1:]):
        f = fam(w)
        if f:
            return f
    return None


for src, paras in (('ZL', L6.load_zl()), ('H', L6.load_h() if hasattr(L6, 'load_h') else None)):
    if paras is None:
        print(src, 'loader not found'); continue
    ps = [p for p in paras if p['lang'] == 'B']
    for scope in ('interior811', 'body'):
        n = nx = ny = nb = 0
        for p in ps:
            body = p['lines'][1:]
            if scope == 'interior811':
                if len(p['lines']) - 1 < 3 or len(body) - 3 < 3:
                    continue
                lines = body[2:-1]
            else:
                lines = body
            for a, b in zip(lines, lines[1:]):
                n += 1
                x = last_lane(a)
                y = fam(b[0]) if b else None
                nx += x is not None
                ny += y is not None
                nb += (x is not None and y is not None)
        print(f'{src} B {scope}: pairs {n}; line N has a lane word after word 1: {nx}; line N+1 starts with a lane word: {ny}; both: {nb}')
