"""fast826.stats against g823.stats_block on device and scribe texts, full pair set and x30 subset. No B text."""
import json, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fast826 as f, g826 as h
g, G = h.g, h.G
M = h.arm_material('S'); st, _ = h.stocks(M['parsed'])
texts = [('device', h.device_text(M['both'], st, np.random.default_rng(i))) for i in range(2)]
a, b = h.write_text(M, h.published(), 1, 2); texts.append(('scribe', a + b))
worst, same_p, tf, tg = 0.0, True, 0.0, 0.0
f.stats(G, g.table(texts[0][1], M['mask']), 2, [0], True)      # compile
for i, (kind, t) in enumerate(texts):
    T = g.table(t, M['mask'])
    for sub in ('all', 'x30'):
        U = T if sub == 'all' else G.take(T, np.nonzero(G.x30_mask(T))[0])
        t0 = time.time(); x = f.stats(G, U, 60, [7, i], True); tf += time.time() - t0
        t0 = time.time(); y = G.stats_block(U, 'S4', 60, np.random.default_rng([7, i]), None, True); tg += time.time() - t0
        worst = max(worst, abs(x['R'] - y['R']), abs(x['Rxv'] - y['Rxv']), abs(x['singleton_share'] - y['singleton_share']))
        same_p &= x['p'] == y['p'] and x['Rxv_p'] == y['Rxv_p']
r = {'cases': 6, 'max_abs_difference': worst, 'p_values_identical': same_p, 'seconds_fast': tf, 'seconds_g823': tg}
print(r); assert worst < 1e-10 and same_p
(h.PH / 'results' / 'check_fast826.json').write_text(json.dumps(r, indent=1))
