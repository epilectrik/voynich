#!/usr/bin/env python3
"""Lean-expert design audit, PHASE_813: distinct raw start glyphs in long interiors of the audit members written by
lean813_generator_checks.py (WORK_DIR/run_<ensemble>_phase/out.jsonl, seeds 1-8), with the same-start count against
its exact shuffle expectation (ls788.exact_parts). No G2/ASYM statistic is computed.
usage: python lean813_glyph_diversity.py WORK_DIR    (prints; appended to results/audit/lean813_generator_checks_log.txt)
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lsq813 as T  # noqa: E402

S, Q = T.S, T.Q
OUT = HERE.parents[1] / 'results' / 'audit' / 'lean813_generator_checks_log.txt'


def main():
    work = Path(sys.argv[1])
    sk = S.skeleton()
    merged = S.merged_flags(sk)
    lines_out = []

    def pairs_offdiag(seqs):
        tot = sum(int(np.sum((s[1:] >= 0) & (s[:-1] >= 0))) for s in seqs)
        return tot, tot - int(Q.same_counts([s[None, :] for s in seqs])[0])

    db, _, _ = S.build(S.paragraphs(sk, [list(ws) for ws in sk['lines']], merged))
    lines_out.append(f'GD B: readable adjacent interior pairs, off-diagonal pairs: {pairs_offdiag(db["seqs"])}')
    for name in ('ts_page', 'ts_align25', 'ts_align50', 'ts_align100'):
        f = work / f'run_{name}_phase' / 'out.jsonl'
        g_long, worst, offd = Counter(), [], []
        for x in map(json.loads, open(f, encoding='utf-8')):
            paras = S.paragraphs(sk, T.place_member(sk, x['lines'], name), merged)
            d, _, _ = S.build(paras)
            offd.append(pairs_offdiag(d['seqs'])[1])
            for s in d['seqs']:
                if len(s) >= 17:
                    o, e = S.L8.exact_parts([s])
                    g = len(set(int(v) for v in s if v >= 0))
                    g_long[g] += 1
                    worst.append((g, len(s), float(o.sum() / e.sum()) if e.sum() else float('nan')))
        worst.sort(reverse=True)
        lines_out.append(f'GD {name}: interiors of >= 17 lines by distinct raw start glyphs {sorted(g_long.items())}; '
                         f'most diverse (glyphs, lines, same-start ratio): {worst[:4]}; off-diagonal pairs per member '
                         f'{sorted(offd)}')
    with open(OUT, 'a', encoding='utf-8') as fh:
        for m in lines_out:
            print(m)
            fh.write(m + '\n')


if __name__ == '__main__':
    main()
