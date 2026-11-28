import sys, numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_783_DIAGRAM_SET_ALIGNMENT\scripts')
import dia783 as d
rng = np.random.default_rng(5)
pool = d.zodiac_pool()
names = sorted({w for w in pool if len(d.units(w)) >= 4})
for lam in (0.0, 1.0, 2.0):
    c = {1.0: 0, 0.5: 0, 0.25: 0, 0.0: 0}
    for _ in range(20000):
        w = names[rng.integers(len(names))]
        a = tuple(d.units(d.n1(w))); b = tuple(d.units(d.n1(d.edits(w, rng, lam))))
        c[d.word_score(a, b)] += 1
    n = sum(c.values())
    print(f'lam={lam}: identical {c[1.0]/n:.3f}  one-unit {c[0.5]/n:.3f}  short-identical {c[0.25]/n:.3f}  lost {c[0.0]/n:.3f}')
# share of name-pool words that fall below 4 units after N1
print('names <4 units after N1:', np.mean([len(d.units(d.n1(w))) < 4 for w in names]).round(3), 'of', len(names))
