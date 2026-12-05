import sys, importlib.util, random, re
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich')
spec = importlib.util.spec_from_file_location('p801', r'C:\git\epilectrik\voynich\phases\PHASE_801_HEAD_ECHO\scripts\probe801.py')
p = importlib.util.module_from_spec(spec); sys.modules['p801'] = p; spec.loader.exec_module(p)
GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')

def close_share(ents, unit, rng, K=5, R=200):
    split = (lambda t: tuple(GL.findall(t))) if unit == 'glyph' else (lambda t: tuple(t))
    pages = [[split(t) for t in e] for e in ents]
    alpha = sorted({u for pg in pages for w in pg for u in w})
    df = Counter(); [df.update(set(pg)) for pg in pages]
    def nbrs(w):
        out = set()
        for i in range(len(w) + 1):
            for a in alpha: out.add(w[:i] + (a,) + w[i:])
        for i in range(len(w)):
            out.add(w[:i] + w[i + 1:])
            for a in alpha: out.add(w[:i] + (a,) + w[i + 1:])
        out.discard(w); return out
    pairs = []      # (page index, private type, neighbour type)
    for i, pg in enumerate(pages):
        ts = set(pg)
        for w in ts:
            if df[w] != 1 or len(w) < 3: continue
            for v in nbrs(w) & ts: pairs.append((i, w, v))
    def stat(pgs):
        pos = [defaultdict(list) for _ in pgs]
        for i, pg in enumerate(pgs):
            for k, t in enumerate(pg): pos[i][t].append(k)
        c = [min(abs(a - b) for a in pos[i][w] for b in pos[i][v]) <= K for i, w, v in pairs]
        return np.mean(c)
    obs = stat(pages)
    null = [stat([rng.sample(pg, len(pg)) for pg in pages]) for _ in range(R)]
    return len(pairs), obs, float(np.mean(null)), float(np.mean(np.array(null) >= obs))

rng = random.Random(801)
folios, paras = p.voynich_units()
for key in [('A', 'H'), ('B', 'H'), ('B', 'S')]:
    n, o, e, pv = close_share(folios[key], 'glyph', rng)
    print('V', key, f'pairs {n}  within 5 tokens: obs {o:.3f}  shuffled {e:.3f}  O/E {o/e:.2f}  p {pv:.3f}')
s1 = p.load_s1()
works = s1.load_works(heading='none')
stocked, ok, info = s1.stocking(works)
for w in ok:
    if w['genre'] != 'HERBAL': continue
    b = [e[:80] for e in w['entries'] if len(e) >= 40]
    if len(b) > 95: b = rng.sample(b, 95)
    n, o, e, pv = close_share(b, 'char', rng)
    print(f"{w['work_id'][:28]:28s} pairs {n}  within 5: obs {o:.3f} shuffled {e:.3f} O/E {o/e:.2f} p {pv:.3f}")
