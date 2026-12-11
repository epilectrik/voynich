# Post hoc audit check (lean-expert results check), PHASE_811, part 4: a first-order chain fitted to B, shrunk toward
# the marginal so that its lag-1 strength is near B's; what does lag 2 look like then? Descriptive only.
import sys, time
import numpy as np
sys.path.insert(0, r'C:/Users/EPILEC~1/AppData/Local/Temp/claude/157221c08219ed8f/07456414-9a20-4b3e-a016-e12d400193fc/scratchpad')
from a1 import build, Q, L6
try:
    import psutil; psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass
paras = L6.load_zl()
d, lines, meta = build(paras, 'B')
seqs = d['seqs']
rng = np.random.default_rng(8116)
Kc = len(d['names'])
Tm = np.full((Kc, Kc), 0.1)
for s in seqs:
    for a, b in zip(s[:-1], s[1:]):
        if a >= 0 and b >= 0: Tm[a, b] += 1
P = Tm / Tm.sum(1, keepdims=True)
lab = np.concatenate(seqs); marg = np.bincount(lab[lab >= 0], minlength=Kc) / np.sum(lab >= 0)
Pm = np.tile(marg, (Kc, 1)); np.fill_diagonal(Pm, np.diag(P)); Pm /= Pm.sum(1, keepdims=True)   # keep the avoidance

def plant(lam):
    PP = (1 - lam) * P + lam * Pm
    out = []
    for s in seqs:
        t = np.empty(len(s), dtype=np.int64); x = s[0] if s[0] >= 0 else rng.choice(Kc, p=marg)
        for i in range(len(s)):
            t[i] = x; x = rng.choice(Kc, p=PP[x])
        t[s < 0] = -1; out.append(t)
    return out
for lam in (0.2, 0.28):
    Z = []; t0 = time.time()
    while len(Z) < 100:
        try:
            e = Q.evaluate(plant(lam), d, rng, nnull=500, lag2=True)
        except Q.SlowSampler:
            continue
        Z.append((e['G2']['z'], e['ASYM']['z'], e['G2L2']['z']))
    Z = np.array(Z); near = np.abs(Z[:, 0] - 6.38) <= 2
    print('lam %.2f: G2 z median %+.1f [%+.1f,%+.1f]  ASYM %+.1f  G2L2 median %+.2f [%+.2f,%+.2f]  share G2L2<=-0.26 %.2f; G2-near n %d share %.2f median %+.2f  (%.0f s)' % (
        lam, *np.quantile(Z[:, 0], (.5, .1, .9)), np.median(Z[:, 1]), *np.quantile(Z[:, 2], (.5, .1, .9)), np.mean(Z[:, 2] <= -0.26),
        near.sum(), np.mean(Z[near, 2] <= -0.26) if near.any() else np.nan, np.median(Z[near, 2]) if near.any() else np.nan, time.time() - t0), flush=True)
