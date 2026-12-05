# -*- coding: utf-8 -*-
"""PHASE_802 B5: two dark-pipeline rows against the obvious nulls (Currier B P text, H track, '*' dropped; MIDDLE from
scripts.voynich Morphology; dark set data/dark_pipeline_middles.json; bridge set
phases/BRIDGE_MIDDLE_SELECTION_MECHANISM/results/bridge_selection.json).

(a) C1146: dark-token density anti-correlates with bridge-token density across folios (r = -0.865).
    Reported: r(dark share, bridge share) over folios; r(dark share, bridge share among non-dark tokens), which removes
    the part that comes from the shares summing to at most 1; and the rare/common analogue: r(HT share, share of the
    480 grammar types), which is -1 by definition.
(b) C1148: section frequency profiles of dark MIDDLEs are "hyper-modulated" (mean pairwise JS 0.483, 3.9x a baseline
    0.124). Reported for the dark set and for the bridge set: mean pairwise Jensen-Shannon divergence (base 2) between
    section profiles, and the same with section labels permuted among the set's tokens (section totals and MIDDLE
    totals kept; 200 permutations). Also the bridge set subsampled to the dark set's token count (200 draws).
Revised after the rigor review: under today's MIDDLE parser the dark MIDDLE list also matches frequent grammar types
(qokeedy, qokeey, ...), so a dark token is now a token whose MIDDLE is on the dark list AND whose word is outside the
480 grammar types (C1135's "unmatched" population). The first run (every token with a dark-list MIDDLE) is kept as
results/*_v1_all_dark_middles.*. Added comparator: OTHER RARE = tokens outside the 480 grammar types whose MIDDLE is
neither dark nor bridge; for (a) its share vs the bridge share, for (b) subsampled to the dark token count.
Output: results/b5_dark_checks.json, results/log_b5_dark_checks.txt
"""
import json
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np

from common802 import ROOT, RES, idle


def js(p, q):
    m = (p + q) / 2

    def kl(a, b):
        nz = a > 0
        return float((a[nz] * np.log2(a[nz] / b[nz])).sum())
    return (kl(p, m) + kl(q, m)) / 2


def mean_js(mids, secs, vocab, sec_list):
    vi = {m: i for i, m in enumerate(vocab)}
    prof = {s: np.zeros(len(vocab)) for s in sec_list}
    for m, s in zip(mids, secs):
        prof[s][vi[m]] += 1
    ps = [prof[s] / prof[s].sum() for s in sec_list if prof[s].sum() > 0]
    return float(np.mean([js(a, b) for a, b in combinations(ps, 2)]))


def main():
    idle()
    from scripts.voynich import Morphology, Transcript
    morph = Morphology()
    dark = set(json.load(open(ROOT / 'data' / 'dark_pipeline_middles.json', encoding='utf-8'))['middles'])
    bridge = set(json.load(open(ROOT / 'phases' / 'BRIDGE_MIDDLE_SELECTION_MECHANISM' / 'results' /
                                'bridge_selection.json', encoding='utf-8'))['t5_structural_profile']['bridge_middles'])
    ctm = json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' / 'class_token_map.json',
                         encoding='utf-8'))['token_to_class']
    toks = []
    cache = {}
    for t in Transcript().all():
        if not t.placement.startswith('P') or not t.word or '*' in t.word or t.language != 'B':
            continue
        if t.word not in cache:
            cache[t.word] = morph.extract(t.word).middle
        toks.append((t.folio, t.section, t.word, cache[t.word]))
    by_f = defaultdict(list)
    for fo, sec, w, m in toks:
        by_f[fo].append((w, m))
    d_sh, b_sh, b_nd, ht_sh, g_sh, o_sh, b_no = [], [], [], [], [], [], []
    for fo, ts in by_f.items():
        n = len(ts)
        nd = sum(m in dark and w not in ctm for w, m in ts)
        no = sum(m not in dark and m not in bridge and w not in ctm for w, m in ts)
        nb = sum(m in bridge for _, m in ts)
        d_sh.append(nd / n)
        o_sh.append(no / n)
        b_no.append(nb / (n - no))
        b_sh.append(nb / n)
        b_nd.append(nb / (n - nd))
        nh = sum(w not in ctm for w, _ in ts)
        ht_sh.append(nh / n)
        g_sh.append(1 - nh / n)
    r = lambda a, b: float(np.corrcoef(a, b)[0, 1])
    out = {'a': {'n_folios': len(by_f), 'r_dark_bridge': r(d_sh, b_sh), 'r_dark_bridge_among_nondark': r(d_sh, b_nd),
                 'r_ht_grammar': r(ht_sh, g_sh), 'r_otherrare_bridge': r(o_sh, b_sh),
                 'r_otherrare_bridge_among_nonotherrare': r(o_sh, b_no), 'mean_otherrare_share': float(np.mean(o_sh)), 'mean_dark_share': float(np.mean(d_sh)),
                 'mean_bridge_share': float(np.mean(b_sh)),
                 'mean_dark_plus_bridge': float(np.mean(np.array(d_sh) + np.array(b_sh)))}}
    rng = np.random.default_rng(802)
    res_b = {}
    sets = {'dark': lambda w, m: m in dark and w not in ctm, 'bridge': lambda w, m: m in bridge,
            'other_rare': lambda w, m: w not in ctm and m not in dark and m not in bridge}
    for name, S in sets.items():
        sel = [(m, sec) for _, sec, w, m in toks if S(w, m)]
        mids = [m for m, _ in sel]
        secs = [s for _, s in sel]
        vocab = sorted(set(mids))
        sec_list = sorted(set(secs))
        obs = mean_js(mids, secs, vocab, sec_list)
        null = [mean_js(mids, list(rng.permutation(secs)), vocab, sec_list) for _ in range(200)]
        res_b[name] = {'n_tokens': len(mids), 'n_middles': len(vocab), 'sections': dict(Counter(secs)),
                       'js_obs': obs, 'js_null_mean': float(np.mean(null)), 'js_null_sd': float(np.std(null)),
                       'excess_over_null': obs - float(np.mean(null))}
    nd_ = res_b['dark']['n_tokens']
    for cname in ('bridge', 'other_rare'):
        bsel = [(m, sec) for _, sec, w, m in toks if sets[cname](w, m)]
        sub_obs, sub_null, ntyp = [], [], []
        for _ in range(200):
            idx = rng.choice(len(bsel), nd_, replace=False)
            mids = [bsel[i][0] for i in idx]
            secs = [bsel[i][1] for i in idx]
            vocab, sl = sorted(set(mids)), sorted(set(secs))
            ntyp.append(len(vocab))
            sub_obs.append(mean_js(mids, secs, vocab, sl))
            sub_null.append(mean_js(mids, list(rng.permutation(secs)), vocab, sl))
        res_b[f'{cname}_subsampled_to_dark_n'] = {'js_obs_mean': float(np.mean(sub_obs)),
                                                  'js_null_mean': float(np.mean(sub_null)),
                                                  'excess': float(np.mean(sub_obs) - np.mean(sub_null)),
                                                  'mean_types': float(np.mean(ntyp))}
    out['b'] = res_b
    log = [f"(a) {out['a']['n_folios']} folios. r(dark share, bridge share) {out['a']['r_dark_bridge']:+.3f}; "
           f"r(dark share, bridge share among non-dark tokens) {out['a']['r_dark_bridge_among_nondark']:+.3f}; "
           f"mean shares dark {out['a']['mean_dark_share']:.3f}, bridge {out['a']['mean_bridge_share']:.3f}, sum "
           f"{out['a']['mean_dark_plus_bridge']:.3f}; r(HT share, grammar share) {out['a']['r_ht_grammar']:+.3f}",
           f"(a) other rare (share {out['a']['mean_otherrare_share']:.3f}): r(other-rare share, bridge share) "
           f"{out['a']['r_otherrare_bridge']:+.3f}; among non-other-rare tokens "
           f"{out['a']['r_otherrare_bridge_among_nonotherrare']:+.3f}"]
    for k in ('dark', 'bridge', 'other_rare'):
        v = res_b[k]
        log.append(f"(b) {k}: {v['n_tokens']} tokens, {v['n_middles']} MIDDLEs, sections {v['sections']}; mean JS "
                   f"{v['js_obs']:.3f}; section-permutation null {v['js_null_mean']:.3f} (sd {v['js_null_sd']:.3f}); "
                   f"excess {v['excess_over_null']:+.3f}")
    for cname in ('bridge', 'other_rare'):
        v = res_b[f'{cname}_subsampled_to_dark_n']
        log.append(f"(b) {cname} subsampled to {nd_} tokens ({v['mean_types']:.0f} MIDDLEs on average): mean JS "
                   f"{v['js_obs_mean']:.3f}; null {v['js_null_mean']:.3f}; excess {v['excess']:+.3f}")
    print('\n'.join(log))
    (RES / 'b5_dark_checks.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (RES / 'log_b5_dark_checks.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
