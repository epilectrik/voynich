#!/usr/bin/env python3
"""Lean-expert results check for PHASE_812 (after the locked run; read-only on all run outputs).

Re-derives every ensemble's label from results/run812_members.json with an INDEPENDENT implementation of the locked
rule (PRE_REGISTRATION section 5: p2, outside at p2 <= 0.01, band 5-95%, FK/R15 scale check, excess guard in either
coding, skip share and the +/-1e9 skip bound), compares with results/run812.json, checks provenance, and computes the
descriptive figures the write-up intends to report (SAME_RATIO, X_ROW_S / X_L_S, G2 excess medians).
Does not import lsq812 or run812 (no generator, no sampler). Output: results/audit/lean812_results_check_log.txt.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:  # pragma: no cover
    pass

PHD = Path(__file__).resolve().parents[2]
ROOT = PHD.parents[1]
RES = PHD / 'results'
OUT = RES / 'audit' / 'lean812_results_check_log.txt'
ALPHA, BAND, MAX_SKIP = 0.01, (0.05, 0.95), 0.05
lines = []


def log(s=''):
    print(s, flush=True)
    lines.append(s)


def place(b, vals):
    m = np.asarray([v for v in vals if v is not None], dtype=float)
    m = m[np.isfinite(m)]
    R = len(m)
    hi, lo = int((m >= b).sum()), int((m <= b).sum())
    q05, q50, q95 = np.quantile(m, (BAND[0], 0.5, BAND[1]))
    p2 = min(1.0, 2 * (min(hi, lo) + 1) / (R + 1))
    side = 'B above' if hi < lo else 'B below' if lo < hi else 'centre'
    return dict(R=R, hi=hi, lo=lo, p2=p2, outside=p2 <= ALPHA, band=bool(q05 <= b <= q95), side=side,
                q05=q05, med=q50, q95=q95, mx=float(m.max()), mn=float(m.min()))


def core(pg, pa):
    out = [p for p in (pg, pa) if p['outside']]
    if out:
        s = {p['side'] for p in out}
        return ('NOT REPRODUCED', 'B above' if s == {'B above'} else 'overshoot' if s == {'B below'} else 'mixed')
    if pg['band'] and pa['band']:
        return ('REPRODUCED', '')
    return ('TAIL', '?')


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def main():
    run = json.loads((RES / 'run812.json').read_text(encoding='utf-8'))
    mem = json.loads((RES / 'run812_members.json').read_text(encoding='utf-8'))
    names = list(run['ensembles'].keys())
    ref = run['B']['placement_reference_nnull']
    rec = run['B']['record_nref']
    Bz = {k: ref[k]['z'] for k in ref if k != 'meta'}
    Bex = {k: ref[k]['excess'] for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')}

    # ---------------------------------------------------------------- provenance
    log('== provenance')
    pv = run['provenance']
    tag = git('rev-parse', 'phase812-lock^{commit}')
    log(f'run git_head {pv["git_head"][:10]}, lock_tag at run {pv["lock_tag"][:10]}, tag now {tag[:10]}, '
        f'changed_since_lock_checksums {pv["changed_since_lock_checksums"]}')
    locked = json.loads(git('show', 'phase812-lock:phases/PHASE_812_LINE_START_GENERATORS/results/input_checksums812.json'))
    same = pv['checksums'] == locked
    log(f'run checksums == input_checksums812.json at the lock tag: {same} ({len(locked)} files)')
    now = {}
    for rel, h in locked.items():
        f = ROOT / rel
        now[rel] = hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else None
    log(f'input files unchanged in the working tree since the lock: {sum(now[k] == locked[k] for k in locked)} of {len(locked)}')
    log('files touched by the results commit 7a56d3eb: ' + git('show', '--name-only', '--format=', '7a56d3eb').replace('\n', ', '))
    log(f'B reference (500 draws) G2 z {Bz["G2_FK"]:+.3f}, ASYM z {Bz["ASYM_FK"]:+.3f}; record (5000) G2 '
        f'{rec["G2_FK"]["z"]:+.3f}, ASYM {rec["ASYM_FK"]["z"]:+.3f}; FK labels == R15 labels for B: '
        f'{all(ref[k + "_FK"]["z"] == ref[k + "_R15"]["z"] for k in ("G2", "ASYM"))}')
    log(f'B excess: G2 {Bex["G2_FK"]:.2f}, ASYM {Bex["ASYM_FK"]:.2f} (record G2 {rec["G2_FK"]["excess"]:.2f})')

    # ---------------------------------------------------------------- labels
    log('\n== labels re-derived (independent implementation of section 5)')
    summary = {}
    for e, name in enumerate(names):
        rows = [r for r in mem if r['e'] == e and r['rep'] == 0]
        n_total = len(rows)
        ok = [r['z'] for r in rows if r.get('z')]
        bad = n_total - len(ok)
        nonfin = max(sum(not np.isfinite(z.get(k, np.nan)) for z in ok) for k in ('G2_FK', 'ASYM_FK'))
        nbad = bad + nonfin
        pl = {k: place(Bz[k], [z.get(k) for z in ok]) for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')}
        fk = core(pl['G2_FK'], pl['ASYM_FK'])
        r15 = core(pl['G2_R15'], pl['ASYM_R15'])
        final = fk
        why = []
        if nbad > MAX_SKIP * n_total:
            final = ('UNRESOLVED', 'share')
        bound = []
        for fill in (1e9, -1e9):
            for cod in ('FK', 'R15'):
                g = place(Bz[f'G2_{cod}'], [z[f'G2_{cod}'] for z in ok] + [fill] * nbad)
                a = place(Bz[f'ASYM_{cod}'], [z[f'ASYM_{cod}'] for z in ok] + [fill] * nbad)
                c = core(g, a)
                bound.append((cod, fill > 0, c, g['hi'], g['p2'], a['hi'], a['p2']))
                if cod == 'FK' and c[0] != fk[0]:
                    final = ('UNRESOLVED', 'skip bound')
        if final[0] != 'UNRESOLVED' and r15[0] != fk[0]:
            final = ('TAIL', 'scale-dependent')
        guard = {}
        if final == ('NOT REPRODUCED', 'B above'):
            outs = [k for k in ('G2', 'ASYM') if pl[f'{k}_FK']['outside']]
            fired = []
            for c in ('FK', 'R15'):
                inb = []
                for k in outs:
                    vals = [z[f'{k}_{c}_EX'] for z in ok if np.isfinite(z.get(f'{k}_FK', np.nan))]
                    p = place(Bex[f'{k}_{c}'], vals)
                    guard[f'{k}_{c}'] = (p['band'], p['hi'], round(p['q95'], 2), round(p['mx'], 2))
                    inb.append(p['band'])
                if all(inb):
                    fired.append(c)
            if fired:
                final = ('TAIL', 'scale-dependent (excess)')
        stored = run['ensembles'][name]
        agree = (stored['label'] == final[0] and stored['direction'] == final[1])
        med = {k: float(np.median([z[k] for z in ok])) for k in ('G2_FK', 'ASYM_FK')}
        summary[name] = dict(final=final, pl=pl, nbad=nbad)
        log(f'-- [{e}] {name}: n_total {n_total}, measured {len(ok)}, bad {nbad}')
        log(f'   FK {fk}, R15 {r15} -> {final}; stored {stored["label"]} {stored["direction"]}; AGREE {agree}')
        for k, p in pl.items():
            log(f'   {k:<9} B {Bz[k]:+.2f} | n>=B {p["hi"]:4d} n<=B {p["lo"]:4d} p2 {p["p2"]:.4f} outside {p["outside"]} '
                f'| med {p["med"]:+.2f} q95 {p["q95"]:+.2f} max {p["mx"]:+.2f} | margin B - max {Bz[k] - p["mx"]:+.2f}')
        for b in bound:
            log(f'   skip bound {b[0]} fill {"+" if b[1] else "-"}1e9: {b[2]}; G2 n>=B {b[3]} p2 {b[4]:.4f}; '
                f'ASYM n>=B {b[5]} p2 {b[6]:.5f}')
        log(f'   excess guard (in band?, members >= B, q95, max): {guard}')
        log(f'   pipeline medians |G2| {abs(med["G2_FK"]):.2f}, |ASYM| {abs(med["ASYM_FK"]):.2f}')

    # ---------------------------------------------------------------- family-wise view
    allg = np.array([r['z']['G2_FK'] for r in mem if r.get('z')])
    alla = np.array([r['z']['ASYM_FK'] for r in mem if r.get('z')])
    log(f'\n== pooled: {len(allg)} measured members; G2_FK max {allg.max():+.2f} (B {Bz["G2_FK"]:+.2f}); '
        f'members >= B on G2: {(allg >= Bz["G2_FK"]).sum()}; on ASYM: {(alla >= Bz["ASYM_FK"]).sum()} '
        f'(N(0,1) expectation at B ASYM {len(alla) * 0.5 * (1 - __import__("math").erf(Bz["ASYM_FK"] / 2 ** 0.5)):.1f})')

    # ---------------------------------------------------------------- descriptives the write-up intends to use
    log('\n== descriptives')
    for e, name in enumerate(names):
        ok = [r for r in mem if r['e'] == e and r['rep'] == 0 and r.get('z')]
        sr = np.array([r['meta']['SAME_RATIO'] for r in ok])
        xr = np.array([r['z']['X_ROW_S_FK'] for r in ok])
        xl = np.array([r['z']['X_L_S_FK'] for r in ok])
        xw = np.array([r['z']['X_W2_S_FK'] for r in ok])
        g2 = np.array([r['z']['G2_FK'] for r in ok])
        ex = np.array([r['excess']['G2_FK'] for r in ok])
        exr = np.array([r['excess']['G2_R15'] for r in ok])
        # X_ROW_S vs X_L_S association (rank correlation)
        rk = lambda v: np.argsort(np.argsort(v))  # noqa: E731
        rho = float(np.corrcoef(rk(xr), rk(xl))[0, 1])
        log(f'-- {name}')
        log(f'   SAME_RATIO B {run["B"]["placement_reference_nnull"]["meta"]["SAME_RATIO"]:.3f}: members min '
            f'{sr.min():.3f}, median {np.median(sr):.3f}; members <= B {int((sr <= 0.555).sum())}')
        log(f'   X_ROW_S_FK median {np.median(xr):+.2f} [q05 {np.quantile(xr, .05):+.2f}, q95 {np.quantile(xr, .95):+.2f}], '
            f'share > 0 {np.mean(xr > 0):.3f}, share > B(+0.74) {np.mean(xr > Bz["X_ROW_S_FK"]):.3f}; '
            f'X_L_S median {np.median(xl):+.2f}; X_W2_S median {np.median(xw):+.2f}; rank r(X_ROW_S, X_L_S) {rho:+.2f}')
        log(f'   G2_FK z median {np.median(g2):+.3f}, share > 0 {np.mean(g2 > 0):.3f}; G2 excess FK median '
            f'{np.median(ex):+.2f} (share > 0 {np.mean(ex > 0):.3f}, max {ex.max():.1f}), R15 median {np.median(exr):+.2f}; '
            f'median as % of B excess {100 * np.median(ex) / Bex["G2_FK"]:.1f}%')

    OUT.write_text('\n'.join(lines) + '\n', encoding='utf-8')


if __name__ == '__main__':
    sys.exit(main())
