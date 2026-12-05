import sys, importlib.util, random, re
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich')
spec = importlib.util.spec_from_file_location('p801', r'C:\git\epilectrik\voynich\phases\PHASE_801_HEAD_ECHO\scripts\probe801.py')
p = importlib.util.module_from_spec(spec); sys.modules['p801'] = p; spec.loader.exec_module(p)
GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')

def near_profile(ents, unit, rng, n_other=20):
    """page-private types: share with a distance-1 neighbour type (one unit substituted, inserted or deleted) on the same
    page, vs on random other pages. Units: 'glyph' (EVA glyph units) or 'char'."""
    split = (lambda t: tuple(GL.findall(t))) if unit == 'glyph' else (lambda t: tuple(t))
    pages = [set(split(t) for t in e) for e in ents]
    alpha = sorted({u for pg in pages for w in pg for u in w})
    df = Counter(); [df.update(pg) for pg in pages]
    def nbrs(w):
        out = set()
        for i in range(len(w) + 1):
            for a in alpha: out.add(w[:i] + (a,) + w[i:])
        for i in range(len(w)):
            out.add(w[:i] + w[i + 1:])
            for a in alpha: out.add(w[:i] + (a,) + w[i + 1:])
        out.discard(w); return out
    same, other, n = 0, 0.0, 0
    for i, pg in enumerate(pages):
        for w in pg:
            if df[w] != 1 or len(w) < 3: continue
            nb = nbrs(w); n += 1
            same += bool(nb & pg)
            js = [j for j in rng.sample(range(len(pages)), min(n_other + 1, len(pages))) if j != i][:n_other]
            other += np.mean([bool(nb & pages[j]) for j in js])
    return n, same / n, other / n

rng = random.Random(801)
folios, paras = p.voynich_units()
for key in [('A', 'H'), ('B', 'H'), ('B', 'S'), ('B', 'B')]:
    n, s, o = near_profile(folios[key], 'glyph', rng)
    print('V', key, f'private types {n}  near-neighbour on same page {s:.3f}  other pages {o:.3f}  ratio {s/o:.2f}')
s1 = p.load_s1()
works = s1.load_works(heading='none')
stocked, ok, info = s1.stocking(works)
for w in ok:
    if w['genre'] not in ('HERBAL', 'REGIMEN', 'RECIPE'): continue
    b = [e[:80] for e in w['entries'] if len(e) >= 40]
    if len(b) > 95: b = rng.sample(b, 95)
    n, s, o = near_profile(b, 'char', rng)
    print(f"{w['genre']:8s} {w['work_id'][:28]:28s} private types {n:5d}  same {s:.3f}  other {o:.3f}  ratio {s/o:.2f}")
