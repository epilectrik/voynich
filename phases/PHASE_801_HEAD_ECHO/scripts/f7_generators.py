# -*- coding: utf-8 -*-
"""PHASE_801 follow-up 7 (exploratory): the page-level rare-word statistics on Currier B and on rival productions
poured into B's page skeleton (PHASE_757 harness: Timm & Schinner self-citation as fitted, class Markov M1, edge-keyed
resampler GEdge, Naibbe GV1 on Pliny NH 16 and on Dante).

Statistics per folio set (entries = folios, P lines, uncertain tokens left out):
  priv      share of tokens whose type is private to its folio
  rep       share of folio-private types that occur at least twice on their folio
  loc2      twice-occurring types: same-folio share / expectation under random placement
  near      page-private types (>= 3 glyph units) with an edit-distance-1 neighbour on the same folio, divided by the
            rate on 20 random other folios
  close     (private type, same-folio neighbour) pairs within 5 tokens, observed / within-folio shuffle (50 shuffles)
"""
import importlib.util
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.voynich import Transcript  # noqa: E402  (cache the current repo's library before the harness import)

GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')


def load_harness():
    p = ROOT / 'phases' / 'PHASE_757_NAIBBE_RIVAL_PANEL' / 'scripts' / 'naibbe_harness.py'
    spec = importlib.util.spec_from_file_location('p801_h757', p)
    h = importlib.util.module_from_spec(spec)
    sys.modules['p801_h757'] = h
    spec.loader.exec_module(h)
    h.ROOT = ROOT                                    # the harness pins an older clone path
    h.NAIBBE_DIR = ROOT / 'external' / 'naibbe-cipher'
    return h


def stats(ents, rng, R=50):
    ents = [e for e in ents if e]
    N = sum(map(len, ents))
    sizes = np.array([len(e) for e in ents], float)
    tot = Counter(t for e in ents for t in e)
    df = Counter()
    for e in ents:
        df.update(set(e))
    priv = sum(1 for e in ents for t in e if df[t] == 1) / N
    n_priv = n_rep = 0
    for e in ents:
        for k, c in Counter(e).items():
            if df[k] == 1:
                n_priv += 1
                n_rep += c >= 2
    occ = defaultdict(list)
    for i, e in enumerate(ents):
        for t in e:
            if tot[t] == 2:
                occ[t].append(i)
    exp2 = (sizes * (sizes - 1)).sum() / (N * (N - 1))
    loc2 = np.mean([a == b for a, b in occ.values()]) / exp2 if occ else float('nan')
    # near-neighbours in glyph units
    sp = lambda t: tuple(GL.findall(t))
    pages = [[sp(t) for t in e] for e in ents]
    psets = [set(pg) for pg in pages]
    alpha = sorted({u for pg in psets for w in pg for u in w})
    dfg = Counter()
    for pg in psets:
        dfg.update(pg)

    def nbrs(w):
        out = set()
        for i in range(len(w) + 1):
            for a in alpha:
                out.add(w[:i] + (a,) + w[i:])
        for i in range(len(w)):
            out.add(w[:i] + w[i + 1:])
            for a in alpha:
                out.add(w[:i] + (a,) + w[i + 1:])
        out.discard(w)
        return out
    same = other = 0.0
    n = 0
    pairs = []
    for i, pg in enumerate(psets):
        for w in pg:
            if dfg[w] != 1 or len(w) < 3:
                continue
            nb = nbrs(w)
            n += 1
            hit = nb & pg
            same += bool(hit)
            pairs += [(i, w, v) for v in hit]
            js = [j for j in rng.sample(range(len(psets)), min(21, len(psets))) if j != i][:20]
            other += np.mean([bool(nb & psets[j]) for j in js])
    near = (same / n) / (other / n) if n and other else float('nan')

    def close_stat(pgs):
        pos = [defaultdict(list) for _ in pgs]
        for i, pg in enumerate(pgs):
            for k, t in enumerate(pg):
                pos[i][t].append(k)
        return np.mean([min(abs(a - b) for a in pos[i][w] for b in pos[i][v]) <= 5 for i, w, v in pairs])
    if pairs:
        obs = close_stat(pages)
        null = np.mean([close_stat([rng.sample(pg, len(pg)) for pg in pages]) for _ in range(R)])
        close = obs / null
    else:
        close = float('nan')
    return {'priv': priv, 'rep': n_rep / n_priv if n_priv else float('nan'), 'loc2': loc2, 'near': near,
            'close': close, 'n_priv_types': n_priv, 'n_dis': len(occ), 'n_pairs': len(pairs)}


def by_folio(lines, folios, keep=None):
    d = defaultdict(list)
    for ln, f in zip(lines, folios):
        if keep is not None and f not in keep:
            continue
        d[f].extend(w for w in ln if w is not None)
    return [d[f] for f in sorted(d)]


def fmt(name, s):
    return (f"{name:26s} priv {s['priv']:.3f}  rep {s['rep']:.4f}  loc2 {s['loc2']:5.2f}  near {s['near']:4.2f}  "
            f"close {s['close']:4.2f}   (priv types {s['n_priv_types']}, dis {s['n_dis']}, pairs {s['n_pairs']})")


def main():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    h = load_harness()
    sk = h.load_skeleton()
    B, folios = sk['B'], sk['folio']
    sec = {}
    for t in Transcript().currier_b():
        sec.setdefault(t.folio, t.section)
    sets = {'B all': None, 'B-H': {f for f in set(folios) if sec.get(f) == 'H'},
            'B-S': {f for f in set(folios) if sec.get(f) == 'S'}}
    rng = random.Random(801)
    out = {}
    for sname, keep in sets.items():
        s = stats(by_folio(B, folios, keep), rng)
        out[('B', sname)] = s
        print(fmt(f'B real | {sname}', s), flush=True)
    gens = {'Timm (fitted)': h.Timm(B, folios), 'M1 class Markov': h.M1(B), 'GEdge resampler': h.GEdge(B)}
    for gname, g in gens.items():
        for seed in (801, 802, 803):
            nrng = np.random.default_rng(seed)
            corpus = g.generate(B, nrng)
            for sname, keep in sets.items():
                s = stats(by_folio(corpus, folios, keep), random.Random(seed))
                out[(gname, sname, seed)] = s
                print(fmt(f'{gname} s{seed} | {sname}', s), flush=True)
    m = h.load_version('GV1')
    for pid in ('P-NH', 'P-ITA'):
        pt = h.plaintext(pid, m)
        for seed in (801, 802):
            t0 = time.time()
            toks, _ = h.gen_stream(m, pt, seed, sk['n_certain'], sr=False)
            corpus = h.pour(toks, B)
            for sname, keep in sets.items():
                s = stats(by_folio(corpus, folios, keep), random.Random(seed))
                out[(f'Naibbe GV1 {pid}', sname, seed)] = s
                print(fmt(f'Naibbe {pid} s{seed} | {sname}', s), f'({time.time() - t0:.0f}s)', flush=True)


if __name__ == '__main__':
    main()
