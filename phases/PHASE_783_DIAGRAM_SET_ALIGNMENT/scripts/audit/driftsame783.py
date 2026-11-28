"""Audit-only: 'drift_same' structured null for PHASE_783 v2. Every set is running Currier B paragraph text (as in
drift_B); in addition, one random cross-page pair is drawn from two NON-overlapping windows of ONE page (shared page
vocabulary plus drift). Uses only item word counts of the real sets (from cal783.json). No tested label is loaded."""
import json, sys, time
import numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_783_DIAGRAM_SET_ALIGNMENT\scripts')
import dia783 as d

cal = json.load(open(r'C:\git\epilectrik\voynich\phases\PHASE_783_DIAGRAM_SET_ALIGNMENT\results\cal783.json'))
SIZES = cal['sizes']
btext = d.b_paragraph_text()
rng = np.random.default_rng(78399)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300


def cut(ws, o, sz):
    out = []
    for c in sz:
        out.append(list(ws[o:o + c])); o += c
    return out


def make(fam):
    sizes = SIZES[fam]
    sets, _ = d.simulate(sizes, None, None, rng, 'drift', texts=btext)
    names = list(sizes)
    conf = d.confirmatory_pairs(names)
    a, b = conf[rng.integers(len(conf))]
    na, nb = names[a], names[b]
    la, lb = sum(sizes[na]), sum(sizes[nb])
    pages = [p for p, ws in btext.items() if len(ws) >= la + lb]
    ws = btext[pages[rng.integers(len(pages))]]
    slack = len(ws) - la - lb
    s1 = int(rng.integers(slack + 1)); gap = int(rng.integers(slack - s1 + 1))
    first, second = (na, nb) if rng.random() < 0.5 else (nb, na)
    sets[first] = cut(ws, s1, sizes[first])
    sets[second] = cut(ws, s1 + sum(sizes[first]) + gap, sizes[second])
    return sets


t0 = time.time()
for fam in ('K8', 'K12'):
    k = fired = 0; p05 = {'minP': 0, 'Fisher': 0}; p01 = {'minP': 0, 'Fisher': 0}
    for i in range(N):
        r = d.family_test(make(fam), rng)
        v, g, f = d.verdict(r)
        k += v == d.CORR; fired += bool(f)
        for t in p05:
            p05[t] += r[t] < 0.05; p01[t] += r[t] < 0.01
    print(f'{fam} drift_same n={N}: CORR {k} fired {fired}  p<.05 {p05}  p<.01 {p01}  [{time.time()-t0:.0f}s]', flush=True)
