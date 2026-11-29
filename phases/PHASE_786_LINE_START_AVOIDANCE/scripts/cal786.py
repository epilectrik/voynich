#!/usr/bin/env python3
"""PHASE_786 calibration of D1 (body test, v2) and D2 (one-line-back test). Seed 7862.

No real start label is ever laid over its own line's body here:
  chain       labels simulated from a first-order chain fitted to the ZL starts, first label from the overall
              distribution of starts;
  transplant  each paragraph receives the real label sequence of ANOTHER paragraph (kept: the real avoidance and any
              dependence of the start on position in the paragraph; broken: any link with these bodies).
Plants are laid over transplanted labels. No real lag-2 or lag-3 count is computed.
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ls786 as L  # noqa: E402

SEED = 7862
OUT = HERE.parent / 'results'
PHI = (0.05, 0.1, 0.2, 0.4)
W2 = (0.05, 0.1, 0.2)
N_NULL, N_PLANT, NPERM, NSIM, N_NULL_D2 = 300, 40, 300, 200, 100
_W = {}


def _init():
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:  # noqa: BLE001
        pass
    paras = L.load_zl()
    for lang in 'AB':
        ps = [p for p in paras if p['lang'] == lang]
        rows = L.d1_rows(ps)
        data = L.d1_data(rows)
        by = defaultdict(list)
        for n, (k, _) in enumerate(data['key']):
            by[k].append(n)
        seqs = [[data['labels'][n] for n in by[k]] for k in sorted(by)]
        T, names = L.transition_matrix(seqs)
        marg = Counter(data['labels'])
        vocab = Counter(w for r in rows for w in r[3])
        words = sorted(vocab)
        first = defaultdict(list)
        for w in words:
            first[L.eva_units(w)[0]].append(w)
        rs = L.start_seqs(ps)
        T2, names2 = L.transition_matrix(rs)
        _W[lang] = {'rows': rows, 'data': data, 'groups': [by[k] for k in sorted(by)], 'seqs': seqs, 'T': T,
                    'names': names, 'marg': marg, 'words': words,
                    'wp': np.array([vocab[w] for w in words], float) / sum(vocab.values()), 'first': first,
                    'first_units': [u for u, _ in Counter(L.eva_units(w)[0] for w in vocab.elements()).most_common(6)],
                    'rs': rs, 'T2': T2, 'names2': names2, 'marg2': Counter(x for s in rs for x in s if x is not None)}


def _chain(T, names, marg, lengths, rng, w2=0.0):
    code = {v: k for k, v in names.items()}
    K = len(code)
    pm = np.array([marg.get(names[i], 0) for i in range(K)], float)
    pm /= pm.sum()
    out = []
    for n in lengths:
        x = [int(rng.choice(K, p=pm))]
        for i in range(1, n):
            x.append(x[i - 2] if (w2 and i >= 2 and rng.random() < w2) else int(rng.choice(K, p=T[x[-1]])))
        out.append([names[i] for i in x])
    return out


def _transplant(seqs, rng):
    """Donor = another paragraph with the same number of labelled lines. If there is none: a longer paragraph, from
    which a run of the right length is taken at a random offset; if there is none of those either (the longest
    paragraph), the label sequences of two other paragraphs joined end to end."""
    by_len = defaultdict(list)
    for j, s in enumerate(seqs):
        by_len[len(s)].append(j)
    out = []
    for i, s in enumerate(seqs):
        m = len(s)
        cand = [j for j in by_len[m] if j != i]
        if cand:
            out.append(list(seqs[int(rng.choice(cand))]))
            continue
        longer = [j for j, t in enumerate(seqs) if len(t) > m]
        if longer:
            t = seqs[int(rng.choice(longer))]
            o = int(rng.integers(len(t) - m + 1))
            out.append(list(t[o:o + m]))
            continue
        t = []
        while len(t) < m:
            t += list(seqs[int(rng.choice([j for j in range(len(seqs)) if j != i]))])
        out.append(t[:m])
    return out


def task(a):
    kind, lang, cell, par, rep = a
    W = _W[lang]
    rng = np.random.default_rng([SEED, 'AB'.index(lang), ('d1', 'd2').index(kind),
                                 ('chain', 'transplant', 'list', 'family', 'lag2').index(cell), int(par * 1000), rep])
    if kind == 'd2':
        labs = _chain(W['T2'], W['names2'], W['marg2'], [len(s) for s in W['rs']], rng, w2=par)
        r = L.first_order_test(labs, rng, nsim=NSIM)
        return kind, lang, cell, par, rep, r['p_two_sided'], r['lag2']['z'], r['lag3']['z']
    lens = [len(s) for s in W['seqs']]
    seqs = _chain(W['T'], W['names'], W['marg'], lens, rng) if cell == 'chain' else _transplant(W['seqs'], rng)
    labels = [None] * len(W['data']['labels'])
    for g, s in zip(W['groups'], seqs):
        for n, x in zip(g, s):
            labels[n] = x
    data = W['data']
    if cell in ('list', 'family'):
        new = dict(zip(W['data']['key'], labels))
        classes = sorted(set(labels))
        if cell == 'list':
            pool = {g: list(rng.choice(W['words'], size=40, replace=False, p=W['wp'])) for g in classes}
        else:
            fu = W['first_units']
            pool = {g: W['first'][fu[i % len(fu)]] for i, g in enumerate(rng.permutation(classes))}
        rows = []
        for k, i, lab, body in W['rows']:
            g = new.get((k, i))
            if g is not None:
                body = [str(rng.choice(pool[g])) if rng.random() < par else w for w in body]
            rows.append((k, i, g if lab is not None else None, body))
        data = L.d1_data(rows)
        labels = None
    r = L.d1_test(data, rng, nperm=NPERM, labels=labels)
    return kind, lang, cell, par, rep, r['p'], r['z_unit_pairs'], r['z_word_types']


def main():
    OUT.mkdir(exist_ok=True)
    tasks = []
    for lang in 'AB':
        tasks += [('d1', lang, c, 0.0, r) for c in ('chain', 'transplant') for r in range(N_NULL)]
        tasks += [('d1', lang, c, phi, r) for c in ('list', 'family') for phi in PHI for r in range(N_PLANT)]
        tasks += [('d2', lang, 'chain', 0.0, r) for r in range(N_NULL_D2)]
        tasks += [('d2', lang, 'lag2', w, r) for w in W2 for r in range(N_PLANT)]
    t0 = time.time()
    res = defaultdict(list)
    log = open(OUT / 'cal786_log.txt', 'w', encoding='utf-8')
    with Pool(6, initializer=_init) as pool:
        for n, (kind, lang, cell, par, rep, p, z1, z2) in enumerate(pool.imap_unordered(task, tasks, chunksize=4)):
            res[f'{kind}|{lang}|{cell}|{par}'].append((p, z1, z2))
            log.write(f'{kind}\t{lang}\t{cell}\t{par}\t{rep}\t{p:.5f}\t{z1:+.3f}\t{z2:+.3f}\n')
            log.flush()
            if (n + 1) % 200 == 0:
                print(f'{n + 1}/{len(tasks)} {time.time() - t0:.0f}s', flush=True)
    summ = {}
    for key in sorted(res):
        a = np.array(res[key])
        summ[key] = {'n': len(a), 'p_below_0.01': int(np.sum(a[:, 0] < 0.01)), 'p_below_0.05': int(np.sum(a[:, 0] < 0.05)),
                     'mean_z1': float(a[:, 1].mean()), 'mean_z2': float(a[:, 2].mean())}
        print(key, summ[key], flush=True)
    json.dump({'seed': SEED, 'nperm': NPERM, 'nsim': NSIM, 'z1': 'd1: unit pairs; d2: lag 2', 'z2': 'd1: word types; d2: lag 3',
               'cells': summ}, open(OUT / 'cal786.json', 'w'), indent=1)
    print(f'done {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
