#!/usr/bin/env python3
"""PHASE_819 design audit (lean-expert), arm A synthetic check C4. Synthetic text only; no corpus is used.

World N (no line-position effect): every word of every line is drawn iid from one Zipf vocabulary whose words have a
  fixed internal structure (initial letter from a small set, final letter mostly 'y'). Any U here comes from word-edge
  composition and context truncation at the line edges, not from line position.
World P (planted line-position effect): as N, but the first word of each line is drawn from a separate rare vocabulary
  (uniform over 400 types beginning with 'p' or 'f').
For each world: fit / select / score with PHASE_810's Cloze as arm A's primary (line context), then
  U_pool (PHASE_691 pooled U), U_w (within-line contrast, lines >= 20 letters) and
  D_rot = U_w(text) - mean over R rotations of U_w(rotated text, refitted), paired per line, unit bootstrap.
Writes audit_a_synth.json. Idle priority, single process.
"""
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / 'scripts'))
import pos819 as A  # noqa: E402
from audit_a_checks import u_w, pooled_U, unit_boot_mean, rotate  # noqa: E402

OUT = HERE / 'audit_a_synth.json'


def vocab(rng, n, first, inner='aeiklrot', final='yyyyn'):
    out = set()
    while len(out) < n:
        L = rng.randint(2, 6)
        out.add(rng.choice(first) + ''.join(rng.choice(inner) for _ in range(L)) + rng.choice(final))
    return sorted(out)


def world(planted, seed, n_lines=3000):
    rng = random.Random(seed)
    V = vocab(rng, 2000, 'qodsc')
    w = np.array([1 / (i + 1) for i in range(len(V))])
    w = w / w.sum()
    Vr = vocab(rng, 400, 'pf', final='ylmn')
    nrng = np.random.default_rng(seed)
    lines = []
    for i in range(n_lines):
        k = rng.randint(6, 10)
        words = [V[j] for j in nrng.choice(len(V), size=k, p=w)]
        if planted:
            words[0] = rng.choice(Vr)
        blk = i // 20
        split = ('train', 'train', 'train', 'val', 'test')[blk % 5]
        lines.append({'unit': f'b{blk:04d}', 'split': split, 'words': words})
    return lines


def measure(lines, R=4, seed=0):
    sc = A.score_corpus(lines, 'line')
    u0, v0 = u_w(sc)
    rots = []
    for r in range(R):
        scr = A.score_corpus(rotate(lines, random.Random(1000 * seed + r)), 'line')
        ur, vr = u_w(scr)
        assert ur == u0
        rots.append(vr)
    d = np.array(v0) - np.mean(np.array(rots), axis=0)
    m, ci = unit_boot_mean(u0, d, np.random.default_rng(seed))
    uw, uwci = unit_boot_mean(u0, v0, np.random.default_rng(seed + 1))
    return {'K': sc['K'], 'U_pool': pooled_U(sc['lines']), 'U_w': uw, 'U_w_ci': uwci, 'D_rot': m, 'D_rot_ci': ci}


def main():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    res = {}
    for planted in (False, True):
        for seed in (1, 2):
            r = measure(world(planted, seed), seed=seed)
            res[f"{'P' if planted else 'N'}_{seed}"] = r
            print(f"C4 world {'P (planted)' if planted else 'N (none)'} seed {seed}: k {r['K']} U_pool {r['U_pool']:+.3f} "
                  f"U_w {r['U_w']:+.3f} [{r['U_w_ci'][0]:+.3f},{r['U_w_ci'][1]:+.3f}]  D_rot {r['D_rot']:+.3f} "
                  f"[{r['D_rot_ci'][0]:+.3f},{r['D_rot_ci'][1]:+.3f}]", flush=True)
            OUT.write_text(json.dumps(res, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
