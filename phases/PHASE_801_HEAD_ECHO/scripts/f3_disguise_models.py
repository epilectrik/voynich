import sys, importlib.util, random
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich')
spec = importlib.util.spec_from_file_location('p801', r'C:\git\epilectrik\voynich\phases\PHASE_801_HEAD_ECHO\scripts\probe801.py')
p = importlib.util.module_from_spec(spec); sys.modules['p801'] = p; spec.loader.exec_module(p)

def stats(ents):
    N = sum(map(len, ents)); sizes = np.array([len(e) for e in ents], float)
    tot = Counter(t for e in ents for t in e)
    df = Counter(); [df.update(set(e)) for e in ents]
    priv_tok = sum(1 for e in ents for t in e if df[t] == 1) / N
    pr = p.private_repeat(ents, lambda t: t)
    occ = defaultdict(list)
    for i, e in enumerate(ents):
        for t in e:
            if tot[t] == 2: occ[t].append(i)
    same = np.mean([a == b for a, b in occ.values()]); exp = (sizes * (sizes - 1)).sum() / (N * (N - 1))
    return priv_tok, pr, same / exp, len(occ)

def rare_variants(ents, F, k, rng, oneoff=False):
    tot = Counter(t for e in ents for t in e); out = []; c = 0
    for e in ents:
        x = []
        for t in e:
            if tot[t] <= F:
                c += 1
                x.append(f'{t}#u{c}' if oneoff else f'{t}#{rng.randrange(k)}')
            else:
                x.append(t)
        out.append(x)
    return out

s1 = p.load_s1()
works = s1.load_works(heading='none')
stocked, ok, info = s1.stocking(works)
herb = [w for w in ok if w['genre'] == 'HERBAL']
models = [('plain', None), ('E3', None), ('E4', None), ('V16', None), ('rare<=3 x16', (3, 16, False)),
          ('rare<=5 x16', (5, 16, False)), ('rare<=10 x16', (10, 16, False)), ('rare<=5 one-off', (5, 0, True)),
          ('rare<=10 one-off', (10, 0, True))]
print('Voynich A-H (full pages): priv share 0.219, private repeat 0.0053 (uncut) / 0.0044 (cut 80), same-page O/E 2.51')
for name, prm in models:
    vals = []
    for w in herb:
        acc = []
        for sd in (801, 802, 803):
            rng = random.Random(sd)
            b = [e[:80] for e in w['entries'] if len(e) >= 40]
            if len(b) > 95: b = rng.sample(b, 95)
            if name == 'plain': ents = b
            elif name in ('E3', 'E4'): ents = [e[:80] for e in s1.apply_form(b, name, rng)]
            elif name == 'V16': ents = p.variants(b, 16, rng)
            else: ents = rare_variants(b, prm[0], prm[1], rng, prm[2])
            acc.append(stats(ents)[:3])
        vals.append(np.mean(acc, axis=0))
    v = np.array(vals)
    print(f'{name:17s} herbals (7): priv share med {np.median(v[:,0]):.3f} [{v[:,0].min():.3f}-{v[:,0].max():.3f}]  '
          f'private repeat med {np.median(v[:,1]):.4f} [{v[:,1].min():.4f}-{v[:,1].max():.4f}]  '
          f'same-page O/E med {np.median(v[:,2]):.2f} [{v[:,2].min():.2f}-{v[:,2].max():.2f}]')
