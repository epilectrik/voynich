#!/usr/bin/env python3
"""PHASE_813 sampler checks (run before the lock; output in results/audit/test_exact813_log.txt).

T1  counts: for small sequences (with unreadable slots, several blocks), ParagraphSampler.count() equals the number of
    distinct glyph sequences with the observed same-start count found by enumerating every permutation.
T2  uniformity: index draws are uniform over the line permutations that keep the count (chi-square against the
    enumerated set; also no draw outside the set).
T3  agreement with lsq811's rejection sampler on Currier B: null mean and sd of G2 and ASYM (R15 and FK codings, N and
    N_B4) within Monte Carlo error.
T4  the hybrid sampler (rejection with a budget, else the exact count) against the pure exact sampler on aligned
    members of the authors' generator, where rejection alone stalls.
"""
from __future__ import annotations

import itertools
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import exact813 as X  # noqa: E402

Q = X.Q


def enumerate_set(s, size):
    m = len(s)
    blk = Q.blocks(m, size)
    read = np.flatnonzero(s >= 0)
    k = Q.same_adj(s)
    by_block = [read[blk[read] == j] for j in range(int(blk.max()) + 1)]
    perms, glyph_seqs = [], set()
    for combo in itertools.product(*[itertools.permutations(r) for r in by_block]):
        idx = np.arange(m)
        for r, p in zip(by_block, combo):
            idx[r] = np.array(p, dtype=np.int64) if len(p) else idx[r]
        t = s[idx]
        if Q.same_adj(t) == k:
            perms.append(tuple(idx))
            glyph_seqs.add(tuple(t))
    return perms, glyph_seqs


def chi2_sf(x, df):
    # Wilson-Hilferty approximation, enough for a pass/fail screen
    z = ((x / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    return 0.5 * math.erfc(z / math.sqrt(2))


def t1_t2(log):
    rng = np.random.default_rng(81301)
    cases = [
        (np.array([0, 0, 1, 1, 2, 0]), Q.BLOCK),
        (np.array([0, 0, 0, 1, 1, 2, 2]), Q.BLOCK),
        (np.array([0, 0, 0, 0, 1, 2, 3]), Q.BLOCK),          # far above a random order's count
        (np.array([0, -1, 0, 1, 1, 0, 2]), Q.BLOCK),          # unreadable slot breaks adjacency
        (np.array([0, 0, 1, 1, 0, 0, 2, 2]), 4),              # N_B4: two blocks, adjacency across the boundary
        (np.array([1, 1, 1, 0, 0, -1, 2, 2, 2]), 4),          # three blocks with an unreadable slot
    ]
    ok = True
    for s, size in cases:
        perms, glyph_seqs = enumerate_set(s, size)
        P = X.ParagraphSampler(s, size)
        c = P.count()
        n = 20000 if len(perms) <= 400 else 60000
        idx = P.index_draws(n, rng)
        cnt = Counter(map(tuple, idx))
        pset = set(perms)
        outside = sum(v for key, v in cnt.items() if key not in pset)
        exp = n / len(perms)
        x2 = sum((cnt.get(p, 0) - exp) ** 2 / exp for p in perms)
        p = chi2_sf(x2, len(perms) - 1) if len(perms) > 1 else 1.0
        good = (c == len(glyph_seqs)) and outside == 0 and p > 0.001
        ok &= good
        log(f'  s={s.tolist()} size={size}: k={Q.same_adj(s)}  DP count {c} vs enumerated {len(glyph_seqs)} glyph '
            f'sequences; {len(perms)} permutations; {n} draws, outside {outside}, chi2 {x2:.1f} df {len(perms) - 1} '
            f'p {p:.3f}  {"ok" if good else "FAIL"}')
    return ok


def t3(log, nnull=3000):
    sys.path.insert(0, str(HERE.parents[2] / 'PHASE_812_LINE_START_GENERATORS' / 'scripts'))
    import lsq812 as S
    sk = S.skeleton()
    paras = S.paragraphs(sk, [list(ws) for ws in sk['lines']], S.merged_flags(sk))
    d, _, _ = S.build(paras)
    dfk = S.recode(d)
    seqs = d['seqs']
    ok = True
    for size, tag in ((Q.BLOCK, 'N'), (Q.BLOCK_ROBUST, 'N_B4')):
        t0 = time.time()
        a = Q.null_index(seqs, nnull, np.random.default_rng(81302), size=size)
        t1 = time.time()
        b = X.null_index(seqs, nnull, np.random.default_rng(81303), size=size)
        t2 = time.time()
        for code, dd in (('R15', d), ('FK', dfk)):
            Ta = Q.tables([s[i] for s, i in zip(seqs, a)], dd)
            Tb = Q.tables([s[i] for s, i in zip(seqs, b)], dd)
            for st, fa, fb in (('G2', Q.g2_quasi(Ta, dd['other']), Q.g2_quasi(Tb, dd['other'])),
                               ('ASYM', Q.asym(Ta), Q.asym(Tb))):
                se_mean = math.sqrt(fa.var() / nnull + fb.var() / nnull)
                zm = (fb.mean() - fa.mean()) / se_mean
                rs = fb.std() / fa.std()
                se_rs = math.sqrt(2 / nnull) * 1.5           # sd-ratio error, kurtosis allowance
                good = abs(zm) < 3.5 and abs(rs - 1) < 3.5 * se_rs
                ok &= good
                log(f'  {tag} {code} {st}: rejection mean {fa.mean():.2f} sd {fa.std():.2f} | exact mean '
                    f'{fb.mean():.2f} sd {fb.std():.2f} | mean diff z {zm:+.2f}, sd ratio {rs:.3f}  '
                    f'{"ok" if good else "FAIL"}')
        same_a = Q.same_counts([s[i] for s, i in zip(seqs, a)])
        same_b = Q.same_counts([s[i] for s, i in zip(seqs, b)])
        log(f'  {tag}: same-start count kept in every draw: rejection {bool(np.all(same_a == same_a[0]))}, exact '
            f'{bool(np.all(same_b == same_b[0]))} ({int(same_b[0])}); time rejection {t1 - t0:.1f} s, exact '
            f'{t2 - t1:.1f} s for {nnull} draws')
        ok &= bool(np.all(same_b == same_a[0]))
    return ok




def t4(log, nnull=2000):
    """T4: hybrid sampler (exact813.null_index_hybrid) against the pure exact sampler on aligned members generated by
    the authors' code (seeds 1, 2; outside the run's seed range), where the hybrid uses both branches."""
    sys.path.insert(0, str(HERE.parent))
    import lsq813 as T
    S = T.S
    sk = S.skeleton()
    merged = S.merged_flags(sk)
    classes = T.build_java()
    ok = True
    for name in ('ts_align25', 'ts_align100'):
        path = T.BUILD / f'test_t4_{name}.jsonl'
        T.generate(name, [1, 2], path, classes, sk)
        for x in map(json.loads, open(path, encoding='utf-8')):
            paras = S.paragraphs(sk, T.place_member(sk, x['lines'], name), merged)
            d, _, _ = S.build(paras)
            dfk = S.recode(d)
            seqs = d['seqs']
            st = {}
            t0 = time.time()
            a = X.null_index_hybrid(seqs, nnull, np.random.default_rng(81304), stats=st)
            t1 = time.time()
            b = X.null_index(seqs, nnull, np.random.default_rng(81305))
            t2 = time.time()
            Ta = Q.tables([s[i] for s, i in zip(seqs, a)], dfk)
            Tb = Q.tables([s[i] for s, i in zip(seqs, b)], dfk)
            for stt, fa, fb in (('G2', Q.g2_quasi(Ta, dfk['other']), Q.g2_quasi(Tb, dfk['other'])),
                                ('ASYM', Q.asym(Ta), Q.asym(Tb))):
                zm = (fb.mean() - fa.mean()) / math.sqrt(fa.var() / nnull + fb.var() / nnull)
                rs = fb.std() / fa.std()
                good = abs(zm) < 3.5 and abs(rs - 1) < 3.5 * math.sqrt(2 / nnull) * 1.5
                ok &= good
                log(f'  {name} seed {x["seed"]} {stt}: hybrid mean {fa.mean():.2f} sd {fa.std():.2f} | exact mean '
                    f'{fb.mean():.2f} sd {fb.std():.2f} | diff z {zm:+.2f}, sd ratio {rs:.3f}  {"ok" if good else "FAIL"}')
            sa = Q.same_counts([s[i] for s, i in zip(seqs, a)])
            ok &= bool(np.all(sa == Q.same_counts([s[None, :] for s in seqs])[0]))
            log(f'  {name} seed {x["seed"]}: {st.get("exact_paragraphs", 0)} of {len(seqs)} paragraphs used the exact '
                f'count in the hybrid; same-start count kept {bool(np.all(sa == sa[0]))}; time hybrid {t1 - t0:.1f} s, '
                f'exact {t2 - t1:.1f} s')
    return ok


if __name__ == '__main__':
    out = HERE.parents[1] / 'results' / 'audit'
    out.mkdir(parents=True, exist_ok=True)
    f = open(out / 'test_exact813_log.txt', 'w', encoding='utf-8')

    def log(x):
        print(x, flush=True)
        f.write(x + '\n')
        f.flush()
    log('T1/T2 exact counts and uniformity on enumerable cases')
    r12 = t1_t2(log)
    log('T3 agreement with lsq811 rejection on Currier B')
    r3 = t3(log)
    log('T4 hybrid against the pure exact sampler on aligned members')
    r4 = t4(log)
    log(f'RESULT: T1/T2 {"PASS" if r12 else "FAIL"}; T3 {"PASS" if r3 else "FAIL"}; T4 {"PASS" if r4 else "FAIL"}')
