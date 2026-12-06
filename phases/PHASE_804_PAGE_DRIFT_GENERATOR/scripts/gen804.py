# -*- coding: utf-8 -*-
"""PHASE_804: page-drift and local-respelling generators on Currier B's P skeleton, scored on PHASE_801's five
page-level rare-word statistics (priv, rep, loc2, near, close). Reading rule: PLAN.md (written before the runs).

Backbone: PHASE_757 harness M1 (49 classes + UN bucket, first-order class Markov, class-conditional emission from B),
re-implemented here with the same estimates so that emission can drift per folio.
  G0          M1
  G1(kappa)   per (folio, type) emission weight x Gamma(kappa, 1/kappa)
  G2(kappa)   per (folio, MIDDLE family) emission weight x Gamma(kappa, 1/kappa)
  G3(lam)     with prob lam: a uniform edit-1 neighbour (B types, EVA glyph units) of one of the previous 5 tokens on
              the folio; class state -> the emitted word's class
  G4(k, lam)  G2 + G3
Statistics: PHASE_801 f7_generators.stats (imported unchanged; R = 20 shuffles for close). 50 splits of the 80 folios
into halves (same for every corpus) -> 100 half-samples. B's band = 2.5-97.5% of its half-sample values; a corpus's
value = median over its half-samples (2 seeds pooled).
Output: results/gen804.json (interim after each corpus), results/log_gen804.txt
"""
import importlib.util
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
RES = HERE.parents[1] / 'results'
STATS = ('priv', 'rep', 'loc2', 'near', 'close')
KAPPAS = (0.25, 1.0, 4.0)
LAMS = (0.05, 0.15, 0.3)
SEEDS = (804, 805)
NSPLIT = 50
WORKERS = 6
GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')
_F7 = None


def load_f7():
    p = ROOT / 'phases' / 'PHASE_801_HEAD_ECHO' / 'scripts' / 'f7_generators.py'
    spec = importlib.util.spec_from_file_location('p804_f7', p)
    m = importlib.util.module_from_spec(spec)
    sys.modules['p804_f7'] = m
    spec.loader.exec_module(m)
    return m


def init_worker():
    global _F7
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    _F7 = load_f7()


def score(task):
    """task = (label, seed, lines, folios, splits) -> full stats and the 100 half-sample stats."""
    label, seed, lines, folios, splits = task
    t0 = time.time()
    full = _F7.stats(_F7.by_folio(lines, folios), random.Random(seed), R=20)
    halves = []
    for i, (a, b) in enumerate(splits):
        for j, keep in enumerate((set(a), set(b))):
            s = _F7.stats(_F7.by_folio(lines, folios, keep), random.Random(seed * 1000 + 2 * i + j), R=20)
            halves.append({k: s[k] for k in STATS})
    return label, seed, {k: full[k] for k in STATS}, halves, time.time() - t0


class Gen:
    def __init__(self, B, t2c, family, nbrs):
        self.cls = lambda w: t2c.get(w, -1)
        starts, trans, emis = Counter(), defaultdict(Counter), defaultdict(Counter)
        for ln in B:
            seq = [w for w in ln if w is not None]
            if not seq:
                continue
            starts[self.cls(seq[0])] += 1
            for a, b in zip(seq, seq[1:]):
                trans[self.cls(a)][self.cls(b)] += 1
            for w in seq:
                emis[self.cls(w)][w] += 1
        self.start = self._s(starts)
        self.trans = {k: self._s(v) for k, v in trans.items()}
        self.etypes = {c: list(v) for c, v in emis.items()}
        self.ew = {c: np.array([emis[c][w] for w in self.etypes[c]], float) for c in emis}
        self.family, self.nbrs = family, nbrs

    @staticmethod
    def _s(counter):
        ks = list(counter)
        p = np.array([counter[k] for k in ks], float)
        return ks, np.cumsum(p / p.sum())

    @staticmethod
    def _draw(s, rng):
        ks, cp = s
        return ks[min(int(np.searchsorted(cp, rng.random(), side='right')), len(ks) - 1)]

    def generate(self, B, folios, rng, kappa=None, by_family=False, lam=0.0):
        emis_cache, gfac = {}, {}

        def emission(f, c):
            key = (f, c)
            if key not in emis_cache:
                types = self.etypes[c]
                w = self.ew[c]
                if kappa is not None:
                    fac = np.empty(len(types))
                    for i, t in enumerate(types):
                        k2 = (f, self.family[t] if by_family else t)
                        if k2 not in gfac:
                            gfac[k2] = rng.gamma(kappa, 1.0 / kappa)
                        fac[i] = gfac[k2]
                    w = w * fac
                emis_cache[key] = (types, np.cumsum(w / w.sum()))
            return self._draw(emis_cache[key], rng)
        out, prev_f, recent = [], None, []
        for ln, f in zip(B, folios):
            if f != prev_f:
                prev_f, recent = f, []
            new, c = [], None
            for slot in ln:
                if slot is None:
                    new.append(None)
                    continue
                word = None
                if lam > 0 and recent and rng.random() < lam:
                    nb = self.nbrs.get(recent[int(rng.integers(len(recent)))])
                    if nb:
                        word = nb[int(rng.integers(len(nb)))]
                if word is None:
                    c = self._draw(self.start, rng) if c is None else self._draw(self.trans.get(c, self.start), rng)
                    word = emission(f, c)
                else:
                    c = self.cls(word)
                new.append(word)
                recent = (recent + [word])[-5:]
            out.append(new)
        return out


def edit1_neighbours(types):
    tset = set(types)
    alpha = sorted({u for t in types for u in GL.findall(t)})
    out = {}
    for t in types:
        u = GL.findall(t)
        cand = set()
        for i in range(len(u)):
            cand.add(''.join(u[:i] + u[i + 1:]))
            for a in alpha:
                cand.add(''.join(u[:i] + [a] + u[i + 1:]))
        for i in range(len(u) + 1):
            for a in alpha:
                cand.add(''.join(u[:i] + [a] + u[i:]))
        cand.discard(t)
        nb = sorted(c for c in cand if c in tset)
        if nb:
            out[t] = nb
    return out


def settings():
    s = [('G0', None, False, 0.0)]
    s += [(f'G1 k={k}', k, False, 0.0) for k in KAPPAS]
    s += [(f'G2 k={k}', k, True, 0.0) for k in KAPPAS]
    s += [(f'G3 l={l}', None, False, l) for l in LAMS]
    s += [(f'G4 k={k} l={l}', k, True, l) for k in KAPPAS for l in LAMS]
    return s


def main():
    init_worker()
    RES.mkdir(parents=True, exist_ok=True)
    f7 = _F7
    h = f7.load_harness()
    sk = h.load_skeleton()
    B, folios = sk['B'], sk['folio']
    from scripts.voynich import Morphology
    morph = Morphology()
    t2c = {t: int(c) for t, c in json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' /
                                                 'class_token_map.json', encoding='utf-8'))['token_to_class'].items()}
    types = sorted({w for ln in B for w in ln if w is not None})
    family = {}
    for t in types:
        m = morph.extract(t).middle
        family[t] = m if m else t
    nbrs = edit1_neighbours(types)
    fol_list = sorted(set(folios))
    srng = np.random.default_rng(804)
    splits = []
    for _ in range(NSPLIT):
        p = list(srng.permutation(fol_list))
        splits.append((p[:len(p) // 2], p[len(p) // 2:]))
    gen = Gen(B, t2c, family, nbrs)
    log = [f"B skeleton: {len(fol_list)} folios, {sk['n_certain']} certain tokens, {len(types)} types; "
           f"{len(nbrs)} types with edit-1 neighbours among B types; {len(set(family.values()))} MIDDLE families"]
    print(log[0], flush=True)
    tasks = [('B', 804, B, folios, splits)]
    for label, k, fam, lam in settings():
        for seed in SEEDS:
            corpus = gen.generate(B, folios, np.random.default_rng(seed), kappa=k, by_family=fam, lam=lam)
            tasks.append((label, seed, corpus, folios, splits))
    out = {'meta': {'n_folios': len(fol_list), 'n_types': len(types), 'nsplit': NSPLIT, 'seeds': SEEDS,
                    'kappas': KAPPAS, 'lams': LAMS}, 'runs': []}
    with Pool(WORKERS, initializer=init_worker) as pool:
        for label, seed, full, halves, dt in pool.imap_unordered(score, tasks):
            out['runs'].append({'label': label, 'seed': seed, 'full': full, 'halves': halves})
            print(f"{label:16s} s{seed}: full " + ' '.join(f"{k} {full[k]:.3f}" for k in STATS)
                  + f"  ({dt:.0f}s)", flush=True)
            (RES / 'gen804.json').write_text(json.dumps(out), encoding='utf-8')
    # reading
    bh = [r for r in out['runs'] if r['label'] == 'B'][0]['halves']
    band = {k: (float(np.percentile([x[k] for x in bh], 2.5)), float(np.percentile([x[k] for x in bh], 97.5)),
                float(np.median([x[k] for x in bh]))) for k in STATS}
    out['B_band'] = band
    summ = {}
    for label, *_ in settings():
        runs = [r for r in out['runs'] if r['label'] == label]
        hv = [x for r in runs for x in r['halves']]
        med = {k: float(np.nanmedian([x[k] for x in hv])) for k in STATS}
        match = {k: band[k][0] <= med[k] <= band[k][1] for k in STATS}
        dist = sum(0.0 if match[k] else min(abs(med[k] - band[k][0]), abs(med[k] - band[k][1])) /
                   (band[k][1] - band[k][0]) for k in STATS)
        summ[label] = {'median': med, 'match': match, 'n_match': sum(match.values()), 'distance': dist,
                       'reproduces': all(match.values()),
                       'full_mean': {k: float(np.mean([r['full'][k] for r in runs])) for k in STATS}}
    out['summary'] = summ
    (RES / 'gen804.json').write_text(json.dumps(out), encoding='utf-8')
    bf = [r for r in out['runs'] if r['label'] == 'B'][0]['full']
    log.append('B full: ' + ', '.join(f"{k} {bf[k]:.3f}" for k in STATS))
    log.append('B half-sample band (2.5-97.5%; median): ' + ', '.join(
        f"{k} [{band[k][0]:.3f}, {band[k][1]:.3f}; {band[k][2]:.3f}]" for k in STATS))
    for label, s in summ.items():
        log.append(f"{label:16s} half-median " + ' '.join(
            f"{k} {s['median'][k]:.3f}{'*' if s['match'][k] else ' '}" for k in STATS)
            + f" | matches {s['n_match']}/5, distance {s['distance']:.2f}"
            + (' REPRODUCES' if s['reproduces'] else '')
            + ' | full ' + ' '.join(f"{s['full_mean'][k]:.3f}" for k in STATS))
    best = sorted(summ.items(), key=lambda kv: kv[1]['distance'])[:3]
    log.append('closest settings: ' + '; '.join(f"{l} ({s['distance']:.2f})" for l, s in best))
    print('\n'.join(log), flush=True)
    (RES / 'log_gen804.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
