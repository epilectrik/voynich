#!/usr/bin/env python3
"""PINNED (confirmation pass E4): its logged numbers came from lsq814.py as committed at ee3c06f0 (the v1 API:
plant(), _choose_copy(upper, g, lex, rng, target)). With the v2 library it does not reproduce them (it fails or
places no copies). To re-run it: git show ee3c06f0:phases/PHASE_814_LINE_START_COPY_MATERIAL/scripts/lsq814.py.

Lean design audit (PHASE_814): references built on B_POS (B's own words, interior first words exchanged among
interior lines of the same paragraph and glyph; edge lines 2, 3, n keep theirs). Scrambled draws only; B's real
interior order is never scored. Copies added top-down as in lsq814.plant: at COPY_LT's cell rates, and at a flat
per-pair rate matching the authors' copier's realised changed-glyph copies (about 117 per member, PHASE_813 timing
members of ts_align100; 117/435 = 0.27 of B's off pairs)."""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import lsq814 as L
S = L.S
R = int(sys.argv[1]) if len(sys.argv) > 1 else 100
sk = S.skeleton(); merged = S.merged_flags(sk)
pB = S.paragraphs(sk, sk['lines'], merged)
lex = L.lexicon(pB); rates = L.link_rates(L.b_cells()); targets = L.author_kin_targets(sk, merged)
def b_pos(rng):
    paras = [{**p, 'lines': [list(ws) for ws in p['lines']]} for p in pB]
    for sp in L.scored_paragraphs(paras):
        body, inter = sp['body'], set(sp['interior'])
        cls = {}
        for i, ws in enumerate(body):
            if i in inter and ws and L.scoreable(ws[0]):
                cls.setdefault(L.u1(ws[0]), []).append(i)
        for idx in cls.values():
            w = [body[i][0] for i in idx]
            for i, j in zip(idx, rng.permutation(len(idx))):
                body[i][0] = w[j]
    return paras
def copies(paras, rng, share=None, scale=1.0):
    lab = rates['labels']; nc = 0
    for sp in L.scored_paragraphs(paras):
        body, inter = sp['body'], sp['interior']
        for i in inter[1:]:
            up, lo = body[i - 1], body[i]
            if not (up and lo and L.scoreable(up[0]) and L.scoreable(lo[0])):
                continue
            ca, cb = L.fk_index(L.u1(up[0]), lab), L.fk_index(L.u1(lo[0]), lab)
            if ca == cb:
                continue
            p = share if share is not None else rates['rate'][ca, cb] * scale
            if rng.random() >= p:
                continue
            w = L._choose_copy(up[0], L.u1(lo[0]), lex, rng, float(targets[int(rng.integers(len(targets)))]))
            if w is not None:
                lo[0] = w; nc += 1
    return paras, nc
res = {}
for k, (name, kw) in enumerate([('B_POS', None), ('B_POS+COPY_LT', dict()), ('B_POS+COPY_LT_HALF', dict(scale=0.5)),
                                 ('B_POS+COPY_GEN117', dict(share=117 / 435))]):
    v, ncs = [], []
    for m in range(R):
        rng = np.random.default_rng([814, 8000 + k, m])
        paras = b_pos(rng)
        nc = 0
        if kw is not None:
            paras, nc = copies(paras, rng, **kw)
        r = L.measure(paras, np.random.default_rng([814, 8100 + k, m]), L.NPERM)
        v.append(r['KOFF']['excess']); ncs.append(nc)
    v = np.array(v); res[name] = v
    print(f'{name:20s} copies median {np.median(ncs):.0f}; KOFF excess median {np.median(v):+.4f} '
          f'[q05 {np.quantile(v,.05):+.4f}, q95 {np.quantile(v,.95):+.4f}]', flush=True)
print('gate on B_POS base (COPY_LT q05 > B_POS q95):', np.quantile(res['B_POS+COPY_LT'], .05) > np.quantile(res['B_POS'], .95))
