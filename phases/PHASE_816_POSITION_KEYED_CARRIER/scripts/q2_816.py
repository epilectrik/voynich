#!/usr/bin/env python3
"""PHASE_816 Q2 -- EXPLORATORY, descriptive (pre-registration section 8; design consult E1-E3; audit N8): residual
conditional entropy per token of Currier B and of comparators, under one fixed pipeline.

Written and committed before it touches B. B is read only after the confirmatory run: in --all mode the script refuses
unless results/run816.json exists from a non-smoke run. --controls runs the comparators only (B is not loaded).

It is a description, not a bound to compare with a payload size (consult E1).

Model (every count, vocabulary, weight and smoothing value comes from training lines only):
- Units: certain tokens. Blockers (uncertain words) are positions; they are never predicted and never context.
- Factors of the token at slot p of a line of length L (blockers count as slots):
  - zone: first / last / other (as key KZ);
  - slot band: key816.BANDS (0|1|2|3-4|5-6|7-9|10+);
  - line type: paragraph-first line or body line;
  - previous two-unit ending: the last two glyph units (key775.GLYPH_RE) of the token in the previous slot of the same
    line; '<s>' at the line start, '<x>' after a blocker;
  - folio (the page, for texts with their own lines).
- Folds: lines held out within folio, K = 5. The j-th line of a folio (transcript order) goes to fold j mod 5, so every
  folio's vocabulary is estimated from its other lines (consult E3).
- Experts: Witten-Bell models over the training vocabulary, each backing off to the training unigram:
  - the unigram;
  - one model per factor;
  - one chain that adds the factors in the fixed order folio, ending, zone, band, line type.
- Full model: a linear mixture of the experts. Its weights are fitted by EM on an inner split: experts trained on
  three of the four training folds and scored on the fourth (fold k + 1 mod 5). The experts are then retrained on all
  four training folds and scored on the test fold.
- Reported, token-weighted over the five folds:
  - in-vocabulary bits: -log2 P(token | context) for test tokens whose type is in the training vocabulary;
  - novel-type rate: the share of test tokens whose type is not;
  - spelling bits of novel tokens: a glyph-unit trigram Witten-Bell model trained on the training types (each type
    once), with a word-end symbol and a uniform floor over the training unit inventory plus one unseen-unit slot.
    Repeated novel types are each scored in full (no cache);
  - flag bits: the cost of the novel / in-vocabulary flag, with the rate estimated on the inner split. Its training
    vocabulary has three folds, not four, so the rate and the flag bits come out slightly high, alike for every corpus;
  - total bits per token (flag + in-vocabulary or spelling bits);
  - per factor:
    - marginal reduction: unigram bits minus the bits of a two-expert mixture (unigram and that factor's expert, weights
      by EM on the inner split), on in-vocabulary tokens. The mixture can fall back on the unigram, so the value is
      the factor's information net of the cost of estimating it, near 0 for a factor that carries nothing;
    - single-expert reduction: unigram bits minus the factor's single expert alone. It includes the cost of splitting
      the counts by the factor, so it is negative for an uninformative factor (the --controls check before the lock
      gave -0.06 to -0.31 bits on band in every comparator); kept as a record;
    - unique reduction: bits of the mixture without that factor minus bits of the full mixture. The factor is dropped
      from its single expert and from the chain, and the weights are refitted.
- Comparators (each through the identical pipeline):
  - NL texts poured into B's skeleton in stream order (segment 0; folio = the B folio the stretch lands in);
  - the Naibbe cipher (GV1, P-REC and P-ITA) poured into B's skeleton;
  - the Timm-Schinner generator (unseeded port, two seeds);
  - the gibberish corpus with its own lines (PHASE_786);
  - the minimal device MIN-D (PHASE_779, R2L, two seeds).
  In --all mode, also B with its certain tokens permuted within each folio (B's composition without its order).
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter, defaultdict
from math import log2
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results'
K = 5
FACTORS = ('folio', 'end', 'zone', 'band', 'type')       # the chain's fixed order
SEED = 816_2000
NL = ('LAT_rec', 'NT_la', 'LAT_mesue', 'LAT_sismel', 'ITA_dante', 'LAT_rupescissa')


def features(lines, folios, types):
    import key816 as KP
    rx = KP.K5.GLYPH_RE
    toks, feats, lidx = [], [], []
    for li, (ln, f, t) in enumerate(zip(lines, folios, types)):
        L = len(ln)
        for p, w in enumerate(ln):
            if w is None:
                continue
            if p == 0:
                end = '<s>'
            elif ln[p - 1] is None:
                end = '<x>'
            else:
                end = ''.join(rx.findall(ln[p - 1])[-2:])
            toks.append(w)
            feats.append({'folio': f, 'end': end, 'zone': 0 if p == 0 else (2 if p == L - 1 else 1),
                          'band': int(KP.band_of(p)), 'type': t})
            lidx.append(li)
    return toks, feats, lidx


def line_folds(folios):
    seen = Counter()
    out = []
    for f in folios:
        out.append(seen[f] % K)
        seen[f] += 1
    return out


class WB:
    """Witten-Bell back-off over the training vocabulary; levels are factor tuples, most general first."""

    def __init__(self, toks, feats, idx, levels):
        self.uni = Counter(toks[i] for i in idx)
        self.N = sum(self.uni.values())
        self.levels = levels
        self.cnt = [defaultdict(Counter) for _ in levels]
        for i in idx:
            for k, lv in enumerate(levels):
                self.cnt[k][tuple(feats[i][f] for f in lv)][toks[i]] += 1
        self.nt = [{c: (sum(v.values()), len(v)) for c, v in d.items()} for d in self.cnt]

    def prob(self, w, feat):
        p = self.uni[w] / self.N
        for k, lv in enumerate(self.levels):
            ctx = tuple(feat[f] for f in lv)
            c = self.cnt[k].get(ctx)
            if c is None:
                continue
            n, T = self.nt[k][ctx]
            p = (c[w] + T * p) / (n + T)
        return p


class Spell:
    """Glyph-unit trigram Witten-Bell spelling model, trained on types."""

    def __init__(self, types):
        import key816 as KP
        self.rx = KP.K5.GLYPH_RE
        seqs = [['<b>', '<b>'] + self.rx.findall(t) + ['</w>'] for t in types]
        self.c1 = Counter(u for s in seqs for u in s[2:])
        self.n1, self.T1 = sum(self.c1.values()), len(self.c1)
        self.p0 = 1.0 / (len(self.c1) + 1)
        self.c2, self.c3 = defaultdict(Counter), defaultdict(Counter)
        for s in seqs:
            for i in range(2, len(s)):
                self.c2[(s[i - 1],)][s[i]] += 1
                self.c3[(s[i - 2], s[i - 1])][s[i]] += 1
        self.nt2 = {c: (sum(v.values()), len(v)) for c, v in self.c2.items()}
        self.nt3 = {c: (sum(v.values()), len(v)) for c, v in self.c3.items()}

    def bits(self, t):
        s = ['<b>', '<b>'] + self.rx.findall(t) + ['</w>']
        b = 0.0
        for i in range(2, len(s)):
            u = s[i]
            p = (self.c1[u] + self.T1 * self.p0) / (self.n1 + self.T1)
            for ctx, tab, nt in (((s[i - 1],), self.c2, self.nt2), ((s[i - 2], s[i - 1]), self.c3, self.nt3)):
                c = tab.get(ctx)
                if c is None:
                    continue
                n, T = nt[ctx]
                p = (c[u] + T * p) / (n + T)
            b -= log2(p)
        return b


def expert_levels():
    ex = {'uni': [], **{f: [(f,)] for f in FACTORS}}

    def chain(fs):
        return [tuple(fs[:i + 1]) for i in range(len(fs))]
    ex['chain'] = chain(FACTORS)
    for f in FACTORS:
        ex[f'chain-{f}'] = chain(tuple(x for x in FACTORS if x != f))
    return ex


def mixtures():
    full = ['uni', *FACTORS, 'chain']
    m = {'full': full}
    for f in FACTORS:
        m[f'without_{f}'] = ['uni', *(x for x in FACTORS if x != f), f'chain-{f}']
    for f in FACTORS:
        m[f'uni+{f}'] = ['uni', f]
    return m


def em(P, iters=500, tol=1e-7):
    w = np.full(P.shape[1], 1.0 / P.shape[1])
    for _ in range(iters):
        R = P * w
        R /= R.sum(1, keepdims=True)
        w2 = R.mean(0)
        if np.abs(w2 - w).max() < tol:
            return w2
        w = w2
    return w


def columns(models, toks, feats, idx, names):
    return np.array([[models[n].prob(toks[i], feats[i]) for n in names] for i in idx])


def measure(lines, folios, types):
    toks, feats, lidx = features(lines, folios, types)
    lf = line_folds(folios)
    tf = np.array([lf[li] for li in lidx])
    EX, MX = expert_levels(), mixtures()
    names = list(EX)
    acc = defaultdict(float)
    weights = []
    for k in range(K):
        kin = (k + 1) % K
        test = np.flatnonzero(tf == k)
        train = np.flatnonzero(tf != k)
        inner = np.flatnonzero(tf == kin)
        itrain = np.flatnonzero((tf != k) & (tf != kin))
        # inner split: mixture weights and the novel rate
        mi = {n: WB(toks, feats, itrain, lv) for n, lv in EX.items()}
        iv = set(toks[i] for i in itrain)
        inn = [i for i in inner if toks[i] in iv]
        r_hat = min(max(1 - len(inn) / len(inner), 1e-6), 1 - 1e-6)
        Pi = columns(mi, toks, feats, inn, names)
        W = {m: em(Pi[:, [names.index(n) for n in ns]]) for m, ns in MX.items()}
        weights.append({m: dict(zip(ns, map(float, W[m]))) for m, ns in MX.items()})
        # test fold
        mo = {n: WB(toks, feats, train, lv) for n, lv in EX.items()}
        tv = set(toks[i] for i in train)
        sp = Spell(tv)
        tin = [i for i in test if toks[i] in tv]
        tnov = [i for i in test if toks[i] not in tv]
        Pt = columns(mo, toks, feats, tin, names)
        acc['n_test'] += len(test)
        acc['n_inv'] += len(tin)
        acc['n_novel'] += len(tnov)
        for n in names:
            acc[f'bits_{n}'] += float(-np.log2(Pt[:, names.index(n)]).sum())
        for m, ns in MX.items():
            acc[f'mix_{m}'] += float(-np.log2(Pt[:, [names.index(n) for n in ns]] @ W[m]).sum())
        sb = sum(sp.bits(toks[i]) for i in tnov)
        acc['spell'] += sb
        acc['flag'] += -len(tin) * log2(1 - r_hat) - len(tnov) * log2(r_hat)
    n_inv, n_nov, n = acc['n_inv'], acc['n_novel'], acc['n_test']
    inv = acc['mix_full'] / n_inv
    out = {'n_tokens': len(toks), 'n_types': len(set(toks)), 'n_lines': len(lines), 'n_folios': len(set(folios)),
           'inv_bits': inv, 'novel_rate': n_nov / n, 'spell_bits_per_novel': acc['spell'] / max(n_nov, 1),
           'flag_bits': acc['flag'] / n, 'total_bits': (acc['mix_full'] + acc['spell'] + acc['flag']) / n,
           'unigram_inv_bits': acc['bits_uni'] / n_inv,
           'single_factor_inv_bits': {f: acc[f'bits_{f}'] / n_inv for f in FACTORS},
           'chain_inv_bits': acc['bits_chain'] / n_inv,
           'marginal_reduction': {f: (acc['bits_uni'] - acc[f'mix_uni+{f}']) / n_inv for f in FACTORS},
           'single_expert_reduction': {f: (acc['bits_uni'] - acc[f'bits_{f}']) / n_inv for f in FACTORS},
           'unique_reduction': {f: (acc[f'mix_without_{f}'] - acc['mix_full']) / n_inv for f in FACTORS},
           'mixture_weights_per_fold': weights}
    return out


def folio_shuffle(sk, seed):
    """B's certain tokens permuted within each folio (composition kept, order removed)."""
    rng = np.random.default_rng(seed)
    pos = defaultdict(list)
    for li, (ln, f) in enumerate(zip(sk['lines'], sk['folios'])):
        for p, w in enumerate(ln):
            if w is not None:
                pos[f].append((li, p))
    out = [list(ln) for ln in sk['lines']]
    for ps in pos.values():
        toks = [sk['lines'][li][p] for li, p in ps]
        for (li, p), j in zip(ps, rng.permutation(len(ps))):
            out[li][p] = toks[j]
    return out


def split_groups(groups):
    return [g.rsplit('|', 1)[0] for g in groups], [g.rsplit('|', 1)[1] for g in groups]


def corpora(with_b):
    """Yields (name, lines, folios, types). B (and its folio shuffle) only when with_b."""
    import cal816 as CA
    import gen816 as GN
    G = GN.G
    sk = GN.b_skeleton()
    if with_b:
        yield 'B', sk['lines'], sk['folios'], sk['types']
        yield 'B_folio_shuffle', folio_shuffle(sk, SEED + 1), sk['folios'], sk['types']
    for pt in NL:
        lines = G.HR.pour(G.segment_stream(G.plaintext_words(pt), sk, 0), sk)
        yield f'NL_{pt}', lines, sk['folios'], sk['types']
    for j, pid in enumerate(('P-REC', 'P-ITA')):
        yield f'naibbe_{pid}', G.naibbe(pid, sk, SEED + 10 + j)[0], sk['folios'], sk['types']
    s7, g7 = GN.sk775()
    for j in range(2):
        yield f'timm_{j}', G.timm_unseeded(s7, SEED + 20 + j), *split_groups(g7)
    lines, groups = CA.text_corpus('gibberish')
    yield 'gibberish', lines, *split_groups(groups)
    for j in range(2):
        lines, groups = GN.mind('R2L', SEED + 30 + j)
        yield f'mind_R2L_{j}', lines, *split_groups(groups)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode not in ('--controls', '--all'):
        raise SystemExit('usage: q2_816.py --controls | --all')
    with_b = mode == '--all'
    if with_b:
        rp = OUT / 'run816.json'
        run = json.loads(rp.read_text(encoding='utf-8')) if rp.exists() else {}
        if run.get('smoke') is not False:
            raise SystemExit('Q2 reads B only after the confirmatory run (results/run816.json from a non-smoke run)')
        # confirmation pass S4: this script must be the one checksummed at the lock, and the run must have been locked
        import hashlib
        pv = run.get('provenance', {})
        me = Path(__file__).resolve()
        key = str(me.relative_to(HERE.parents[2].resolve())).replace('\\', '/')
        if not pv.get('lock_tag') or pv.get('checksums', {}).get(key) != hashlib.sha256(me.read_bytes()).hexdigest():
            raise SystemExit('q2_816.py differs from the copy checksummed by the locked run, or the run was not locked')
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    stem = 'q2_816' if with_b else 'q2_816_controls'
    t0 = time.time()
    res = {'label': 'EXPLORATORY (descriptive; after the confirmatory run; not a payload bound)', 'K': K,
           'factors_chain_order': FACTORS, 'seed': SEED, 'corpora': {}}
    with open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8') as fh:
        def log(msg):
            print(msg, flush=True)
            fh.write(msg + '\n')
            fh.flush()
        log(res['label'])
        for name, lines, folios, types in corpora(with_b):
            r = measure(lines, folios, types)
            res['corpora'][name] = r
            log(f"{name}: tokens {r['n_tokens']} types {r['n_types']} folios {r['n_folios']} | inv {r['inv_bits']:.3f} "
                f"(unigram {r['unigram_inv_bits']:.3f}, chain {r['chain_inv_bits']:.3f}) novel {r['novel_rate']:.3f} "
                f"spell {r['spell_bits_per_novel']:.2f} flag {r['flag_bits']:.3f} total {r['total_bits']:.3f} | "
                'marginal ' + ' '.join(f'{f} {v:.3f}' for f, v in r['marginal_reduction'].items())
                + ' | unique ' + ' '.join(f'{f} {v:.3f}' for f, v in r['unique_reduction'].items())
                + ' | single-expert ' + ' '.join(f'{f} {v:.3f}' for f, v in r['single_expert_reduction'].items())
                + f' | {time.time() - t0:.0f} s')
            (OUT / f'{stem}.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')
        log(f'runtime {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
