#!/usr/bin/env python3
"""Lean-expert confirmation pass, PHASE_813: unit cases for lsq813.per_pair_reading and a check of
exact813.predicted_dp_size against the DP's actual memo size. Synthetic inputs only; no corpus data.

P  per_pair_reading on hand-made label / per-pair placements covering every branch (in band, outside B above, tail on
   either side, outside B below, mixed), with whether the section 7 implication would count the ensemble as TAIL
D  predicted_dp_size (an "upper bound" per its docstring) against len(memo) after count(), on random sequences with
   and without unreadable slots; reports cases where the prediction is below the actual size (exactness unaffected:
   the budget depends only on composition)
Output: results/audit/lean813c_per_pair_cases_log.txt
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lsq813 as T  # noqa: E402
import exact813 as X  # noqa: E402

Q = T.Q
OUT = HERE.parents[1] / 'results' / 'audit' / 'lean813c_per_pair_cases_log.txt'


def plc(where, side):
    """A lsq812.place-like dict: where in {'band', 'tail', 'out'}."""
    return {'in_band': where == 'band', 'outside': where == 'out', 'side': side}


def main():
    fh = open(OUT, 'w', encoding='utf-8')

    def log(m):
        print(m, flush=True)
        fh.write(m + '\n')

    lab1 = {'label': 'NOT REPRODUCED', 'direction': 'B above',
            'placement': {'G2_FK': {'outside': True}, 'ASYM_FK': {'outside': False}}}
    lab2 = {'label': 'NOT REPRODUCED', 'direction': 'B above',
            'placement': {'G2_FK': {'outside': True}, 'ASYM_FK': {'outside': True}}}
    cases = [
        ('z: G2 outside; per pair G2 in band', lab1, {'G2_FK': plc('band', 'B above'), 'ASYM_FK': plc('band', 'centre')}),
        ('z: G2 outside; per pair G2 outside B above', lab1, {'G2_FK': plc('out', 'B above'), 'ASYM_FK': plc('band', 'centre')}),
        ('z: G2 outside; per pair G2 tail, B high', lab1, {'G2_FK': plc('tail', 'B above'), 'ASYM_FK': plc('band', 'centre')}),
        ('z: G2 outside; per pair G2 tail, B low', lab1, {'G2_FK': plc('tail', 'B below'), 'ASYM_FK': plc('band', 'centre')}),
        ('z: G2 outside; per pair G2 outside B BELOW (members exceed B per pair)', lab1,
         {'G2_FK': plc('out', 'B below'), 'ASYM_FK': plc('band', 'centre')}),
        ('z: both outside; per pair G2 out B above, ASYM in band (ALIGN_50 pattern)', lab2,
         {'G2_FK': plc('out', 'B above'), 'ASYM_FK': plc('band', 'centre')}),
        ('z: both outside; per pair G2 out B above, ASYM out B below (per-pair mixed)', lab2,
         {'G2_FK': plc('out', 'B above'), 'ASYM_FK': plc('out', 'B below')}),
        ('z: both outside; per pair G2 in band, ASYM tail B high', lab2,
         {'G2_FK': plc('band', 'B above'), 'ASYM_FK': plc('tail', 'B above')}),
    ]
    log('P  per_pair_reading branches (TAIL for the section 7 implication only when the string says so):')
    for tag, lab, pp in cases:
        r = T.per_pair_reading(lab, pp)
        counts_tail = bool(r) and 'counts as TAIL' in r
        log(f'   {tag}\n      -> {r!r}; counts as TAIL for the implication: {counts_tail}')

    log('D  predicted_dp_size vs actual DP memo size (random sequences, 8-18 slots, 2-5 glyphs, planted runs):')
    rng = np.random.default_rng(81399)
    under, n, worst = 0, 0, 0.0
    for t in range(400):
        m = int(rng.integers(8, 19))
        G = int(rng.integers(2, 6))
        s = rng.integers(0, G, m)
        for _ in range(int(rng.integers(0, 4))):          # plant runs (same-start excess)
            i = int(rng.integers(1, m))
            s[i] = s[i - 1]
        if t % 2:
            for i in rng.choice(m, int(rng.integers(1, 3)), replace=False):
                s[i] = -1                                  # unreadable slots
        for size in (Q.BLOCK, Q.BLOCK_ROBUST):
            P = X.ParagraphSampler(s, size)
            P.count()
            pred = X.predicted_dp_size(s, size)
            n += 1
            if len(P.memo) > pred:
                under += 1
                worst = max(worst, len(P.memo) / pred)
    log(f'   {n} cases; prediction below the actual memo size in {under} (worst actual/predicted {worst:.2f})')
    fh.close()


if __name__ == '__main__':
    main()
