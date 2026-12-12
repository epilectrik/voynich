#!/usr/bin/env python3
"""PINNED (confirmation pass E4): its logged numbers came from lsq814.py as committed at ee3c06f0 (the v1 API:
plant(), _choose_copy(upper, g, lex, rng, target)). With the v2 library it does not reproduce them (it fails or
places no copies). To re-run it: git show ee3c06f0:phases/PHASE_814_LINE_START_COPY_MATERIAL/scripts/lsq814.py.

Lean design audit (PHASE_814). No statistic of B's real start-word order is computed.
C1 composition: exchange-class sizes, pool lines 2..n against interior only.
C2 position leakage of X: B_POS = B with interior first words exchanged only among interior lines of the same
   paragraph and glyph (edge lines 2, 3, n keep their words); one scrambled draw per member; KOFF/K1OFF under X.
   Mean excess over draws = bias of X from position effects in a world with no interior adjacency.
C3 copy realism: realised kin of COPY_LT copies; COPY_LT with copy candidates restricted to B's line-start types.
C4 copy count: generator's realised changed-glyph aligned copies on scored interior lag-1 pairs (timing members,
   composition only); a COPY plant at that share (uniform over FK-off pairs); COPY_LT at rate_scale 0.27 (about the
   positive excess beyond its null, 22 of 81.8)."""
import sys, json, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import lsq814 as L
T, S = L.T, L.S
R = int(sys.argv[1]) if len(sys.argv) > 1 else 100
sk = S.skeleton(); merged = S.merged_flags(sk)
pB = S.paragraphs(sk, sk['lines'], merged)
lex = L.lexicon(pB); rates = L.link_rates(L.b_cells())
targets = L.author_kin_targets(sk, merged)
out = {}

# C1
sps = L.scored_paragraphs(pB)
n_int, n_int_ex_pool, n_int_ex_interior = 0, 0, 0
for sp in sps:
    body, inter = sp['body'], set(sp['interior'])
    lab = {i: L.u1(ws[0]) for i, ws in enumerate(body) if ws and L.scoreable(ws[0])}
    for i in inter:
        if i not in lab:
            continue
        n_int += 1
        same_pool = [j for j in lab if j != i and lab[j] == lab[i]]
        same_int = [j for j in same_pool if j in inter]
        n_int_ex_pool += bool(same_pool)
        n_int_ex_interior += bool(same_int)
print(f'C1 scoreable interior lines {n_int}; with a same-glyph partner in lines 2..n {n_int_ex_pool}; '
      f'in interior only {n_int_ex_interior}')
out['C1'] = dict(interior=n_int, partner_pool=n_int_ex_pool, partner_interior=n_int_ex_interior)

# C2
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
t0 = time.time()
ex = {s: [] for s in L.STATS}
for m in range(R):
    r = L.measure(b_pos(np.random.default_rng([814, 4000, m])), np.random.default_rng([814, 4001, m]), L.NPERM)
    for s in L.STATS:
        ex[s].append(r[s]['excess'])
for s in L.STATS:
    v = np.array(ex[s]); print(f'C2 B_POS {s:6s} excess mean {v.mean():+.4f} (se {v.std()/np.sqrt(len(v)):.4f}) '
                               f'median {np.median(v):+.4f} [q05 {np.quantile(v,.05):+.4f}, q95 {np.quantile(v,.95):+.4f}]')
out['C2'] = {s: float(np.mean(ex[s])) for s in L.STATS}
print(f'   ({time.time()-t0:.0f} s)')

# C3 / C4 plants
def copy_kin_realised(paras_plant, paras_glyph_seq=None):
    ks = []
    return ks
def plant_var(rng, mode, rate_scale=1.0, share=None, lexv=None):
    lx = lexv or lex
    paras = [{**p, 'lines': [list(ws) for ws in p['lines']]} for p in pB]
    sps_ = L.scored_paragraphs(paras)
    for sp in sps_:
        for ws in sp['body']:
            if ws and L.scoreable(ws[0]):
                pool = lex['starts'][L.u1(ws[0])]
                ws[0] = pool[int(rng.integers(len(pool)))]
    lab = rates['labels']; nc = 0; kins = []
    for sp in sps_:
        body, inter = sp['body'], sp['interior']
        for i in inter[1:]:
            up, lo = body[i - 1], body[i]
            if not (up and lo and L.scoreable(up[0]) and L.scoreable(lo[0])):
                continue
            ca, cb = L.fk_index(L.u1(up[0]), lab), L.fk_index(L.u1(lo[0]), lab)
            if ca == cb:
                continue
            p = share if share is not None else rates['rate'][ca, cb] * rate_scale
            if rng.random() >= p:
                continue
            t = float(targets[int(rng.integers(len(targets)))])
            w = L._choose_copy(up[0], L.u1(lo[0]), lx, rng, t)
            if w is not None:
                kins.append(L.kin(up[0], w)); lo[0] = w; nc += 1
    return paras, nc, kins

# C4a: generator's realised changed-glyph aligned copies on interior-interior lag-1 pairs (composition only)
path = L.GEN813 / 'timing_run813_ts_align100.jsonl'
want = {T.gen_seed(L.ENSEMBLES.index('ts_align100'), m) for m in L.TARGET_MEMBERS}
inter = set(T.interior_line_indices(sk, merged))
per_member = []
with open(path, encoding='utf-8') as f:
    for raw in f:
        x = json.loads(raw)
        if x['seed'] not in want or 'error' in x:
            continue
        lines = T.place_member(sk, x['lines'])
        c_int, n_off, c_all = 0, 0, 0
        for i in sorted(inter):
            a = lines[i - 1][0] if lines[i - 1] else None
            b = lines[i][0] if lines[i] else None
            if not (a and b and L.scoreable(a) and L.scoreable(b)):
                continue
            both_int = (i - 1) in inter
            off = L.u1(a) != L.u1(b)
            if both_int and off:
                n_off += 1
            if x['src'][i] == 'A' and off:
                c_all += 1
                if both_int:
                    c_int += 1
        per_member.append((c_all, c_int, n_off))
pm = np.array(per_member)
share_gen = float(pm[:, 1].sum() / pm[:, 2].sum())
print(f'C4a ts_align100 timing members {len(pm)}: changed-glyph aligned copies per member {pm[:,0].mean():.1f} '
      f'(interior-interior {pm[:,1].mean():.1f}); lag-1 interior off pairs per member {pm[:,2].mean():.1f}; '
      f'share {share_gen:.3f}')
out['C4a'] = dict(copies_all=float(pm[:,0].mean()), copies_int=float(pm[:,1].mean()), off_pairs=float(pm[:,2].mean()),
                  share=share_gen)

lex_start = {'starts': lex['starts'], 'types': {g: sorted(set(v)) for g, v in lex['starts'].items()}}
variants = [('COPY_LT', dict(mode='LT')), ('COPY_LT_starttypes', dict(mode='LT', lexv=lex_start)),
            ('COPY_LT_x0.27', dict(mode='LT', rate_scale=0.27)), ('COPY_GENSHARE', dict(mode='LT', share=share_gen)),
            ('COPY_GENSHARE_starttypes', dict(mode='LT', share=share_gen, lexv=lex_start))]
out['plants'] = {}
for k, (name, kw) in enumerate(variants):
    t0 = time.time()
    exs, ncs, kk = [], [], []
    for m in range(R):
        paras, nc, kins = plant_var(np.random.default_rng([814, 5000 + k, m]), **kw)
        r = L.measure(paras, np.random.default_rng([814, 6000 + k, m]), L.NPERM)
        exs.append(r['KOFF']['excess']); ncs.append(nc); kk += kins
    v = np.array(exs)
    print(f'{name:26s} copies median {np.median(ncs):.0f}; realised copy kin mean {np.mean(kk):.3f} '
          f'(target mean {targets.mean():.3f}); KOFF excess median {np.median(v):+.4f} [q05 {np.quantile(v,.05):+.4f}, '
          f'q95 {np.quantile(v,.95):+.4f}] ({time.time()-t0:.0f} s)')
    out['plants'][name] = dict(copies=float(np.median(ncs)), kin=float(np.mean(kk)), median=float(np.median(v)),
                               q05=float(np.quantile(v,.05)), q95=float(np.quantile(v,.95)), ex=[float(x) for x in v])
(HERE.parents[1] / 'results' / 'audit' / 'lean814_checks.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
