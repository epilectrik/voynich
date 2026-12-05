import sys, importlib.util, random, re
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich')
spec = importlib.util.spec_from_file_location('p801', r'C:\git\epilectrik\voynich\phases\PHASE_801_HEAD_ECHO\scripts\probe801.py')
p = importlib.util.module_from_spec(spec); sys.modules['p801'] = p; spec.loader.exec_module(p)
from scripts.voynich import Transcript, Morphology
morph = Morphology()

def dist_profile(ents, maxd=4):
    """dis legomena: O/E of the distance (in entry order) between their two entries, d = 0..maxd.
    E: random placement of the two tokens over all token slots (entry sizes fixed)."""
    sizes = np.array([len(e) for e in ents], float); N = sizes.sum(); n = len(ents)
    tot = Counter(t for e in ents for t in e)
    occ = defaultdict(list)
    for i, e in enumerate(ents):
        for t in e:
            if tot[t] == 2: occ[t].append(i)
    ds = Counter(abs(a - b) for a, b in occ.values())
    m = len(occ)
    out = []
    for d in range(maxd + 1):
        if d == 0:
            e = (sizes * (sizes - 1)).sum() / (N * (N - 1))
        else:
            e = 2 * (sizes[:-d] * sizes[d:]).sum() / (N * (N - 1))
        out.append((ds[d] / m) / e)
    return m, out

# Voynich folios in folio order (A-H), keyed three ways
tx = Transcript()
by = defaultdict(list); sec = {}
for t in tx.all():
    if not t.placement.startswith('P') or not t.word or '*' in t.word: continue
    by[t.folio].append(t); sec.setdefault(t.folio, (t.language, t.section))
def fkey(f):
    m = re.match(r'f(\d+)([rv])(\d*)', f); return (int(m.group(1)), m.group(2), m.group(3))
def ordered(f):
    ts = by[f]; order = {l: i for i, l in enumerate(sorted({t.line for t in ts}, key=p.line_key))}
    return [t.word for _, t in sorted(enumerate(ts), key=lambda it: (order[it[1].line], it[0]))]
for unit in [('A', 'H'), ('B', 'S'), ('B', 'B'), ('B', 'H')]:
    fs = sorted([f for f in by if sec[f] == unit], key=fkey)
    ents = [ordered(f) for f in fs]
    for lev, kf in [('exact', lambda t: t), ('middle', lambda t: morph.extract(t).middle or t)]:
        m, prof = dist_profile([[kf(t) for t in e] for e in ents])
        print('V', unit, lev, 'n', m, ' O/E by folio distance 0..4:', ' '.join(f'{x:.2f}' for x in prof))

s1 = p.load_s1()
works = s1.load_works(heading='none')
stocked, ok, info = s1.stocking(works)
for w in ok:
    base = [e[:80] for e in w['entries'] if len(e) >= 40]
    if len(base) < 15: continue
    res = []
    for form in ('E0', 'E3', 'E4', 'V16'):
        acc = []
        for sd in (801, 802, 803):
            rng = random.Random(sd)
            b = base
            if len(b) > 95:
                st = rng.randrange(len(b) - 95 + 1); b = b[st:st + 95]      # a contiguous run keeps entry order
            ents = p.variants(b, 16, rng) if form == 'V16' else s1.apply_form(b, form, rng)
            acc.append(dist_profile([e[:80] for e in ents])[1])
        res.append(form + ' ' + ' '.join(f'{x:5.2f}' for x in np.mean(acc, axis=0)))
    print(f"{w['genre']:8s} {w['work_id'][:26]:26s}", ' | '.join(res))
