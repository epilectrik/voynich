#!/usr/bin/env python3
"""PHASE_791 run.

  python run791.py --dry      Currier A's interiors fully permuted first (no real order is read by any test);
                              writes to results/dryrun/. For checking the code path.
  python run791.py --locked   the one confirmatory run. Refuses unless tag phase791-lock exists and the scripts
                              and the pre-registration are unchanged since it.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent
sys.path.insert(0, str(HERE))
import wj791 as W  # noqa: E402

DRY = '--dry' in sys.argv
LOCKED = '--locked' in sys.argv
assert DRY != LOCKED, 'give exactly one of --dry, --locked'
NPERM = 200 if DRY else 5000
NBOOT = 40 if DRY else 400
SEED = 7910
TAG = 'phase791-lock'

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass


ROOT = PHASE.parents[1]
LOCKED_FILES = ['scripts/wj791.py', 'scripts/run791.py', 'PRE_REGISTRATION.md',
                '../PHASE_786_LINE_START_AVOIDANCE/scripts/ls786.py',
                '../../data/transcriptions/reference/ZL_official.txt',
                '../../data/transcriptions/interlinear_full_words.txt']


def check_lock():
    for f in LOCKED_FILES:
        full = (PHASE / f).resolve().relative_to(ROOT).as_posix()
        assert subprocess.run(['git', 'cat-file', '-e', f'{TAG}:{full}'], cwd=ROOT).returncode == 0, f'{full} not in {TAG}'
    r = subprocess.run(['git', 'diff', '--quiet', TAG, '--'] + LOCKED_FILES, cwd=PHASE)
    assert r.returncode == 0, f'{TAG} missing, or locked files changed since it'
    assert not (PHASE / 'results' / 'phase791_results.json').exists(), 'the locked run has already been made'


def main():
    if LOCKED:
        check_lock()
    res_dir = PHASE / 'results' / ('dryrun' if DRY else '')
    res_dir.mkdir(parents=True, exist_ok=True)
    log = open(res_dir / 'phase791_log.txt', 'w', encoding='utf-8')
    out = {'mode': 'dry' if DRY else 'locked', 'nperm': NPERM, 'seed': SEED}

    def say(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + '\n')
        log.flush()

    def save():
        json.dump(out, open(res_dir / 'phase791_results.json', 'w'), indent=1, default=float)

    def show(name, r):
        for k in ('J', 'D', 'S', 'Jrev', 'Jlag2'):
            if k in r:
                q = r[k]
                extra = f'  p_flip {q["p_flip"]:.4f}' if 'p_flip' in q else f'  p_scr {q["p_scr"]:.4f}' if 'p_scr' in q else ''
                say(f'  {name:34s} {k:6s} obs {q["obs"]:+.4f}  null {q["null_mean"]:+.4f} ± {q["null_sd"]:.4f}  '
                    f'excess {q["excess"]:+.4f}  z {q["z"]:+6.2f}  p {q["p"]:.4f}{extra}')

    rng = np.random.default_rng(SEED)

    def variant(name, lines_a, lines_b, confirm=False, nperm=NPERM):
        code = W.Code()
        GA = W.groups(W.usable(lines_a), code)
        GB = W.groups(W.usable(lines_b), code)
        K = code.n
        if DRY:
            GA = W.full_perm(GA, np.random.default_rng(1))
        WB = W.logratio(GB, K, rng)
        r = W.test(GA, K, rng, nperm, WB)
        r['verdicts'] = W.verdicts(r)
        say(f'--- {name}: A {r["n_lines"]} lines, {r["n_pairs"]} pairs' + ('   [CONFIRMATORY]' if confirm else ''))
        show(name, r)
        if confirm:
            say('  VERDICTS:', r['verdicts'])
        else:
            say('  (descriptive) labels the rule would give:', r['verdicts'])
        out[name] = r
        save()
        return code, GA, GB, K, WB

    za, zb = W.load_zl('A'), W.load_zl('B')
    code, GA, GB, K, WB = variant('ZL merged', za, zb, confirm=True)

    # ---- size, with B for comparison
    bo = W.boot_excess(GA, K, rng, NBOOT)
    out['J_excess_boot95'] = [float(np.percentile(bo, 2.5)), float(np.percentile(bo, 97.5))]
    say(f'  J excess, bootstrap over lines: 95% {out["J_excess_boot95"][0]:+.4f} to {out["J_excess_boot95"][1]:+.4f}')
    rb = W.test(GB, K, rng, max(200, NPERM // 5))
    rb1 = W.test(GB, K, rng, max(200, NPERM // 5), nbands=1)
    say(f'--- Currier B (descriptive): {rb["n_lines"]} lines, {rb["n_pairs"]} pairs')
    show('B', rb)
    bb = W.boot_excess(GB, K, rng, NBOOT)
    ratio = bo / bb
    out['B'] = rb
    out['B_full_permutation'] = rb1
    show('B, full permutation', rb1)
    out['ratio_A_over_B'] = {'point': out['ZL merged']['J']['excess'] / rb['J']['excess'],
                             'boot95': [float(np.percentile(ratio, 2.5)), float(np.percentile(ratio, 97.5))]}
    say(f'  A / B J excess: {out["ratio_A_over_B"]["point"]:.3f}  (95% {out["ratio_A_over_B"]["boot95"][0]:.3f} to '
        f'{out["ratio_A_over_B"]["boot95"][1]:.3f})')
    save()

    # ---- other nulls
    for nb in (1, 2):
        r = W.test(GA, K, rng, NPERM // 5, WB, nbands=nb)
        say(f'--- ZL merged, {"full permutation" if nb == 1 else "two bands"} (descriptive)')
        show(f'{nb} band(s)', r)
        out[f'bands_{nb}'] = r
    save()

    # ---- tables
    OA, EA = W.obs_exp(GA, K, rng)
    OB, EB = W.obs_exp(GB, K, rng)
    names = {v: k for k, v in code.u.items()}
    ok = (EA >= 5) & (EB >= 5)
    la, lb = np.log((OA + .5) / (EA + .5)), np.log((OB + .5) / (EB + .5))
    cor = float(np.corrcoef(la[ok], lb[ok])[0, 1])
    out['table_correlation'] = {'cells': int(ok.sum()), 'r': cor}
    say(f'--- junction tables (descriptive): correlation of log ratios over {int(ok.sum())} cells with expected >= 5 in both: r {cor:+.3f}')
    contrib = (OA / OA.sum()) * np.log2(np.maximum(OA, 1e-9) / np.maximum(EA, 1e-9))
    top = np.dstack(np.unravel_index(np.argsort(-np.abs(np.where(EA >= 5, contrib, 0)), axis=None)[:15], OA.shape))[0]
    out['top_pairs'] = []
    for t, f in top:
        row = {'last': names[t], 'first': names[f], 'A_obs': float(OA[t, f]), 'A_exp': float(EA[t, f]),
               'B_obs': float(OB[t, f]), 'B_exp': float(EB[t, f])}
        out['top_pairs'].append(row)
        say(f'  -{row["last"]:3s} {row["first"]:3s}-   A {row["A_obs"]:5.0f} / {row["A_exp"]:6.1f} = {row["A_obs"] / row["A_exp"]:.2f}   '
            f'B {row["B_obs"]:5.0f} / {row["B_exp"]:6.1f} = {row["B_obs"] / max(row["B_exp"], 1e-9):.2f}')
    save()

    # ---- line edges
    for which in ('first', 'last'):
        for lang, ls in (('A', za), ('B', zb)):
            if DRY and lang == 'A':      # interiors shuffled, first and last word kept
                r1 = np.random.default_rng(1)
                ls = [[l[0]] + list(r1.permutation(l[1:-1])) + [l[-1]] if len(l) > 2 else l for l in ls]
            e = W.edge_test(ls, W.Code(), rng, NPERM // 5, which)
            out[f'edge_{which}_{lang}'] = e
            say(f'--- {which} pair of the line, {lang} (descriptive): n {e["n"]}  obs {e["obs"]:.4f}  null {e["null_mean"]:.4f} ± '
                f'{e["null_sd"]:.4f}  excess {e["excess"]:+.4f}  z {e["z"]:+.2f}  p {e["p"]:.4f}')
    save()

    # ---- other readings
    variant('ZL split at uncertain spaces', W.load_zl('A', merge=False), W.load_zl('B', merge=False), nperm=NPERM // 5)
    variant('ZL lines without uncertain spaces', W.load_zl('A', drop_comma_lines=True), W.load_zl('B', drop_comma_lines=True),
            nperm=NPERM // 5)
    variant('H track', W.load_h('A'), W.load_h('B'), nperm=NPERM // 5)
    say('done')


if __name__ == '__main__':
    main()
