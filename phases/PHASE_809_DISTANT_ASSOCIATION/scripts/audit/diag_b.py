# Audit diagnostic B (controls only; nothing computed on Currier B):
# V5 as drafted vs four modifications, on size controls (G0, G1, G2, AR-T bound, REG, REGX) and power controls (CB-S).
#   V5   as drafted (IPF 60 iterations, Pearson residuals, 3 distance bins in block index)
#   V5c  IPF run to 400 iterations (convergence check); bootstrap drawn from the 400-iteration fit
#   V5h  register model fitted separately within each vocabulary half (removes the cross-half mirror of level margins)
#   V5d  one dummy per transcript-order distance instead of 3 bins in block index
#   V5n  cosine-normalised page-pair similarity (S_pq divided by the two residual norms within the half)
import sys, time, zlib, json
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
import numpy as np

ROOT = Path(r'C:/git/epilectrik/voynich')
SC = ROOT / 'phases' / 'PHASE_809_DISTANT_ASSOCIATION' / 'scripts'
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(SC))
M = 10
R = 40
_FK = None


def idle():
    try:
        import psutil; psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def init():
    global _FK
    idle()
    import core809 as C
    _FK = C.FormKeys()


def pearson(N, E):
    return np.divide(N - E, np.sqrt(E), out=np.zeros_like(N), where=E > 0)


def corr(a, c):
    sa, sc = a.std(), c.std()
    return 0.0 if sa == 0 or sc == 0 else float(np.dot(a - a.mean(), c - c.mean()) / (len(a) * sa * sc))


class Stat:
    def __init__(self, pages, blocks, fk, variant):
        import core809 as C
        self.C = C
        self.v = variant
        self.st = C.IPFSVC(pages, blocks, fk, seed=809, m_splits=M)
        self.iters = 400 if variant == 'V5c' else 60
        self.Q = []
        for blk, b in zip(blocks, self.st.B):
            pr = b['pr']
            if variant == 'V5d':
                d = np.array([blk[j] - blk[i] for i, j in pr])
                vals = sorted(set(d.tolist()))
                n = len(blk)
                D = np.zeros((len(pr), 1 + n + len(vals)))
                D[:, 0] = 1
                for r, (i, j) in enumerate(pr):
                    D[r, 1 + i] += 1; D[r, 1 + j] += 1
                    D[r, 1 + n + vals.index(d[r])] = 1
                self.Q.append(np.eye(len(pr)) - D @ np.linalg.pinv(D))
            else:
                self.Q.append(b['Q'])

    def counts(self, pages):
        return [self.st.counts(pages, b) for b in self.st.B]

    def fit(self, N, b, cols=None):
        if cols is None:
            return self.C.ipf_fit(N, b['parts'], iters=self.iters, tol=1e-10 if self.iters > 60 else 1e-7)
        P = type('P', (), {})()
        P.levels = [lv[cols] for lv in b['parts'].levels]
        return self.C.ipf_fit(N[:, cols], P, iters=self.iters)

    def value(self, Ns, return_E=False):
        comps = [[] for _ in range(M)]
        Es = []
        for b, N, Q in zip(self.st.B, Ns, self.Q):
            E = self.fit(N, b)
            Es.append(E)
            pr = b['pr']
            ana = b['h1'][0] | b['h2'][0]
            if self.v == 'V5h':
                famhalf = None
            Rfull = pearson(N, E)
            for m in range(M):
                h1, h2 = b['h1'][m], b['h2'][m]
                if self.v == 'V5h':
                    # all types of the family half (analysed or not) define the half's register fit
                    full1 = np.array([b['_fammask'][m][t] for t in range(N.shape[1])], dtype=bool)
                    c1 = np.where(full1)[0]; c2 = np.where(~full1)[0]
                    R1 = np.zeros_like(N); R2 = np.zeros_like(N)
                    E1 = self.fit(N, b, c1); E2 = self.fit(N, b, c2)
                    R1[:, c1] = pearson(N[:, c1], E1); R2[:, c2] = pearson(N[:, c2], E2)
                    A, Bm = R1[:, h1], R2[:, h2]
                else:
                    A, Bm = Rfull[:, h1], Rfull[:, h2]
                v1 = np.einsum('ij,ij->i', A[pr[:, 0]], A[pr[:, 1]])
                v2 = np.einsum('ij,ij->i', Bm[pr[:, 0]], Bm[pr[:, 1]])
                if self.v == 'V5n':
                    n1 = np.linalg.norm(A, axis=1); n2 = np.linalg.norm(Bm, axis=1)
                    v1 = v1 / np.maximum(n1[pr[:, 0]] * n1[pr[:, 1]], 1e-12)
                    v2 = v2 / np.maximum(n2[pr[:, 0]] * n2[pr[:, 1]], 1e-12)
                comps[m].append((Q @ v1, Q @ v2))
        cs = [corr(np.concatenate([x for x, _ in per]), np.concatenate([y for _, y in per])) for per in comps]
        return (float(np.mean(cs)), Es) if return_E else float(np.mean(cs))


def run(args):
    label, pages, blocks, variant = args
    t0 = time.time()
    s = Stat(pages, blocks, _FK, variant)
    if variant == 'V5h':
        # family-half masks over ALL block types (needed for the per-half register fit)
        import core809 as C
        rng = np.random.default_rng(809)
        tot = Counter(t for p in pages for t in p)
        fams = sorted({_FK.family(t) for t in tot})
        masks = [{f: bool(x) for f, x in zip(fams, rng.random(len(fams)) < 0.5)} for _ in range(M)]
        for b in s.st.B:
            b['_fammask'] = [np.array([mk[_FK.family(t)] for t in b['types']], dtype=bool) for mk in masks]
    Ns = s.counts(pages)
    obs, Es = s.value(Ns, return_E=True)
    rng = np.random.default_rng(zlib.crc32(label.encode()) + 1)
    nul = []
    for _ in range(R):
        Nb = []
        for N, E in zip(Ns, Es):
            X = np.zeros_like(N)
            for a in range(N.shape[0]):
                X[a] = rng.multinomial(int(N[a].sum()), E[a] / E[a].sum())
            Nb.append(X)
        nul.append(s.value(Nb))
    nul = np.array(nul)
    sd = nul.std(ddof=1)
    return label, variant, obs, float(nul.mean()), float(sd), float((obs - nul.mean()) / sd), time.time() - t0


def main():
    idle()
    import core809 as C
    import gen809 as G
    sk = G.skeleton()
    blocks = [b for b in sk['blocks'] if len(b) >= 10]
    bb = G.Backbone(sk)
    corpora = []
    settings = [('G0', {}, 1), ('G0', {}, 2), ('G1', {'kappa': 0.25}, 1), ('G2', {'kappa': 0.25}, 0),
                ('G2', {'kappa': 0.25}, 1), ('G2', {'kappa': 0.25}, 2), ('G2', {'kappa': 0.25}, 3),
                ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'bound'}, 0),
                ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'bound'}, 1),
                ('REG', {'R': 5, 'kappa': 0.25}, 0), ('REGX', {'R': 5, 'kappa': 0.25}, 0)]
    for kind, kw, s in settings:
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
    print(f'{len(corpora)} corpora built', flush=True)
    tasks = [(lab, pg, blocks, v) for lab, pg in corpora for v in ('V5', 'V5c', 'V5h', 'V5d', 'V5n')]
    tasks.sort(key=lambda t: {'V5h': 0, 'V5c': 1}.get(t[3], 2))
    res = []
    logf = open(OUT / 'diag_b_log.txt', 'w', encoding='utf-8')
    with Pool(7, initializer=init) as pool:
        for r in pool.imap_unordered(run, tasks):
            res.append(r)
            msg = f'{r[0]:45s} {r[1]:4s} obs {r[2]:+.3f} null {r[3]:+.3f} ({r[4]:.3f}) z {r[5]:+6.2f} ({r[6]:.0f}s)'
            print(msg, flush=True); logf.write(msg + '\n'); logf.flush()
            (OUT / 'diag_b.json').write_text(json.dumps(res, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
