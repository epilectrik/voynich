"""Scratch check (reads only). Junction types and order790 MI with uncertain-space words merged."""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass

ROOT = Path(r'C:\git\epilectrik\voynich')
sys.path.insert(0, str(ROOT / 'phases/PHASE_789_LINE_ABOVE_INTERIOR/scripts'))
sys.path.insert(0, str(ROOT / 'phases/CAS_currier_a_schema'))
import ls789 as L  # noqa
import ls786 as L6  # noqa
import cas_phase2_fields as C  # noqa

# ---- C234 loader check
hdr = open(ROOT / 'data/transcriptions/interlinear_full_words.txt', encoding='utf-8').readline().strip().split('\t')
print('header[:4]', hdr[:4], "'folio' in header:", 'folio' in hdr, "'line' in header:", 'line' in hdr,
      "unquoted names:", [h.strip('"') for h in hdr][:13])
data = C.load_currier_a_data()
g = defaultdict(list)
for x in data:
    g[x['folio_line']].append(x['token'])
lens = [len(v) for v in g.values()]
print('CAS groups', len(g), 'median len', np.median(lens), 'groups >1 distinct', sum(len(set(v)) > 1 for v in g.values()),
      'example', list(g.items())[:2])
# what the loader stores as folio/line
print('first record', data[0])


def load(lang):
    """Lines of ZL paragraph text for a language, words before first break, with separator list."""
    meta, out = {}, []
    for line in open(L6.ZL, encoding='utf-8'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if m:
            gg = lambda k: (re.search(r'\$%s=(\w)' % k, m.group(2)) or [None, '?'])[1]
            meta[m.group(1)] = gg('L')
            continue
        m = re.match(r'<(f\w+)\.(\d+),([@+=*])(\w+)>\s+(.*)', line)
        if not m:
            continue
        pg, _, mark, typ, raw = m.groups()
        if not typ.startswith('P') or meta.get(pg) != lang:
            continue
        i = raw.find('<->')
        if i >= 0:
            raw = raw[:i]
        t = L6._clean(raw)
        parts = re.split(r'([.,])', t)
        words, seps = [], []
        for p in parts:
            if p in ('.', ','):
                if words:
                    seps.append(p)
            elif p:
                if len(seps) < len(words):  # two words without separator? should not happen
                    seps.append('.')
                words.append(p)
        seps = seps[:max(len(words) - 1, 0)]
        while len(seps) < len(words) - 1:
            seps.append('.')
        out.append((words, seps))
    return out


def mi(a, b):
    n = len(a)
    k = int(b.max()) + 1
    j = np.bincount(a * k + b, minlength=(int(a.max()) + 1) * k).reshape(-1, k).astype(float) / n
    pa, pb = j.sum(1, keepdims=True), j.sum(0, keepdims=True)
    m = j > 0
    return float((j[m] * np.log2(j[m] / (pa @ pb)[m])).sum())


def run(lines, label, rng, NP=500):
    vocab = {w: i for i, w in enumerate(sorted({w for l in lines for w in l}))}
    us = {}
    F = np.array([us.setdefault(L.units(w)[0], len(us)) for w in vocab])
    T = np.array([us.setdefault(L.units(w)[-1], len(us)) for w in vocab])
    arr = [np.array([vocab[w] for w in l]) for l in lines]

    def st(ls):
        out = {}
        for nm in ('first', 'interior'):
            a, b = [], []
            for l in ls:
                if nm == 'first':
                    a.append(l[0]); b.append(l[1])
                else:
                    a.extend(l[1:-2]); b.extend(l[2:-1])
            a, b = np.array(a), np.array(b)
            out[nm] = (mi(T[a], F[b]), len(a), mi(F[b], F[b]))  # last = H(F_next)
        return out
    o = st(arr)
    nul = [st([np.concatenate([l[:1], rng.permutation(l[1:-1]), l[-1:]]) for l in arr]) for _ in range(NP)]
    for nm in ('first', 'interior'):
        x = np.array([q[nm][0] for q in nul])
        print(f'  {label:28s} {nm:9s} n {o[nm][1]:6d} obs {o[nm][0]:.4f} null {x.mean():.4f}+-{x.std():.4f} '
              f'excess {o[nm][0]-x.mean():+.4f} z {(o[nm][0]-x.mean())/x.std():+6.1f}  excess/H(F_next) {(o[nm][0]-x.mean())/o[nm][2]:.3f}')
    return arr, (F, T), o


rng = np.random.default_rng(1)
for lang in 'AB':
    raw = load(lang)
    keep = [(w, s) for w, s in raw if len(w) >= 4 and all(L.readable(x) for x in w)]
    js = Counter(x for w, s in keep for x in s)
    ints = Counter(x for w, s in keep for x in s[1:-1])
    print(f'\n=== {lang}: {len(keep)} lines (as order790); junction types all {dict(js)}; interior {dict(ints)}; '
          f'lines with any comma {sum(1 for w,s in keep if "," in s)}')
    run([w for w, s in keep], 'as order790 (commas split)', rng)
    # merged across uncertain spaces
    merged = []
    for w, s in raw:
        mw = [w[0]] if w else []
        for x, sep in zip(w[1:], s):
            if sep == ',':
                mw[-1] = mw[-1] + x
            else:
                mw.append(x)
        if len(mw) >= 4 and all(L.readable(x) for x in mw):
            merged.append(mw)
    print(f'  merged lines {len(merged)}')
    run(merged, 'commas merged', rng)
    # comma-free lines only
    cf = [w for w, s in keep if ',' not in s]
    run(cf, 'lines with no comma', rng)
