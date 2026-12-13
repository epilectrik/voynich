"""Audit check: size of the IL null under synthetic no-key token processes laid into B's skeleton (positions only).
No B token is used: only the certain-slot mask, line lengths and the page/paragraph layout.
Usage: python synth_null.py <gen> <n_draws> <R> [seed0]"""
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import psutil

psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
ROOT = Path(r'C:\git\epilectrik\voynich')
sys.path.insert(0, str(ROOT / 'phases' / 'PHASE_817_RUNNING_KEY_CARRIER' / 'scripts'))
sys.path.insert(0, str(ROOT / 'phases' / 'PHASE_816_POSITION_KEYED_CARRIER' / 'scripts'))
import gen816 as GN  # noqa
import rk817 as RK  # noqa

OUT = Path(__file__).resolve().parent
sk = GN.b_skeleton()
GROUPS = GN.ef_groups(sk)
MASK = [[w is not None for w in ln] for ln in sk['lines']]
del sk
PG, PAR, CLS = RK.layout(MASK, GROUPS)
LL = np.array([len(m) for m in MASK])
V = 3000
ZW = 1.0 / np.arange(1, V + 1) ** 1.05
ZW /= ZW.sum()


KEYLAM = {'key10': 0.10, 'key20': 0.20, 'key05': 0.05, 'key30': 0.30, 'key40': 0.40}
LF = np.array([8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, .15, .77, 4.0, 2.4, 6.7, 7.5, 1.9, .095, 6.0, 6.3, 9.1,
               2.8, .98, 2.4, .15, 2.0, .074])
LF /= LF.sum()
KHASH = {}
COUNTER = []
_n = 0
for _i, _m in enumerate(MASK):
    if _i == 0 or PAR[_i] != PAR[_i - 1]:
        _n = 0
    COUNTER.append([_n + _p for _p in range(len(_m))])
    _n += len(_m)


def place(p, L):
    return 11 if p == L - 1 and p > 0 else min(p, 10)


def gen(kind, rng):
    q = 0.5
    sub_slot = {c: rng.choice(V, size=50, replace=False, p=ZW) for c in range(12)}
    sub_len = {b: rng.choice(V, size=60, replace=False, p=ZW) for b in range(4)}
    pal = {}
    KHASH.clear()
    lines = []
    for i, m in enumerate(MASK):
        L = len(m)
        lb = 0 if L <= 7 else (1 if L <= 9 else (2 if L <= 11 else 3))
        if PAR[i] not in pal:
            pal[PAR[i]] = rng.choice(V, size=40, replace=False, p=ZW)
        cur = []
        for p, ok in enumerate(m):
            if not ok:
                cur.append(None)
                continue
            t = None
            r = rng.random()
            if kind == 'iid':
                pass
            elif kind == 'slot' and r < q:
                s = sub_slot[place(p, L)]
                t = s[min(int(rng.zipf(1.3)) - 1, 49)]
            elif kind == 'edge' and r < 0.6 and (p == 0 or p == L - 1):
                s = sub_slot[place(p, L)]
                t = s[min(int(rng.zipf(1.3)) - 1, 29)]
            elif kind == 'lenvocab' and r < q:
                s = sub_len[lb]
                t = s[min(int(rng.zipf(1.3)) - 1, 59)]
            elif kind == 'palette' and r < q:
                s = pal[PAR[i]]
                t = s[min(int(rng.zipf(1.3)) - 1, 39)]
            elif kind.startswith('key') and r < KEYLAM[kind]:
                u = int(rng.choice(26, p=LF))
                c = COUNTER[i][p] % 24
                if c not in KHASH:
                    KHASH[c] = rng.integers(0, 26, size=V)
                cand = np.flatnonzero(KHASH[c] == u)
                w = ZW[cand]
                t = int(cand[int(rng.choice(cand.shape[0], p=w / w.sum()))])
            elif kind == 'palslot':
                if r < 0.35:
                    s = pal[PAR[i]]
                    t = s[min(int(rng.zipf(1.3)) - 1, 39)]
                elif r < 0.7:
                    s = sub_slot[place(p, L)]
                    t = s[min(int(rng.zipf(1.3)) - 1, 49)]
            if t is None:
                t = int(rng.choice(V, p=ZW))
            cur.append(f'w{t}')
        lines.append(cur)
    return lines


def main():
    kind, nd, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    s0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    rows = []
    t0 = time.time()
    for d in range(nd):
        rng = np.random.default_rng(10_000 * s0 + d)
        lines = gen(kind, rng)
        res = RK.score(RK.build(lines, GROUPS), R=R, seed=d + 1)
        rows.append({a: {'p': v['p'], 'T': v['T'], 'P_hat': v['P_hat'], 'z': v['z'], 'pairs': v['pairs']}
                     for a, v in res.items()})
        if d == 0:
            print(kind, 'first draw', round(time.time() - t0, 1), 's; pairs', {a: v['pairs'] for a, v in res.items()},
                  flush=True)
        (OUT / f'synth_{kind}_{s0}.json').write_text(json.dumps(rows), encoding='utf-8')
    for a, (lo, hi) in RK.P_RANGE.items():
        p = np.array([r[a]['p'] for r in rows])
        Z = np.array([r[a]['z'] for r in rows])
        Ps = np.arange(lo, hi + 1)
        zm = Z.mean(0)
        print(f'{kind} {a}: n {len(p)} p<=.05 {np.mean(p <= .05):.3f} p<=.01 {np.mean(p <= .01):.3f} '
              f'p<=.0025 {np.mean(p <= .0025):.3f} | mean z {Z.mean():+.3f} sd(z) {Z.std():.3f} | even {zm[Ps % 2 == 0].mean():+.3f} '
              f'odd {zm[Ps % 2 == 1].mean():+.3f} | max mean z {zm.max():+.2f} at P {Ps[zm.argmax()]} | min {zm.min():+.2f} '
              f'at P {Ps[zm.argmin()]} | {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    main()
