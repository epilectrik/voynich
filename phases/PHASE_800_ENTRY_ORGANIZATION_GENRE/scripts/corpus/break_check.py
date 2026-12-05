# -*- coding: utf-8 -*-
"""Draw breaks at random (fixed seed) from a PHASE_800 corpus file for the by-eye break check (CORPUS_SPEC v2).

Usage: python -I break_check.py <file.json> [--seed S] [--n 20] [--level entry|group] [--words 14]
Prints, for each drawn break, the end of the unit before it and the start of the unit after it
(label, heading, verse, first words), so each can be checked against the source. Computes no feature.
"""
import json
import random
import sys


def main():
    args = sys.argv[1:]
    path = args[0]
    opt = {'--seed': '800', '--n': '20', '--level': 'entry', '--words': '14'}
    for i in range(1, len(args) - 1, 2):
        opt[args[i]] = args[i + 1]
    seed, n, level, w = int(opt['--seed']), int(opt['--n']), opt['--level'], int(opt['--words'])
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(path, encoding='utf-8'))
    E = d['entries']
    if level == 'entry':
        cand = list(range(1, len(E)))
    else:
        cand = [i for i in range(1, len(E)) if E[i]['group'] != E[i - 1]['group']]
    rng = random.Random(seed)
    pick = sorted(rng.sample(cand, min(n, len(cand))))
    print(f'{path}: level={level} seed={seed} breaks available={len(cand)} drawn={len(pick)}')
    for k, i in enumerate(pick, 1):
        a, b = E[i - 1], E[i]
        ta = ' '.join(a['subentries']).split()
        tb = ' '.join(b['subentries']).split()
        print(f"[{k:2d}] {b['id']}  group={b['group'][:40]!r}")
        print(f"     ...{' '.join(ta[-w:])}")
        print(f"     || label={b['heading_label']!r} heading={b['heading'][:70]!r} verse={b['heading_verse'][:50]!r}")
        print(f"     >> {' '.join(tb[:w])}")


if __name__ == '__main__':
    main()
