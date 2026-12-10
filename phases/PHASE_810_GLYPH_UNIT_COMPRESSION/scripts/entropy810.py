# -*- coding: utf-8 -*-
"""PHASE_810: character-compression contrast (C2015) in EVA letters and in glyph units (PRE_REGISTRATION.md).

Causal interpolated Kneser-Ney (orders 1-8, order chosen on validation) and a two-sided cloze estimator (k 1-4,
beta chosen on validation) per corpus and segmentation; h1 = train plug-in unigram entropy of content units.
Output: results/entropy810.json, results/entropy810.txt
"""
import functools
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

print = functools.partial(print, flush=True)

PH = Path(__file__).resolve().parents[1]
DATA = PH / 'data'
OUT = PH / 'results'
SEED = 810
NMAX = 8
KMAX = 4
BETAS = (0.25, 0.5, 1, 2, 4, 8, 16)
NBOOT = 1000

SEGS = {
    'G0': None,
    'G1': re.compile(r'c[tkpf]h|ch|sh|.'),
    'G2': re.compile(r'c[tkpf]h|ch|sh|i+[nrlm]|.'),
    'G3': re.compile(r'c[tkpf]h|ch|sh|i+[nrlm]|e{2,}|.'),
}
NL = ('LAT-691', 'ENG-691', 'LAT-EBEN', 'LAT-PICC', 'GER-BR1500', 'ITA-DANTE')
C2015 = {'VOY': 0.207, 'LAT-691': 0.362, 'ENG-691': 0.299}

SP, EOL, BOS, PAD, OOV = '<sp>', '<eol>', '<bos>', '<pad>', '<oov>'


def segment(word, seg):
    return list(word) if SEGS[seg] is None else SEGS[seg].findall(word)


def streams(lines, seg):
    out = []
    for r in lines:
        s = []
        for i, w in enumerate(r['words']):
            if i:
                s.append(SP)
            s.extend(segment(w, seg))
        s.append(EOL)
        out.append((r['unit'], s, len(r['words'])))
    return out


def discount(counter_of_counters):
    n1 = n2 = 0
    for c in counter_of_counters.values():
        for v in c.values():
            if v == 1:
                n1 += 1
            elif v == 2:
                n2 += 1
    # floor 0.1: a table with no singletons (low orders, small alphabets) would otherwise give D = 0 and zero
    # probability to unseen units (implementation note in INDEX.md)
    return max(n1 / (n1 + 2 * n2), 0.1) if n1 + 2 * n2 else 0.5


class KN:
    def __init__(self, train):
        self.raw = [None] + [defaultdict(Counter) for _ in range(NMAX)]
        vocab = set()
        for _, s, _ in train:
            p = [BOS] * (NMAX - 1) + s
            for i in range(NMAX - 1, len(p)):
                x = p[i]
                vocab.add(x)
                for m in range(1, NMAX + 1):
                    self.raw[m][tuple(p[i - m + 1:i])][x] += 1
        self.vocab = vocab
        self.vpred = len(vocab) + 1
        self.cont = [None] + [defaultdict(Counter) for _ in range(NMAX - 1)]
        for m in range(1, NMAX):
            for ctx, c in self.raw[m + 1].items():
                for x in c:
                    self.cont[m][ctx[1:]][x] += 1
        self.stats = {}
        for kind, tabs in (('raw', self.raw), ('cont', self.cont)):
            for m in range(1, len(tabs)):
                tab = tabs[m]
                self.stats[(kind, m)] = ({ctx: (sum(c.values()), len(c)) for ctx, c in tab.items()}, discount(tab))

    def line_costs(self, s, M):
        p_ = [BOS] * (NMAX - 1) + s
        content = total = 0.0
        for i in range(NMAX - 1, len(p_)):
            x = p_[i] if p_[i] in self.vocab else OOV
            p = 1.0 / self.vpred
            for m in range(1, M + 1):
                kind = 'raw' if m == M else 'cont'
                tab = (self.raw if kind == 'raw' else self.cont)[m]
                ctx = tuple(p_[i - m + 1:i])
                c = tab.get(ctx)
                if c is None:
                    continue
                tots, d = self.stats[(kind, m)]
                T, n1 = tots[ctx]
                p = max(c.get(x, 0) - d, 0) / T + d * n1 / T * p
            b = -math.log2(p)
            total += b
            if p_[i] not in (SP, EOL):
                content += b
        return content, total


class Cloze:
    def __init__(self, train):
        self.c = [None] + [defaultdict(Counter) for _ in range(KMAX)]
        self.uni = Counter()
        for _, s, _ in train:
            p = [BOS] * KMAX + s + [PAD] * KMAX
            for i in range(KMAX, KMAX + len(s)):
                x = p[i]
                if x in (SP, EOL):
                    continue
                self.uni[x] += 1
                for k in range(1, KMAX + 1):
                    self.c[k][(tuple(p[i - k:i]), tuple(p[i + 1:i + 1 + k]))][x] += 1
        self.tot = [None] + [{ctx: sum(c.values()) for ctx, c in self.c[k].items()} for k in range(1, KMAX + 1)]
        self.N = sum(self.uni.values())
        self.vc = len(self.uni) + 1

    def features(self, s):
        """per content position: (p0, [(count_k, total_k) for k 1..KMAX])"""
        p = [BOS] * KMAX + s + [PAD] * KMAX
        out = []
        for i in range(KMAX, KMAX + len(s)):
            x = p[i]
            if x in (SP, EOL):
                continue
            p0 = (self.uni.get(x, 0) + 0.5) / (self.N + 0.5 * self.vc)
            lv = []
            for k in range(1, KMAX + 1):
                ctx = (tuple(p[i - k:i]), tuple(p[i + 1:i + 1 + k]))
                lv.append((self.c[k].get(ctx, {}).get(x, 0) if ctx in self.c[k] else 0, self.tot[k].get(ctx, 0)))
            out.append((p0, lv))
        return out

    @staticmethod
    def bits(feats, K, beta):
        tot = 0.0
        for p0, lv in feats:
            p = p0
            for k in range(K):
                c, T = lv[k]
                p = (c + beta * p) / (T + beta)
            tot -= math.log2(p)
        return tot


def entropy(counter):
    n = sum(counter.values())
    return -sum(v / n * math.log2(v / n) for v in counter.values())


def boot_ci(units, num, den, h, rng):
    uu = sorted(set(units))
    idx = {u: i for i, u in enumerate(uu)}
    U = np.zeros((len(uu), 2))
    for u, a, b in zip(units, num, den):
        U[idx[u]] += (a, b)
    draws = rng.integers(0, len(uu), size=(NBOOT, len(uu)))
    s = U[draws].sum(axis=1)
    r = s[:, 0] / s[:, 1] / h
    return [float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))]


def run(name, lines, seg):
    st = streams(lines, seg)
    sp = {k: [x for x, r in zip(st, lines) if r['split'] == k] for k in ('train', 'val', 'test')}
    allc = Counter(u for _, s, _ in st for u in s if u not in (SP, EOL))
    words = sum(n for _, _, n in st)
    trainc = Counter(u for _, s, _ in sp['train'] for u in s if u not in (SP, EOL))
    h1 = entropy(trainc)
    V = len(allc)
    kn = KN(sp['train'])
    val_bits = {}
    for M in range(1, NMAX + 1):
        val_bits[M] = sum(kn.line_costs(s, M)[1] for _, s, _ in sp['val'])
    M = min(val_bits, key=val_bits.get)
    tl = [(u, *kn.line_costs(s, M), sum(1 for x in s if x not in (SP, EOL)), n) for u, s, n in sp['test']]
    cz = Cloze(sp['train'])
    vf = [f for _, s, _ in sp['val'] for f in cz.features(s)]
    grid = {(K, b): Cloze.bits(vf, K, b) for K in range(1, KMAX + 1) for b in BETAS}
    K, beta = min(grid, key=grid.get)
    cl = [Cloze.bits(cz.features(s), K, beta) for _, s, _ in sp['test']]
    units = [t[0] for t in tl]
    ccont = np.array([t[1] for t in tl])
    ctot = np.array([t[2] for t in tl])
    ncont = np.array([t[3] for t in tl])
    nw = np.array([t[4] for t in tl])
    clz = np.array(cl)
    causal = ccont.sum() / ncont.sum()
    cloze = clz.sum() / ncont.sum()
    rng = np.random.default_rng(SEED)
    oov = sum(1 for _, s, _ in sp['test'] for x in s if x not in kn.vocab)
    res = {
        'corpus': name, 'seg': seg, 'V': V, 'log2V': math.log2(V), 'h1': h1, 'words': words,
        'content_units_per_word': sum(allc.values()) / words, 'test_content_units': int(ncont.sum()),
        'test_oov_units': oov,
        'causal_order': M, 'causal_val_bits_by_order': {m: v for m, v in val_bits.items()},
        'causal_bits_per_content_unit': float(causal),
        'causal_bits_per_word': float(ctot.sum() / nw.sum()),
        'cloze_k': K, 'cloze_beta': beta, 'cloze_bits_per_content_unit': float(cloze),
        'causal_h1': float(causal / h1), 'cloze_h1': float(cloze / h1), 'cloze_log2V': float(cloze / math.log2(V)),
        'causal_h1_ci': boot_ci(units, ccont, ncont, h1, rng),
        'cloze_h1_ci': boot_ci(units, clz, ncont, h1, rng),
        'cloze_log2V_ci': boot_ci(units, clz, ncont, math.log2(V), rng),
    }
    print(f"  {name:<12s} {seg}  V {V:3d}  h1 {h1:.3f}  u/w {res['content_units_per_word']:.2f}  "
          f"causal n={M} {causal:.3f} b/u ({res['causal_bits_per_word']:.2f} b/w) ratio/h1 {res['causal_h1']:.3f}  "
          f"cloze k={K} b={beta} {cloze:.3f} ratio/h1 {res['cloze_h1']:.3f} /log2V {res['cloze_log2V']:.3f}  oov {oov}")
    return res


def call(voy, nl_rows):
    out = {}
    for key in ('causal_h1', 'cloze_h1'):
        vals = [r[key] for r in nl_rows]
        out[key] = {'voynich': voy[key], 'nl_min': min(vals), 'nl_max': max(vals),
                    'below_all_nl': voy[key] < min(vals)}
    b = [out[k]['below_all_nl'] for k in out]
    out['call'] = 'SURVIVES IN GLYPH UNITS' if all(b) else ('UNIT EFFECT' if not any(b) else 'MIXED')
    return out


def gaps(res, voyname, nlnames):
    out = {}
    for key in ('causal_h1', 'cloze_h1', 'cloze_log2V'):
        med = float(np.median([res[(n, 'G0')][key] for n in nlnames]))
        g = {s: med / res[(voyname, s)][key] for s in SEGS}
        out[key] = {'nl_median': med, 'gap': g,
                    'share_of_G0_excess_removed_by_G2': 1 - (g['G2'] - 1) / (g['G0'] - 1) if g['G0'] != 1 else None}
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    result = {'sets': {}}
    lines_txt = []
    for suffix, voy in (('', 'VOY-ALL'), ('__B', 'VOY-ALL__B')):
        print(f"set {'full' if not suffix else 'B-size'}")
        res = {}
        for name in (voy,) + tuple(n + suffix for n in NL):
            d = json.load(open(DATA / f'{name}.json', encoding='utf-8'))
            for seg in (SEGS if name == voy else ('G0',)):
                res[(name, seg)] = run(name, d['lines'], seg)
        nln = [n + suffix for n in NL]
        nl_rows = [res[(n, 'G0')] for n in nln]
        setres = {
            'rows': [res[k] for k in res],
            'instrument_check_G0_cloze_log2V': {
                'voynich': res[(voy, 'G0')]['cloze_log2V'], 'LAT-691': res[('LAT-691' + suffix, 'G0')]['cloze_log2V'],
                'ENG-691': res[('ENG-691' + suffix, 'G0')]['cloze_log2V'], 'C2015_reference': C2015,
                'passes': res[(voy, 'G0')]['cloze_log2V'] < min(res[('LAT-691' + suffix, 'G0')]['cloze_log2V'],
                                                              res[('ENG-691' + suffix, 'G0')]['cloze_log2V'])},
            'call_by_seg': {s: call(res[(voy, s)], nl_rows) for s in SEGS},
            'call_by_seg_without_LAT-PICC': {s: call(res[(voy, s)], [r for r in nl_rows if not r['corpus'].startswith('LAT-PICC')])
                                             for s in SEGS},
            'gaps': gaps(res, voy, nln),
        }
        result['sets']['full' if not suffix else 'B_size'] = setres
        lines_txt.append(f"== {'FULL (VOY-ALL, primary)' if not suffix else 'B-SIZE (VOY-B, secondary)'}")
        lines_txt.append(f"{'corpus':<14s}{'seg':<4s}{'V':>4s}{'h1':>7s}{'u/w':>6s}{'n':>3s}{'causal':>8s}{'b/word':>8s}"
                         f"{'c/h1':>7s}{'  95% CI':<16s}{'k':>2s}{'beta':>6s}{'cloze':>7s}{'z/h1':>7s}{'  95% CI':<16s}{'z/log2V':>8s}")
        for r in setres['rows']:
            lines_txt.append(
                f"{r['corpus']:<14s}{r['seg']:<4s}{r['V']:>4d}{r['h1']:>7.3f}{r['content_units_per_word']:>6.2f}"
                f"{r['causal_order']:>3d}{r['causal_bits_per_content_unit']:>8.3f}{r['causal_bits_per_word']:>8.2f}"
                f"{r['causal_h1']:>7.3f}  [{r['causal_h1_ci'][0]:.3f},{r['causal_h1_ci'][1]:.3f}] "
                f"{r['cloze_k']:>2d}{r['cloze_beta']:>6g}{r['cloze_bits_per_content_unit']:>7.3f}{r['cloze_h1']:>7.3f}"
                f"  [{r['cloze_h1_ci'][0]:.3f},{r['cloze_h1_ci'][1]:.3f}] {r['cloze_log2V']:>8.3f}")
        ic = setres['instrument_check_G0_cloze_log2V']
        lines_txt.append(f"instrument check (G0 cloze/log2V): voynich {ic['voynich']:.3f}, LAT-691 {ic['LAT-691']:.3f}, "
                         f"ENG-691 {ic['ENG-691']:.3f} (C2015: 0.207 / 0.362 / 0.299) -> {'PASS' if ic['passes'] else 'FAIL'}")
        for lab, cb in (('six NL', setres['call_by_seg']), ('without LAT-PICC', setres['call_by_seg_without_LAT-PICC'])):
            for s in SEGS:
                c = cb[s]
                lines_txt.append(f"call {s} ({lab}): {c['call']}  causal/h1 voy {c['causal_h1']['voynich']:.3f} vs NL "
                                 f"{c['causal_h1']['nl_min']:.3f}-{c['causal_h1']['nl_max']:.3f}; cloze/h1 voy "
                                 f"{c['cloze_h1']['voynich']:.3f} vs NL {c['cloze_h1']['nl_min']:.3f}-{c['cloze_h1']['nl_max']:.3f}")
        for key, g in setres['gaps'].items():
            lines_txt.append(f"gap {key}: NL median {g['nl_median']:.3f}; NL/voy " +
                             ', '.join(f"{s} {v:.2f}" for s, v in g['gap'].items()) +
                             f"; share of G0 excess removed by G2 {g['share_of_G0_excess_removed_by_G2']:.2f}")
    (OUT / 'entropy810.json').write_text(json.dumps(result, indent=1, default=str), encoding='utf-8')
    (OUT / 'entropy810.txt').write_text('\n'.join(lines_txt) + '\n', encoding='utf-8')
    print('\n'.join(lines_txt))


if __name__ == '__main__':
    main()
