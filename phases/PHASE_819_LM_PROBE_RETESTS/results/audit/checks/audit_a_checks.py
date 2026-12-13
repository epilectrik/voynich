#!/usr/bin/env python3
"""PHASE_819 design audit (lean-expert), arm A checks. Shuffled / rotated / synthetic data ONLY: no real corpus is
scored position by position here.

C1  Length-mix artefact: on within-line LETTER shuffles (no position effect by construction) compare
    - U_pool      : PHASE_691 pooled U-signal (the pre-registered primary statistic)
    - U_pool20    : the same, lines with >= 20 scored letters only (a 'common band')
    - U_w         : within-line contrast u_i = (mean bits in bins 0 and 9)/2 - (mean bits in bins 4 and 5)/2 per line,
                    lines with >= 20 scored letters, averaged over lines; unit bootstrap
    and the per-line correlation of mean bits with line length (the mechanism).
C2  Synthetic length effect: bits iid per letter with a mean that depends only on line length (VOY-ALL test lengths).
C3  Rotation null: rot0 = one random within-line ROTATION of the corpus (words cyclically shifted; adjacency kept
    except one junction; the edge words become random words of the line). By exchangeability, rotating rot0 again
    gives the same distribution, so D_rot = U_w(rot0) - mean_r U_w(rot_r(rot0)) has mean 0 exactly. Also
    D_word = U_w(rot0) - U_w(word shuffle of rot0), which is NOT 0 in expectation if cross-word context matters.
    Every version is refitted (fit, select, score) as the arm A primary.
Writes audit_a_checks.json beside this script. Idle priority, single process.
"""
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'scripts'))
import pos819 as A  # noqa: E402

OUT = HERE / 'audit_a_checks.json'
LMIN = 20
NBOOT = 2000


def binof(i, L):
    return min(9, int((i / max(1, L - 1)) * 10))


def per_line_u(bits):
    L = len(bits)
    b = [[] for _ in range(10)]
    for i, x in enumerate(bits):
        b[binof(i, L)].append(x)
    if not (b[0] and b[4] and b[5] and b[9]):
        return None
    return (np.mean(b[0]) + np.mean(b[9])) / 2 - (np.mean(b[4]) + np.mean(b[5])) / 2


def pooled_U(lines_scored, lmin=0):
    recs = [{'pos_frac': i / max(1, len(bits) - 1), 'bits': x}
            for u, bits in lines_scored if len(bits) >= lmin for i, x in enumerate(bits)]
    return A.u_shape_signal(A.buckets(recs))


def unit_boot_mean(units, vals, rng, nboot=NBOOT):
    uu = sorted(set(units))
    ix = {u: i for i, u in enumerate(uu)}
    S = np.zeros((len(uu), 2))
    for u, v in zip(units, vals):
        S[ix[u]] += (v, 1.0)
    d = rng.integers(0, len(uu), size=(nboot, len(uu)))
    D = S[d].sum(axis=1)
    m = D[:, 0] / D[:, 1]
    return float(S[:, 0].sum() / S[:, 1].sum()), [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def u_w(scored, lmin=LMIN):
    units, vals = [], []
    for u, bits in scored['lines']:
        if len(bits) < lmin:
            continue
        x = per_line_u(bits)
        if x is not None:
            units.append(u)
            vals.append(x)
    return units, vals


def rotate(lines, rng):
    out = []
    for r in lines:
        w = list(r['words'])
        k = rng.randrange(len(w))
        out.append({**r, 'words': w[k:] + w[:k]})
    return out


def wshuffle(lines, rng):
    out = []
    for r in lines:
        w = list(r['words'])
        rng.shuffle(w)
        out.append({**r, 'words': w})
    return out


def main():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    res = {'C1': {}, 'C2': {}, 'C3': {}}
    t0 = time.time()
    # ---------------- C1 letter shuffles
    for name in A.PRIMARY + (A.VOY_B,):
        base = A.load_lines(name)
        rows = []
        for seed in (1, 2, 3):
            sh = A.letter_shuffle(base, random.Random(A.name_seed(9_819_000 + seed, name)))
            sc = A.score_corpus(sh, 'line')
            units, vals = u_w(sc)
            m, ci = unit_boot_mean(units, vals, np.random.default_rng(seed))
            Ls = np.array([len(b) for _, b in sc['lines']])
            mb = np.array([np.mean(b) for _, b in sc['lines']])
            rho = float(np.corrcoef(np.log(Ls), mb)[0, 1])
            short = mb[Ls < 20].mean() - mb[Ls >= 20].mean() if (Ls < 20).any() else None
            rows.append({'seed': seed, 'K': sc['K'], 'beta': sc['beta'], 'U_pool': pooled_U(sc['lines']),
                         'U_pool20': pooled_U(sc['lines'], 20), 'U_w20': m, 'U_w20_ci': ci, 'n_lines_w': len(vals),
                         'corr_logL_meanbits': rho, 'meanbits_short_minus_long': short})
            print(f"C1 {name:<11s} seed {seed} k {sc['K']} U_pool {rows[-1]['U_pool']:+.3f} U_pool20 "
                  f"{rows[-1]['U_pool20']:+.3f} U_w20 {m:+.3f} [{ci[0]:+.3f},{ci[1]:+.3f}] r(logL,meanbits) {rho:+.3f} "
                  f"short-long {short if short is None else round(short, 3)}  ({time.time() - t0:.0f} s)", flush=True)
        res['C1'][name] = rows
        OUT.write_text(json.dumps(res, indent=1), encoding='utf-8')
    # ---------------- C2 synthetic length effect (no position effect)
    Ls = [sum(len(w) for w in r['words']) for r in A.load_lines(A.VOY) if r['split'] == 'test']
    units = [r['unit'] for r in A.load_lines(A.VOY) if r['split'] == 'test']
    for slope in (0.0, 0.5, 1.0):
        out = []
        for rep in range(20):
            rng = np.random.default_rng(1000 + rep)
            lines_scored = [(u, list(4.0 + slope * (10.0 / max(L, 2)) + rng.normal(0, 1.5, L))) for u, L in zip(units, Ls)
                            if L >= 2]
            sc = {'lines': lines_scored}
            uu, vv = u_w(sc)
            out.append((pooled_U(lines_scored), float(np.mean(vv)), pooled_U(lines_scored, 20)))
        o = np.array(out)
        res['C2'][f'slope_{slope}'] = {'U_pool_mean': float(o[:, 0].mean()), 'U_pool_sd': float(o[:, 0].std(ddof=1)),
                                      'U_w20_mean': float(o[:, 1].mean()), 'U_w20_sd': float(o[:, 1].std(ddof=1)),
                                      'U_pool20_mean': float(o[:, 2].mean())}
        print(f"C2 slope {slope}: U_pool {o[:, 0].mean():+.3f} (sd {o[:, 0].std(ddof=1):.3f})  U_pool20 "
              f"{o[:, 2].mean():+.3f}  U_w20 {o[:, 1].mean():+.3f} (sd {o[:, 1].std(ddof=1):.3f})", flush=True)
    OUT.write_text(json.dumps(res, indent=1), encoding='utf-8')
    # ---------------- C3 rotation null and word-shuffle contrast on rotated corpora
    R = 4
    for name in A.PRIMARY:
        base = A.load_lines(name)
        rows = []
        for s0 in (1, 2):
            rot0 = rotate(base, random.Random(A.name_seed(7_819_000 + s0, name)))
            sc0 = A.score_corpus(rot0, 'line')
            u0, v0 = u_w(sc0)
            per_rot = []
            for r in range(R):
                rr = rotate(rot0, random.Random(A.name_seed(7_829_000 + 10 * s0 + r, name)))
                scr = A.score_corpus(rr, 'line')
                ur, vr = u_w(scr)
                if ur != u0:
                    raise AssertionError('line alignment broken')
                per_rot.append(vr)
            dr = np.array(v0) - np.mean(np.array(per_rot), axis=0)
            ws = wshuffle(rot0, random.Random(A.name_seed(7_839_000 + s0, name)))
            scw = A.score_corpus(ws, 'line')
            uw_, vw = u_w(scw)
            dw = np.array(v0) - np.array(vw)
            mr, cir = unit_boot_mean(u0, dr, np.random.default_rng(s0))
            mw, ciw = unit_boot_mean(u0, dw, np.random.default_rng(s0 + 10))
            rows.append({'seed0': s0, 'K_rot0': sc0['K'], 'K_wshuf': scw['K'], 'D_rot': mr, 'D_rot_ci': cir,
                         'D_word': mw, 'D_word_ci': ciw, 'n_lines': len(v0)})
            print(f"C3 {name:<11s} rot0 seed {s0} k {sc0['K']} (wshuf k {scw['K']})  D_rot {mr:+.4f} "
                  f"[{cir[0]:+.4f},{cir[1]:+.4f}]  D_word {mw:+.4f} [{ciw[0]:+.4f},{ciw[1]:+.4f}]  "
                  f"({time.time() - t0:.0f} s)", flush=True)
            res['C3'][name] = rows
            OUT.write_text(json.dumps(res, indent=1), encoding='utf-8')
    res['seconds'] = time.time() - t0
    OUT.write_text(json.dumps(res, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
