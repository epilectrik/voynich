# -*- coding: utf-8 -*-
"""PHASE_802 B1: is "the 480 most frequent words cover 69.5% of Currier B" unusual?

Share of tokens covered by a text's own 480 most frequent word types, at matched size.
- Voynich: whole manuscript (Phase 20A population, N_all tokens): its own top 480. Currier B P text (N_B tokens):
  coverage by the manuscript's top 480 (the C124 figure) and by B's own top 480.
- Real works (PHASE_800 corpora, E0 tokens, headings as in Stage 1): the first N tokens (whole entries, the last one
  cut), N = N_B and N = N_all where the work is long enough; coverage by the sample's own top 480.
Also reported: frequency of the 480th type, type count, hapax share of types.
Output: results/b1_coverage.json, results/log_b1_coverage.txt
"""
import json
from collections import Counter

import numpy as np

from common802 import RES, idle, real_works, sample_entries, voynich_all_words_h, voynich_lines


def cov(tokens, top=480, ref=None):
    c = Counter(tokens)
    ref = ref if ref is not None else c
    topset = {t for t, _ in ref.most_common(top)}
    n = len(tokens)
    return {'n': n, 'coverage': sum(v for t, v in c.items() if t in topset) / n,
            'freq_rank480': ref.most_common(top)[-1][1] if len(ref) >= top else None,
            'types': len(c), 'hapax_share_types': sum(1 for v in c.values() if v == 1) / len(c)}


def main():
    idle()
    allw = voynich_all_words_h()
    lines, _ = voynich_lines('B')
    btoks = [w for f in lines for ln in lines[f] for w in ln]
    N_all, N_B = len(allw), len(btoks)
    out = {'voynich': {'all_own': cov(allw), 'B_by_manuscript_top480': cov(btoks, ref=Counter(allw)),
                       'B_own': cov(btoks)}}
    log = [f"Voynich whole manuscript (N={N_all}): own top-480 coverage {out['voynich']['all_own']['coverage']:.3f}",
           f"Currier B P text (N={N_B}): by manuscript top 480 {out['voynich']['B_by_manuscript_top480']['coverage']:.3f};"
           f" own top 480 {out['voynich']['B_own']['coverage']:.3f}; types {out['voynich']['B_own']['types']}"]
    real = {}
    for w in real_works():
        toks = [t for e in w['entries'] for t in e]
        r = {'genre': w['genre'], 'lang': w['language'], 'n_total': len(toks)}
        for lab, N in (('N_B', N_B), ('N_all', N_all)):
            s = sample_entries(w['entries'], N)
            if s is not None:
                r[lab] = cov([t for e in s for t in e])
        real[w['work_id']] = r
    out['real'] = real
    for lab in ('N_B', 'N_all'):
        vals = sorted((r[lab]['coverage'], k) for k, r in real.items() if lab in r)
        if not vals:
            continue
        v = np.array([x for x, _ in vals])
        vb = out['voynich']['B_own']['coverage'] if lab == 'N_B' else out['voynich']['all_own']['coverage']
        log.append(f"{lab}: {len(v)} real works; coverage min {v.min():.3f} median {np.median(v):.3f} max {v.max():.3f};"
                   f" Voynich {vb:.3f}; works below Voynich {int((v < vb).sum())}")
        log.append('   ' + '; '.join(f"{k} {x:.3f}" for x, k in vals))
    print('\n'.join(log))
    (RES / 'b1_coverage.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (RES / 'log_b1_coverage.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
