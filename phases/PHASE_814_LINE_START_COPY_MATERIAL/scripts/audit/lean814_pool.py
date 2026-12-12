#!/usr/bin/env python3
"""PINNED (confirmation pass E4): its logged numbers came from lsq814.py as committed at ee3c06f0 (the v1 API:
plant(), _choose_copy(upper, g, lex, rng, target)). With the v2 library it does not reproduce them (it fails or
places no copies). To re-run it: git show ee3c06f0:phases/PHASE_814_LINE_START_COPY_MATERIAL/scripts/lsq814.py.

Lean design audit (PHASE_814): (a) interior-only exchange pool on plants and on B_POS (no B real order);
(b) main-reading outcome rates from cal814.json rows (plant worlds placed against GLYPH and COPY_LT, leave-one-out)."""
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

# (b) outcome rates from the rule check rows (no new computation on B)
cal = json.loads((HERE.parents[1] / 'results' / 'cal814.json').read_text(encoding='utf-8'))
rows = cal['rows']; kinds = cal['kinds']
ex = {kd: np.array([r['KOFF']['excess'] for r in rows if r['k'] == k]) for k, kd in enumerate(kinds)}
def lab(b, m):
    m = np.asarray(m); hi, lo = np.sum(m >= b), np.sum(m <= b); Rr = len(m)
    p2 = min(1, 2 * (min(hi, lo) + 1) / (Rr + 1)); q05, q95 = np.quantile(m, [.05, .95])
    if p2 <= 0.01: return ('OUT', 'above' if hi < lo else 'below')
    if q05 <= b <= q95: return ('IN', '')
    return ('TAIL', 'high' if b > q95 else 'low')
def reading(g, c):
    if g == ('OUT', 'below'): return 'UNLIKE'
    if c == ('OUT', 'above'): return 'ABOVE COPY'
    if c == ('OUT', 'below') and g == ('OUT', 'above'): return 'BETWEEN'
    if c == ('OUT', 'below'): return 'GLYPH-LEVEL' + (' (GLYPH tail high)' if g[0] == 'TAIL' else '')
    if g == ('OUT', 'above'): return 'COPY-LEVEL' + (' (COPY tail low)' if c[0] == 'TAIL' else '')
    return 'NOT SEPARATED'
print('(b) main-reading rates, rule-check members as "B" against R=199/200 references (p2<=0.01 = beyond all members)')
for world in kinds:
    out = {}
    for i, b in enumerate(ex[world]):
        g = ex['GLYPH'] if world != 'GLYPH' else np.delete(ex['GLYPH'], i)
        c = ex['COPY_LT'] if world != 'COPY_LT' else np.delete(ex['COPY_LT'], i)
        rd = reading(lab(b, g), lab(b, c)); out[rd] = out.get(rd, 0) + 1
    print(f'   {world:13s}', {k: round(v / len(ex[world]), 3) for k, v in sorted(out.items())})
# where B's excess must fall: thresholds from the rule-check references
g, c = ex['GLYPH'], ex['COPY_LT']
print('   COPY_LT: B "below" needs B < min of 200 =', round(c.min(), 4), '; 0.5% quantile', round(np.quantile(c, .005), 4))
print('   GLYPH: q95', round(np.quantile(g, .95), 4), '; above all 200 =', round(g.max(), 4))

# (a) interior-only pool
def blocks_int(paras, pos=0):
    out = L.blocks(paras, pos)
    sps = {sp['para']: sp for sp in L.scored_paragraphs(paras)}
    for b in out:
        sp = sps[b['para']]
        body = sp['body']; inter = set(sp['interior'])
        sel = [i for i, ws in enumerate(body) if len(ws) > pos and L.scoreable(ws[pos])]
        is_int = np.array([i in inter for i in sel])
        b['classes'] = [c[is_int[c]] for c in b['classes'] if is_int[c].sum() > 1]
    return out
def measure_int(paras, rng):
    st, meta = L.kin_stats(blocks_int(paras), L.NPERM, rng)
    return {k: L.summ(st[k]) for k in L.STATS}, meta
sk = S.skeleton(); merged = S.merged_flags(sk)
pB = S.paragraphs(sk, sk['lines'], merged)
lex = L.lexicon(pB); rates = L.link_rates(L.b_cells()); targets = L.author_kin_targets(sk, merged)
res = {}
for k, kind in enumerate(('GLYPH', 'COPY_LT')):
    v, z = [], []
    for m in range(R):
        paras, _ = L.plant(pB, kind, np.random.default_rng([814, 7000 + k, m]), lex, rates, targets)
        r, meta = measure_int(paras, np.random.default_rng([814, 7100 + k, m]))
        v.append(r['KOFF']['excess']); z.append(r['KOFF']['z'])
    v = np.array(v); res[kind] = v
    print(f'(a) interior-only pool {kind:8s} KOFF excess median {np.median(v):+.4f} [q05 {np.quantile(v,.05):+.4f}, '
          f'q95 {np.quantile(v,.95):+.4f}] z median {np.median(z):+.2f}; exchangeable lines {meta["exchangeable_lines"]}')
print('    gate (COPY_LT q05 > GLYPH q95):', np.quantile(res['COPY_LT'], .05) > np.quantile(res['GLYPH'], .95))
