import sys, importlib.util, random
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich')
spec = importlib.util.spec_from_file_location('p801', r'C:\git\epilectrik\voynich\phases\PHASE_801_HEAD_ECHO\scripts\probe801.py')
p = importlib.util.module_from_spec(spec); sys.modules['p801'] = p; spec.loader.exec_module(p)

def locality(ents, fmin=2, fmax=2):
    """types with corpus count in [fmin,fmax]: observed share with all occurrences in one entry, and the expectation
    under random placement of tokens over entries (entry sizes fixed)."""
    N = sum(map(len, ents)); sizes = np.array([len(e) for e in ents], float)
    tot = Counter(t for e in ents for t in e)
    where = defaultdict(Counter)
    for i, e in enumerate(ents):
        for t in e:
            if fmin <= tot[t] <= fmax:
                where[t][i] += 1
    obs = np.mean([len(w) == 1 for w in where.values()]) if where else np.nan
    # expectation for f = 2: sum n(n-1) / N(N-1)
    exp2 = (sizes * (sizes - 1)).sum() / (N * (N - 1))
    return obs, exp2, len(where)

folios, paras = p.voynich_units()
for key in [('A','H'),('B','H'),('B','S'),('B','B'),('A','P')]:
    e = p.prep(folios[key]) if False else folios[key]
    o, x, n = locality(e)
    print('V folio', key, f'dis legomena {n:4d} same-folio {o:.3f} random {x:.3f} O/E {o/x:.2f}')
for key in [('B','S'),('B','B'),('A','H')]:
    o, x, n = locality(paras[key])
    print('V para ', key, f'dis legomena {n:4d} same-para {o:.3f} random {x:.3f} O/E {o/x:.2f}')

s1 = p.load_s1()
works = s1.load_works(heading='none')
stocked, ok, info = s1.stocking(works)
rows = defaultdict(list)
for w in ok:
    for form in ('E0', 'E1', 'E2', 'E3', 'E4', 'V8', 'V16'):
        acc = []
        for sd in (801, 802, 803):
            rng = random.Random(sd)
            base = [e[:80] for e in w['entries'] if len(e) >= 40]
            if len(base) < 15: break
            if len(base) > 95: base = rng.sample(base, 95)
            ents = p.variants(base, int(form[1:]), rng) if form.startswith('V') else s1.apply_form(base, form, rng)
            ents = [e[:80] for e in ents]
            o, x, n = locality(ents)
            acc.append(o / x)
        if acc:
            rows[(w['genre'], form)].append((np.mean(acc), w['work_id']))
for form in ('E0', 'E1', 'E2', 'E3', 'E4', 'V8', 'V16'):
    allv = sorted(v for (g, f), vs in rows.items() if f == form for v in vs)
    print(form, 'all works O/E: min %.2f (%s) median %.2f' % (allv[0][0], allv[0][1], np.median([a for a, b in allv])),
          ' by genre median:', {g: round(float(np.median([a for a, b in vs])), 2) for (g, f), vs in sorted(rows.items()) if f == form})
