# -*- coding: utf-8 -*-
"""PHASE_809 pilot (controls only; no statistic is computed on Currier B).

Question for the pilot: does a page-pair association statistic separate real text written with k spellings per word
from no-message productions, at B's page sizes, and at which k does it stop?

Statistic SVC (split-vocabulary consistency of residual page sharing):
  per section (B's section labels on B's page skeleton): binary incidence X (pages x types) over mid-frequency types
  (count in section >= 2, top TOPN types by count left out). Split the types at random into halves V1, V2.
  S1 = sharing counts between pages over V1 types, S2 over V2. Keep page pairs with |index difference| >= g.
  Remove page main effects (least squares S_pq ~ c + a_p + a_q on the kept pairs). SVC = corr(resid1, resid2) over
  the kept pairs of all sections, averaged over M random splits.
Null: tokens permuted across the pages of a section (page sizes and type counts kept). z = (obs - null mean) / sd.

Corpora poured into B's certain token slots (80 pages, 21,610 tokens):
  H_C  PHASE_800 works, contiguous stretch, word w written as one of k spellings at random (w#i).
  H_I  PHASE_804 class-Markov generators fitted to B (G0, G1, G2, G3) and an AR(1) drift variant of G1.
Usage: python pilot809.py
"""
import importlib.util
import json
import sys
import time
import zlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
OUT = HERE.parents[1] / 'results' / 'pilot'
sys.path.insert(0, str(ROOT))

TOPN = 50
M_SPLITS = 10
R_NULL = 100


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def load_mod(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------------------------------------------ skeleton
def skeleton():
    h = load_mod('p809_h757', 'phases/PHASE_757_NAIBBE_RIVAL_PANEL/scripts/naibbe_harness.py')
    h.ROOT = ROOT
    sk = h.load_skeleton()
    from scripts.voynich import Transcript
    sec = {}
    for t in Transcript().currier_b():
        if t.placement.startswith('P'):
            sec.setdefault(t.folio, t.section)
    order = []
    for f in sk['folio']:
        if not order or order[-1] != f:
            if f not in order:
                order.append(f)
    return sk['B'], sk['folio'], order, sec


def pages_of(lines, folios, order):
    d = defaultdict(list)
    for ln, f in zip(lines, folios):
        d[f].extend(w for w in ln if w is not None)
    return [d[f] for f in order]


def pour(stream, B):
    it = iter(stream)
    return [[None if w is None else next(it) for w in ln] for ln in B]


# ------------------------------------------------------------------------------------------------ statistic
class SVC:
    def __init__(self, sections, g, rng):
        """sections: list of page-index lists (one per section, in manuscript order)."""
        self.sections = [s for s in sections if len(s) >= 4]
        self.g = g
        self.pairs, self.proj = [], []
        for s in self.sections:
            n = len(s)
            pr = [(i, j) for i in range(n) for j in range(i + 1, n) if j - i >= g]
            D = np.zeros((len(pr), n + 1))
            D[:, 0] = 1
            for r, (i, j) in enumerate(pr):
                D[r, 1 + i] += 1
                D[r, 1 + j] += 1
            P = D @ np.linalg.pinv(D)
            self.pairs.append(np.array(pr))
            self.proj.append(np.eye(len(pr)) - P)
        self.rng = rng

    def setup_types(self, pages):
        """Fix the type list and the M splits per section (type counts are invariant under the null)."""
        self.tinfo = []
        for s in self.sections:
            cnt = Counter(t for p in s for t in pages[p])
            top = {t for t, _ in cnt.most_common(TOPN)}
            types = sorted(t for t, c in cnt.items() if c >= 2 and t not in top)
            idx = {t: i for i, t in enumerate(types)}
            masks = [self.rng.random(len(types)) < 0.5 for _ in range(M_SPLITS)]
            self.tinfo.append((idx, masks))

    def value(self, pages):
        r1s = [[] for _ in range(M_SPLITS)]
        r2s = [[] for _ in range(M_SPLITS)]
        for s, pr, Q, (idx, masks) in zip(self.sections, self.pairs, self.proj, self.tinfo):
            X = np.zeros((len(s), len(idx)))
            for a, p in enumerate(s):
                for t in pages[p]:
                    j = idx.get(t)
                    if j is not None:
                        X[a, j] = 1.0
            for m, mask in enumerate(masks):
                X1, X2 = X[:, mask], X[:, ~mask]
                S1, S2 = X1 @ X1.T, X2 @ X2.T
                v1 = S1[pr[:, 0], pr[:, 1]]
                v2 = S2[pr[:, 0], pr[:, 1]]
                r1s[m].append(Q @ v1)
                r2s[m].append(Q @ v2)
        cs = []
        for m in range(M_SPLITS):
            a, b = np.concatenate(r1s[m]), np.concatenate(r2s[m])
            if a.std() == 0 or b.std() == 0:
                cs.append(0.0)
            else:
                cs.append(float(np.corrcoef(a, b)[0, 1]))
        return float(np.mean(cs))


def null_pages(pages, sections, rng):
    out = list(pages)
    for s in sections:
        toks = [t for p in s for t in pages[p]]
        rng.shuffle(toks)
        k = 0
        for p in s:
            n = len(pages[p])
            out[p] = toks[k:k + n]
            k += n
    return out


def evaluate(pages, sections, g, seed):
    rng = np.random.default_rng(seed)
    st = SVC(sections, g, rng)
    st.setup_types(pages)
    obs = st.value(pages)
    nul = np.array([st.value(null_pages(pages, st.sections, rng)) for _ in range(R_NULL)])
    sd = nul.std(ddof=1)
    return {'obs': obs, 'null_mean': float(nul.mean()), 'null_sd': float(sd),
            'z': float((obs - nul.mean()) / sd) if sd > 0 else float('nan'),
            'p_upper': float((1 + (nul >= obs).sum()) / (1 + len(nul)))}


# ------------------------------------------------------------------------------------------------ corpora
def hc_stream(work_tokens, n, k, rng):
    start = int(rng.integers(0, max(1, len(work_tokens) - n)))
    seq = work_tokens[start:start + n]
    while len(seq) < n:
        seq = seq + work_tokens[:n - len(seq)]
    if k == 1:
        return list(seq)
    return [f"{w}#{int(rng.integers(k))}" for w in seq]


def ar_drift_generate(gen, B, folios, order, rng, kappa, rho):
    """G1 with per-type log multipliers following an AR(1) over the folio order (stationary Gamma-matched variance)."""
    sig2 = np.log1p(1.0 / kappa)                                   # lognormal with the Gamma(kappa) CV^2 = 1/kappa
    fidx = {f: i for i, f in enumerate(order)}
    nF = len(order)
    cache = {}

    def factors(t):
        if t not in cache:
            z = np.empty(nF)
            z[0] = rng.normal()
            for i in range(1, nF):
                z[i] = rho * z[i - 1] + np.sqrt(1 - rho * rho) * rng.normal()
            cache[t] = np.exp(np.sqrt(sig2) * z - sig2 / 2)
        return cache[t]
    emis = {}

    def emission(f, c):
        key = (f, c)
        if key not in emis:
            types = gen.etypes[c]
            w = gen.ew[c] * np.array([factors(t)[fidx[f]] for t in types])
            emis[key] = (types, np.cumsum(w / w.sum()))
        return gen._draw(emis[key], rng)
    out = []
    for ln, f in zip(B, folios):
        new, c = [], None
        for slot in ln:
            if slot is None:
                new.append(None)
                continue
            c = gen._draw(gen.start, rng) if c is None else gen._draw(gen.trans.get(c, gen.start), rng)
            new.append(emission(f, c))
        out.append(new)
    return out


def main():
    idle()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    B, folios, order, sec = skeleton()
    n_tok = sum(w is not None for ln in B for w in ln)
    secs = defaultdict(list)
    for i, f in enumerate(order):
        secs[sec[f]].append(i)
    sections = [secs[s] for s in sorted(secs)]
    log = [f"skeleton: {len(order)} pages, {n_tok} tokens; sections " +
           ', '.join(f"{s} {len(v)}" for s, v in sorted(secs.items()))]
    print(log[-1], flush=True)
    results = []

    def run(label, lines, extra):
        pages = pages_of(lines, folios, order)
        for g in (1, 4):
            r = evaluate(pages, sections, g, seed=809)
            r.update(extra, label=label, g=g)
            results.append(r)
            msg = (f"{label:44s} g={g}: SVC {r['obs']:+.4f}  null {r['null_mean']:+.4f} ({r['null_sd']:.4f})  "
                   f"z {r['z']:+6.2f}  p {r['p_upper']:.3f}")
            print(msg, flush=True)
            log.append(msg)
        (OUT / 'pilot809.json').write_text(json.dumps(results, indent=1), encoding='utf-8')
        (OUT / 'pilot809_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')

    # H_I generators (fitted to B's global tables; B's page content is not used)
    g804 = load_mod('p809_g804', 'phases/PHASE_804_PAGE_DRIFT_GENERATOR/scripts/gen804.py')
    from scripts.voynich import Morphology
    morph = Morphology()
    t2c = {t: int(c) for t, c in json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' /
                                                 'class_token_map.json', encoding='utf-8'))['token_to_class'].items()}
    types = sorted({w for ln in B for w in ln if w is not None})
    family = {t: (morph.extract(t).middle or t) for t in types}
    nbrs = g804.edit1_neighbours(types)
    gen = g804.Gen(B, t2c, family, nbrs)
    for label, kap, fam, lam in [('HI G0', None, False, 0.0), ('HI G1 k=1', 1.0, False, 0.0),
                                 ('HI G1 k=0.25', 0.25, False, 0.0), ('HI G2 k=1', 1.0, True, 0.0),
                                 ('HI G3 l=0.15', None, False, 0.15)]:
        lines = gen.generate(B, folios, np.random.default_rng(8090), kappa=kap, by_family=fam, lam=lam)
        run(label, lines, {'family': 'HI'})
    for kap, rho in [(0.25, 0.9), (1.0, 0.9), (0.25, 0.7)]:
        lines = ar_drift_generate(gen, B, folios, order, np.random.default_rng(8091), kap, rho)
        run(f'HI AR-drift k={kap} rho={rho}', lines, {'family': 'HI'})

    # H_C real texts with k spellings
    s1 = load_mod('p809_s1', 'phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/stage1_800.py')
    works = {w['work_id']: w for w in s1.load_works()}
    pick = ['treasure_pore_men_1526', 'brunschwig_1512_v', 'henslow_1899', 'hildegard_physica',
            'brunschwig_1500_herbal', 'turner_herbal_1568', 'paynell_regimen_1528', 'pseudo_lull_testamentum']
    for wid in pick:
        w = works[wid]
        toks = [t for e in w['entries'] for t in e]
        for k in (1, 2, 4, 8, 16):
            stream = hc_stream(toks, n_tok, k, np.random.default_rng(zlib.crc32(f'{wid}|{k}'.encode())))
            run(f'HC {wid} k={k}', pour(stream, B), {'family': 'HC', 'work': wid, 'genre': w['genre'], 'k': k})
    log.append(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'pilot809_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    print(log[-1], flush=True)


if __name__ == '__main__':
    main()
