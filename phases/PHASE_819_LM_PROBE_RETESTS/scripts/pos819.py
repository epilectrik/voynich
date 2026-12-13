#!/usr/bin/env python3
"""PHASE_819 arm A (C2016), v2: line-position bits with a within-line rotation null (PRE_REGISTRATION §3, §5).

Library only (no work at import; run819.py and cal819.py call it). The functions the design audit's check scripts
import (load_lines, letter_shuffle, name_seed, score_corpus(lines, 'line'), buckets, u_shape_signal, PRIMARY, VOY,
VOY_B) keep their v1 behaviour: score_corpus without kmax_rule uses PHASE_810's grid (KMAX 4).
- Corpora: PHASE_810's data/<NAME>.json (built deterministically by build_corpora810.py; never rebuilt here).
- Estimator: PHASE_810's Cloze, imported unedited from entropy810.py; fitted on train in G0, (k, beta) chosen on
  validation as entropy810.run does. The grid's k range is the module global entropy810.KMAX, set in-process (kmax()).
  Primary: KMAX_START 8, extended by KMAX_STEP while the selected k equals the cap, up to KMAX_LIMIT (design audit D6).
  Fidelity: totals_only at KMAX 4 against PHASE_810's entropy810.json and posthoc810_checks.json R3 (D10).
- Context: 'line' (primary; PHASE_810's own streams, one per line) or 'stream' (descriptive wrapper).
- Positions: PHASE_691's per_position_logprobs rule (letters only, 256-id truncation, L < 4 skip).
- Statistic (D1): D_rot = U(sum_u S_u) - (1/R) sum_r U(sum_u S^r_u). S_u are per-unit sums of bits and counts in
  PHASE_691's 10 pooled bins; S^r from the same corpus with every line of every split rotated by k ~ U{0..n-1} words
  (seed (819500 + crc32(name) mod 100000, r)) and refitted. U is PHASE_691's u_shape_signal(buckets), copied verbatim.
  95% CI: 2,000 unit draws applied to the real and rotated terms alike. Masked variant (D9): in each rotated line,
  letters within K_r stream units of the wrap junction excluded. U_w20 form beside it.
"""
import json
import math
import random
import sys
import zlib
from contextlib import contextmanager
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHD = HERE.parent
ROOT = PHD.parents[1]
P810 = ROOT / 'phases' / 'PHASE_810_GLYPH_UNIT_COMPRESSION'
DATA810 = P810 / 'data'
ENT810_JSON = P810 / 'results' / 'entropy810.json'
R3_JSON = P810 / 'results' / 'posthoc' / 'posthoc810_checks.json'
ENT810_PY = P810 / 'scripts' / 'entropy810.py'
BUILD810_PY = P810 / 'scripts' / 'build_corpora810.py'
DIAG810_PY = P810 / 'scripts' / 'diag810_p691.py'
POSTHOC810_PY = P810 / 'scripts' / 'posthoc810_checks.py'
if str(P810 / 'scripts') not in sys.path:
    sys.path.insert(0, str(P810 / 'scripts'))
import entropy810 as E  # noqa: E402  PHASE_810's Cloze, imported unedited

VOY = 'VOY-ALL'
VOY_B = 'VOY-ALL__B'
NL = tuple(E.NL)  # LAT-691, ENG-691, LAT-EBEN, LAT-PICC, GER-BR1500, ITA-DANTE
PRIMARY = (VOY,) + NL
ALL_A = PRIMARY + (VOY_B,)
STRUCTURED = ('LAT-691', 'ENG-691', 'ITA-DANTE')
ARBITRARY = ('LAT-EBEN', 'LAT-PICC', 'GER-BR1500')
UNIT_TYPE = {VOY: 'manuscript line (Currier A, B and AZC)', VOY_B: 'manuscript line (Currier B)',
             'LAT-691': 'clause chunk (random line order)', 'ENG-691': 'clause chunk (random line order)',
             'ITA-DANTE': 'verse line', 'LAT-EBEN': 'print-line fragment', 'LAT-PICC': 'print-line fragment',
             'GER-BR1500': 'print-line fragment'}
STREAM_DESC = (VOY, 'LAT-EBEN', 'LAT-PICC', 'GER-BR1500', 'ITA-DANTE', VOY_B)  # not LAT-691 / ENG-691 (D7)
P691_LFL = ('VOY-691', 'LAT-691-orig', 'ENG-691-orig')
SEG = 'G0'
N_BINS = 10
KMAX_FID = 4
KMAX_START, KMAX_STEP, KMAX_LIMIT = 8, 2, 16
R_ROT = 10
NBOOT_A = 2000
LMIN_W = 20
SEED_A = 819_100
SEED_ROT = 819_500
SEED_GATE_ROT0 = 819_600
SEED_GATE_ROTR = 819_700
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


@contextmanager
def kmax(n):
    """Set PHASE_810's module global KMAX (the cloze k range) for the block; restored afterwards."""
    old = E.KMAX
    E.KMAX = n
    try:
        yield
    finally:
        E.KMAX = old


def letter_shuffle(lines, rng):
    """Within-line letter shuffle (smoke data): letters permuted over the line's letter slots; word lengths kept."""
    out = []
    for r in lines:
        letters = [c for w in r['words'] for c in w]
        rng.shuffle(letters)
        it = iter(letters)
        out.append({**r, 'words': [''.join(next(it) for _ in w) for w in r['words']]})
    return out


def rotate_lines(lines, rng):
    """Every line rotated by k ~ Uniform{0..n-1} words (numpy Generator rng). 'jn' = words before the wrap junction in
    the rotated line (None when k = 0: no junction)."""
    out = []
    for r in lines:
        w = list(r['words'])
        n = len(w)
        k = int(rng.integers(0, n)) if n else 0
        out.append({**r, 'words': w[k:] + w[:k], 'jn': (n - k) if k else None})
    return out


def smoke_subset(lines, every=4):
    """Every `every`-th unit of each split (order of first appearance): the smoke's tiny corpora."""
    seen = {}
    for r in lines:
        d = seen.setdefault(r['split'], {})
        d.setdefault(r['unit'], len(d))
    return [r for r in lines if seen[r['split']][r['unit']] % every == 0]


def positions691(words, max_len=256):
    """Letters of one line that PHASE_691's per_position_logprobs scores: (n_scored, truncated); the scored letters are
    the line's first n; n = 0 means the line is skipped (fewer than 4 ids)."""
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


def junction_mask(words, jn, n_scored, K):
    """True for scored letters within K stream units (letters and spaces) of the wrap-junction space."""
    if jn is None:
        return None
    pos, idx = [], 0
    for m, w in enumerate(words):
        if m:
            idx += 1
        for _ in w:
            pos.append(idx)
            idx += 1
    sp = sum(len(w) for w in words[:jn]) + (jn - 1)
    return [abs(p - sp) <= K for p in pos[:n_scored]]


def _streams(lines, context):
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


def _fit(strs):
    """entropy810.run's cloze fit and validation selection, at the current E.KMAX."""
    tr = [(u, s, 0) for u, sp, s, _ in strs if sp == 'train']
    va = [s for _, sp, s, _ in strs if sp == 'val']
    cz = E.Cloze(tr)
    vf = [f for s in va for f in cz.features(s)]
    grid = {(K, b): E.Cloze.bits(vf, K, b) for K in range(1, E.KMAX + 1) for b in E.BETAS}
    K, beta = min(grid, key=grid.get)
    return cz, K, beta, grid


def _score(lines, strs, cz, K, beta, totals_only):
    per_line, masks, cl, ncont = [], [], [], []
    n_skip = n_trunc = 0
    for u, sp, s, idx in strs:
        if sp != 'test':
            continue
        feats = cz.features(s)
        tot = E.Cloze.bits(feats, K, beta)
        cl.append(tot)
        ncont.append(len(feats))
        if totals_only:
            continue
        bits = [E.Cloze.bits([f], K, beta) for f in feats]
        if not math.isclose(sum(bits), tot, rel_tol=1e-9, abs_tol=1e-6):
            raise AssertionError('per-position bits do not sum to the stream total')
        pos = 0
        for i in idx:
            r = lines[i]
            nl_ = sum(len(w) for w in r['words'])
            lb = bits[pos:pos + nl_]
            pos += nl_
            n, tr_ = positions691(r['words'])
            n_trunc += tr_
            if n == 0:
                n_skip += 1
                continue
            per_line.append((u, lb[:n]))
            masks.append(junction_mask(r['words'], r.get('jn'), n, K))
        if pos != len(bits):
            raise AssertionError('letters per line do not add up to the stream')
    cl, ncont = np.array(cl), np.array(ncont)
    out = {'test_letters': int(ncont.sum()), 'bits_per_letter': float(cl.sum() / ncont.sum())}
    if not totals_only:
        out.update(lines=per_line, masks=masks, lines_scored=len(per_line), lines_skipped_691=n_skip,
                   lines_truncated_691=n_trunc)
    return out


def score_corpus(lines, context='line', totals_only=False, kmax_rule=False):
    """Fit, select (validation) and score the test split. kmax_rule: start at KMAX_START, refit at +KMAX_STEP while the
    selected k equals the cap, up to KMAX_LIMIT. Otherwise the current E.KMAX (PHASE_810's 4 unless set).
    totals_only: K, beta, bits per letter and test letters only (no per-position bits are formed)."""
    strs = _streams(lines, context)
    km = KMAX_START if kmax_rule else E.KMAX
    while True:
        with kmax(km):
            cz, K, beta, grid = _fit(strs)
            if kmax_rule and K == km and km < KMAX_LIMIT:
                km += KMAX_STEP
                continue
            out = _score(lines, strs, cz, K, beta, totals_only)
        break
    out.update(context=context, K=K, beta=beta, kmax=km, kmax_ceiling_binds=bool(K == km),
               val_grid=[[k, b, v] for (k, b), v in grid.items()])
    return out


def unit_bins(sc, uu, masked=False):
    ix = {u: i for i, u in enumerate(uu)}
    S = np.zeros((len(uu), N_BINS, 2))
    for (u, bits), m in zip(sc['lines'], sc['masks']):
        L = len(bits)
        for i, b in enumerate(bits):
            if masked and m is not None and m[i]:
                continue
            S[ix[u], min(N_BINS - 1, int((i / max(1, L - 1)) * N_BINS))] += (b, 1.0)
    return S


def U_of(S):
    """PHASE_691's U from bin sums (empty bin = 0.0, as buckets()); S[..., bins, 2]."""
    n = S[..., 1]
    M = np.where(n > 0, S[..., 0] / np.where(n > 0, n, 1.0), 0.0)
    return (M[..., 0] + M[..., N_BINS - 1]) / 2 - (M[..., 4] + M[..., 5]) / 2


def per_line_u(bits):
    """Within-line contrast (design audit C1): bins 0 and 9 against 4 and 5 of one line; None if any is empty."""
    L = len(bits)
    b = [[] for _ in range(N_BINS)]
    for i, x in enumerate(bits):
        b[min(N_BINS - 1, int((i / max(1, L - 1)) * N_BINS))].append(x)
    if not (b[0] and b[4] and b[5] and b[9]):
        return None
    return (np.mean(b[0]) + np.mean(b[9])) / 2 - (np.mean(b[4]) + np.mean(b[5])) / 2


def _w20(sc):
    keep, vals = [], []
    for j, (u, bits) in enumerate(sc['lines']):
        if len(bits) >= LMIN_W:
            x = per_line_u(bits)
            if x is not None:
                keep.append(j)
                vals.append(x)
    return keep, np.array(vals)


def _unit_mean_boot(units, vals, draws_idx, uu):
    ix = {u: i for i, u in enumerate(uu)}
    S = np.zeros((len(uu), 2))
    for u, v in zip(units, vals):
        S[ix[u]] += (v, 1.0)
    D = S[draws_idx].sum(axis=1)
    return float(S[:, 0].sum() / S[:, 1].sum()), D[:, 0] / np.where(D[:, 1] > 0, D[:, 1], np.nan)


def pct(a):
    a = np.asarray(a)
    a = a[np.isfinite(a)]
    return [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))]


def d_rot(name, lines, context='line', R=R_ROT, seed_rot=SEED_ROT, seed_boot=SEED_A, nboot=NBOOT_A, levels=True,
          extras=True, log=None):
    """D_rot for one corpus. Returns (summary, boot) where boot holds the draw-by-draw arrays (kept out of JSON).
    levels=False drops every U level (U_pool, the rotated term, bins) from the summary: the gate's form."""
    real = score_corpus(lines, context, kmax_rule=True)
    uu = sorted({u for u, _ in real['lines']})
    shape = [(u, len(b)) for u, b in real['lines']]
    S0 = unit_bins(real, uu)
    recs = [{'pos_frac': i / max(1, len(b) - 1), 'bits': x} for _, b in real['lines'] for i, x in enumerate(b)]
    if not math.isclose(U_of(S0.sum(0)), u_shape_signal(buckets(recs)), rel_tol=1e-9, abs_tol=1e-12):
        raise AssertionError('bin sums do not reproduce PHASE_691 u_shape_signal')
    kw, v0 = _w20(real) if extras else (None, None)
    Sr, Srm, vr, krot = [], [], [], []
    masked_n = total_n = 0
    for r in range(R):
        rl = rotate_lines(lines, np.random.default_rng((name_seed(seed_rot, name), r)))
        sc = score_corpus(rl, context, kmax_rule=True)
        if [(u, len(b)) for u, b in sc['lines']] != shape:
            raise AssertionError('rotated scoring does not cover the same lines')
        Sr.append(unit_bins(sc, uu))
        krot.append([sc['K'], sc['beta'], sc['kmax'], sc['kmax_ceiling_binds']])
        if extras:
            Srm.append(unit_bins(sc, uu, masked=True))
            masked_n += sum(sum(m) for m in sc['masks'] if m is not None)
            total_n += sum(len(b) for _, b in sc['lines'])
            kr, vv = _w20(sc)
            if kr != kw:
                raise AssertionError('U_w20 line sets differ')
            vr.append(vv)
        if log:
            log(f"    {name} {context} rotation {r + 1}/{R}: k {sc['K']} (KMAX {sc['kmax']})")
    rng = np.random.default_rng((name_seed(seed_boot, name), 0 if context == 'line' else 1))
    draws = rng.integers(0, len(uu), size=(nboot, len(uu)))
    U0 = float(U_of(S0.sum(0)))
    rot_pts = [float(U_of(s.sum(0))) for s in Sr]
    U0b = U_of(S0[draws].sum(1))
    Urb = np.mean([U_of(s[draws].sum(1)) for s in Sr], axis=0)
    Db = U0b - Urb
    summ = {'corpus': name, 'context': context, 'unit_type': UNIT_TYPE.get(name), 'R': R,
            'D_rot': U0 - float(np.mean(rot_pts)), 'D_rot_ci': pct(Db), 'D_rot_boot_sd': float(Db.std(ddof=1)),
            'K': real['K'], 'beta': real['beta'], 'kmax': real['kmax'], 'kmax_ceiling_binds': real['kmax_ceiling_binds'],
            'rotations_k_beta_kmax_ceiling': krot, 'units': len(uu), 'positions': int(S0[..., 1].sum()),
            'lines_scored': real['lines_scored'], 'lines_skipped_691': real['lines_skipped_691'],
            'lines_truncated_691': real['lines_truncated_691'], 'nboot': nboot}
    boot = {'D': Db, 'U': U0b}
    if levels:
        bk = [float(x) for x in (S0.sum(0)[:, 0] / S0.sum(0)[:, 1])]
        SB = S0[draws].sum(1)
        Mb = np.where(SB[..., 1] > 0, SB[..., 0] / np.where(SB[..., 1] > 0, SB[..., 1], 1.0), 0.0)
        summ.update(U_pool=U0, U_pool_ci=pct(U0b), rot_term=float(np.mean(rot_pts)), rot_term_sd_over_r=float(
            np.std(rot_pts, ddof=1)) if R > 1 else None, buckets=bk, bucket_n=[int(x) for x in S0.sum(0)[:, 1]],
            bucket_ci=[pct(Mb[:, j]) for j in range(N_BINS)], bits_per_letter=real['bits_per_letter'])
    if extras:
        Um = np.mean([U_of(s[draws].sum(1)) for s in Srm], axis=0)
        Dm = U0b - Um
        units_w = [real['lines'][j][0] for j in kw]
        uw, uwb = _unit_mean_boot(units_w, v0, draws, uu)
        dw, dwb = _unit_mean_boot(units_w, v0 - np.mean(vr, axis=0), draws, uu)
        summ.update(D_masked=U0 - float(np.mean([U_of(s.sum(0)) for s in Srm])), D_masked_ci=pct(Dm),
                    masked_letter_share=masked_n / total_n if total_n else None,
                    D_rot_w20=dw, D_rot_w20_ci=pct(dwb), lines_w20=len(kw))
        boot['Dm'] = Dm
        if levels:
            summ.update(U_w20=uw, U_w20_ci=pct(uwb))
    return summ, boot


def pair(a_pt, b_pt, a_boot, b_boot):
    return {'diff': float(a_pt - b_pt), 'ci': pct(np.asarray(a_boot) - np.asarray(b_boot))}


def call_a(res, boots):
    """PRE_REGISTRATION §3.6 (primary: D_rot, line context). res/boots: corpus -> d_rot summary / arrays."""
    v, vb = res[VOY], res[VOY_B]
    pairs = {n: pair(v['D_rot'], res[n]['D_rot'], boots[VOY]['D'], boots[n]['D']) for n in NL}
    nl_max = max(NL, key=lambda n: res[n]['D_rot'])
    b_agrees = bool(vb['D_rot'] > 0 and vb['D_rot'] > res[nl_max]['D_rot'])
    if v['D_rot_ci'][1] < 0:
        call = 'NOT REPRODUCED (opposite sign)'
    elif v['D_rot_ci'][0] <= 0 or v['D_rot'] <= res[nl_max]['D_rot']:
        call = 'NOT REPRODUCED'
    elif all(p['ci'][0] > 0 for p in pairs.values()) and b_agrees:
        call = 'SURVIVES'
    else:
        call = 'PARTIAL'
    u_pairs = {n: pair(v['U_pool'], res[n]['U_pool'], boots[VOY]['U'], boots[n]['U']) for n in NL}
    m_pairs = {n: pair(v['D_masked'], res[n]['D_masked'], boots[VOY]['Dm'], boots[n]['Dm']) for n in NL}
    return {'call': call, 'voynich_D_rot': v['D_rot'], 'voynich_D_rot_ci': v['D_rot_ci'],
            'nl_max_D_rot': res[nl_max]['D_rot'], 'nl_max_corpus': nl_max, 'pairs_D_rot': pairs,
            'pairs_not_separated': sorted(n for n, p in pairs.items() if p['ci'][0] <= 0),
            'voynich_B_D_rot': vb['D_rot'], 'voynich_B_D_rot_ci': vb['D_rot_ci'], 'voynich_B_direction_agrees': b_agrees,
            'raw_U_holds': bool(all(p['ci'][0] > 0 for p in u_pairs.values())), 'pairs_U_pool': u_pairs,
            'masked_holds': bool(v['D_masked_ci'][0] > 0 and all(p['ci'][0] > 0 for p in m_pairs.values())),
            'pairs_D_masked': m_pairs, 'structured_nl': list(STRUCTURED), 'arbitrary_cut_nl': list(ARBITRARY)}


# ---------------------------------------------------------------- fidelity (totals only) and like-for-like
def fidelity_810(names=ALL_A, transform=None):
    """Totals-only fit at KMAX 4 on each corpus against entropy810.json (k, beta, bits per letter, test letters)."""
    ref = json.load(open(ENT810_JSON, encoding='utf-8'))
    rows = {(r['corpus'], r['seg']): r for s in ref['sets'].values() for r in s['rows']}
    out = {}
    for name in names:
        lines = load_lines(name)
        with kmax(KMAX_FID):
            sc = score_corpus(lines, 'line', totals_only=True)
        x = rows[(name, SEG)]
        d = abs(sc['bits_per_letter'] - x['cloze_bits_per_content_unit'])
        out[name] = {'ok': bool(sc['K'] == x['cloze_k'] and float(sc['beta']) == float(x['cloze_beta']) and d <= FID_TOL
                                and sc['test_letters'] == x['test_content_units']),
                     'K': sc['K'], 'beta': sc['beta'], 'bits': sc['bits_per_letter'], 'test_letters': sc['test_letters'],
                     'ref_K': x['cloze_k'], 'ref_beta': x['cloze_beta'], 'ref_bits': x['cloze_bits_per_content_unit'],
                     'ref_test_letters': x['test_content_units'], 'abs_diff': d}
    return out


def _p691_modules():
    import diag810_p691 as D
    import posthoc810_checks as P
    return D, P


def lfl_lines(name, transform=None):
    """C2016's own scoring set (PHASE_810 R3): PHASE_691's corpus files, fitted on its train/val, scored on the first
    300 test lines with PHASE_691's truncation and skip rules. Test lines are their own bootstrap units (the NL test
    lines all share one folio id; PHASE_810 R14)."""
    D, P = _p691_modules()
    d = {'VOY-691': D.P691, 'LAT-691-orig': D.P691 / 'lang_latin', 'ENG-691-orig': D.P691 / 'lang_english'}[name]
    lines = D.load(d)
    if transform is not None:
        lines = transform(lines, name)
    test = P.first300(lines)
    return [r for r in lines if r['split'] != 'test'] + [{**r, 'unit': f'L{i:04d}'} for i, r in enumerate(test)]


def fidelity_r3():
    """Totals-only fit at KMAX 4 on C2016's scoring set against posthoc810_checks.json R3."""
    ref = json.load(open(R3_JSON, encoding='utf-8'))['R3']
    out = {}
    for name in P691_LFL:
        with kmax(KMAX_FID):
            sc = score_corpus(lfl_lines(name), 'line', totals_only=True)
        x = ref[name]
        d = abs(sc['bits_per_letter'] - x['ngram_cloze_bits'])
        out[name] = {'ok': bool(sc['K'] == x['K'] and float(sc['beta']) == float(x['beta']) and d <= FID_TOL
                                and sc['test_letters'] == x['positions']),
                     'K': sc['K'], 'beta': sc['beta'], 'bits': sc['bits_per_letter'], 'test_letters': sc['test_letters'],
                     'ref_K': x['K'], 'ref_beta': x['beta'], 'ref_bits': x['ngram_cloze_bits'],
                     'ref_test_letters': x['positions'], 'abs_diff': d}
    return out


def fidelity_run810(name, lines):
    """Smoke form (shuffled corpora): the wrapper's totals-only fit at KMAX 4 against entropy810.run on the same lines."""
    ref = E.run(name, lines, SEG)
    with kmax(KMAX_FID):
        sc = score_corpus(lines, 'line', totals_only=True)
    d = abs(sc['bits_per_letter'] - ref['cloze_bits_per_content_unit'])
    return {'ok': bool(sc['K'] == ref['cloze_k'] and sc['beta'] == ref['cloze_beta'] and d <= FID_TOL),
            'K': sc['K'], 'beta': sc['beta'], 'bits': sc['bits_per_letter'], 'ref_K': ref['cloze_k'],
            'ref_beta': ref['cloze_beta'], 'ref_bits': ref['cloze_bits_per_content_unit'], 'abs_diff': d}


def like_for_like(seed=SEED_A, nboot=NBOOT_A, transform=None):
    """Locked descriptive (D8): U_pool with the primary estimator (KMAX rule) on C2016's own corpora and lines;
    line bootstrap; pair differences VOY-691 minus each NL."""
    out, boots = {}, {}
    for name in P691_LFL:
        sc = score_corpus(lfl_lines(name, transform), 'line', kmax_rule=True)
        uu = sorted({u for u, _ in sc['lines']})
        S = unit_bins(sc, uu)
        rng = np.random.default_rng((name_seed(seed, name), 2))
        draws = rng.integers(0, len(uu), size=(nboot, len(uu)))
        Ub = U_of(S[draws].sum(1))
        out[name] = {'U_pool': float(U_of(S.sum(0))), 'U_pool_ci': pct(Ub), 'K': sc['K'], 'beta': sc['beta'],
                     'kmax': sc['kmax'], 'positions': int(S[..., 1].sum()), 'lines': len(uu),
                     'buckets': [float(x) for x in (S.sum(0)[:, 0] / S.sum(0)[:, 1])]}
        boots[name] = Ub
    v = out['VOY-691']
    prs = {n: pair(v['U_pool'], out[n]['U_pool'], boots['VOY-691'], boots[n]) for n in P691_LFL[1:]}
    if v['U_pool'] <= max(out[n]['U_pool'] for n in P691_LFL[1:]):
        status = 'not reproduced on C2016 own corpora'
    elif all(p['ci'][0] > 0 for p in prs.values()):
        status = 'reproduced on C2016 own corpora'
    else:
        status = 'unresolved on C2016 own corpora'
    return {'rows': out, 'pairs': prs, 'status': status, 'c2016_transformer_U': C2016_REF}


# ---------------------------------------------------------------- gate A2 and descriptives
def gate_rotation_null(names=PRIMARY, R=R_ROT, transform=None, log=print):
    """Gate A2: rot0 = one rotation of each corpus (seed 819600); D_rot(rot0) against R rotations of rot0 (seed
    819700), refitted, with the locked code. Only D_rot and its CI are kept: no U level is formed for output."""
    out = {}
    for name in names:
        lines = load_lines(name)
        if transform is not None:
            lines = transform(lines, name)
        rot0 = rotate_lines(lines, np.random.default_rng((name_seed(SEED_GATE_ROT0, name), 0)))
        rot0 = [{k: v for k, v in r.items() if k != 'jn'} for r in rot0]
        s, _ = d_rot(name, rot0, 'line', R, SEED_GATE_ROTR, SEED_GATE_ROT0, levels=False, extras=False)
        s['covers_0_95'] = bool(s['D_rot_ci'][0] <= 0 <= s['D_rot_ci'][1])
        # gate rule (v2.1): Bonferroni over the 7 corpora, normal interval from the bootstrap sd, z = 2.69 (two-sided
        # 0.05 / 7); the 95% percentile interval is kept as a descriptive
        s['bonf_half_width'] = 2.69 * s['D_rot_boot_sd']
        s['covers_0'] = bool(abs(s['D_rot']) <= s['bonf_half_width'])
        out[name] = s
        log(f"  gate A2 {name:<11s} D_rot(rot0) {s['D_rot']:+.4f}; Bonferroni half-width {s['bonf_half_width']:.4f} "
            f"covers 0: {s['covers_0']}; 95% [{s['D_rot_ci'][0]:+.4f}, {s['D_rot_ci'][1]:+.4f}] "
            f"(k {s['K']}, KMAX {s['kmax']}, {s['units']} units)")
    return out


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


def smoke_transform(seed):
    """Smoke data: within-line letter shuffle of every line (and a quarter of the units for PHASE_810 corpora)."""
    def tf(lines, name, subset=True):
        sh = letter_shuffle(lines, random.Random(name_seed(seed, name)))
        return smoke_subset(sh) if subset and not name.endswith('-orig') and name != 'VOY-691' else sh
    return tf
