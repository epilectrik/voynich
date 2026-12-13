import sys, numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_811_LINE_START_SEQUENCE\scripts')
import lsq811 as Q
rng = np.random.default_rng(int(sys.argv[1]))
d = Q.interior_corpus(Q.L6.load_zl(), 'B')
mins = []
for rep in range(60):
    pl = Q.plant_reversible(d['seqs'], d, 1.0, rng)
    worst = 1.0; wl = None
    for s in pl:
        t = Q.same_adj(s)
        P = np.argsort(rng.random((20000, len(s))), axis=1)
        u = s[P]
        dd = np.sum((u[:, 1:] == u[:, :-1]) & (u[:, 1:] >= 0), axis=1)
        a = np.mean(dd == t)
        if a < worst:
            worst, wl = a, (len(s), t)
    mins.append((worst, wl))
w = np.array([m[0] for m in mins])
print('min acceptance over paragraphs, 60 eps-1.0 replicates: quantiles', np.quantile(w, [0, .05, .25, .5]).round(5),
      'replicates with a paragraph below 1e-4:', int(np.sum(w < 1e-4)), [m for m in mins if m[0] < 1e-3][:5])
