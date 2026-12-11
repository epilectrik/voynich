"""Confirmation-pass check (B and B-derived plants only; no generator run): power of a pooled line-above statistic
X_ROW_S (independence G2, diagonal included, between the first glyph of every word 2..n of line N and the start of
line N+1; FK coding; same N draws) against cal812's COPY plant, beside the registered X_W2_S_FK and X_L_S_FK."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np

sys.path.insert(0, r'C:/git/epilectrik/voynich/phases/PHASE_812_LINE_START_GENERATORS/scripts')
import lsq812 as S
import cal812 as C
Q = S.Q
NN = 300


def row_stat(paras, rng, nnull):
    d = Q.interior_corpus(paras, 'B')
    dfk = S.recode(d)
    code = {v: k for k, v in d['names'].items()}
    ps = [p for p in paras if p['lang'] == 'B' and len(p['lines']) - 1 >= 3]
    lines = [p['lines'][1:][2:-1] for p in ps if len(p['lines'][1:]) - 3 >= 3]
    Kt = dfk['K']
    mats = []
    for ls in lines:
        M = np.zeros((len(ls), Kt))
        for i, ws in enumerate(ls):
            for w in ws[1:]:
                u = S.L6.eva_units(w) if w else []
                if not u or u[0] == '@':
                    continue
                g = code.get(u[0], -1)
                t = dfk['tcode'].get(g, dfk['other']) if g >= 0 else dfk['other']
                M[i, t] += 1
        mats.append(M)
    seqs = d['seqs']
    idx = Q.null_index(seqs, nnull, rng)
    idx = [np.vstack([np.arange(len(s))[None, :], i]) for s, i in zip(seqs, idx)]
    T = np.zeros((nnull + 1, Kt, Kt))
    for s, M, ix in zip(seqs, mats, idx):
        st = Q.to_table_codes(s[None, :], dfk)[0]
        A = M[ix[:, :-1]]
        b = st[ix[:, 1:]]
        oh = np.zeros(b.shape + (Kt,))
        ok = b >= 0
        oh[ok, b[ok]] = 1.0
        T += np.einsum('ntk,ntj->nkj', A, oh)
    r, c = T.sum(2, keepdims=True), T.sum(1, keepdims=True)
    Mx = r * c / np.maximum(T.sum((1, 2), keepdims=True), 1)
    with np.errstate(divide='ignore', invalid='ignore'):
        g2 = 2 * np.sum(np.where(T > 0, T * np.log(T / np.where(Mx > 0, Mx, 1)), 0.0), axis=(1, 2))
    return float((g2[0] - g2[1:].mean()) / g2[1:].std())


_G = {}


def _init(pB):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    _G['pB'] = pB


def one(task):
    name, m = task
    rng = np.random.default_rng([9812, len(name), m])
    ps = C.copy_plant(_G['pB'], rng) if name == 'COPY' else C.neg(_G['pB'], rng) if name == 'NEG' else C.pos(_G['pB'], rng)
    try:
        return name, row_stat(ps, rng, NN)
    except S.Q.SlowSampler:
        return name, float('nan')


if __name__ == '__main__':
    sk = S.skeleton()
    pB = S.paragraphs(sk, sk['lines'], S.merged_flags(sk))
    b = row_stat(pB, np.random.default_rng([812, 99, 0]), NN)
    print(f'B X_ROW_S z {b:+.2f}', flush=True)
    tasks = [(n, m) for n in ('COPY', 'NEG', 'POS') for m in range(100)]
    out = {}
    with Pool(6, initializer=_init, initargs=(pB,)) as pool:
        for n, z in pool.imap_unordered(one, tasks, chunksize=5):
            out.setdefault(n, []).append(z)
    for n, zs in out.items():
        zs = np.array(zs); zs = zs[np.isfinite(zs)]
        print(f'{n}: X_ROW_S median {np.median(zs):+.2f} q05 {np.quantile(zs, .05):+.2f} q95 {np.quantile(zs, .95):+.2f}; '
              f'members <= B {int(np.sum(zs <= b))} of {len(zs)}', flush=True)
