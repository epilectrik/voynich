"""PHASE_823 section 13.3: label operating characteristic on the pilot texts (leave-one-out; a text's window median and
window interval stand in for B's median and CI). Reads the P1 cache at N = 8,000 (statistics available there: R,
R_coarse, Rxv, Rxv_coarse). Pilot texts only. Writes results/oc823_pilot.json."""
from __future__ import annotations

import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np

PH = Path(__file__).resolve().parents[1]
RES = PH / 'results'
STATS = ('R', 'R_coarse', 'Rxv', 'Rxv_coarse')


def label(med, ci, tq, meta):
    # Here the text's window interval stands for both its CI and its window interval, so the run's rule (CI bound
    # and window bound must both clear, run823.q2_label) and this containment-gated form give identical labels.
    lo, hi = ci
    inci = lo <= med <= hi
    if inci and lo > max(q[2] for q in tq.values()):
        return 'ABOVE'
    if inci and hi < min(q[0] for q in tq.values()):
        return 'BELOW'
    ins = [t for t, q in tq.items() if q[0] <= med <= q[2]]
    ok = len(ins) >= 2 and len({meta[t][0] for t in ins}) >= 2 and len({meta[t][1] for t in ins}) >= 2
    return 'INSIDE' if ok else 'EDGE'


def main():
    d = json.load(open(RES / 'pilot823.json', encoding='utf-8'))
    meta = {os.path.basename(t['path']): (t['lang'], t['cls']) for t in d['selection']['texts']}
    vals = defaultdict(lambda: defaultdict(list))
    for line in open(RES / 'pilot_cache/P1.jsonl', encoding='utf-8'):
        r = json.loads(line)['res']
        if r['res'] is None or r['N'] != 8000:
            continue
        k = os.path.basename(r['path'])
        for s in STATS:
            vals[k][s].append(r['res'][s])
    texts = sorted(vals)
    q = {s: {t: (np.percentile(vals[t][s], 2.5), np.median(vals[t][s]), np.percentile(vals[t][s], 97.5))
             for t in texts} for s in STATS}
    out = {'n_texts': len(texts), 'per_stat': {}, 'joint_R_Rcoarse': defaultdict(int)}
    per_text = defaultdict(dict)
    for s in STATS:
        c = defaultdict(int)
        for t in texts:
            tq = {u: q[s][u] for u in texts if u != t}
            lab = label(q[s][t][1], (q[s][t][0], q[s][t][2]), tq, meta)
            c[lab] += 1
            per_text[t][s] = lab
        out['per_stat'][s] = dict(c)
    for t in texts:
        a, b = per_text[t]['R'], per_text[t]['R_coarse']
        out['joint_R_Rcoarse'][a if a == b else 'SCALE-DEPENDENT'] += 1
    out['joint_R_Rcoarse'] = dict(out['joint_R_Rcoarse'])
    out['per_text'] = per_text
    print(json.dumps({k: v for k, v in out.items() if k != 'per_text'}, indent=1))
    json.dump(out, open(RES / 'oc823_pilot.json', 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
