"""Exploratory: is an extra first glyph used where the word underneath it would repeat the line above?"""
import contextlib
import io
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()):
    import vert as v  # noqa: E402

rng = np.random.default_rng(3)
paras, lang = v.paras, v.lang
# mid-line vocabulary: words that occur away from line starts
mid = Counter(w for p in paras for ws in p['lines'] for w in ws[1:])


def stripped(w):
    """first unit removed, if what is left is a known mid-line word and the whole word is not"""
    u = v.units(w)
    rest = ''.join(u[1:])
    return rest if len(u) > 2 and mid[rest] >= 2 and mid[w] == 0 else None


for L in ('A', 'B'):
    seqs = []
    for p in paras:
        if lang.get(p['page']) != L:
            continue
        s = [(v.units(ws[0])[0], v.units(ws[0])[1] if len(v.units(ws[0])) > 1 else None, stripped(ws[0]) is not None)
             for ws in p['lines'][1:]]
        if len(s) > 2:
            seqs.append(s)
    n = sum(len(s) for s in seqs)
    extra = sum(x[2] for s in seqs for x in s)
    print(f'{L}: lines {n}, first word = extra glyph + known mid-line word: {extra} ({extra / n:.2f})')

    def stat(ss):
        a = b = c = d = 0
        for s in ss:
            for i in range(1, len(s)):
                prev, cur = s[i - 1], s[i]
                if cur[2]:
                    a += cur[1] == prev[0]      # glyph under the extra one equals the start of the line above
                    b += 1
                else:
                    c += cur[1] == prev[0]      # control: second unit of an ordinary start
                    d += 1
        return a, b, c, d
    a, b, c, d = stat(seqs)
    nl = []
    for _ in range(1000):
        sh = []
        for s in seqs:
            idx = rng.permutation(len(s))
            sh.append([s[j] for j in idx])
        nl.append(stat(sh))
    nl = np.array(nl, float)
    ra, rc = nl[:, 0] / nl[:, 1], nl[:, 2] / nl[:, 3]
    print(f'   extra-glyph starts: glyph underneath = start of line above: {a}/{b} = {a / b:.3f}; shuffle {ra.mean():.3f} ± {ra.std():.3f}; z {(a / b - ra.mean()) / ra.std():+.2f}')
    print(f'   ordinary starts:    second unit       = start of line above: {c}/{d} = {c / d:.3f}; shuffle {rc.mean():.3f} ± {rc.std():.3f}; z {(c / d - rc.mean()) / rc.std():+.2f}')
    # same-start avoidance separately for extra-glyph and ordinary starts
    for flag, name in ((True, 'extra-glyph'), (False, 'ordinary')):
        def cnt(ss):
            return sum(1 for s in ss for i in range(1, len(s)) if s[i][2] == flag and s[i][0] == s[i - 1][0])
        o = cnt(seqs)
        m = np.array([cnt([[s[j] for j in rng.permutation(len(s))] for s in seqs]) for _ in range(1000)])
        print(f'   same start as line above, {name} starts: obs {o}, shuffle {m.mean():.1f} ± {m.std():.1f}, ratio {o / m.mean():.2f}, z {(o - m.mean()) / m.std():+.2f}')
