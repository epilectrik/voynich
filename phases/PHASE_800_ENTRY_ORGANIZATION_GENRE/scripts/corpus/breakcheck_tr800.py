# -*- coding: utf-8 -*-
"""PHASE_800 break check helper (CORPUS_SPEC v2): print 20 random breaks of a corpus file for checking by eye.

Usage: python -I breakcheck_tr800.py FILE.json [--level entry|group] [--n 20] [--seed 800] [--tail 14] [--head 30]
For each sampled break: entry id, label, heading, group, the last words of the previous unit and the first words
of this unit. Computes nothing else (no features).
"""
import argparse
import json
import random


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('file')
    ap.add_argument('--level', default='entry', choices=['entry', 'group'])
    ap.add_argument('--n', type=int, default=20)
    ap.add_argument('--seed', type=int, default=800)
    ap.add_argument('--tail', type=int, default=14)
    ap.add_argument('--head', type=int, default=30)
    a = ap.parse_args()
    d = json.load(open(a.file, encoding='utf-8'))
    E = d['entries']
    if a.level == 'entry':
        starts = list(range(len(E)))
    else:
        starts = [i for i, e in enumerate(E) if i == 0 or e['group'] != E[i - 1]['group']]
    rng = random.Random(a.seed)
    pick = sorted(rng.sample(starts, min(a.n, len(starts))))
    print(f"{d['work_id']}: level={a.level} breaks={len(starts)} sampled={len(pick)} seed={a.seed}")
    for i in pick:
        e = E[i]
        prev = ' '.join(E[i - 1]['subentries']).split()[-a.tail:] if i else []
        cur = ' '.join(e['subentries']).split()[:a.head]
        print(f"--- [{i}] {e['id']} label={e['heading_label']!r} heading={e['heading'][:70]!r} group={e['group']!r}")
        print('   PREV ...', ' '.join(prev))
        print('   THIS', ' '.join(cur), '...')


if __name__ == '__main__':
    main()
