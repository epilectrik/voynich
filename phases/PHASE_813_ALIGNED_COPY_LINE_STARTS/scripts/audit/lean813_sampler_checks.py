#!/usr/bin/env python3
"""Lean-expert design audit, PHASE_813: independent checks of the sampler and of lsq813.measure (no run seeds used).

A  skeleton facts the driver relies on (lines with no readable word, page lengths, interior lengths).
B  lsq813.measure equals lsq812.measure bit for bit on Currier B (where no paragraph exceeds the rejection budget).
C  ParagraphSampler.count() against brute-force enumeration of glyph sequences on medium random cases (N and N_B4,
   unreadable slots), and with the pairs_from bound switched off.
D  the hybrid mixture: rejection with a budget small enough that about half the calls fall back to the exact count;
   pooled draws against the enumerated permutation set (chi-square), N and N_B4.
Output: results/audit/lean813_sampler_checks_log.txt
"""
import itertools
import math
import os
import sys
import time
from collections import Counter
from pathlib import Path

for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_k, '1')
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lsq813 as T  # noqa: E402
import exact813 as X  # noqa: E402

S, Q = T.S, T.Q
OUT = HERE.parents[1] / 'results' / 'audit' / 'lean813_sampler_checks_log.txt'


def log(msg, fh):
    print(msg, flush=True)
    fh.write(msg + '\n')
    fh.flush()


def section_a(fh, sk):
    n_read = [sum(w is not None for w in ws) for ws in sk['lines']]
    zero = [i for i, n in enumerate(n_read) if n == 0]
    log(f'A  skeleton lines {len(n_read)}; readable words per line min {min(n_read)} max {max(n_read)}; '
        f'lines with 0 readable words: {len(zero)} {[sk["keys"][i] for i in zero][:10]}', fh)
    pages = Counter(sk['folio'])
    log(f'   folios {len(pages)}; lines per folio mean {np.mean(list(pages.values())):.1f} '
        f'median {np.median(list(pages.values())):.0f} max {max(pages.values())}', fh)
    merged = S.merged_flags(sk)
    paras = S.paragraphs(sk, [list(ws) for ws in sk['lines']], merged)
    d, _, _ = S.build(paras)
    lens = sorted(len(s) for s in d['seqs'])
    ng = sorted(len(set(int(x) for x in s if x >= 0)) for s in d['seqs'])
    log(f'   interiors {len(lens)}; interior length median {np.median(lens):.0f}, max {lens[-1]}, top 5 {lens[-5:]}; '
        f'distinct raw start glyphs per interior max {ng[-1]}', fh)
    # line above empty for an interior line (would make AlignStart defer to the page chooser)
    rows = T.layout_rows(sk)
    empty_above = sum(1 for i in range(1, len(rows)) if rows[i].split()[1] == '0' and rows[i - 1].split()[2] == '0')
    log(f'   non-paragraph-initial lines whose line above has 0 readable words: {empty_above}', fh)
    return paras


def section_b(fh, paras):
    for nn in (200,):
        a = S.measure(paras, np.random.default_rng([4242, nn]), nn)
        b = T.measure(paras, np.random.default_rng([4242, nn]), nn)
        diffs = []
        for k, v in a.items():
            if k == 'meta':
                for mk, mv in v.items():
                    if b['meta'].get(mk) != mv:
                        diffs.append(f'meta.{mk}')
                continue
            if isinstance(v, dict):
                for kk, vv in v.items():
                    w = b[k][kk]
                    if not (vv == w or (isinstance(vv, float) and math.isnan(vv) and math.isnan(w))):
                        diffs.append(f'{k}.{kk} {vv} vs {w}')
        extra = sorted(set(b) - set(a))
        log(f'B  lsq812.measure vs lsq813.measure on Currier B, nnull {nn}, same seed: {len(diffs)} differences '
            f'{diffs[:5]}; keys only in lsq813: {extra}; exact paragraphs {b["meta"]["exact_paragraphs"]}/'
            f'{b["meta"]["exact_paragraphs_B4"]}; G2_FK z {b["G2_FK"]["z"]:+.3f} ASYM_FK z {b["ASYM_FK"]["z"]:+.3f}', fh)


def multiset_perms(items):
    """Distinct permutations of a multiset (list), generated without duplicates."""
    cnt = Counter(items)
    keys = sorted(cnt)
    n = len(items)
    out, cur = [], []

    def rec():
        if len(cur) == n:
            out.append(tuple(cur))
            return
        for g in keys:
            if cnt[g]:
                cnt[g] -= 1
                cur.append(g)
                rec()
                cur.pop()
                cnt[g] += 1
    rec()
    return out


def brute_count(s, size):
    """Distinct glyph sequences (block multisets over readable slots) with the observed same-start count."""
    m = len(s)
    blk = Q.blocks(m, size)
    read = np.flatnonzero(s >= 0)
    k = Q.same_adj(s)
    per = []
    for j in range(int(blk.max()) + 1):
        pos = read[blk[read] == j]
        per.append((pos, multiset_perms(s[pos].tolist())))
    c = 0
    for combo in itertools.product(*[p[1] for p in per]):
        t = s.copy()
        for (pos, _), g in zip(per, combo):
            t[pos] = g
        c += Q.same_adj(t) == k
    return c


def section_c(fh):
    rng = np.random.default_rng(91301)
    bad = 0
    ncase = 0
    for trial in range(60):
        m = int(rng.integers(6, 12))
        ng = int(rng.integers(2, 5))
        s = rng.integers(0, ng, m)
        if rng.random() < 0.5:                     # bias toward runs (aligned-copy-like excess)
            for i in range(1, m):
                if rng.random() < 0.5:
                    s[i] = s[i - 1]
        for i in range(m):
            if rng.random() < 0.12:
                s[i] = -1
        size = Q.BLOCK if trial % 2 == 0 else 4
        nperm_glyph = 1
        blk = Q.blocks(m, size)
        for j in range(int(blk.max()) + 1):
            pos = np.flatnonzero((blk == j) & (s >= 0))
            cnt = Counter(s[pos].tolist())
            nperm_glyph *= math.factorial(len(pos)) // math.prod(math.factorial(v) for v in cnt.values())
        if nperm_glyph > 60000:
            continue
        ncase += 1
        P = X.ParagraphSampler(s, size)
        c_dp = P.count()
        P2 = X.ParagraphSampler(s, size)
        P2.pairs_from = np.full(m + 1, 10 ** 9, dtype=np.int64)   # bound off
        c_nob = P2.count()
        c_bf = brute_count(s, size)
        if not (c_dp == c_nob == c_bf):
            bad += 1
            log(f'   MISMATCH s={s.tolist()} size={size}: DP {c_dp}, DP without bound {c_nob}, brute {c_bf}', fh)
    log(f'C  DP count vs brute force on {ncase} random cases (m 6-11, 2-4 glyphs, runs, unreadable slots, N and N_B4):'
        f' {bad} mismatches', fh)


def enum_perms(s, size):
    m = len(s)
    blk = Q.blocks(m, size)
    read = np.flatnonzero(s >= 0)
    k = Q.same_adj(s)
    by = [read[blk[read] == j] for j in range(int(blk.max()) + 1)]
    out = set()
    for combo in itertools.product(*[itertools.permutations(r) for r in by]):
        idx = np.arange(m)
        for r, p in zip(by, combo):
            if len(p):
                idx[r] = p
        if Q.same_adj(s[idx]) == k:
            out.add(tuple(idx.tolist()))
    return out


def chi2_sf(x, df):
    z = ((x / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    return 0.5 * math.erfc(z / math.sqrt(2))


def section_d(fh):
    cases = [(np.array([0, 0, 0, 0, 1, 2, 3]), Q.BLOCK, 5, 40),
             (np.array([0, 0, 1, 1, 0, 0, 2, 2]), 4, 5, 25),
             (np.array([0, 0, 0, 1, 1, -1, 2, 2]), Q.BLOCK, 5, 30)]
    rng = np.random.default_rng(91302)
    for s, size, n, budget in cases:
        perms = enum_perms(s, size)
        cnt, nfall, outside, calls = Counter(), 0, 0, 0
        target_draws = 40 * len(perms)
        while sum(cnt.values()) < target_draws:
            calls += 1
            idx = X._rejection(s, n, rng, size, budget)
            if idx is None:
                idx = X.ParagraphSampler(s, size).index_draws(n, rng)
                nfall += 1
            for row in idx:
                t = tuple(int(v) for v in row)
                if t not in perms:
                    outside += 1
                cnt[t] += 1
        N = sum(cnt.values())
        exp = N / len(perms)
        x2 = sum((cnt.get(p, 0) - exp) ** 2 / exp for p in perms)
        p = chi2_sf(x2, len(perms) - 1)
        log(f'D  hybrid mixture s={s.tolist()} size={size} n={n} budget={budget}: {calls} calls, {nfall} fell back '
            f'({nfall / calls:.2f}); {N} draws over {len(perms)} permutations; outside {outside}; chi2 {x2:.1f} '
            f'df {len(perms) - 1} p {p:.3f}', fh)


def main():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        t0 = time.time()
        sk = S.skeleton()
        paras = section_a(fh, sk)
        section_b(fh, paras)
        section_c(fh)
        section_d(fh)
        log(f'runtime {time.time() - t0:.0f} s', fh)


if __name__ == '__main__':
    main()
