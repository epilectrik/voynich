"""Exploratory (not locked).
(1) Re-run the C234 source functions on the present transcript, without writing anything.
(2) If the writer avoided a clash by bringing another word of the line to the front, the displaced word (which starts
    like the line above) should turn up inside the line: count lower lines whose word k starts with the first glyph of
    the line above, against line orders shuffled inside the paragraph."""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'phases/PHASE_789_LINE_ABOVE_INTERIOR/scripts'))
sys.path.insert(0, str(ROOT / 'phases/CAS_currier_a_schema'))
import ls789 as L  # noqa: E402
import cas_phase2_fields as C  # noqa: E402

data = C.load_currier_a_data()
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    e = C.test_position_entropy(data)
    f = C.test_field_structure(data)
print('C234 source re-run today:', len(data), 'tokens')
print(' entropies', {k: round(v, 3) for k, v in e['entropies'].items()})
print(' 3-token lines: JS', {k: round(float(v), 4) for k, v in f.items()})
print(buf.getvalue()[-900:])

NP = 5000
rng = np.random.default_rng(791)
KS = [0, 1, 2, 3, 'any interior', 'last']
for lang in 'AB':
    pars = L.kept(L.load_zl(), lang)
    us = {}
    P = []
    for p in pars:
        rows = []
        for l in p:
            w = [x for x in l[:L.cut_of(l)]]
            g = [us.setdefault(L.units(x)[0], len(us)) if L.readable(x) else -1 for x in w]
            rows.append(g)
        P.append(rows)

    def count(order_lists):
        c = np.zeros(len(KS))
        for rows in order_lists:
            for up, lo in zip(rows, rows[1:]):
                if not up or up[0] < 0 or len(lo) < 5:
                    continue
                a = up[0]
                for i, k in enumerate(KS):
                    if k == 'any interior':
                        c[i] += a in lo[1:-1]
                    elif k == 'last':
                        c[i] += lo[-1] == a
                    else:
                        c[i] += lo[k] == a
        return c

    obs = count(P)
    null = np.array([count([[rows[j] for j in rng.permutation(len(rows))] for rows in P]) for _ in range(NP)])
    n = sum(1 for rows in P for up, lo in zip(rows, rows[1:]) if up and up[0] >= 0 and len(lo) >= 5)
    print(f'\n=== Currier {lang}: {n} adjacent pairs (lower line 5+ words). Lower-line word starts like the line above:')
    for i, k in enumerate(KS):
        x = null[:, i]
        print(f'  word {k if isinstance(k, str) else k + 1!s:13s} obs {obs[i]:6.0f}  shuffle {x.mean():7.1f} ± {x.std():5.1f}  diff {obs[i] - x.mean():+7.1f}  z {(obs[i] - x.mean()) / x.std():+5.1f}')

# What the C234/C233 source scripts call a "line": the header fields are quoted, so header.index('folio') and
# header.index('line') fail and the fallbacks group rows by (complex_word, folio) -- one word repeated on one folio.
from collections import defaultdict
g = defaultdict(list)
for x in data:
    g[x['folio_line']].append(x['token'])
print(f"\nC234/C233 source grouping: {len(g)} 'lines'; groups holding more than one distinct word: "
      f"{sum(1 for v in g.values() if len(set(v)) > 1)}; first keys {list(g)[:3]}")
real = [len(l) for l in L.all_lines(L.load_zl(), 'A')]
print(f'real Currier A paragraph lines (ZL): {len(real)}, median words {int(np.median(real))}')
