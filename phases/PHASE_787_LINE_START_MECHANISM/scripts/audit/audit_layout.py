#!/usr/bin/env python3
"""PHASE_787 design audit: layout counts and R only (no Q1, Q2, Q3, K or nesting on real data).

- R (cross_test pos 0) reproduced; the exact per-paragraph shuffle expectation (1/n per ordered pair) checked against
  the Monte Carlo null mean.
- Layout: Q1-eligible lines (>= 5 words, line below, labelled start), short lines with a line below, paragraph sizes.
- K: lines free to move under the exchange null (same-start groups of size >= 2 among kin-eligible lines).
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ls787 as L  # noqa: E402


def exact_R(paras, pos=0):
    """Exact expectation under within-paragraph line-order shuffle: sum over ordered pairs x != y of 1[a_x == b_y]/n."""
    e = 0.0
    for p in paras:
        ls = L.kept_lines(p)
        n = len(ls)
        if n < 3:
            continue
        a = [L.u1(ws[0]) for ws in ls]
        b = [L.u1(ws[pos]) if len(ws) > pos else None for ws in ls]
        s = sum(1 for x in range(n) for y in range(n) if x != y and a[x] is not None and a[x] == b[y])
        e += s / n
    return e


def main():
    zl = L.L6.load_zl()
    for lang in 'AB':
        ps = [p for p in zl if p['lang'] == lang]
        r = L.cross_test(ps, np.random.default_rng(1), 0, 2000)
        print(f'{lang}: R pairs {r["pairs"]} obs {r["obs"]} MC null {r["null_mean"]:.1f} sd {r["null_sd"]:.1f} '
              f'exact {exact_R(ps):.1f} deficit {-r["excess"]:.1f}')
        nkept = [len(L.kept_lines(p)) for p in ps if len(L.kept_lines(p)) >= 3]
        print(f'   paragraphs (>=3 kept lines) {len(nkept)}; kept lines {sum(nkept)}; median n {np.median(nkept)}; '
              f'n distribution {sorted(Counter(nkept).items())[:12]}')
        q1_el = short = above = 0
        for p in ps:
            ls = L.kept_lines(p)
            for i in range(len(ls) - 1):
                above += 1
                if len(ls[i]) >= 5 and L.u1(ls[i][0]) is not None:
                    q1_el += 1
                elif len(ls[i]) < 5:
                    short += 1
        print(f'   lines with a line below {above}; Q1-eligible (>=5 words, labelled start) {q1_el}; <5 words {short}')
        blocks = L.kin_blocks(ps)
        lines = sum(len(b['lab']) for b in blocks)
        free = 0
        grp = Counter()
        for b in blocks:
            c = Counter(b['lab'])
            free += sum(v for v in c.values() if v > 1)
            for v in c.values():
                grp[v] += 1
        n1 = n2 = 0
        for b in blocks:
            d = np.abs(b['pos'][:, None] - b['pos'][None, :])
            n1 += int(np.sum(np.triu(d == 1)))
            n2 += int(np.sum(np.triu(d == 2)))
        print(f'   K blocks {len(blocks)} lines {lines} free to move {free} ({free / lines:.2f}); '
              f'group sizes {sorted(grp.items())}; lag1 pairs {n1} lag2 pairs {n2}')


if __name__ == '__main__':
    main()
