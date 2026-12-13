# Audit diagnostic C (controls only): V5hd = per-half register fit (V5h) + one dummy per transcript distance (V5d).
import sys, time, zlib, json
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diag_b as D  # noqa: E402


def run(args):
    label, pages, blocks = args
    t0 = time.time()
    s = D.Stat(pages, blocks, D._FK, 'V5d')   # distance-dummy projections
    s.v = 'V5h'                                # per-half register fit in value()
    rng = np.random.default_rng(809)
    tot = Counter(t for p in pages for t in p)
    fams = sorted({D._FK.family(t) for t in tot})
    masks = [{f: bool(x) for f, x in zip(fams, rng.random(len(fams)) < 0.5)} for _ in range(D.M)]
    for b in s.st.B:
        b['_fammask'] = [np.array([mk[D._FK.family(t)] for t in b['types']], dtype=bool) for mk in masks]
    Ns = s.counts(pages)
    obs, Es = s.value(Ns, return_E=True)
    rng = np.random.default_rng(zlib.crc32(label.encode()) + 1)
    nul = []
    for _ in range(D.R):
        Nb = []
        for N, E in zip(Ns, Es):
            X = np.zeros_like(N)
            for a in range(N.shape[0]):
                X[a] = rng.multinomial(int(N[a].sum()), E[a] / E[a].sum())
            Nb.append(X)
        nul.append(s.value(Nb))
    nul = np.array(nul)
    sd = nul.std(ddof=1)
    return label, 'V5hd', obs, float(nul.mean()), float(sd), float((obs - nul.mean()) / sd), time.time() - t0


def main():
    D.idle()
    import gen809 as G
    sk = G.skeleton()
    blocks = [b for b in sk['blocks'] if len(b) >= 10]
    bb = G.Backbone(sk)
    corpora = []
    for kind, kw, s in (('G2', {'kappa': 0.25}, 1), ('G2', {'kappa': 0.25}, 3),
                        ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'bound'}, 0),
                        ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'bound'}, 1),
                        ('REGX', {'R': 5, 'kappa': 0.25}, 0)):
        lab = G.label_hi(kind, kw)
        seed = zlib.crc32(lab.encode()) if s == 0 else 1000 * s + zlib.crc32(lab.encode()) % 997
        lines = bb.make(kind, np.random.default_rng(seed), **kw)
        corpora.append((f'HI {lab} s{s}', G.pages_of(lines, sk['folios'], sk['order'])))
    b_counter = Counter(w for ln in sk['B'] for w in ln if w is not None)
    fp = G.FormPool(b_counter, n_synth=150000)
    works = G.load_works()
    for wid, k in (('treasure_pore_men_1526', 4), ('hildegard_physica', 4), ('brunschwig_1512_v', 16)):
        rng = np.random.default_rng(zlib.crc32(f'{wid}|CB-S|{k}'.encode()))
        stream = G.stretch(works[wid]['tokens'], sk['n'], rng)
        enc = G.cb_synth(stream, k, rng, fp)
        corpora.append((f'HC CB-S k={k} {wid}', G.pages_of(G.pour(enc, sk['B']), sk['folios'], sk['order'])))
    logf = open(HERE / 'diag_c_log.txt', 'w', encoding='utf-8')
    with Pool(8, initializer=D.init) as pool:
        for r in pool.imap_unordered(run, [(lab, pg, blocks) for lab, pg in corpora]):
            msg = f'{r[0]:45s} {r[1]:4s} obs {r[2]:+.3f} null {r[3]:+.3f} ({r[4]:.3f}) z {r[5]:+6.2f} ({r[6]:.0f}s)'
            print(msg, flush=True); logf.write(msg + '\n'); logf.flush()


if __name__ == '__main__':
    main()
