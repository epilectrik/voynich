"""Scratch (reads only): displaced790 interior counts under the plain line-order shuffle and under the count-matched
null (orders keeping each paragraph's number of same-start adjacent pairs, ls789.matched_perms); and an exchange plant."""
import sys
from pathlib import Path

import numpy as np

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass

ROOT = Path(r'C:\git\epilectrik\voynich')
sys.path.insert(0, str(ROOT / 'phases/PHASE_789_LINE_ABOVE_INTERIOR/scripts'))
import ls789 as L  # noqa

rng = np.random.default_rng(11)


def build(lang):
    us, P = {}, []
    for p in L.kept(L.load_zl(), lang):
        rows = []
        for l in p:
            w = list(l[:L.cut_of(l)])
            rows.append([us.setdefault(L.units(x)[0], len(us)) if L.readable(x) else -1 for x in w])
        P.append(rows)
    return P


def count(order_lists):
    """word1, any-interior (boolean), interior g-words (count), last."""
    c = np.zeros(4)
    for rows in order_lists:
        for up, lo in zip(rows, rows[1:]):
            if not up or up[0] < 0 or len(lo) < 5:
                continue
            a = up[0]
            c[0] += lo[0] == a
            c[1] += a in lo[1:-1]
            c[2] += sum(1 for x in lo[1:-1] if x == a)
            c[3] += lo[-1] == a
    return c


def st_of(rows):
    return np.array([r[0] if r and r[0] >= 0 else -1 for r in rows])


def nulls(P, nperm):
    plain = np.array([count([[rows[j] for j in rng.permutation(len(rows))] for rows in P]) for _ in range(nperm)])
    Q = [L.matched_perms(st_of(rows), nperm, rng) for rows in P]
    matched = np.array([count([[rows[j] for j in Q[k][i]] for k, rows in enumerate(P)]) for i in range(nperm)])
    return plain, matched


names = ['word 1', 'any interior (bool)', 'interior g-words (count)', 'last']


def report(tag, obs, plain, matched):
    for i, nm in enumerate(names):
        print(f'  {tag:10s} {nm:26s} obs {obs[i]:6.0f}  plain {plain[:, i].mean():7.1f}+-{plain[:, i].std():5.1f} '
              f'(diff {obs[i]-plain[:, i].mean():+6.1f})  matched {matched[:, i].mean():7.1f}+-{matched[:, i].std():5.1f} '
              f'(diff {obs[i]-matched[:, i].mean():+6.1f}, z {(obs[i]-matched[:, i].mean())/max(matched[:, i].std(),1e-9):+.1f})')


def plant(P, q):
    """Shuffled order; top to bottom, where the lower line would start like the line above, with prob q exchange its
    first word with a random interior word (index 1..len-2) of another first unit."""
    out, ev = [], 0
    for rows in P:
        R = [list(rows[j]) for j in rng.permutation(len(rows))]
        for a in range(len(R) - 1):
            up, lo = R[a], R[a + 1]
            if up and up[0] >= 0 and len(lo) >= 5 and lo[0] == up[0] and rng.random() < q:
                cand = [k for k in range(1, len(lo) - 1) if lo[k] != up[0] and lo[k] >= 0]
                if cand:
                    k = cand[rng.integers(len(cand))]
                    lo[0], lo[k] = lo[k], lo[0]
                    ev += 1
        out.append(R)
    return out, ev


for lang in 'AB':
    P = build(lang)
    obs = count(P)
    plain, matched = nulls(P, 1000)
    print(f'\n=== {lang}')
    report('real', obs, plain, matched)
    # plant: exchange world at q chosen to give a word-1 deficit near the real one
    res = []
    for r in range(30):
        W, ev = plant(P, 0.75)
        o = count(W)
        pl, ma = nulls(W, 150)
        res.append([ev] + list(o - pl.mean(0)) + list(o - ma.mean(0)) + list(ma.std(0)))
    res = np.array(res)
    print(f'  plant q 0.75 (30 worlds): exchanges {res[:,0].mean():.0f}; vs plain: word1 {res[:,1].mean():+.1f}, '
          f'any-int {res[:,2].mean():+.1f}, int-count {res[:,3].mean():+.1f}; vs matched: word1 {res[:,5].mean():+.1f}, '
          f'any-int {res[:,6].mean():+.1f} (sd {res[:,10].mean():.1f}), int-count {res[:,7].mean():+.1f} (sd {res[:,11].mean():.1f})')
