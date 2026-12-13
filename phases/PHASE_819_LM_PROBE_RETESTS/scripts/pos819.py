#!/usr/bin/env python3
"""PHASE_819 arm A (C2016): cloze bits by position in the line, and the arm A calibration gate (PRE_REGISTRATION §3, §5).

Library only (no work at import; run819.py and cal819.py call it).
- Corpora: PHASE_810's data/<NAME>.json (built deterministically by build_corpora810.py; never rebuilt here).
- Estimator: PHASE_810's Cloze class, imported unedited from entropy810.py, fitted on train in G0 (EVA letters for
  Voynich, letters for NL), with (k, beta) chosen on validation exactly as entropy810.run does (the fit gate).
- Context:
    'line'   (primary)     PHASE_810's own streams, one per line, padded at both line edges: C2016's setting.
    'stream' (descriptive) a wrapper: each folio's / block's line streams concatenated in order, end-of-line units kept,
                           so the context crosses line ends; (k, beta) re-selected on validation the same way.
- Positions: PHASE_691's per_position_logprobs rule (three_lm_comparison.py): content letters only (spaces excluded),
  pos_frac = index / max(1, L - 1) over the line's letters, the 256-id truncation and the L < 4 skip reproduced.
- Statistic: PHASE_691's buckets() and u_shape_signal(), copied verbatim below; 95% CI by a unit bootstrap (test folios
  or blocks, as PHASE_810's boot_ci), NBOOT_A draws.
"""
import json
import math
import random
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHD = HERE.parent
ROOT = PHD.parents[1]
P810 = ROOT / 'phases' / 'PHASE_810_GLYPH_UNIT_COMPRESSION'
DATA810 = P810 / 'data'
ENT810_JSON = P810 / 'results' / 'entropy810.json'
ENT810_PY = P810 / 'scripts' / 'entropy810.py'
BUILD810_PY = P810 / 'scripts' / 'build_corpora810.py'
if str(P810 / 'scripts') not in sys.path:
    sys.path.insert(0, str(P810 / 'scripts'))
import entropy810 as E  # noqa: E402  PHASE_810's Cloze, imported unedited

VOY = 'VOY-ALL'
VOY_B = 'VOY-ALL__B'
NL = tuple(E.NL)  # LAT-691, ENG-691, LAT-EBEN, LAT-PICC, GER-BR1500, ITA-DANTE
PRIMARY = (VOY,) + NL
ALL_A = PRIMARY + (VOY_B,)
SEG = 'G0'
N_BINS = 10
NBOOT_A = 2000
SEED_A = 819_100
SEED_GATE_A = 819_200
MAX_LEN_691 = 256
C2016_REF = {'Voynich': 0.281, 'Latin': 0.091, 'English': -0.066}
FID_TOL = 1e-9


# ---------------------------------------------------------------- PHASE_691 statistic (verbatim from main() of
# phases/PHASE_691_VOYNICH_CHARLM/scripts/three_lm_comparison.py; nested there, so copied, not imported)
def buckets(recs, n_bins=10):
    b = [[] for _ in range(n_bins)]
    for r in recs:
        idx = min(n_bins - 1, int(r['pos_frac'] * n_bins))
        b[idx].append(r['bits'])
    return [float(np.mean(x)) if x else 0.0 for x in b]


def u_shape_signal(buckets):
    edges = (buckets[0] + buckets[-1]) / 2
    middle = (buckets[4] + buckets[5]) / 2
    return edges - middle  # positive = U-shape (high at edges, low at middle)
# ----------------------------------------------------------------


def corpus_path(name):
    return DATA810 / f'{name}.json'


def check_data(names=ALL_A):
    missing = [n for n in names if not corpus_path(n).exists()]
    if missing:
        raise SystemExit(f'PHASE_810 corpora missing: {missing}. Regenerate them with `python {BUILD810_PY}` '
                         f'(deterministic) and compare with data/build_report.json before going on.')


def load_lines(name):
    return json.load(open(corpus_path(name), encoding='utf-8'))['lines']


def name_seed(base, name):
    return base + zlib.crc32(name.encode()) % 100_000


def letter_shuffle(lines, rng):
    """Within-line letter shuffle: a line's letters are permuted over its letter slots. Word lengths (space positions),
    line lengths, units and splits are kept."""
    out = []
    for r in lines:
        letters = [c for w in r['words'] for c in w]
        rng.shuffle(letters)
        it = iter(letters)
        out.append({**r, 'words': [''.join(next(it) for _ in w) for w in r['words']]})
    return out


def smoke_subset(lines, every=4):
    """Every `every`-th unit of each split (order of first appearance): the smoke's tiny corpora."""
    seen = {}
    for r in lines:
        d = seen.setdefault(r['split'], {})
        d.setdefault(r['unit'], len(d))
    return [r for r in lines if seen[r['split']][r['unit']] % every == 0]


def positions691(words, max_len=MAX_LEN_691):
    """Letters of one line that PHASE_691's per_position_logprobs scores: ids = CLS + letters with SPACE between words
    + SEP, truncated to ids[:max_len - 1] + SEP; the line is skipped if len(ids) < 4. Returns (n_letters_scored,
    truncated); the scored letters are the line's first n. n = 0 means the line is skipped."""
    sym = []
    for i, w in enumerate(words):
        if i:
            sym.append(' ')
        sym.extend(w)
    truncated = len(sym) + 2 > max_len
    if truncated:
        sym = sym[:max_len - 2]
    if len(sym) + 2 < 4:
        return 0, truncated
    return sum(1 for c in sym if c != ' '), truncated


def _streams(lines, context):
    """[(unit, split, s, [line indices])]: one stream per line ('line') or per folio/block ('stream')."""
    st = E.streams(lines, SEG)
    if context == 'line':
        return [(u, r['split'], s, [i]) for i, ((u, s, _), r) in enumerate(zip(st, lines))]
    if context != 'stream':
        raise ValueError(context)
    groups = []
    for i, r in enumerate(lines):
        if groups and groups[-1][0] == r['unit'] and groups[-1][1] == r['split']:
            groups[-1][2].append(i)
        else:
            groups.append((r['unit'], r['split'], [i]))
    if len({g[0] for g in groups}) != len(groups):
        raise ValueError('a unit is not contiguous in the corpus file')
    return [(u, sp, [x for i in idx for x in st[i][1]], idx) for u, sp, idx in groups]


def score_corpus(lines, context='line'):
    """Fit, select and score as entropy810.run's cloze part (G0); keep every test letter's bits."""
    strs = _streams(lines, context)
    tr = [(u, s, 0) for u, sp, s, _ in strs if sp == 'train']
    va = [s for _, sp, s, _ in strs if sp == 'val']
    te = [(u, s, idx) for u, sp, s, idx in strs if sp == 'test']
    cz = E.Cloze(tr)
    vf = [f for s in va for f in cz.features(s)]
    grid = {(K, b): E.Cloze.bits(vf, K, b) for K in range(1, E.KMAX + 1) for b in E.BETAS}
    K, beta = min(grid, key=grid.get)
    per_line, cl, ncont = [], [], []
    n_skip = n_trunc = 0
    for u, s, idx in te:
        feats = cz.features(s)
        tot = E.Cloze.bits(feats, K, beta)
        bits = [E.Cloze.bits([f], K, beta) for f in feats]
        if not math.isclose(sum(bits), tot, rel_tol=1e-9, abs_tol=1e-6):
            raise AssertionError('per-position bits do not sum to the stream total')
        cl.append(tot)
        ncont.append(len(feats))
        pos = 0
        for i in idx:
            nl_ = sum(len(w) for w in lines[i]['words'])
            lb = bits[pos:pos + nl_]
            pos += nl_
            n, tr_ = positions691(lines[i]['words'])
            n_trunc += tr_
            if n == 0:
                n_skip += 1
                continue
            per_line.append((u, lb[:n]))
        if pos != len(bits):
            raise AssertionError('letters per line do not add up to the stream')
    cl, ncont = np.array(cl), np.array(ncont)
    return {'context': context, 'K': K, 'beta': beta,
            'val_grid': [[k, b, v] for (k, b), v in grid.items()],
            'test_letters': int(ncont.sum()), 'bits_per_letter': float(cl.sum() / ncont.sum()),
            'lines_scored': len(per_line), 'lines_skipped_691': n_skip, 'lines_truncated_691': n_trunc,
            'lines': per_line}


def profile(scored, rng, nboot=NBOOT_A):
    """PHASE_691's 10-bin profile and U-signal (pooled over positions), with a unit bootstrap of both."""
    recs, units = [], []
    for u, bits in scored['lines']:
        Lc = len(bits)
        for bi, b in enumerate(bits):
            recs.append({'pos_frac': bi / max(1, Lc - 1), 'bits': b})
            units.append(u)
    bk = buckets(recs, N_BINS)
    U = u_shape_signal(bk)
    uu = sorted(set(units))
    ix = {u: i for i, u in enumerate(uu)}
    ub = np.zeros((len(uu), N_BINS, 2))
    for u, r in zip(units, recs):
        ub[ix[u], min(N_BINS - 1, int(r['pos_frac'] * N_BINS))] += (r['bits'], 1.0)
    S = ub.sum(axis=0)
    chk = [float(S[j, 0] / S[j, 1]) if S[j, 1] else 0.0 for j in range(N_BINS)]
    if not np.allclose(chk, bk, rtol=1e-9, atol=1e-12):
        raise AssertionError('unit sums do not reproduce the pooled buckets')
    draws = rng.integers(0, len(uu), size=(nboot, len(uu)))
    D = ub[draws].sum(axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        M = np.where(D[..., 1] > 0, D[..., 0] / np.where(D[..., 1] > 0, D[..., 1], 1.0), 0.0)
    Ub = (M[:, 0] + M[:, -1]) / 2 - (M[:, 4] + M[:, 5]) / 2
    return {'buckets': bk, 'bucket_n': [int(x) for x in S[:, 1]],
            'bucket_ci': [[float(np.percentile(M[:, j], 2.5)), float(np.percentile(M[:, j], 97.5))]
                          for j in range(N_BINS)],
            'U': float(U), 'U_ci': [float(np.percentile(Ub, 2.5)), float(np.percentile(Ub, 97.5))],
            'U_boot_sd': float(Ub.std(ddof=1)), 'positions': len(recs), 'units': len(uu), 'nboot': nboot}


def run_corpus(name, lines, context, seed=SEED_A, nboot=NBOOT_A):
    sc = score_corpus(lines, context)
    pr = profile(sc, np.random.default_rng((name_seed(seed, name), 0 if context == 'line' else 1)), nboot)
    return {'corpus': name, **{k: v for k, v in sc.items() if k != 'lines'}, **pr}


def call_a(res):
    """res: {corpus: line-context result}. PRE_REGISTRATION §3.5."""
    v = res[VOY]
    nl = {n: res[n] for n in NL}
    max_hi = max(r['U_ci'][1] for r in nl.values())
    max_pt_name = max(nl, key=lambda n: nl[n]['U'])
    survives = v['U_ci'][0] > max_hi
    not_rep = v['U'] <= nl[max_pt_name]['U']
    call = 'SURVIVES' if survives else ('NOT REPRODUCED' if not_rep else 'PARTIAL')
    return {'call': call, 'voynich_U': v['U'], 'voynich_U_ci': v['U_ci'],
            'nl_max_point': nl[max_pt_name]['U'], 'nl_max_point_corpus': max_pt_name, 'nl_max_upper': max_hi,
            'nl_overlapping_voynich_lower': sorted(n for n, r in nl.items() if r['U_ci'][1] >= v['U_ci'][0]),
            'nl_U': {n: r['U'] for n, r in nl.items()}, 'nl_U_ci': {n: r['U_ci'] for n, r in nl.items()}}


def fidelity_810(res_line):
    """The wrapper must reproduce PHASE_810's G0 cloze fit on each real corpus: (k, beta) and bits per letter
    (entropy810.json; whole-test-split aggregates, known before this phase)."""
    ref = json.load(open(ENT810_JSON, encoding='utf-8'))
    rows = {(r['corpus'], r['seg']): r for s in ref['sets'].values() for r in s['rows']}
    out = {}
    for name, r in res_line.items():
        x = rows.get((name, SEG))
        if x is None:
            out[name] = {'ok': False, 'reason': 'no PHASE_810 row'}
            continue
        d = abs(r['bits_per_letter'] - x['cloze_bits_per_content_unit'])
        out[name] = {'ok': bool(r['K'] == x['cloze_k'] and float(r['beta']) == float(x['cloze_beta']) and d <= FID_TOL
                                and r['test_letters'] == x['test_content_units']),
                     'K': r['K'], 'beta': r['beta'], 'bits_per_letter': r['bits_per_letter'],
                     'ref_K': x['cloze_k'], 'ref_beta': x['cloze_beta'], 'ref_bits': x['cloze_bits_per_content_unit'],
                     'abs_diff': d, 'test_letters': r['test_letters'], 'ref_test_letters': x['test_content_units']}
    return {'all_ok': all(v['ok'] for v in out.values()), 'rows': out}


def fidelity_run810(name, lines):
    """On any corpus (used on shuffled corpora only, before the lock): this wrapper's line-context fit against
    entropy810.run's own output on the same lines."""
    ref = E.run(name, lines, SEG)
    sc = score_corpus(lines, 'line')
    d = abs(sc['bits_per_letter'] - ref['cloze_bits_per_content_unit'])
    return {'ok': bool(sc['K'] == ref['cloze_k'] and sc['beta'] == ref['cloze_beta'] and d <= FID_TOL),
            'K': sc['K'], 'beta': sc['beta'], 'bits': sc['bits_per_letter'], 'ref_K': ref['cloze_k'],
            'ref_beta': ref['cloze_beta'], 'ref_bits': ref['cloze_bits_per_content_unit'], 'abs_diff': d}


def line_lengths(lines, splits=('test',)):
    """Words and letters per line (no bits): the NL-against-Voynich line-length descriptive."""
    sel = [r for r in lines if r['split'] in splits]
    w = np.array([len(r['words']) for r in sel])
    le = np.array([sum(len(x) for x in r['words']) for r in sel])

    def q(a):
        return {'mean': float(a.mean()), 'p10': float(np.percentile(a, 10)), 'p25': float(np.percentile(a, 25)),
                'p50': float(np.percentile(a, 50)), 'p75': float(np.percentile(a, 75)),
                'p90': float(np.percentile(a, 90)), 'max': int(a.max())}
    edges = list(range(0, 210, 10))
    return {'splits': list(splits), 'lines': len(sel), 'words_per_line': q(w), 'letters_per_line': q(le),
            'letters_hist_edges': edges, 'letters_hist': [int(x) for x in np.histogram(le, bins=edges + [10_000])[0]]}


def gate_letter_shuffle(names=(VOY, 'ENG-691'), seed=SEED_GATE_A, nboot=NBOOT_A, subset=False, log=print,
                        check_run810=True):
    """Gate A (descriptive of the instrument): the within-line letter shuffle of each named corpus (all splits),
    fitted and scored as arm A's primary. Optionally checks the wrapper against entropy810.run on the same shuffle."""
    out = {}
    for name in names:
        lines = load_lines(name)
        if subset:
            lines = smoke_subset(lines)
        sh = letter_shuffle(lines, random.Random(name_seed(seed, name)))
        r = run_corpus(name + '#lettershuffle', sh, 'line', seed, nboot)
        if check_run810:
            r['fidelity_vs_entropy810_run'] = fidelity_run810(name + '#lettershuffle', sh)
        out[name] = r
        log(f"  gate A {name} letter shuffle: k {r['K']} beta {r['beta']} bits/letter {r['bits_per_letter']:.3f}  "
            f"U {r['U']:+.3f} [{r['U_ci'][0]:+.3f}, {r['U_ci'][1]:+.3f}]  ({r['positions']} positions, {r['units']} units)"
            + (f"  wrapper = entropy810.run: {r['fidelity_vs_entropy810_run']['ok']}" if check_run810 else ''))
    return out
