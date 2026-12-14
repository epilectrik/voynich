"""PHASE_822 post-stop diagnosis (NL calibration data only; B never loaded). Not pre-registered: descriptive only.

Why no class was callable: the REML new-language bounds against the classes' own maxima, and the full-strength plants
on the lower-half power hosts against those bounds; plant self-detection (planted G above the text's own unplanted
97.5th percentile) per text, against window hapax share. Reads results/cal822.json, cal822_reps.jsonl.gz and the two
build reports; writes results/diag822_power.json.
Usage: PYTHONHASHSEED=0 python scripts/post/diag822_power.py
"""
from __future__ import annotations

import collections
import gzip
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
PH = HERE.parents[1]
RES = PH / 'results'
P821 = PH.parent / 'PHASE_821_NL_EXCLUSION_BASIS'

spec = importlib.util.spec_from_file_location('g822', PH / 'scripts' / 'g822.py')
G = importlib.util.module_from_spec(spec)
sys.modules['g822'] = G
spec.loader.exec_module(G)


def main():
    c = json.loads((RES / 'cal822.json').read_text(encoding='utf-8'))
    assert not c['smoke']
    b1 = json.loads((P821 / 'results/build821_report.json').read_text(encoding='utf-8'))
    b2 = json.loads((RES / 'build822_report.json').read_text(encoding='utf-8'))
    meta = {t['text_id']: t for t in b1['texts']}
    meta.update({t['text_id']: t for t in b2['texts']})
    s_ids = set(b2['decisive_S'])
    texts = [{'text_id': tid, 'cls': 'S' if tid in s_ids else meta[tid]['class'], 'lang': meta[tid]['language'],
              'p5_lt8': not meta[tid]['p5']['phrase_repeating'], 'G': v['G'], 'Gn': v['Gn']}
             for tid, v in c['texts'].items()]
    m = G.panel_model(texts, 'G')
    out = {'note': 'post-stop diagnosis, NL only, not pre-registered', 'reml_G': G.model_public(m)}
    out['class_max_median'] = {cl: max(t['G']['median'] for t in texts if t['cls'] == cl) for cl in 'LNS'}
    out['class_median'] = {cl: float(np.median([t['G']['median'] for t in texts if t['cls'] == cl])) for cl in 'LNS'}

    host = collections.defaultdict(list)
    hap = collections.defaultdict(list)
    with gzip.open(RES / 'cal822_reps.jsonl.gz', 'rt', encoding='utf-8') as f:
        for line in f:
            r = json.loads(line)
            k = r['task']
            if k[0] == 'host':
                host[(k[1], k[2], k[3])].append(r['G'])
            elif k[0] == 'main':
                hap[k[1]].append(r['win_hapax'] / r['win_tokens'])
    hosts = []
    for (cl, h, lev), v in sorted(host.items()):
        lo, md, hi = np.percentile(v, [2.5, 50, 97.5])
        hosts.append({'cls': cl, 'host': h, 'level': lev, 'median': float(md), 'lo': float(lo), 'hi': float(hi),
                      'base_median': c['texts'][h]['G']['median'], 'increment': float(md - c['texts'][h]['G']['median']),
                      'bound95_full_panel': m['bound95'][cl], 'median_above_bound95': bool(md > m['bound95'][cl])})
    out['hosts'] = hosts
    out['power'] = {cl: {'full_label': c['power'][cl]['pooled'], 'main_rule_only': c['power'][cl]['pooled_main_rule_only']}
                    for cl in 'LNS'}

    sd = []
    for tid, v in c['power_curves'].items():
        sd.append({'text_id': tid, 'cls': next(t['cls'] for t in texts if t['text_id'] == tid),
                   'self_detection_both_p1.0': v['both']['rates']['1.0'], 'self_detection_both_p0.4': v['both']['rates']['0.4'],
                   'window_hapax_per_token': float(np.median(hap[tid])), 'G_median': c['texts'][tid]['G']['median'],
                   'G_sd': math.sqrt(c['texts'][tid]['G']['var'])})
    out['self_detection'] = sorted(sd, key=lambda x: x['self_detection_both_p1.0'])
    rho = spearmanr([x['window_hapax_per_token'] for x in sd], [x['self_detection_both_p1.0'] for x in sd])
    out['spearman_hapax_vs_self_detection_p1.0'] = {'rho': float(rho.statistic), 'p': float(rho.pvalue), 'n': len(sd)}
    # results-check figures (lean_results_check.md section 3): per-class variance components, case-folded vs kept,
    # and the z requirement against each class's widest text (B's variance at the floor)
    from scipy.stats import t as tdist
    per = {}
    for cl in 'LNS':
        tc = [t for t in texts if t['cls'] == cl]
        mu, cov, tau2, sig2, _ = G.reml([t['G']['median'] for t in tc], [t['lang'] for t in tc], [cl] * len(tc),
                                        [t['G']['var'] for t in tc])
        I = len(set(t['lang'] for t in tc))
        per[cl] = {'tau2': tau2, 'sigma2': sig2, 'mu': mu[cl], 'I': I,
                   'bound95': mu[cl] + float(tdist.ppf(0.95, max(I - 1, 1))) * math.sqrt(tau2 + sig2 + cov[0, 0])}
    out['per_class_reml_descriptive'] = per
    c4 = c['gates']['C4']['per_text']
    ids = sorted(c4)
    sub = [t for t in texts if t['text_id'] in ids]
    kept = G.reml([t['G']['median'] for t in sub], [t['lang'] for t in sub], [t['cls'] for t in sub],
                  [t['G']['var'] for t in sub])
    fold = G.reml([c4[t['text_id']]['G']['median'] for t in sub], [t['lang'] for t in sub], [t['cls'] for t in sub],
                  [c4[t['text_id']]['G']['var'] for t in sub])
    out['case_folded_vs_kept_reml'] = {'n_texts': len(sub), 'kept': {'tau2': kept[2], 'sigma2': kept[3]},
                                       'folded': {'tau2': fold[2], 'sigma2': fold[3]}}
    vf = m['vfloor']
    zreq = {}
    for cl in 'LNS':
        tc = [t for t in texts if t['cls'] == cl]
        need = [(t['G']['median'] + G.Z975 * math.sqrt(vf + max(t['G']['var'], vf)), t['text_id']) for t in tc]
        zreq[cl] = {'required_median': max(need)[0], 'set_by': max(need)[1]}
    out['z_requirement_B_at_floor'] = zreq
    (RES / 'diag822_power.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('per-class REML', {k: (round(v['tau2'], 4), round(v['bound95'], 3)) for k, v in per.items()})
    print('case kept vs folded (n=%d): tau2 %.4f -> %.4f, sigma2 %.4f -> %.4f' % (len(sub), kept[2], fold[2], kept[3],
                                                                                 fold[3]))
    print('z requirement', zreq)

    print(f"REML G: mu {m['mu']}  tau2 {m['tau2']:.5f}  sigma2 {m['sigma2']:.5f}  df {m['df']}")
    print(f"bound95 {m['bound95']}\nbound99 {m['bound99']}\nclass max {out['class_max_median']}")
    for x in hosts:
        if x['level'] == 'p1.0':
            print(f"{x['cls']} {x['host']:26s} p1.0 {x['median']:+.3f} (+{x['increment']:.3f})  above bound95: "
                  f"{x['median_above_bound95']}")
    print('self-detection < 0.8 at p1.0:', [(x['text_id'], x['self_detection_both_p1.0']) for x in out['self_detection']
                                          if x['self_detection_both_p1.0'] < 0.8])
    print('spearman', out['spearman_hapax_vs_self_detection_p1.0'])


if __name__ == '__main__':
    main()
