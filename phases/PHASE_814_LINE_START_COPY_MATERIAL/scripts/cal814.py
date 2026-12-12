#!/usr/bin/env python3
"""PHASE_814 rule check: does KOFF (and its companions) behave as the design needs on plants built from B?

No statistic of B's real start-word order is computed here. Every plant either replaces all scoreable first words
of the scored paragraphs' lines 2..n (GLYPH and the COPY family) or exchanges B's first words once under X (B_EXCH,
one null draw). R = 200 per plant, seeds [814, 50 + k, m] (plant) and [814, 60 + k, m] (measurement), disjoint from
the run's.

Expected outcomes (written before the first run of this script):
  B_EXCH   null-like: median KOFF z within +-0.3; about 1% of members with two-sided p <= 0.01 (at most 3% at R 200).
  GLYPH    null-like on the same terms (start words are random given their glyph).
  COPY_L   KOFF excess positive in every member; median z above +3.
  COPY_LT  KOFF excess positive; median z above +2.5; below COPY_L's median (copies less close on average).
  COPY_LT_HALF (COPY_LT at half the link rate): between GLYPH and COPY_LT.
  COPY_T80, COPY_T60 (copies at a fixed kin of 0.80 / 0.60): ordered COPY_L > COPY_T80 > COPY_T60 > GLYPH on the
           median excess; no threshold predicted for COPY_T60.
  POWER GATE (pre-registered; decides whether the phase proceeds): COPY_LT's 5% quantile of KOFF excess lies above
           GLYPH's 95% quantile. If not, the phase stops at this stage and nothing is run on B.
  K1OFF behaves like KOFF with larger z; KALL is diluted by the same-start pairs; K1DIAG is not predicted.
Writes results/cal814.json and results/cal814_log.txt.
"""
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lsq814 as L  # noqa: E402

PHD = HERE.parent
OUT = PHD / 'results'
R = 200
KINDS = ('B_EXCH', 'GLYPH', 'COPY_L', 'COPY_LT', 'COPY_LT_HALF', 'COPY_T80', 'COPY_T60')
WORKERS = 4
_G = {}


def init(targets):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    sk = L.S.skeleton()
    merged = L.S.merged_flags(sk)
    pB = L.S.paragraphs(sk, sk['lines'], merged)
    _G.update(pB=pB, lex=L.lexicon(pB), rates=L.link_rates(L.b_cells()), targets=targets)


def b_exch(pB, rng):
    """B with its scoreable body first words exchanged once under X (one null draw)."""
    paras = [{**p, 'lines': [list(ws) for ws in p['lines']]} for p in pB]
    for sp in L.scored_paragraphs(paras):
        body = sp['body']
        sel = [i for i, ws in enumerate(body) if ws and L.scoreable(ws[0])]
        cls = {}
        for i in sel:
            cls.setdefault(L.u1(body[i][0]), []).append(i)
        for idx in cls.values():
            ws = [body[i][0] for i in idx]
            for i, j in zip(idx, rng.permutation(len(idx))):
                body[i][0] = ws[j]
    return paras


def one(task):
    k, m = task
    kind = KINDS[k]
    rp = np.random.default_rng([814, 50 + k, m])
    t0 = time.time()
    if kind == 'B_EXCH':
        paras, nc = b_exch(_G['pB'], rp), 0
    else:
        base = 'COPY_LT' if kind == 'COPY_LT_HALF' else kind
        paras, nc = L.plant(_G['pB'], base, rp, _G['lex'], _G['rates'], _G['targets'],
                            rate_scale=0.5 if kind == 'COPY_LT_HALF' else 1.0)
    r = L.measure(paras, np.random.default_rng([814, 60 + k, m]), L.NPERM)
    return {'k': k, 'm': m, 'copies': nc, 'sec': time.time() - t0,
            **{s: {x: r[s][x] for x in ('obs', 'null_mean', 'null_sd', 'z', 'excess', 'p_two_sided')} for s in L.STATS},
            'meta': r['meta']}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / 'cal814_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    t0 = time.time()
    sk = L.S.skeleton()
    merged = L.S.merged_flags(sk)
    targets = L.author_kin_targets(sk, merged)
    log(f'authors\' copy-kin targets: n {len(targets)}, mean {targets.mean():.3f}, median {np.median(targets):.3f}')
    tasks = [(k, m) for k in range(len(KINDS)) for m in range(R)]
    rows = []
    with mp.Pool(WORKERS, initializer=init, initargs=(targets,), maxtasksperchild=100) as pool:
        for r in pool.imap_unordered(one, tasks, chunksize=4):
            rows.append(r)
    res = {'R': R, 'kinds': KINDS, 'summary': {}}
    for k, kind in enumerate(KINDS):
        mine = sorted([r for r in rows if r['k'] == k], key=lambda r: r['m'])
        sm = {}
        for s in L.STATS:
            ex = np.array([r[s]['excess'] for r in mine], dtype=float)
            z = np.array([r[s]['z'] for r in mine], dtype=float)
            p = np.array([r[s]['p_two_sided'] for r in mine], dtype=float)
            ok = np.isfinite(ex)
            sm[s] = {'n': int(ok.sum()), 'excess_q05': float(np.quantile(ex[ok], 0.05)),
                     'excess_median': float(np.median(ex[ok])), 'excess_q95': float(np.quantile(ex[ok], 0.95)),
                     'z_median': float(np.median(z[ok])), 'share_p2_le_001': float(np.mean(p[ok] <= 0.01))}
        sm['copies_median'] = float(np.median([r['copies'] for r in mine]))
        sm['sec_median'] = float(np.median([r['sec'] for r in mine]))
        res['summary'][kind] = sm
        log(f'== {kind}: copies median {sm["copies_median"]:.0f}; sec median {sm["sec_median"]:.2f}')
        for s in L.STATS:
            x = sm[s]
            log(f'   {s:6s} excess median {x["excess_median"]:+.4f} [q05 {x["excess_q05"]:+.4f}, q95 {x["excess_q95"]:+.4f}]'
                f' | z median {x["z_median"]:+.2f} | share p2<=0.01 {x["share_p2_le_001"]:.3f} (n {x["n"]})')
    g, c = res['summary']['GLYPH']['KOFF'], res['summary']['COPY_LT']['KOFF']
    gate = c['excess_q05'] > g['excess_q95']
    res['power_gate'] = {'COPY_LT_q05': c['excess_q05'], 'GLYPH_q95': g['excess_q95'], 'passes': bool(gate)}
    log(f'POWER GATE: COPY_LT q05 {c["excess_q05"]:+.4f} vs GLYPH q95 {g["excess_q95"]:+.4f} -> '
        f'{"PASSES" if gate else "FAILS: the phase stops here"}')
    log(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'cal814.json').write_text(json.dumps({**res, 'rows': rows}, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
