#!/usr/bin/env python3
"""PHASE_817 S0 size gate and strata choice (PRE_REGISTRATION v2 §2, §5; design audit D3, D4, P1, P2). Synthetic tokens
only, laid into B's skeleton (certain-slot mask, line lengths, page and paragraph layout; no B token is used).

Generators (the design audit's E4 mixture, `results/audit/checks/synth_null.py`, copied with attribution):
  iid       Zipf(1.05) over 3,000 types
  slot      50% from a 50-type vocabulary per exact slot 0-10 plus the last slot
  edge      60% of first and last tokens from a 30-type vocabulary each
  palette   50% from a 40-type palette per paragraph
  lenvocab  50% from a 60-type vocabulary per own line-length bin (<= 7, 8-9, 10-11, >= 12)
  palslot   35% palette plus 35% slot
  keyLL     a running key (P 24, paragraph restart, a random 26-class hash per table, English letter frequencies) on a
            share LL/100 of the certain tokens (power draws for the strata choice)
Steps (fixed before any run):
  1. Size: N_SIZE draws per generator (6 generators), R_SIZE replicates, scored under both strata (page x class,
     paragraph x class). Per strata: pooled rates of p <= 0.05, 0.01, 0.0025 per arm, and the T distribution.
  2. Power: N_POW draws of key20, key30, key40, R_SIZE, both strata: detections at p <= 0.0025 (UP).
  3. Strata choice: a strata passes size if, pooled over generators and arms, p <= 0.05 in <= 7.5% and p <= 0.01 in
     <= 2.5% of arm-runs. Among passing strata, the one with more UP detections in step 2; a tie goes to paragraph x
     class (it keeps more of the skeleton's length coupling). If neither passes, the phase stops for a redesign.
  4. tau_T per arm (chosen strata) = max(99.75th percentile of T over the size draws, Gaussian Bonferroni z*: 3.81 UP,
     4.09 UF).
Writes results/size817.json and results/size817_log.txt.
"""
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1] / 'PHASE_816_POSITION_KEYED_CARRIER' / 'scripts'))
OUT = HERE.parent / 'results'
WORKERS = 4
GENS = ('iid', 'slot', 'edge', 'palette', 'lenvocab', 'palslot')
KEYS = {'key20': 0.20, 'key30': 0.30, 'key40': 0.40}
N_SIZE, N_POW, R_SIZE = 350, 20, 400
STRATA = ('page', 'paragraph')
ZSTAR = {'UP': 3.81, 'UF': 4.09}
V = 3000
ZW = 1.0 / np.arange(1, V + 1) ** 1.05
ZW /= ZW.sum()
LF = np.array([8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, .15, .77, 4.0, 2.4, 6.7, 7.5, 1.9, .095, 6.0, 6.3, 9.1,
               2.8, .98, 2.4, .15, 2.0, .074])
LF /= LF.sum()
_S = {}


def _setup():
    if 'mask' in _S:
        return
    import gen816 as GN
    import rk817 as RK
    sk = GN.b_skeleton()
    groups = GN.ef_groups(sk)
    mask = [[w is not None for w in ln] for ln in sk['lines']]
    pg, par, cls = RK.layout(mask, groups)
    counter, n = [], 0
    for i, m in enumerate(mask):
        if i == 0 or par[i] != par[i - 1]:
            n = 0
        counter.append([n + p for p in range(len(m))])
        n += len(m)
    _S.update(mask=mask, groups=groups, par=par, counter=counter)


def _place(p, L):
    return 11 if p == L - 1 and p > 0 else min(p, 10)


def gen(kind, rng):
    _setup()
    mask, par, counter = _S['mask'], _S['par'], _S['counter']
    q = 0.5
    sub_slot = {c: rng.choice(V, size=50, replace=False, p=ZW) for c in range(12)}
    sub_len = {b: rng.choice(V, size=60, replace=False, p=ZW) for b in range(4)}
    pal, khash = {}, {}
    lines = []
    for i, m in enumerate(mask):
        L = len(m)
        lb = 0 if L <= 7 else (1 if L <= 9 else (2 if L <= 11 else 3))
        if par[i] not in pal:
            pal[par[i]] = rng.choice(V, size=40, replace=False, p=ZW)
        cur = []
        for p, ok in enumerate(m):
            if not ok:
                cur.append(None)
                continue
            t = None
            r = rng.random()
            if kind == 'slot' and r < q:
                t = sub_slot[_place(p, L)][min(int(rng.zipf(1.3)) - 1, 49)]
            elif kind == 'edge' and r < 0.6 and (p == 0 or p == L - 1):
                t = sub_slot[_place(p, L)][min(int(rng.zipf(1.3)) - 1, 29)]
            elif kind == 'lenvocab' and r < q:
                t = sub_len[lb][min(int(rng.zipf(1.3)) - 1, 59)]
            elif kind == 'palette' and r < q:
                t = pal[par[i]][min(int(rng.zipf(1.3)) - 1, 39)]
            elif kind in KEYS and r < KEYS[kind]:
                u = int(rng.choice(26, p=LF))
                c = counter[i][p] % 24
                if c not in khash:
                    khash[c] = rng.integers(0, 26, size=V)
                cand = np.flatnonzero(khash[c] == u)
                w = ZW[cand]
                t = int(cand[int(rng.choice(cand.shape[0], p=w / w.sum()))])
            elif kind == 'palslot':
                if r < 0.35:
                    t = pal[par[i]][min(int(rng.zipf(1.3)) - 1, 39)]
                elif r < 0.7:
                    t = sub_slot[_place(p, L)][min(int(rng.zipf(1.3)) - 1, 49)]
            if t is None:
                t = int(rng.choice(V, p=ZW))
            cur.append(f'w{t}')
        lines.append(cur)
    return lines


def one(job):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    import rk817 as RK
    kind, d = job
    _setup()
    rng = np.random.default_rng(817_000 + 10_000 * (list(GENS) + list(KEYS)).index(kind) + d)
    B = RK.build(gen(kind, rng), _S['groups'])
    out = {}
    for st in STRATA:
        r = RK.score(B, R=R_SIZE, seed=d + 1, strata=st)
        out[st] = {a: {'p': v['p'], 'T': v['T'], 'P_hat': v['P_hat']} for a, v in r.items()}
    return kind, d, out


def _atomic(path, text):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(text, encoding='utf-8')
    os.replace(tmp, path)


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / 'size817.json').exists():
        raise SystemExit('size817.json exists: S0 is complete (move it aside to rerun)')
    part = OUT / 'size817_rows.partial.json'
    fh = open(OUT / 'size817_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    t0 = time.time()
    jobs = [(g, d) for d in range(N_SIZE) for g in GENS] + [(k, d) for d in range(N_POW) for k in KEYS]
    log(f'S0 / strata choice: {len(jobs)} draws (size {N_SIZE} x {len(GENS)}, power {N_POW} x {len(KEYS)}), R {R_SIZE}')
    rows = []
    with mp.Pool(WORKERS, maxtasksperchild=50) as pool:
        for j, (kind, d, out) in enumerate(pool.imap_unordered(one, jobs, chunksize=4)):
            rows.append({'kind': kind, 'draw': d, **out})
            if (j + 1) % 200 == 0:
                log(f'{j + 1}/{len(jobs)} draws, {time.time() - t0:.0f} s')
                _atomic(part, json.dumps(rows))
    res = {'N_SIZE': N_SIZE, 'N_POW': N_POW, 'R': R_SIZE, 'size': {}, 'power': {}}
    for st in STRATA:
        sz = [r for r in rows if r['kind'] in GENS]
        ps = np.array([[r[st][a]['p'] for a in ('UP', 'UF')] for r in sz])
        rate = {lv: float((ps <= lv).mean()) for lv in (0.05, 0.01, 0.0025)}
        per = {g: {a: {lv: float(np.mean([r[st][a]['p'] <= lv for r in sz if r['kind'] == g])) for lv in (0.05, 0.01)}
                   for a in ('UP', 'UF')} for g in GENS}
        T = {a: np.array([r[st][a]['T'] for r in sz]) for a in ('UP', 'UF')}
        q9975 = {a: float(np.quantile(T[a], 0.9975)) for a in T}
        passes = rate[0.05] <= 0.075 and rate[0.01] <= 0.025
        pw = [r for r in rows if r['kind'] in KEYS]
        det = {k: int(sum(r[st]['UP']['p'] <= 0.0025 for r in pw if r['kind'] == k)) for k in KEYS}
        res['size'][st] = {'pooled_rates': rate, 'per_generator': per, 'T_q9975': q9975, 'passes': passes,
                           'n_arm_runs': int(ps.size)}
        res['power'][st] = {'UP_detections_p_le_0.0025': det, 'total': int(sum(det.values())), 'n_per_key': N_POW}
        log(f'{st}: pooled p<=.05 {rate[0.05]:.4f} p<=.01 {rate[0.01]:.4f} p<=.0025 {rate[0.0025]:.4f} '
            f'({ps.size} arm-runs) -> size {"PASS" if passes else "FAIL"}; T 99.75th pct {q9975}; power UP {det}')
        for g in GENS:
            log(f'   {st} {g}: {per[g]}')
    ok = [st for st in STRATA if res['size'][st]['passes']]
    if not ok:
        res['strata'] = None
        log('neither strata passes size: STOP for a redesign')
    else:
        best = max(res['power'][st]['total'] for st in ok)
        cand = [st for st in ok if res['power'][st]['total'] == best]
        res['strata'] = 'paragraph' if 'paragraph' in cand else cand[0]
        st = res['strata']
        res['tau_T'] = {a: max(res['size'][st]['T_q9975'][a], ZSTAR[a]) for a in ('UP', 'UF')}
        log(f'chosen strata: {st}; tau_T {res["tau_T"]}')
    res['runtime_s'] = time.time() - t0
    _atomic(OUT / 'size817_rows.json', json.dumps(rows))
    _atomic(OUT / 'size817.json', json.dumps(res, indent=1, default=float))
    if part.exists():
        part.unlink()
    log(f'runtime {res["runtime_s"]:.0f} s')


if __name__ == '__main__':
    main()
