# -*- coding: utf-8 -*-
"""PHASE_800 decision D7: label-free textual dependence check between works (shared word 6-grams).
A pair of works in different families sharing more than 1% of either work's distinct 6-grams is merged into one
family. Writes results/stage1/family_merges.json. Uses the central tokenizer, plain form, headings excluded.
"""
import importlib.util
import json
import sys
from itertools import combinations
from pathlib import Path

PH = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('s1_800', PH / 'scripts' / 'stage1_800.py')
s1 = importlib.util.module_from_spec(spec)
sys.modules['s1_800'] = s1
spec.loader.exec_module(s1)
THRESH = 0.01
N = 6


def main():
    works = s1.load_works(heading='none', apply_merges=False)
    grams = {}
    for w in works:
        g = set()
        for e in w['entries']:
            g.update(tuple(e[i:i + N]) for i in range(len(e) - N + 1))
        grams[w['work_id']] = g
    fam = {w['work_id']: w['family'] for w in works}
    rows = []
    for a, b in combinations(sorted(grams), 2):
        if not grams[a] or not grams[b]:
            continue
        sh = len(grams[a] & grams[b])
        r = {'a': a, 'b': b, 'shared': sh, 'share_a': sh / len(grams[a]), 'share_b': sh / len(grams[b]),
             'same_family': fam[a] == fam[b]}
        rows.append(r)
    rows.sort(key=lambda r: -max(r['share_a'], r['share_b']))
    merges = [r for r in rows if not r['same_family'] and max(r['share_a'], r['share_b']) > THRESH]
    print('top pairs by max share:')
    for r in rows[:25]:
        print(f"  {r['a']:32s} {r['b']:32s} shared {r['shared']:6d}  {r['share_a']:.4f} {r['share_b']:.4f}  "
              f"{'same family' if r['same_family'] else ''}")
    print('merges (different families, > 1%):', [(r['a'], r['b']) for r in merges])
    out = s1.OUT
    out.mkdir(parents=True, exist_ok=True)
    json.dump({'threshold': THRESH, 'n': N, 'top_pairs': rows[:60], 'merges': [(r['a'], r['b']) for r in merges]},
              open(out / 'family_merges.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
