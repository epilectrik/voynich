"""PHASE_823 diff check D1 (alternative, before the freeze): regenerate the two survivors' members (vi 18, 24;
m = 0-19 at offset 0, m = 0-4 at offset 5,000,000) and compare D2-D6 (already exposed in PHASE_778) with the stored
panels. No R or R_xv is computed. Single process, Idle priority. Writes results/regen_prefreeze823.json."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run823 as RUN  # noqa: E402


def main():
    RUN.idle()
    RUN.GEN.init_grille()
    npz = {0: np.load(RUN.P778 / 'results/panel_raw778_offset0.npz')['D'],
           5_000_000: np.load(RUN.P778 / 'results/panel_raw778_offset5000000.npz')['D']}
    tasks = [(vi, m, 0) for vi in (18, 24) for m in range(20)] + [(vi, m, 5_000_000) for vi in (18, 24) for m in range(5)]
    rows, t0 = [], time.time()
    for vi, m, off in tasks:
        a = np.asarray(RUN.GEN.grille_member(vi, m, off, with_stats=True)['D'], float)
        b = np.asarray(npz[off][vi, m], float)
        same_nan = bool(np.array_equal(np.isnan(a), np.isnan(b)))
        d = float(np.nanmax(np.abs(a - b))) if (~np.isnan(a)).any() else 0.0
        rows.append({'vi': vi, 'm': m, 'offset': off, 'same_nan': same_nan, 'max_abs_diff': d,
                     'ok': bool(same_nan and d <= 1e-9)})
    out = {'pass': all(r['ok'] for r in rows), 'max_abs_diff': max(r['max_abs_diff'] for r in rows), 'n': len(rows),
           'names': {vi: RUN.GEN._S['variants'][vi]['name'] for vi in (18, 24)}, 'sec': round(time.time() - t0, 1),
           'rows': rows}
    print(json.dumps({k: v for k, v in out.items() if k != 'rows'}))
    json.dump(out, open(RUN.RES / 'regen_prefreeze823.json', 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
