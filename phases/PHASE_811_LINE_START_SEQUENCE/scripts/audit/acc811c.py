"""Acceptance of the primary N per paragraph (depends only on multiset, unreadable slots and the same-start count;
computed on a null-resampled base, so no real-order information beyond the published counts)."""
import sys, numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_811_LINE_START_SEQUENCE\scripts')
import lsq811 as Q
try:
    import psutil; psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass
rng = np.random.default_rng(4)
for tr, paras in (('ZL', Q.L6.load_zl()), ('H', Q.L6.load_h())):
    for lang in ('B', 'A'):
        d = Q.interior_corpus(paras, lang)
        base = Q.resample_null(d['seqs'], rng)
        acc = []
        for s in base:
            r = np.flatnonzero(s >= 0); tgt = Q.same_adj(s); hit = tot = 0
            for _ in range(10):
                idx = np.tile(np.arange(len(s)), (20000, 1))
                idx[:, r] = r[np.argsort(rng.random((20000, len(r))), axis=1)]
                t = s[idx]
                hit += int(np.sum(np.sum((t[:, 1:] == t[:, :-1]) & (t[:, 1:] >= 0), axis=1) == tgt)); tot += 20000
            acc.append(hit / tot)
        acc = np.array(acc)
        o = np.argsort(acc)[:3]
        print(f'{tr} {lang}: min acceptance {acc.min():.2e}; 3 lowest {[(round(acc[i],5), len(base[i])) for i in o]}; '
              f'paragraphs needing >2e6 proposals for 5000 draws: {int(np.sum(5000/np.maximum(acc,1e-9) > 2e6))}', flush=True)
