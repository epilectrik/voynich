import sys, numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_811_LINE_START_SEQUENCE\scripts')
import lsq811 as Q
rng = np.random.default_rng(3)
d = Q.interior_corpus(Q.L6.load_zl(), 'B')
for eps in (0.5, 1.0):
    worst = []
    for rep in range(5):
        pl = Q.plant_reversible(d['seqs'], d, eps, rng)
        accs = []
        for s in pl:
            t = Q.same_adj(s)
            P = np.argsort(rng.random((4000, len(s))), axis=1)
            u = s[P]
            dd = np.sum((u[:, 1:] == u[:, :-1]) & (u[:, 1:] >= 0), axis=1)
            accs.append(np.mean(dd == t))
        accs = np.array(accs)
        worst.append((accs.min(), np.sum(accs < 1e-3), sum(Q.same_adj(s) for s in pl)))
    print(eps, [(f'{a:.4f}', n, sm) for a, n, sm in worst], flush=True)
