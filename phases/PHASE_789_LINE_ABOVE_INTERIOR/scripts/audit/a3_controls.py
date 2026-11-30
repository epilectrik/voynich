#!/usr/bin/env python3
"""Audit 3: the four controls in their TRUE order (allowed: controls only). Reproduce the registered control figures
and look at the shape behind them (displacement profile), with the two candidate guards of a2 (within-pair
contrast; overhead against displacement +-1)."""
import json
import sys
from pathlib import Path

import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import ls789 as L  # noqa: E402
import a2_drift as A2  # noqa: E402

sys.path.insert(0, str(HERE.parents[2] / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'))
import ctl786 as C  # noqa: E402

A2.NPERM = 2000


def main():
    out = {}
    for ki, (name, fn) in enumerate((('aberdeen', C.aberdeen), ('brunschwig1500', C.brunschwig1500),
                                     ('gibberish', C.gibberish), ('seraphinianus', C.seraphinianus))):
        cp, u = fn()
        L.set_units(u)
        pars = [p['lines'][1:] for p in cp if len(p['lines']) - 1 >= 3]
        rng = np.random.default_rng([600 + ki])
        r = L.v_test(pars, rng, 2000)
        res, els = A2.run_world(pars, np.random.default_rng([700 + ki]))
        pr = L.profile(pars, np.random.default_rng([800 + ki]), 1000, span=4)
        mean_words = float(np.mean([len(l) for p in pars for l in p]))
        o = {'paragraphs': len(pars), 'lines': sum(len(p) for p in pars), 'mean_words_per_line': mean_words,
             'v_test': {s: {k: r[s][k] for k in ('z', 'p', 'overhead_vs_shuffle', 'elsewhere_vs_shuffle', 'overhead_count', 'overhead_null_count')} for s in L.STATS},
             'guards_z_p_GWU': {k: [list(map(float, v[0])), list(map(float, v[1]))] for k, v in res.items()},
             'profile_obs_over_null': {d: {s: (q[s][0] / q[s][1] if q[s][1] else None) for s in ('G', 'W', 'U')} | {'pairs': q['pairs'], 'W_obs_null': q['W']}
                                       for d, q in pr.items()}}
        out[name] = o
        print(name, json.dumps(o, indent=None, default=float)[:3000], flush=True)
        L.set_units(L.L6.eva_units)
        json.dump(out, open(HERE / 'a3_controls_out.json', 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
