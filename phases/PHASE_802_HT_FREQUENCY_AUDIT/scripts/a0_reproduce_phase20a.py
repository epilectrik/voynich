# -*- coding: utf-8 -*-
"""PHASE_802 step A0: reproduce how the 480-type grammar vocabulary and its 49 classes were made (Phase 20A,
phases/01-09_early_hypothesis/phase20_operational_normalization.py), and check the class-count choice.

1. Rebuild the Phase 20A token list: the 480 most frequent words of the whole manuscript, H track (no language
   filter), '*' and '?' words dropped. Compare with the 480 types of the class map in use
   (phases/CLASS_COSURVIVAL_TEST/results/class_token_map.json).
2. Rebuild the Phase 20A feature vectors (the Phase 15/17/19 input files are not in the repo; their loaders use bare
   except and fall back to defaults, so the run is reproduced with the defaults) and the Ward clustering. Compare the
   partition with the stored one (adjusted Rand index).
3. Compute the class-count score Phase 20A used (between/within sum of squares) for k = 5..479 and report where it
   peaks. Phase 20A searched k in range(5, 50).
Output: results/a0_phase20a_reproduction.json and stdout.
"""
import json
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist
from sklearn.metrics import adjusted_rand_score

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'phases' / 'PHASE_802_HT_FREQUENCY_AUDIT' / 'results' / 'a0_phase20a_reproduction.json'

KERNEL_NODES = {'k', 'h', 'e'}
HUB_NODES = {'k', 'h', 'e', 't', 'daiin', 'ch', 'ol'}
BRIDGE_NODES = {'chedy', 'shedy', 'o', 'aiin', 'ar', 'chol', 'or', 'al'}


def load_words():
    words = []
    with open(ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt', encoding='utf-8') as f:
        header = None
        for line in f:
            if not line.strip():
                continue
            parts = line.strip().split('\t')
            if header is None:
                header = parts
                continue
            if len(parts) >= 13:
                if parts[12].strip('"') != 'H':
                    continue
                w = parts[0].strip('"')
                if '*' in w or '?' in w:
                    continue
                words.append((parts[2].strip('"'), w))
    return words


def features(top, freq_unused=None):
    feats = []
    for rank, t in enumerate(top):
        conv = 0.03
        kp = 1.0 if t in KERNEL_NODES else 0.8 if t in HUB_NODES else 0.5 if t in BRIDGE_NODES else 0.2
        op = t[:2] if len(t) >= 2 else t
        ot = {'qo': 1.0, 'ch': 0.8, 'sh': 0.8, 'da': 0.6, 'al': 0.6, 'ar': 0.6, 'ot': 0.4, 'ok': 0.4,
              'ct': 0.2, 'ol': 0.2}.get(op, 0.0)
        nt = 1.0 if t in HUB_NODES else 0.5 if t in BRIDGE_NODES else 0.0
        fr = 1.0 - rank / len(top)
        ln = min(len(t) / 8.0, 1.0)
        feats.append([conv, kp, ot, nt, fr, ln])
    X = np.array(feats)
    for i in range(X.shape[1]):
        c = X[:, i]
        if c.max() > c.min():
            X[:, i] = (c - c.min()) / (c.max() - c.min())
    return X


def score(X, labels):
    g = X.mean(axis=0)
    w = b = 0.0
    for lab in np.unique(labels):
        P = X[labels == lab]
        m = P.mean(axis=0)
        w += ((P - m) ** 2).sum()
        b += len(P) * ((m - g) ** 2).sum()
    return b / w if w > 0 else float('inf')


def main():
    words = load_words()
    # Phase 20A counts over entries grouped by folio, in folio first-appearance order
    order, by = [], {}
    for fo, w in words:
        if fo not in by:
            by[fo] = []
            order.append(fo)
        by[fo].append(w)
    freq = Counter()
    for fo in order:
        for w in by[fo]:
            freq[w] += 1
    top = [t for t, _ in freq.most_common(480)]
    ctm = json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' / 'class_token_map.json',
                         encoding='utf-8'))
    tc = ctm['token_to_class']
    stored20 = json.load(open(ROOT / 'results' / 'phase20a_operator_equivalence.json', encoding='utf-8'))
    s_lab = {m: c['class_id'] for c in stored20['classes'] for m in c['members']}
    out = {'n_H_words': len(words), 'top480_eq_classmap': set(top) == set(tc),
           'top480_minus_classmap': sorted(set(top) - set(tc))[:20],
           'classmap_minus_top480': sorted(set(tc) - set(top))[:20],
           'top480_eq_phase20a_members': set(top) == set(s_lab),
           'freq_of_rank480': freq[top[-1]], 'freq_of_rank481': freq.most_common(481)[-1][1]}
    print(json.dumps(out, indent=1))
    X = features(top)
    Z = linkage(pdist(X, metric='euclidean'), method='ward')
    sc = {k: score(X, fcluster(Z, k, criterion='maxclust')) for k in range(5, 480)}
    best_in_range = max(range(5, 50), key=lambda k: sc[k])
    lab49 = fcluster(Z, best_in_range, criterion='maxclust')
    ari_stored = adjusted_rand_score([s_lab[t] for t in top if t in s_lab], [l for t, l in zip(top, lab49) if t in s_lab])
    ari_classmap = adjusted_rand_score([tc[t] for t in top if t in tc], [l for t, l in zip(top, lab49) if t in tc])
    mono = all(sc[k + 1] >= sc[k] for k in range(5, 479))
    n_distinct = len({tuple(r) for r in X})
    out.update({'best_k_in_phase20a_range': best_in_range, 'ari_vs_stored_phase20a': ari_stored,
                'ari_vs_classmap': ari_classmap, 'score_monotone_increasing_k5_to_479': mono,
                'n_distinct_feature_vectors': n_distinct,
                'score_at': {k: sc[k] for k in (5, 10, 20, 30, 40, 48, 49, 60, 100, 200, 300, 479) if k in sc}})
    print(json.dumps({k: out[k] for k in ('best_k_in_phase20a_range', 'ari_vs_stored_phase20a', 'ari_vs_classmap',
                                          'score_monotone_increasing_k5_to_479', 'n_distinct_feature_vectors',
                                          'score_at')}, indent=1))
    OUT.write_text(json.dumps(out, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
