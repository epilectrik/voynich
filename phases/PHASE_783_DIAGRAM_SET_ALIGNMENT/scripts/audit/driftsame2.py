"""Audit-only rerun of drift_same with diagnostics: is minP carried by the same-page pair, and does it depend on the
gap between the two windows? Item word counts only; no tested label is loaded."""
import json, sys, time
import numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_783_DIAGRAM_SET_ALIGNMENT\scripts')
import dia783 as d
cal = json.load(open(r'C:\git\epilectrik\voynich\phases\PHASE_783_DIAGRAM_SET_ALIGNMENT\results\cal783.json'))
SIZES = cal['sizes']; btext = d.b_paragraph_text()
rng = np.random.default_rng(int(sys.argv[2]))
N = int(sys.argv[1])
def cut(ws, o, sz):
    out = []
    for c in sz:
        out.append(list(ws[o:o + c])); o += c
    return out
t0 = time.time()
for fam in ('K8', 'K12'):
    k = star_is_pair = 0; small = [0, 0]; large = [0, 0]; p01 = 0; p01_star = 0
    for i in range(N):
        sizes = SIZES[fam]; names = list(sizes)
        sets, _ = d.simulate(sizes, None, None, rng, 'drift', texts=btext)
        conf = d.confirmatory_pairs(names)
        a, b = conf[rng.integers(len(conf))]; na, nb = names[a], names[b]
        la, lb = sum(sizes[na]), sum(sizes[nb])
        pages = [p for p, ws in btext.items() if len(ws) >= la + lb]
        ws = btext[pages[rng.integers(len(pages))]]
        slack = len(ws) - la - lb
        s1 = int(rng.integers(slack + 1)); gap = int(rng.integers(slack - s1 + 1))
        first, second = (na, nb) if rng.random() < 0.5 else (nb, na)
        sets[first] = cut(ws, s1, sizes[first]); sets[second] = cut(ws, s1 + sum(sizes[first]) + gap, sizes[second])
        r = d.family_test(sets, rng)
        v, g, f = d.verdict(r)
        hit = v == d.CORR
        same = set(r['best_pair']) == {na, nb}
        k += hit; star_is_pair += hit and same
        p01 += r['minP'] < 0.01; p01_star += (r['minP'] < 0.01) and same
        grp = small if gap < 40 else large
        grp[0] += 1; grp[1] += r['minP'] < 0.01
    print(f'{fam} drift_same n={N}: CORR {k} (on the same-page pair {star_is_pair}); minP<.01 {p01} '
          f'(same-page pair {p01_star}); minP<.01 by gap: <40 words {small[1]}/{small[0]}, >=40 {large[1]}/{large[0]} '
          f'[{time.time()-t0:.0f}s]', flush=True)
