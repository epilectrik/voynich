#!/usr/bin/env python3
"""PHASE_814 rule check, v2 (after the lean-expert design audit, D1-D14).

No statistic of B's real start-word or last-word order is computed here. Every B-derived world replaces or exchanges
B's interior first words (NOCOPY/BPOS base, GLYPH base) or exchanges B's first words once (B_EXCH). The positive
control reads the authors' generator on PHASE_813's timing members 5000-5039 (not the run's members 0-999).
Seeds [814, 500 + k, m] (plant) and [814, 600 + k, m] (measurement); timing members [814, 700 + e, m]: disjoint from
the run's (814: 10+, 20+, 30+, 99) and the smoke's (8140).

References (R = 1,000; the run's decision references, on other seeds):
  REF_NOCOPY   BPOS base: B's words, interior first words exchanged once within glyph among interior lines
  REF_COPY_C   BPOS + copies on each scored interior lag-1 pair with different first glyphs with probability
               COPY_RATE = (the authors' copier's changed-glyph copies per member) / (B's such pairs) = 117.15 / 435,
               kin to the upper word near a draw from the authors' targets, lexicon: B's word types
Worlds (R = 200), each member read as a pseudo-B against the two references with the run's rule (outside = at most 4
of 1,000 at or beyond; band 5-95%), giving the main-reading rates (operating characteristics, audit D6).

Expected outcomes (written before the first run of this version):
  W_NOCOPY, W_B_EXCH   null-like on KOFF (median excess within +-0.01 of REF_NOCOPY's median); main reading
                       GLYPH-LEVEL or NOT SEPARATED in at least 95%
  W_COPY_C             main reading COPY-LEVEL (with or without the tail note) or NOT SEPARATED in at least 95%;
                       GLYPH-LEVEL at most 5%
  W_COPY_22, W_COPY_40, W_COPY_80 (flat, those copy counts)   KOFF excess ordered 22 < 40 < 80 < COPY_C; the
                       false GLYPH-LEVEL rate falls with the count; no threshold predicted for 22 and 40
  W_COPY_C_START (start-type lexicon)  below W_COPY_C on KOFF (audit D8: about 0.01 lower)
  W_COPY_C_T60 (kin 0.60), W_COPY_C_NEAR (largest kin)  T60 < COPY_C < NEAR on KOFF
  W_GLYPH              null-like on its own terms; centred about 0.005-0.01 above REF_NOCOPY (audit D3/D4: edge
                       structure)
  W_COPY_CELLRATE      between W_COPY_40 and W_COPY_C (about 80 copies)
  PC_ts_align100       the authors' own copies, own vocabulary: KOFF median z at least +2 (positive control)
  PC_ts_page           the released default: KOFF median z within +-0.5 (matching control)
GATES (pre-registered; all must pass or the phase stops and nothing is run on B):
  G1  REF_COPY_C's 5% quantile of KOFF excess lies above REF_NOCOPY's 95% quantile;
  G2  W_NOCOPY: the copy-type readings (COPY-LEVEL with or without its tail note, BETWEEN, ABOVE COPY) together at
      most 5%; W_COPY_C: GLYPH-LEVEL (with or without its tail note) and UNLIKE together at most 5%;
  G3  PC_ts_align100: median KOFF z at least +2.
Writes results/cal814.json and results/cal814_log.txt (v1's outputs are kept as results/audit/cal814_v1*).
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
import run814 as RUN  # noqa: E402  (labels and the main reading only; importing it runs nothing)

PHD = HERE.parent
OUT = PHD / 'results'
WORKERS = 4
R_REF, R_W = 1000, 200
_G = {}


def flat(rate_key, **kw):
    return {'base': 'BPOS', 'copies': 'flat', 'rate': rate_key, 'target': 'auth', 'lexicon': 'types', **kw}


WORLDS = [  # (name, spec or special, R)
    ('REF_NOCOPY', L.PLANT_SPECS['NOCOPY'], R_REF),
    ('REF_COPY_C', L.PLANT_SPECS['COPY_C'], R_REF),
    ('W_NOCOPY', L.PLANT_SPECS['NOCOPY'], R_W),
    ('W_B_EXCH', 'B_EXCH', R_W),
    ('W_COPY_C', L.PLANT_SPECS['COPY_C'], R_W),
    ('W_COPY_22', flat('N22'), R_W),
    ('W_COPY_40', flat('N40'), R_W),
    ('W_COPY_80', flat('N80'), R_W),
    ('W_COPY_C_START', L.PLANT_SPECS['COPY_C_START'], R_W),
    ('W_COPY_C_T60', flat('COPY_RATE', target=0.60), R_W),
    ('W_COPY_C_NEAR', flat('COPY_RATE', target='near'), R_W),
    ('W_GLYPH', L.PLANT_SPECS['GLYPH'], R_W),
    ('W_COPY_CELLRATE', L.PLANT_SPECS['COPY_CELLRATE'], R_W),
    ('PC_ts_align100', 'TIMING', 40),
    ('PC_ts_page', 'TIMING', 40),
]


def init(targets, copy_rate, b_off):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    sk = L.S.skeleton()
    merged = L.S.merged_flags(sk)
    pB = L.S.paragraphs(sk, sk['lines'], merged)
    _G.update(sk=sk, merged=merged, pB=pB, lex=L.lexicon(pB), rates=L.link_rates(L.b_cells()), targets=targets,
              copy_rate=copy_rate, b_off=b_off)


def one(task):
    k, m, extra = task
    name, spec, _ = WORLDS[k]
    t0 = time.time()
    nc, ck = 0, float('nan')
    if spec == 'B_EXCH':
        paras = L.exchange_once(_G['pB'], np.random.default_rng([814, 500 + k, m]), positions=(0,))
    elif spec == 'TIMING':
        gen = extra
        paras = L.member_paragraphs(_G['sk'], _G['merged'], gen)
        ck, _ = L.aligned_copy_kin(_G['sk'], _G['merged'], gen)
    else:
        spec = dict(spec)
        if isinstance(spec.get('rate'), str) and spec['rate'].startswith('N'):
            spec['rate'] = int(spec['rate'][1:]) / _G['b_off']
        paras, nc = L.make_plant(_G['pB'], spec, np.random.default_rng([814, 500 + k, m]), _G['lex'], _G['rates'],
                                 _G['targets'], _G['copy_rate'])
    rs = np.random.default_rng([814, 700 + k, m]) if spec == 'TIMING' else np.random.default_rng([814, 600 + k, m])
    r = L.measure(paras, rs, L.NPERM)
    return {'k': k, 'world': name, 'm': m, 'copies': nc, 'aligned_copy_kin': ck, 'sec': time.time() - t0,
            **{s: {x: r[s][x] for x in ('obs', 'null_mean', 'null_sd', 'z', 'excess', 'p_two_sided')} for s in L.STATS},
            'meta': r['meta']}


def timing_members(name, members=L.TARGET_MEMBERS):
    want = {L.T.gen_seed(L.ENSEMBLES.index(name), m) for m in members}
    out = []
    with open(L.GEN813 / f'timing_run813_{name}.jsonl', encoding='utf-8') as f:
        for raw in f:
            x = json.loads(raw)
            if x['seed'] in want and 'error' not in x:
                out.append(x)
    return out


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
    pB = L.S.paragraphs(sk, sk['lines'], merged)
    targets = L.author_kin_targets(sk, merged)
    count, _, nmem = L.copier_copy_count(sk, merged)
    b_off = int(sum(len(b['pairs'][(1, 'off')][0]) for b in L.blocks(pB)))
    copy_rate = count / b_off
    log(f'design inputs: targets n {len(targets)} mean {targets.mean():.3f}; copier copies per member {count:.2f} '
        f'({nmem} members); B pairs {b_off}; COPY_RATE {copy_rate:.5f}')
    tasks = []
    for k, (name, spec, n) in enumerate(WORLDS):
        if spec == 'TIMING':
            tasks += [(k, m, g) for m, g in enumerate(timing_members(name[3:]))]
        else:
            tasks += [(k, m, None) for m in range(n)]
    rows = []
    with mp.Pool(WORKERS, initializer=init, initargs=(targets, copy_rate, b_off), maxtasksperchild=200) as pool:
        for r in pool.imap_unordered(one, tasks, chunksize=4):
            rows.append(r)
    rows.sort(key=lambda r: (r['k'], r['m']))
    res = {'design_inputs': {'copier_copies_per_member': count, 'B_scored_lag1_off_pairs': b_off,
                             'COPY_RATE': copy_rate, 'targets_mean': float(targets.mean())},
           'summary': {}, 'operating_characteristics': {}}
    ref = {n: [r for r in rows if r['world'] == n] for n in ('REF_NOCOPY', 'REF_COPY_C')}
    for k, (name, _, _) in enumerate(WORLDS):
        mine = [r for r in rows if r['k'] == k]
        sm = {}
        for s in L.STATS:
            ex = np.array([r[s]['excess'] for r in mine], dtype=float)
            z = np.array([r[s]['z'] for r in mine], dtype=float)
            ok = np.isfinite(ex)
            sm[s] = {'n': int(ok.sum()), 'excess_q05': float(np.quantile(ex[ok], 0.05)),
                     'excess_median': float(np.median(ex[ok])), 'excess_q95': float(np.quantile(ex[ok], 0.95)),
                     'z_median': float(np.median(z[ok]))}
        sm['copies_median'] = float(np.median([r['copies'] for r in mine]))
        ck = [r['aligned_copy_kin'] for r in mine if np.isfinite(r['aligned_copy_kin'])]
        sm['aligned_copy_kin_mean'] = float(np.mean(ck)) if ck else None
        res['summary'][name] = sm
        x = sm['KOFF']
        log(f'== {name}: n {x["n"]}, copies median {sm["copies_median"]:.0f}'
            + (f', aligned copy kin {sm["aligned_copy_kin_mean"]:.3f}' if ck else '')
            + f' | KOFF excess median {x["excess_median"]:+.4f} [q05 {x["excess_q05"]:+.4f}, q95 {x["excess_q95"]:+.4f}]'
              f' z median {x["z_median"]:+.2f} | K1OFF z median {sm["K1OFF"]["z_median"]:+.2f}')
        if name.startswith('REF'):
            continue
        cnt = {}
        for r in mine:                                   # pseudo-B against the two references (the run's rule)
            if not np.isfinite(r['KOFF']['excess']):
                cnt['bad'] = cnt.get('bad', 0) + 1
                continue
            lab = {}
            for rn, key in (('REF_COPY_C', 'c'), ('REF_NOCOPY', 'n')):
                others = [x['KOFF']['excess'] for x in ref[rn] if x is not r]
                lab[key] = RUN.label1(L.S.place(r['KOFF']['excess'], others), 0, len(others))
            rd = RUN.main_reading(lab['c'], lab['n'])
            cnt[rd] = cnt.get(rd, 0) + 1
        tot = sum(cnt.values())
        oc = {kk: v / tot for kk, v in sorted(cnt.items())}
        res['operating_characteristics'][name] = oc
        log('   readings: ' + '; '.join(f'{kk} {v:.3f}' for kk, v in oc.items()))
    rn, rc = res['summary']['REF_NOCOPY']['KOFF'], res['summary']['REF_COPY_C']['KOFF']
    g1 = rc['excess_q05'] > rn['excess_q95']
    copyish = ('COPY-LEVEL', 'COPY-LEVEL (B in the copy lower tail)', 'BETWEEN', 'ABOVE COPY')
    glyphish = ('GLYPH-LEVEL', 'GLYPH-LEVEL (B in the no-copy upper tail)', 'UNLIKE')
    f_copy = sum(res['operating_characteristics']['W_NOCOPY'].get(x, 0) for x in copyish)
    f_glyph = sum(res['operating_characteristics']['W_COPY_C'].get(x, 0) for x in glyphish)
    g2 = f_copy <= 0.05 and f_glyph <= 0.05
    g3 = res['summary']['PC_ts_align100']['KOFF']['z_median'] >= 2
    res['gates'] = {'G1': {'REF_COPY_C_q05': rc['excess_q05'], 'REF_NOCOPY_q95': rn['excess_q95'], 'passes': bool(g1)},
                    'G2': {'W_NOCOPY_copy_type_rate': f_copy, 'W_COPY_C_glyph_type_rate': f_glyph, 'passes': bool(g2)},
                    'G3': {'PC_ts_align100_KOFF_z_median': res['summary']['PC_ts_align100']['KOFF']['z_median'],
                           'passes': bool(g3)},
                    'all_pass': bool(g1 and g2 and g3)}
    log(f'GATE G1: REF_COPY_C q05 {rc["excess_q05"]:+.4f} vs REF_NOCOPY q95 {rn["excess_q95"]:+.4f} -> {"passes" if g1 else "FAILS"}')
    log(f'GATE G2: W_NOCOPY copy-type readings {f_copy:.3f}; W_COPY_C glyph-type readings {f_glyph:.3f} -> '
        f'{"passes" if g2 else "FAILS"}')
    log(f'GATE G3: PC_ts_align100 KOFF z median {res["summary"]["PC_ts_align100"]["KOFF"]["z_median"]:+.2f} -> '
        f'{"passes" if g3 else "FAILS"}')
    log(f'ALL GATES {"PASS" if res["gates"]["all_pass"] else "DO NOT PASS: the phase stops here"}; runtime {time.time() - t0:.0f} s')
    (OUT / 'cal814.json').write_text(json.dumps({**res, 'rows': rows}, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
