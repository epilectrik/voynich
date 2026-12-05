import sys, importlib.util, random, re
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich')
spec = importlib.util.spec_from_file_location('p801', r'C:\git\epilectrik\voynich\phases\PHASE_801_HEAD_ECHO\scripts\probe801.py')
p = importlib.util.module_from_spec(spec); sys.modules['p801'] = p; spec.loader.exec_module(p)
from scripts.voynich import Transcript
GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')

def near_by_distance(ents, unit, maxd=4, far=(10, 30)):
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
    hit = defaultdict(list)
    for i, pg in enumerate(pages):
        for w in pg:
            if df[w] != 1 or len(w) < 3: continue
            nb = nbrs(w)
            hit[0].append(bool(nb & pg))
            for d in range(1, maxd + 1):
                for j in (i - d, i + d):
                    if 0 <= j < len(pages): hit[d].append(bool(nb & pages[j]))
            for j in list(range(i - far[1], i - far[0])) + list(range(i + far[0], i + far[1])):
                if 0 <= j < len(pages): hit['far'].append(bool(nb & pages[j]))
    base = np.mean(hit['far'])
    return [np.mean(hit[d]) / base for d in range(maxd + 1)], base

tx = Transcript(); by = defaultdict(list); sec = {}
for t in tx.all():
    if not t.placement.startswith('P') or not t.word or '*' in t.word: continue
    by[t.folio].append(t); sec.setdefault(t.folio, (t.language, t.section))
def fkey(f):
    m = re.match(r'f(\d+)([rv])(\d*)', f); return (int(m.group(1)), m.group(2), m.group(3))
def ordered(f):
    ts = by[f]; order = {l: i for i, l in enumerate(sorted({t.line for t in ts}, key=p.line_key))}
    return [t.word for _, t in sorted(enumerate(ts), key=lambda it: (order[it[1].line], it[0]))]
for unit in [('A', 'H'), ('B', 'H')]:
    fs = sorted([f for f in by if sec[f] == unit], key=fkey)
    prof, base = near_by_distance([ordered(f) for f in fs], 'glyph')
    print('V', unit, 'near-neighbour rate / far-page rate, page distance 0..4:', ' '.join(f'{x:.2f}' for x in prof), f'(far rate {base:.3f})')
s1 = p.load_s1()
works = s1.load_works(heading='none')
stocked, ok, info = s1.stocking(works)
for w in ok:
    if w['genre'] != 'HERBAL': continue
    b = [e[:80] for e in w['entries'] if len(e) >= 40][:95]       # first 95 entries, in book order
    prof, base = near_by_distance(b, 'char')
    print(f"{w['work_id'][:28]:28s}", ' '.join(f'{x:.2f}' for x in prof), f'(far rate {base:.3f})')
