"""Audit: sign-level label structure (no degree-level content at all) against the PHASE_785 omnibus. No labels.

S is built from sign identity only:
  - within-sign homogeneity: every within-sign pair of the signs in a set gets 1 (other pairs 0);
  - cross-sign affinity: every pair (i in s, j in t) for sign pairs in a relation gets 1.
A small p means labels with only sign-level structure (no relation to any degree) would push the test towards a
call. Also runs the same S after centring every sign-pair block (within and cross) on its own mean, the fix under
consideration. Writes audit_signlevel.txt beside this file.
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import zl785 as z  # noqa: E402

slots = z.load_slots(with_forms=False)
tables = z.load_tables()
des = z.Design(slots, tables)
use = des.use
sg = np.array([z.SIGNS.index(slots[i]['sign']) for i in use])
SI = {s: k for k, s in enumerate(z.SIGNS)}
RULER = {'Pisces': 'Ju', 'Aries': 'Ma', 'Taurus': 'Ve', 'Gemini': 'Me', 'Cancer': 'Mo', 'Leo': 'Su', 'Virgo': 'Me',
         'Libra': 'Ve', 'Scorpio': 'Ma', 'Sagittarius': 'Ju'}
ELEMENT = {'Aries': 'F', 'Leo': 'F', 'Sagittarius': 'F', 'Taurus': 'E', 'Virgo': 'E', 'Gemini': 'A', 'Libra': 'A',
           'Cancer': 'W', 'Scorpio': 'W', 'Pisces': 'W'}


def within(signset):
    M = np.zeros((len(use), len(use)))
    m = np.isin(sg, [SI[s] for s in signset])
    M[np.ix_(m, m)] = 1.0
    M[sg[:, None] != sg[None, :]] = 0.0
    np.fill_diagonal(M, 0)
    return M


def cross(rel):
    M = np.zeros((len(use), len(use)))
    for a, b in combinations(z.SIGNS, 2):
        if rel(a, b):
            ia, ib = sg == SI[a], sg == SI[b]
            M[np.ix_(ia, ib)] = 1.0
            M[np.ix_(ib, ia)] = 1.0
    return M


def centre(S):
    S = S.copy()
    for s in range(z.NS):
        for t in range(s, z.NS):
            ia, ib = np.where(sg == s)[0], np.where(sg == t)[0]
            blk = S[np.ix_(ia, ib)]
            if s == t:
                off = ~np.eye(len(ia), dtype=bool)
                mu = blk[off].mean()
                blk = np.where(off, blk - mu, 0.0)
            else:
                blk = blk - blk.mean()
            S[np.ix_(ia, ib)] = blk
            S[np.ix_(ib, ia)] = blk.T
    return S


rng = np.random.default_rng(78513)
cases = {'within_Gemini_to_Sagittarius': within(z.SIGNS[3:]),
         'within_Pisces_Aries_Taurus': within(z.SIGNS[:3]),
         'cross_same_ruler': cross(lambda a, b: RULER[a] == RULER[b]),
         'cross_same_element': cross(lambda a, b: ELEMENT[a] == ELEMENT[b]),
         'cross_same_gender(alternate)': cross(lambda a, b: (SI[a] - SI[b]) % 2 == 0),
         'cross_adjacent_in_list': cross(lambda a, b: abs(SI[a] - SI[b]) == 1)}
for k in range(6):                       # random sign subsets for within-sign homogeneity
    sub = list(np.random.default_rng(100 + k).choice(z.SIGNS, 4, replace=False))
    cases['within_random4_' + '+'.join(x[:3] for x in sub)] = within(sub)
lines = [f'omnibus on sign-level-only similarity (5000 permutations); tests {z.TESTS}']
for name, S in cases.items():
    for lab, M in (('raw', S), ('block-centred', centre(S))):
        B, tot = des.blocks(M), des.totals(M)
        r = z.omnibus(des, B, tot, rng, 5000)
        lines.append(f'{name:44s} {lab:13s} omnibus p {r["p_omnibus"]:.4f}  tests ' +
                     ' '.join(f'{t["p"]:.4f}' for t in r['tests']))
        print(lines[-1], flush=True)
(HERE / 'audit_signlevel.txt').write_text('\n'.join(lines) + '\n')
