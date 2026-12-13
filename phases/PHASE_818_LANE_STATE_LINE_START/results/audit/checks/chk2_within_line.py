#!/usr/bin/env python3
"""Audit check 2 (lean design audit v1): WITHIN-LINE quantities only (no line N vs line N+1 statistic).
(a) the yardstick as coded (strictly adjacent lane pairs, words 2..L shuffled within the line);
(b) switch excess between consecutive lane words by gap (number of non-lane words between them), same null;
(c) the gap of X: number of words after line N's last lane word (over X-defined pairs; line N only);
(d) within-line relation of a line's start unit with its own X (last lane word after word 1) and X1st;
(e) X family by the line's own length; a line's own start family by its own length;
(f) X family by word 1's first three units, given the first unit (within-line)."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import psutil

psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'scripts'))
import lane818 as LN  # noqa: E402

rng = np.random.default_rng(2)
zl = LN.L6.load_zl()
ps = [p for p in zl if p['lang'] == 'B' and len(p['lines']) - 1 >= 3]
lines = [ws for p in ps for ws in p['lines'][1:]]
F = [[LN.fam(w) for w in ws] for ws in lines]

ys = LN.within_line_switch(zl, 'B', rng, R=300)
print('(a) yardstick as coded: share %.3f null %.3f excess %+.2f points z %+.2f pairs %d' %
      (ys['share'], ys['null_share'], ys['excess_points'], ys['z'], ys['pairs']))


def gap_counts(FF, skip_word1=False):
    out = defaultdict(lambda: [0, 0])               # gap -> [switch, pairs]
    for f in FF:
        idx = [i for i, x in enumerate(f) if x and not (skip_word1 and i == 0)]
        for a, b in zip(idx, idx[1:]):
            g = min(b - a - 1, 3)
            out[g][1] += 1
            out[g][0] += f[a] != f[b]
    return out


for skip in (False, True):
    obs = gap_counts(F, skip)
    nul = defaultdict(list)
    for _ in range(300):
        sh = []
        for f in F:
            body = f[1:]
            rng.shuffle(body)
            sh.append([f[0]] + body)
        g = gap_counts(sh, skip)
        for k in range(4):
            nul[k].append(g[k][0] / max(g[k][1], 1))
    print('(b) consecutive lane words by gap%s:' % (' (word 1 excluded)' if skip else ''))
    for k in range(4):
        s, n = obs[k]
        print('    gap %s: pairs %d share %.3f null %.3f excess %+.2f points; OR %.2f' %
              (k if k < 3 else '3+', n, s / n, np.mean(nul[k]), 100 * (s / n - np.mean(nul[k])),
               (s / n / (1 - s / n)) / (np.mean(nul[k]) / (1 - np.mean(nul[k])))))

rows = LN.body_pairs(zl, 'B')
gaps = []
for p in ps:
    for ws in p['lines'][1:-1]:                      # X-lines of pairs: lines 2 .. n-1
        f = [LN.fam(w) for w in ws]
        idx = [i for i, x in enumerate(f) if x and i > 0]
        if idx:
            gaps.append(min(len(ws) - 1 - idx[-1], 3))
c = Counter(gaps)
print('(c) words after line N\'s last lane word (X-lines, n=%d): ' % len(gaps) +
      ', '.join('%s: %.3f' % (k if k < 3 else '3+', c[k] / len(gaps)) for k in range(4)))

tab = defaultdict(Counter)
tab1 = defaultdict(Counter)
for ws in lines:
    s = LN.start_unit(ws[0])
    x, x1 = LN.last_lane(ws), LN.first_lane_after1(ws)
    if x:
        tab[s][x] += 1
    if x1:
        tab1[s][x1] += 1
print('(d) within-line: start unit -> share of X = q (last lane word after word 1) / X1st = q (first lane word after word 1)')
for s, cc in sorted(tab.items(), key=lambda kv: -sum(kv[1].values()))[:10]:
    n = sum(cc.values())
    n1 = sum(tab1[s].values())
    print('    %-5s n %4d  X=q %.3f   X1st=q %.3f' % (s, n, cc['q'] / n, tab1[s]['q'] / max(n1, 1)))

print('(e) X family and own start family by the line\'s own length (words)')
bins = [(0, 7), (8, 9), (10, 11), (12, 99)]
for lo, hi in bins:
    sel = [ws for ws in lines if lo <= len(ws) <= hi]
    xs = [LN.last_lane(ws) for ws in sel]
    xs = [x for x in xs if x]
    st = [LN.fam(ws[0]) for ws in sel]
    stl = [x for x in st if x]
    print('    L %2d-%2d: lines %4d  X=q %.3f (n %d)  start lane %.3f, start=q among lane starts %.3f (n %d)' %
          (lo, hi, len(sel), sum(x == 'q' for x in xs) / len(xs), len(xs), len(stl) / len(sel),
           sum(x == 'q' for x in stl) / max(len(stl), 1), len(stl)))

print('(f) X = q by word 1\'s first three units, within first unit q / ch / sh (groups with n >= 15)')
g3 = defaultdict(Counter)
for ws in lines:
    u = LN.L6.eva_units(ws[0])
    x = LN.last_lane(ws)
    if x and u and u[0] in ('q', 'ch', 'sh'):
        g3[(u[0], ''.join(u[:3]))][x] += 1
for u0 in ('q', 'ch', 'sh'):
    items = [(k[1], v) for k, v in g3.items() if k[0] == u0 and sum(v.values()) >= 15]
    for w, v in sorted(items, key=lambda kv: -sum(kv[1].values())):
        n = sum(v.values())
        print('    %-3s %-8s n %4d  X=q %.3f' % (u0, w, n, v['q'] / n))
