"""PHASE_823 confirmation-pass finding 3 (optional, B-blind): is the folio half-sampling CI centred on the contiguous
window median when the corpus has section structure? Composite corpora of two pilot texts in different languages
(builder pseudo-pages as folios, about B's size). Writes results/hscheck823.json. Pilot texts only."""
from __future__ import annotations

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pilot823 as P  # noqa: E402

G, g821 = P.G, P.g821
N, K, W_CONT, N_REP, W_REP = 8000, 100, 50, 40, 15
SEED = 823_800_000
PAIRS = (('ren_valentin', 'hsms_BER'), ('ref_F092_appenwiler', 'hsms_BAS'))
_C = {}


def composite(ids):
    sel, _ = P.pilot_selection()
    path = {t['text_id']: t['path'] for t in sel}
    lines, page, ltype = [], [], []
    for j, tid in enumerate(ids):
        raw, _ = G.nl_raw(json.load(open(path[tid], encoding='utf-8')), g821.retain)
        pages = list(dict.fromkeys(raw['page']))
        keep = set(pages[:len(pages) // 2]) if j == 1 else set(pages)   # half of the larger Castilian text
        for ln, pg, lt in zip(raw['lines'], raw['page'], raw['ltype']):
            if pg in keep:
                lines.append(ln)
                page.append(f'{j}:{pg}')
                ltype.append(lt)
    return {'lines': lines, 'page': page, 'ltype': ltype}


def init(ci):
    P.idle()
    _C['raw'] = composite(PAIRS[ci])


def win_R(T, cm, rng):
    starts = G.window_starts(T, N)
    s = int(starts[rng.integers(len(starts))])
    idx = np.arange(s, s + N)
    b = G.stats_block(G.take(T, idx), 'S4', K, rng, {k: v[idx] for k, v in cm.items()}, False)
    return b['R']


def task(args):
    kind, ci, rep = args
    raw = _C['raw']
    if kind == 'cont':
        C = G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_nl)
        T = G.pair_table(C)
        cm = G.coarse_maps(T)
        rng = np.random.default_rng([SEED, ci, 0, rep])
        return win_R(T, cm, rng)
    folios = list(dict.fromkeys(raw['page']))
    by = {}
    for li, f in enumerate(raw['page']):
        by.setdefault(f, []).append(li)
    rng = np.random.default_rng([SEED, ci, 1, rep])
    while True:
        pick = np.sort(rng.choice(len(folios), size=len(folios) // 2, replace=False))
        idx = [li for fi in pick for li in by[folios[fi]]]
        C = G.corpus_from_lines([raw['lines'][i] for i in idx], [raw['page'][i] for i in idx],
                                [raw['ltype'][i] for i in idx], G.units_nl)
        T = G.pair_table(C)
        if len(G.window_starts(T, N)):
            break
    cm = G.coarse_maps(T)
    return float(np.median([win_R(T, cm, rng) for _ in range(W_REP)]))


def main():
    out = {}
    for ci, ids in enumerate(PAIRS):
        with Pool(4, initializer=init, initargs=(ci,)) as pool:
            cont = pool.map(task, [('cont', ci, w) for w in range(W_CONT)])
            reps = pool.map(task, [('half', ci, r) for r in range(N_REP)])
        raw = composite(ids)
        n = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_nl))['n']
        med = float(np.median(cont))
        ci_ = [float(np.percentile(reps, 2.5)), float(np.percentile(reps, 97.5))]
        out['+'.join(ids)] = {'pairs': int(n), 'n_pages': len(set(raw['page'])), 'contiguous_median': med,
                              'contiguous_q': [float(np.percentile(cont, 2.5)), float(np.percentile(cont, 97.5))],
                              'half_ci': ci_, 'half_median': float(np.median(reps)),
                              'median_inside_ci': bool(ci_[0] <= med <= ci_[1])}
        print(ids, out['+'.join(ids)], flush=True)
    json.dump(out, open(P.RES / 'hscheck823.json', 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
