#!/usr/bin/env python3
"""PHASE_792 run.

  python run792.py --dry      Currier A's interiors fully permuted first (no real order is read by any test);
                              writes to results/dryrun/.
  python run792.py --locked   the one confirmatory run. Refuses unless tag phase792-lock exists and the scripts,
                              the pre-registration and the transcriptions are unchanged since it.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent
sys.path.insert(0, str(HERE))
import wp792 as P  # noqa: E402
W1 = P.W1

DRY = '--dry' in sys.argv
LOCKED = '--locked' in sys.argv
if DRY == LOCKED:
    sys.exit('give exactly one of --dry, --locked')
NPERM = 200 if DRY else 5000
SEED = 7921
TAG = 'phase792-lock'
ROOT = PHASE.parents[1]
LOCKED_FILES = ['scripts/wp792.py', 'scripts/run792.py', 'scripts/cal792.py', 'results/cal792.json', 'PRE_REGISTRATION.md',
                '../PHASE_791_A_JUNCTION_COUPLING/scripts/wj791.py',
                '../PHASE_786_LINE_START_AVOIDANCE/scripts/ls786.py',
                '../../data/transcriptions/reference/ZL_official.txt',
                '../../data/transcriptions/interlinear_full_words.txt']

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass


def check_lock():
    for f in LOCKED_FILES:
        full = (PHASE / f).resolve().relative_to(ROOT).as_posix()
        if subprocess.run(['git', 'cat-file', '-e', f'{TAG}:{full}'], cwd=ROOT).returncode != 0:
            sys.exit(f'{full} not in {TAG}')
    if subprocess.run(['git', 'diff', '--quiet', TAG, '--'] + LOCKED_FILES, cwd=PHASE).returncode != 0:
        sys.exit(f'{TAG} missing, or locked files changed since it')
    if (PHASE / 'results' / 'phase792_results.json').exists():
        sys.exit('the locked run has already been made')


def main():
    if LOCKED:
        check_lock()
    res_dir = PHASE / 'results' / ('dryrun' if DRY else '')
    res_dir.mkdir(parents=True, exist_ok=True)
    log = open(res_dir / 'phase792_log.txt', 'w', encoding='utf-8')
    out = {'mode': 'dry' if DRY else 'locked', 'nperm': NPERM, 'seed': SEED}

    def say(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + '\n')
        log.flush()

    def save():
        json.dump(out, open(res_dir / 'phase792_results.json', 'w'), indent=1, default=float)

    def show(r):
        for k in ('J', 'T1', 'T2', 'Tnid', 'R', 'H', 'H2'):
            q = r[k]
            say(f'  {k:5s} obs {q["obs"]:+10.4f}  null {q["null_mean"]:+10.4f} ± {q["null_sd"]:8.4f}  '
                f'excess {q["excess"]:+10.4f}  z {q["z"]:+6.2f}  p {q["p"]:.4f}')

    rng = np.random.default_rng(SEED)

    def variant(name, lines, confirm=False, nperm=NPERM, ntop=P.NTOP):
        code = W1.Code()
        c = P.Corpus(W1.usable(lines), code, ntop)
        G = P.full_perm(c.G, np.random.default_rng(1)) if DRY else c.G
        r = P.test(c, G, code.n, rng, nperm)
        r['verdicts'] = P.verdicts(r)
        say(f'--- {name}: {r["n_lines"]} lines, {r["n_pairs"]} pairs, {c.V} word types; {r["n_T2"]} junctions with neither '
            f'word among the {ntop} most frequent' + ('   [CONFIRMATORY]' if confirm else ''))
        show(r)
        say('  VERDICTS:' if confirm else '  (descriptive) labels the rule would give:', r['verdicts'])
        out[name] = r
        save()
        return c, G, code.n

    za = W1.load_zl('A')
    c, G, K = variant('ZL merged', za, confirm=True)

    # ---- the ordered word pairs that recur most (descriptive)
    L, R = P.junctions(G)
    pid = L.astype(np.int64) * c.V + R
    u, cn = np.unique(pid, return_counts=True)
    top = u[np.argsort(-cn, kind='stable')[:20]]
    exp = np.zeros(len(top))
    nsh = max(200, NPERM // 5)
    for _ in range(nsh):
        Lp, Rp = P.junctions(P.band_perm(G, rng))
        pp = Lp.astype(np.int64) * c.V + Rp
        exp += np.array([(pp == t).sum() for t in top])
    exp /= nsh
    say(f'--- ordered word pairs occurring most often (descriptive): {int((cn > 1).sum())} pair types recur, '
        f'{int(cn[cn > 1].sum())} junctions; {int((L == R).sum())} junctions repeat the same word')
    out['top_word_pairs'] = []
    for t, e in zip(top, exp):
        a, b = divmod(int(t), c.V)
        row = {'left': c.words[a], 'right': c.words[b], 'obs': int(cn[u == t][0]), 'exp': float(e)}
        out['top_word_pairs'].append(row)
        say(f'  {row["left"]:10s} {row["right"]:10s} {row["obs"]:3d}  expected {row["exp"]:5.2f}')
    save()

    # ---- other choices of "frequent" (descriptive)
    for nt in (10, 100, 300):
        variant(f'ZL merged, {nt} most frequent words removed in T2', za, nperm=NPERM // 5, ntop=nt)

    # ---- other readings and Currier B (descriptive)
    variant('ZL lines without uncertain spaces', W1.load_zl('A', drop_comma_lines=True), nperm=NPERM // 5)
    variant('H track', W1.load_h('A'), nperm=NPERM // 5)
    variant('Currier B (ZL merged)', W1.load_zl('B'), nperm=NPERM // 5)
    say('done')


if __name__ == '__main__':
    main()
