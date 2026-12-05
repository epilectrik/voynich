# -*- coding: utf-8 -*-
"""PHASE_802 B2: do the 49 classes group words by how they behave in context, and do B's frequent words form
discrete context classes at all?

Context vector of a word w: distribution of the preceding word and of the following word (within a line for the
Voynich, within an entry for real works) over the sample's 60 most frequent words + OTHER; square-root (Hellinger)
embedding, left and right concatenated.

Part 1 (--partition; Currier B P text only). Weighted between-group share of context variance (R^2), weight = the
word's count in the evaluation half. Folios split at random into two halves (20 splits, seeds 802..821); vectors from
the evaluation half; words = the 480 grammar types with >= 8 occurrences in that half.
  C121        the 49 classes (class map in use)
  RAND49      random partition of the same words with the same group sizes (200 per split)
  PREFIX6     the six Phase 20A "operator type" groups (first two letters: qo | ch,sh | da,al,ar | ot,ok | ct,ol | other)
  RAND6       random partition with PREFIX6's group sizes (200 per split)
  C121|PREFIX C121 labels permuted among words of the same PREFIX6 group (200 per split): C121's finer split beyond
              prefix group
  KM49        k-means with k = 49 fitted on the other half's vectors of the same words (out of sample)
Part 2 (--real, then --voynich). Discreteness. Words with >= 30 occurrences in the sample; vectors in the first 10
principal components; k-means (n_init 20) for k = 2..12; silhouette. Null: 100 Gaussian samples with the same mean
and covariance and the same n, same pipeline. z(k) = (sil - null mean) / null sd; report max_k z and the k.
Real works: the 25 PHASE_800 works with >= N_B tokens, first N_B tokens. Voynich: Currier B P text (N_B tokens);
Currier A P text reported too.
"""
import argparse
import json
import random
from collections import Counter, defaultdict

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

from common802 import ROOT, RES, idle, real_works, sample_entries, voynich_lines

N_CTX = 60
OPT = {'qo': 0, 'ch': 1, 'sh': 1, 'da': 2, 'al': 2, 'ar': 2, 'ot': 3, 'ok': 3, 'ct': 4, 'ol': 4}


def prefix6(w):
    return OPT.get(w[:2] if len(w) >= 2 else w, 5)


def context_vectors(units, targets, ctx_words):
    """units: list of token lists (lines or entries). Returns (words, counts, X)."""
    ci = {c: i for i, c in enumerate(ctx_words)}
    K = len(ctx_words) + 1
    L = defaultdict(lambda: np.zeros(K))
    R = defaultdict(lambda: np.zeros(K))
    cnt = Counter()
    tset = set(targets)
    for u in units:
        for i, w in enumerate(u):
            if w not in tset:
                continue
            cnt[w] += 1
            if i > 0:
                L[w][ci.get(u[i - 1], K - 1)] += 1
            if i + 1 < len(u):
                R[w][ci.get(u[i + 1], K - 1)] += 1
    words = [w for w in targets if cnt[w] > 0 and L[w].sum() > 0 and R[w].sum() > 0]
    X = np.array([np.concatenate([np.sqrt(L[w] / L[w].sum()), np.sqrt(R[w] / R[w].sum())]) for w in words])
    return words, np.array([cnt[w] for w in words], float), X


def r2(X, wts, labels):
    mu = np.average(X, axis=0, weights=wts)
    tot = (wts[:, None] * (X - mu) ** 2).sum()
    between = 0.0
    for g in np.unique(labels):
        m = labels == g
        mg = np.average(X[m], axis=0, weights=wts[m])
        between += wts[m].sum() * ((mg - mu) ** 2).sum()
    return between / tot


def part1():
    lines, _ = voynich_lines('B')
    ctm = json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' / 'class_token_map.json',
                         encoding='utf-8'))['token_to_class']
    folios = sorted(lines)
    allc = Counter(w for f in folios for ln in lines[f] for w in ln)
    ctx = [w for w, _ in allc.most_common(N_CTX)]
    res = defaultdict(list)
    for s in range(20):
        rng = random.Random(802 + s)
        fs = folios[:]
        rng.shuffle(fs)
        h1, h2 = set(fs[:len(fs) // 2]), set(fs[len(fs) // 2:])
        u1 = [ln for f in h1 for ln in lines[f]]
        u2 = [ln for f in h2 for ln in lines[f]]
        c2 = Counter(w for u in u2 for w in u)
        c1 = Counter(w for u in u1 for w in u)
        targets = [w for w in ctm if c2[w] >= 8 and c1[w] >= 8]
        both = set(context_vectors(u2, targets, ctx)[0]) & set(context_vectors(u1, targets, ctx)[0])
        targets = [w for w in targets if w in both]          # words with left and right context in both halves
        words, wts, X = context_vectors(u2, targets, ctx)
        w1, _, X1 = context_vectors(u1, words, ctx)
        assert w1 == words
        lab = np.array([ctm[w] for w in words])
        pre = np.array([prefix6(w) for w in words])
        res['n_words'].append(len(words))
        res['C121'].append(r2(X, wts, lab))
        res['PREFIX6'].append(r2(X, wts, pre))
        nrng = np.random.default_rng(802 + s)
        res['RAND49'].append(np.mean([r2(X, wts, nrng.permutation(lab)) for _ in range(200)]))
        res['RAND6'].append(np.mean([r2(X, wts, nrng.permutation(pre)) for _ in range(200)]))
        cond = []
        for _ in range(200):
            perm = lab.copy()
            for g in np.unique(pre):
                idx = np.where(pre == g)[0]
                perm[idx] = nrng.permutation(lab[idx])
            cond.append(r2(X, wts, perm))
        res['C121|PREFIX_mean'].append(np.mean(cond))
        res['C121|PREFIX_p'].append((1 + sum(c >= res['C121'][-1] for c in cond)) / 201)
        k = min(49, len(words) - 1)
        km = KMeans(n_clusters=k, n_init=10, random_state=802 + s).fit(X1, sample_weight=np.array(
            [c1[w] for w in words], float))
        res['KM49'].append(r2(X, wts, km.labels_))
        res['n_classes_present'].append(len(np.unique(lab)))
        print(f"split {s}: n {len(words)} classes {len(np.unique(lab))} | C121 {res['C121'][-1]:.3f} "
              f"RAND49 {res['RAND49'][-1]:.3f} PREFIX6 {res['PREFIX6'][-1]:.3f} RAND6 {res['RAND6'][-1]:.3f} "
              f"C121|PREFIX {res['C121|PREFIX_mean'][-1]:.3f} (p {res['C121|PREFIX_p'][-1]:.3f}) "
              f"KM49 {res['KM49'][-1]:.3f}", flush=True)
    summ = {k: [float(np.mean(v)), float(np.min(v)), float(np.max(v))] for k, v in res.items()}
    print(json.dumps(summ, indent=1))
    (RES / 'b2_part1_partition.json').write_text(json.dumps({'per_split': {k: [float(x) for x in v] for k, v in
                                                                         res.items()}, 'summary': summ}, indent=1),
                                                encoding='utf-8')


def discreteness(units, seed, n_null=100, min_count=30):
    c = Counter(w for u in units for w in u)
    ctx = [w for w, _ in c.most_common(N_CTX)]
    targets = [w for w, v in c.items() if v >= min_count]
    words, wts, X = context_vectors(units, targets, ctx)
    Z = PCA(n_components=10, random_state=seed).fit_transform(X)
    rng = np.random.default_rng(seed)
    mu, cov = Z.mean(axis=0), np.cov(Z, rowvar=False)
    ks = list(range(2, 13))

    def sil_curve(D):
        return [silhouette_score(D, KMeans(n_clusters=k, n_init=20, random_state=seed).fit_predict(D)) for k in ks]
    real = sil_curve(Z)
    nulls = np.array([sil_curve(rng.multivariate_normal(mu, cov, size=len(Z))) for _ in range(n_null)])
    z = (np.array(real) - nulls.mean(axis=0)) / nulls.std(axis=0)
    above99 = [bool(r > np.quantile(nulls[:, i], 0.99)) for i, r in enumerate(real)]
    i = int(np.argmax(z))
    return {'n_words': len(words), 'sil': real, 'null_mean': nulls.mean(axis=0).tolist(),
            'null_sd': nulls.std(axis=0).tolist(), 'z': z.tolist(), 'zmax': float(z[i]), 'k_at_zmax': ks[i],
            'sil_at_zmax': real[i], 'above_null99': above99}


def part2_real():
    lines, _ = voynich_lines('B')
    N_B = sum(len(ln) for f in lines for ln in lines[f])
    out = {}
    for w in real_works():
        s = sample_entries(w['entries'], N_B)
        if s is None:
            continue
        r = discreteness(s, 802)
        r.update({'genre': w['genre'], 'lang': w['language']})
        out[w['work_id']] = r
        print(f"{w['work_id']:32s} n {r['n_words']:3d} zmax {r['zmax']:6.2f} at k {r['k_at_zmax']:2d} "
              f"sil {r['sil_at_zmax']:.3f} above99 {sum(r['above_null99'])}/11", flush=True)
    zs = np.array([r['zmax'] for r in out.values()])
    print(f"real works: {len(zs)}; zmax min {zs.min():.2f} 10th pct {np.quantile(zs, 0.1):.2f} median "
          f"{np.median(zs):.2f} max {zs.max():.2f}")
    (RES / 'b2_part2_real.json').write_text(json.dumps(out, indent=1), encoding='utf-8')


def part2_voynich():
    out = {}
    for lang in ('B', 'A'):
        lines, _ = voynich_lines(lang)
        units = [ln for f in sorted(lines) for ln in lines[f]]
        r = discreteness(units, 802)
        out[lang] = r
        print(f"Currier {lang}: n {r['n_words']} zmax {r['zmax']:.2f} at k {r['k_at_zmax']} sil {r['sil_at_zmax']:.3f} "
              f"above99 {sum(r['above_null99'])}/11; z by k {[round(x, 1) for x in r['z']]}", flush=True)
    (RES / 'b2_part2_voynich.json').write_text(json.dumps(out, indent=1), encoding='utf-8')


if __name__ == '__main__':
    idle()
    ap = argparse.ArgumentParser()
    ap.add_argument('--partition', action='store_true')
    ap.add_argument('--real', action='store_true')
    ap.add_argument('--voynich', action='store_true')
    a = ap.parse_args()
    if a.partition:
        part1()
    if a.real:
        part2_real()
    if a.voynich:
        part2_voynich()
