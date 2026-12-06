# -*- coding: utf-8 -*-
"""PHASE_805: open-vocabulary coinage on Currier B's P skeleton, scored on PHASE_801's five page-level rare-word
statistics with PHASE_804's scoring and band. Reading rule: PLAN.md (written before the runs).

Backbone: PHASE_804's M1 (gen804.Gen), optional per-folio drift (word or MIDDLE family, kappa = 1).
Coinage: at a UN-bucket slot, with prob mu, the backbone's word is replaced by one glyph-unit edit of a source word:
  self      the backbone's own UN draw for the slot
  page(rho) with prob rho a UN token among the previous 5 on the folio (if any), else a uniform UN token from earlier on
            the folio; self if the folio has none yet
Edit: sub/ins/del 1/3 each (del needs >= 2 units), uniform position, new unit ~ B's UN-token unit frequencies; the
result must differ and re-segment into exactly the edited units; up to 50 draws, else no coinage. Class state stays UN.
Stage 1: 36 settings + G0 reference, seeds 804/805. Stage 2: every setting that REPRODUCES, seeds 806/807.
Output: results/gen805.json (interim after each corpus), results/log_gen805.txt
"""
import importlib.util
import json
import re
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
RES = HERE.parents[1] / 'results'
P804 = ROOT / 'phases' / 'PHASE_804_PAGE_DRIFT_GENERATOR'
STATS = ('priv', 'rep', 'loc2', 'near', 'close')
DRIFTS = (('none', None, False), ('word', 1.0, False), ('family', 1.0, True))
MUS = (0.15, 0.3, 0.45)
SOURCES = (('self', 0.0), ('page', 0.0), ('page', 0.2), ('page', 0.5))
SEEDS = (804, 805)
CONFIRM_SEEDS = (806, 807)
NSPLIT = 50
WORKERS = 6
GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')
_G4 = None


def load_g804():
    if 'p805_g804' in sys.modules:
        return sys.modules['p805_g804']
    p = P804 / 'scripts' / 'gen804.py'
    spec = importlib.util.spec_from_file_location('p805_g804', p)
    m = importlib.util.module_from_spec(spec)
    sys.modules['p805_g804'] = m
    spec.loader.exec_module(m)
    return m


def init_worker():
    global _G4
    _G4 = load_g804()
    _G4.init_worker()          # Idle priority; loads PHASE_801 f7 into gen804's module global


def score(task):
    return _G4.score(task)


def coin(src, rng, units, ucum):
    u = GL.findall(src)
    for _ in range(50):
        op = int(rng.integers(3))
        if op == 2:
            if len(u) < 2:
                continue
            i = int(rng.integers(len(u)))
            v = u[:i] + u[i + 1:]
        else:
            a = units[min(int(np.searchsorted(ucum, rng.random(), side='right')), len(units) - 1)]
            if op == 0:
                i = int(rng.integers(len(u)))
                if a == u[i]:
                    continue
                v = u[:i] + [a] + u[i + 1:]
            else:
                i = int(rng.integers(len(u) + 1))
                v = u[:i] + [a] + u[i:]
        s = ''.join(v)
        if s != src and GL.findall(s) == v:
            return s
    return None


def generate(gen, B, folios, rng, units, ucum, btypes, kappa=None, by_family=False, mu=0.0, source='self', rho=0.0):
    """gen804.Gen.generate with lam = 0 plus coinage; identical random draws when mu = 0."""
    emis_cache, gfac = {}, {}

    def emission(f, c):
        key = (f, c)
        if key not in emis_cache:
            types = gen.etypes[c]
            w = gen.ew[c]
            if kappa is not None:
                fac = np.empty(len(types))
                for i, t in enumerate(types):
                    k2 = (f, gen.family[t] if by_family else t)
                    if k2 not in gfac:
                        gfac[k2] = rng.gamma(kappa, 1.0 / kappa)
                    fac[i] = gfac[k2]
                w = w * fac
            emis_cache[key] = (types, np.cumsum(w / w.sum()))
        return gen._draw(emis_cache[key], rng)
    out, prev_f, recent, hist = [], None, [], []
    info = Counter()
    for ln, f in zip(B, folios):
        if f != prev_f:
            prev_f, recent, hist = f, [], []
        new, c = [], None
        for slot in ln:
            if slot is None:
                new.append(None)
                continue
            c = gen._draw(gen.start, rng) if c is None else gen._draw(gen.trans.get(c, gen.start), rng)
            word = emission(f, c)
            info['tokens'] += 1
            if c == -1:
                info['un_slots'] += 1
                if mu > 0 and rng.random() < mu:
                    src, kind = word, 'self'
                    if source == 'page':
                        near_un = [w for w in recent if gen.cls(w) == -1]
                        if rho > 0 and near_un and rng.random() < rho:
                            src, kind = near_un[int(rng.integers(len(near_un)))], 'local'
                        elif hist:
                            src, kind = hist[int(rng.integers(len(hist)))], 'page'
                    cw = coin(src, rng, units, ucum)
                    if cw is None:
                        info['coin_failed'] += 1
                    else:
                        word = cw
                        info['coined'] += 1
                        info['coined_btype'] += cw in btypes
                        info['src_' + kind] += 1
            new.append(word)
            if gen.cls(word) == -1:
                hist.append(word)
            recent = (recent + [word])[-5:]
        out.append(new)
    return out, dict(info)


def settings():
    s = [('G0', None, False, 0.0, 'self', 0.0)]
    for dname, k, fam in DRIFTS:
        for mu in MUS:
            for src, rho in SOURCES:
                lab = f"{dname} mu={mu} " + ('self' if src == 'self' else f'page rho={rho}')
                s.append((lab, k, fam, mu, src, rho))
    return s


def summarise(runs, band, labels):
    summ = {}
    for label in labels:
        rr = [r for r in runs if r['label'] == label]
        if not rr:
            continue
        hv = [x for r in rr for x in r['halves']]
        med = {k: float(np.nanmedian([x[k] for x in hv])) for k in STATS}
        match = {k: band[k][0] <= med[k] <= band[k][1] for k in STATS}
        dist = {k: 0.0 if match[k] else min(abs(med[k] - band[k][0]), abs(med[k] - band[k][1])) /
                (band[k][1] - band[k][0]) for k in STATS}
        summ[label] = {'median': med, 'match': match, 'n_match': sum(match.values()), 'dist_by_stat': dist,
                       'distance': sum(dist.values()), 'reproduces': all(match.values()),
                       'full_mean': {k: float(np.mean([r['full'][k] for r in rr])) for k in STATS},
                       'seeds': sorted(r['seed'] for r in rr)}
    return summ


def line(label, s):
    return (f"{label:26s} half-median " + ' '.join(
        f"{k} {s['median'][k]:.3f}{'*' if s['match'][k] else ' '}" for k in STATS)
        + f" | matches {s['n_match']}/5, distance {s['distance']:.2f}"
        + (' REPRODUCES' if s['reproduces'] else '')
        + ' | full ' + ' '.join(f"{s['full_mean'][k]:.3f}" for k in STATS))


def run_pool(tasks, out, key):
    with Pool(WORKERS, initializer=init_worker) as pool:
        for label, seed, full, halves, dt in pool.imap_unordered(score, tasks):
            out[key].append({'label': label, 'seed': seed, 'full': full, 'halves': halves})
            print(f"{label:26s} s{seed}: full " + ' '.join(f"{k} {full[k]:.3f}" for k in STATS)
                  + f"  ({dt:.0f}s)", flush=True)
            (RES / 'gen805.json').write_text(json.dumps(out), encoding='utf-8')


def main():
    t_start = time.time()
    init_worker()
    RES.mkdir(parents=True, exist_ok=True)
    g4 = _G4
    f7 = g4._F7
    h = f7.load_harness()
    sk = h.load_skeleton()
    B, folios = sk['B'], sk['folio']
    from scripts.voynich import Morphology
    morph = Morphology()
    t2c = {t: int(c) for t, c in json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' /
                                                 'class_token_map.json', encoding='utf-8'))['token_to_class'].items()}
    types = sorted({w for ln in B for w in ln if w is not None})
    btypes = set(types)
    family = {}
    for t in types:
        m = morph.extract(t).middle
        family[t] = m if m else t
    ucount = Counter(u for ln in B for w in ln if w is not None and w not in t2c for u in GL.findall(w))
    units = sorted(ucount)
    up = np.array([ucount[u] for u in units], float)
    ucum = np.cumsum(up / up.sum())
    fol_list = sorted(set(folios))
    srng = np.random.default_rng(804)
    splits = []
    for _ in range(NSPLIT):
        p = list(srng.permutation(fol_list))
        splits.append((p[:len(p) // 2], p[len(p) // 2:]))
    gen = g4.Gen(B, t2c, family, {})
    n_un = sum(1 for ln in B for w in ln if w is not None and w not in t2c)
    log = [f"B skeleton: {len(fol_list)} folios, {sk['n_certain']} certain tokens, {len(types)} types; "
           f"UN tokens {n_un} ({n_un / sk['n_certain']:.3f}); {len(units)} glyph units in UN tokens; "
           f"{len(set(family.values()))} MIDDLE families"]
    print(log[0], flush=True)
    out = {'meta': {'n_folios': len(fol_list), 'n_types': len(types), 'nsplit': NSPLIT, 'seeds': SEEDS,
                    'confirm_seeds': CONFIRM_SEEDS, 'drifts': DRIFTS, 'mus': MUS, 'sources': SOURCES,
                    'un_share_B': n_un / sk['n_certain'], 'units': {u: ucount[u] for u in units}},
           'runs': [], 'confirm': [], 'gen_info': {}}
    tasks = [('B', 804, B, folios, splits)]
    for label, k, fam, mu, src, rho in settings():
        for seed in SEEDS:
            corpus, info = generate(gen, B, folios, np.random.default_rng(seed), units, ucum, btypes,
                                    kappa=k, by_family=fam, mu=mu, source=src, rho=rho)
            out['gen_info'][f'{label} s{seed}'] = info
            tasks.append((label, seed, corpus, folios, splits))
    print(f"stage 1: {len(tasks)} corpora generated ({time.time() - t_start:.0f}s)", flush=True)
    run_pool(tasks, out, 'runs')
    bh = [r for r in out['runs'] if r['label'] == 'B'][0]['halves']
    band = {k: (float(np.percentile([x[k] for x in bh], 2.5)), float(np.percentile([x[k] for x in bh], 97.5)),
                float(np.median([x[k] for x in bh]))) for k in STATS}
    out['B_band'] = band
    labels = [s[0] for s in settings()]
    summ = summarise(out['runs'], band, labels)
    out['summary'] = summ
    # check against PHASE_804
    p804 = json.loads((P804 / 'results' / 'gen804.json').read_text(encoding='utf-8'))
    dband = max(abs(band[k][i] - p804['B_band'][k][i]) for k in STATS for i in range(3))
    dg0 = max(max(abs(summ['G0']['median'][k] - p804['summary']['G0']['median'][k]),
                  abs(summ['G0']['full_mean'][k] - p804['summary']['G0']['full_mean'][k])) for k in STATS)
    out['check_804'] = {'max_abs_diff_band': dband, 'max_abs_diff_G0': dg0,
                        'reproduces_804': bool(dband < 1e-9 and dg0 < 1e-9)}
    (RES / 'gen805.json').write_text(json.dumps(out), encoding='utf-8')
    # stage 2: confirmation of every setting that REPRODUCES
    repro = [s for s in settings() if s[0] != 'G0' and summ[s[0]]['reproduces']]
    ctasks = []
    for label, k, fam, mu, src, rho in repro:
        for seed in CONFIRM_SEEDS:
            corpus, info = generate(gen, B, folios, np.random.default_rng(seed), units, ucum, btypes,
                                    kappa=k, by_family=fam, mu=mu, source=src, rho=rho)
            out['gen_info'][f'{label} s{seed}'] = info
            ctasks.append((label, seed, corpus, folios, splits))
    if ctasks:
        print(f"stage 2: {len(ctasks)} confirmation corpora", flush=True)
        run_pool(ctasks, out, 'confirm')
    csumm = summarise(out['confirm'], band, [s[0] for s in repro])
    out['confirm_summary'] = csumm
    out['confirmed'] = [l for l in csumm if csumm[l]['reproduces']]
    out['unconfirmed'] = [l for l in csumm if not csumm[l]['reproduces']]
    # per mechanism: which (drift, source) combinations reach the band at any mu
    # label = '<drift> mu=<mu> <source>'; mechanism = '<drift> <source>'
    mech = {k: sorted({' '.join(l.split(' ', 2)[::2]) for l in labels if l != 'G0' and summ[l]['match'][k]})
            for k in STATS}
    out['per_mechanism'] = mech
    (RES / 'gen805.json').write_text(json.dumps(out), encoding='utf-8')
    # log
    bf = [r for r in out['runs'] if r['label'] == 'B'][0]['full']
    log.append('B full: ' + ', '.join(f"{k} {bf[k]:.3f}" for k in STATS))
    log.append('B half-sample band (2.5-97.5%; median): ' + ', '.join(
        f"{k} [{band[k][0]:.3f}, {band[k][1]:.3f}; {band[k][2]:.3f}]" for k in STATS))
    log.append(f"check against PHASE_804: band max diff {dband:.2e}, G0 max diff {dg0:.2e} -> "
               f"{'REPRODUCES PHASE_804' if out['check_804']['reproduces_804'] else 'DOES NOT REPRODUCE PHASE_804'}")
    for label in labels:
        s = summ[label]
        gi = [out['gen_info'].get(f'{label} s{sd}', {}) for sd in SEEDS]
        tok = sum(g.get('tokens', 0) for g in gi)
        cn = sum(g.get('coined', 0) for g in gi)
        cb = sum(g.get('coined_btype', 0) for g in gi)
        log.append(line(label, s) + (f" | coined {cn / tok:.3f} of tokens, {cb / cn:.3f} existing B types"
                                     if cn else ''))
    log.append('per mechanism (drift + source reaching the band at any mu): ' + '; '.join(
        f"{k}: {', '.join(v) if v else 'none'}" for k, v in mech.items()))
    best = sorted(((l, s) for l, s in summ.items() if l != 'G0'), key=lambda kv: kv[1]['distance'])[:5]
    log.append('closest settings: ' + '; '.join(
        f"{l} ({s['distance']:.2f}; binding {max(s['dist_by_stat'], key=s['dist_by_stat'].get)})" for l, s in best))
    if repro:
        log.append('confirmation (seeds 806/807):')
        for label in csumm:
            log.append('  ' + line(label, csumm[label]) + (' CONFIRMED' if csumm[label]['reproduces']
                                                           else ' UNCONFIRMED'))
    else:
        log.append('no setting REPRODUCES; no confirmation run')
    log.append(f"runtime {time.time() - t_start:.0f}s")
    print('\n'.join(log), flush=True)
    (RES / 'log_gen805.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
