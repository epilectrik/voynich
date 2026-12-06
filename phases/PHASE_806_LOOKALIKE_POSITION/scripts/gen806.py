# -*- coding: utf-8 -*-
"""PHASE_806 Part B: held-out test of a mixed-source coinage model. Reading rule: PLAN.md.

Generators on B's P skeleton (PHASE_805 gen805 machinery; PHASE_804 M1 backbone), seeds 804/805:
  references  G0; G2 kappa=0.25 (family drift); PHASE_805 word/family kappa=1, mu=0.3, page source rho=0
  mixed       word/family kappa=1, mu=0.3; each coinage's source is a uniform earlier UN token on the folio with prob pi,
              otherwise the backbone's own draw; pi in {0.15, 0.25, 0.35}
Scores: the five PHASE_801 statistics via gen804.score (B's half-sample band, REPRODUCES rule) and the held-out
near_FRONT / near_BACK (pos806, exact) on the same 100 half-samples. PASSES HELD-OUT: both medians inside B's bands.
Confirmation (seeds 806/807) for every mixed setting that REPRODUCES.
Output: results/gen806.json (interim), results/log_gen806.txt
"""
import importlib.util
import json
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
RES = HERE.parents[1] / 'results'
P805 = ROOT / 'phases' / 'PHASE_805_OPEN_VOCABULARY_COINAGE' / 'scripts' / 'gen805.py'
FIVE = ('priv', 'rep', 'loc2', 'near', 'close')
HELD = ('FRONT', 'BACK')
ALL7 = FIVE + HELD
PIS = (0.15, 0.25, 0.35)
SEEDS = (804, 805)
CONFIRM_SEEDS = (806, 807)
NSPLIT = 50
WORKERS = 6
_G5 = None
_POS = None


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def init_worker():
    global _G5, _POS
    _G5 = _load('p806_g805', P805)
    _G5.init_worker()                                  # Idle priority; gen804 + PHASE_801 f7
    _POS = _load('p806_pos', HERE.parent / 'pos806.py')


def task(t):
    """(label, seed, lines, folios, splits) -> five statistics (gen804.score) + held-out, full and per half."""
    label, seed, lines, folios, splits = t
    t0 = time.time()
    _, _, full, halves, _ = _G5.score(t)
    g4 = sys.modules['p805_g804']
    pages = g4._F7.by_folio(lines, folios)              # sorted folio order
    fidx = {f: i for i, f in enumerate(sorted(set(folios)))}
    assert len(pages) == len(fidx), 'a folio without certain tokens would shift the page index'
    la = _POS.LookAlikes(pages, _POS.glyph_units)
    cls = ('all',) + HELD
    nf, _ = la.near(None, cls)
    full.update({'FRONT': nf['FRONT'], 'BACK': nf['BACK'], 'near_exact': nf['all']})
    k = 0
    for a, b in splits:
        for half in (a, b):
            m = 0
            for f in half:
                m |= 1 << fidx[f]
            nh, _ = la.near(m, cls)
            halves[k].update({'FRONT': nh['FRONT'], 'BACK': nh['BACK'], 'near_exact': nh['all']})
            k += 1
    return label, seed, full, halves, time.time() - t0


def generate_mix(gen, B, folios, rng, units, ucum, btypes, kappa=None, by_family=False, mu=0.0, pi=1.0):
    """gen805.generate with source='page', rho=0, plus the source mix pi (no extra draw when pi >= 1)."""
    coin = sys.modules['p806_g805'].coin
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
            if c == -1 and mu > 0 and rng.random() < mu:
                src, kind = word, 'self'
                if pi >= 1 or (pi > 0 and rng.random() < pi):
                    if hist:
                        src, kind = hist[int(rng.integers(len(hist)))], 'page'
                cw = coin(src, rng, units, ucum)
                if cw is not None:
                    word = cw
                    info['coined'] += 1
                    info['src_' + kind] += 1
            new.append(word)
            if gen.cls(word) == -1:
                hist.append(word)
            recent = (recent + [word])[-5:]
        out.append(new)
    return out, dict(info)


def settings():
    s = [('G0', None, False, 0.0, 1.0, 'ref'), ('G2 k=0.25', 0.25, True, 0.0, 1.0, 'ref'),
         ('word mu=0.3 page (805)', 1.0, False, 0.3, 1.0, 'ref'),
         ('family mu=0.3 page (805)', 1.0, True, 0.3, 1.0, 'ref')]
    for dname, fam in (('word', False), ('family', True)):
        for pi in PIS:
            s.append((f'{dname} mu=0.3 mix pi={pi}', 1.0, fam, 0.3, pi, 'mixed'))
    return s


def band_of(halves):
    return {k: (float(np.nanpercentile([x[k] for x in halves], 2.5)),
                float(np.nanpercentile([x[k] for x in halves], 97.5)),
                float(np.nanmedian([x[k] for x in halves]))) for k in ALL7 + ('near_exact',)}


def summarise(runs, band, labels):
    summ = {}
    for label in labels:
        rr = [r for r in runs if r['label'] == label]
        if not rr:
            continue
        hv = [x for r in rr for x in r['halves']]
        med = {k: float(np.nanmedian([x[k] for x in hv])) for k in ALL7 + ('near_exact',)}
        match = {k: band[k][0] <= med[k] <= band[k][1] for k in ALL7}
        dist = {k: 0.0 if match[k] else min(abs(med[k] - band[k][0]), abs(med[k] - band[k][1])) /
                (band[k][1] - band[k][0]) for k in ALL7}
        summ[label] = {'median': med, 'match': match, 'n_match5': sum(match[k] for k in FIVE),
                       'distance5': sum(dist[k] for k in FIVE), 'dist': dist,
                       'reproduces': all(match[k] for k in FIVE), 'held_out': all(match[k] for k in HELD),
                       'full_mean': {k: float(np.mean([r['full'][k] for r in rr])) for k in ALL7 + ('near_exact',)},
                       'seeds': sorted(r['seed'] for r in rr)}
    return summ


def line(label, s):
    return (f"{label:26s} " + ' '.join(f"{k} {s['median'][k]:.3f}{'*' if s['match'][k] else ' '}" for k in ALL7)
            + f" | five {s['n_match5']}/5 (dist {s['distance5']:.2f})" + (' REPRODUCES' if s['reproduces'] else '')
            + (' PASSES HELD-OUT' if s['held_out'] else ' fails held-out')
            + f" | Q {s['median']['BACK'] / s['median']['FRONT']:.2f}")


def run_pool(tasks, out, key):
    with Pool(WORKERS, initializer=init_worker) as pool:
        for label, seed, full, halves, dt in pool.imap_unordered(task, tasks):
            out[key].append({'label': label, 'seed': seed, 'full': full, 'halves': halves})
            print(f"{label:26s} s{seed}: full " + ' '.join(f"{k} {full[k]:.3f}" for k in ALL7)
                  + f"  ({dt:.0f}s)", flush=True)
            (RES / 'gen806.json').write_text(json.dumps(out), encoding='utf-8')


def main():
    t_start = time.time()
    init_worker()
    RES.mkdir(parents=True, exist_ok=True)
    g5 = _G5
    g4 = sys.modules['p805_g804']
    f7 = g4._F7
    sk = f7.load_harness().load_skeleton()
    B, folios = sk['B'], sk['folio']
    from scripts.voynich import Morphology
    morph = Morphology()
    t2c = {t: int(c) for t, c in json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' /
                                                 'class_token_map.json', encoding='utf-8'))['token_to_class'].items()}
    types = sorted({w for ln in B for w in ln if w is not None})
    btypes = set(types)
    family = {t: (morph.extract(t).middle or t) for t in types}
    ucount = Counter(u for ln in B for w in ln if w is not None and w not in t2c for u in g5.GL.findall(w))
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
    # check: pi = 1 reproduces PHASE_805's page rho=0 corpus token for token
    a, _ = g5.generate(gen, B, folios, np.random.default_rng(804), units, ucum, btypes, kappa=1.0, by_family=False,
                       mu=0.3, source='page', rho=0.0)
    b, _ = generate_mix(gen, B, folios, np.random.default_rng(804), units, ucum, btypes, kappa=1.0,
                        by_family=False, mu=0.3, pi=1.0)
    same805 = a == b
    print(f"check: pi=1 reproduces PHASE_805 word mu=0.3 page rho=0 (seed 804) token for token: {same805}",
          flush=True)
    out = {'meta': {'pis': PIS, 'seeds': SEEDS, 'confirm_seeds': CONFIRM_SEEDS, 'nsplit': NSPLIT},
           'check_pi1_reproduces_805': same805, 'runs': [], 'confirm': [], 'gen_info': {}}
    tasks = [('B', 804, B, folios, splits)]
    for label, k, fam, mu, pi, _ in settings():
        for seed in SEEDS:
            corpus, info = generate_mix(gen, B, folios, np.random.default_rng(seed), units, ucum, btypes,
                                        kappa=k, by_family=fam, mu=mu, pi=pi)
            out['gen_info'][f'{label} s{seed}'] = info
            tasks.append((label, seed, corpus, folios, splits))
    print(f"stage 1: {len(tasks)} corpora ({time.time() - t_start:.0f}s)", flush=True)
    run_pool(tasks, out, 'runs')
    bh = [r for r in out['runs'] if r['label'] == 'B'][0]['halves']
    band = band_of(bh)
    out['B_band'] = band
    labels = [s[0] for s in settings()]
    summ = summarise(out['runs'], band, labels)
    out['summary'] = summ
    (RES / 'gen806.json').write_text(json.dumps(out), encoding='utf-8')
    repro = [s for s in settings() if s[5] == 'mixed' and summ[s[0]]['reproduces']]
    ctasks = []
    for label, k, fam, mu, pi, _ in repro:
        for seed in CONFIRM_SEEDS:
            corpus, info = generate_mix(gen, B, folios, np.random.default_rng(seed), units, ucum, btypes,
                                        kappa=k, by_family=fam, mu=mu, pi=pi)
            out['gen_info'][f'{label} s{seed}'] = info
            ctasks.append((label, seed, corpus, folios, splits))
    if ctasks:
        print(f"stage 2: {len(ctasks)} confirmation corpora", flush=True)
        run_pool(ctasks, out, 'confirm')
    csumm = summarise(out['confirm'], band, [s[0] for s in repro])
    out['confirm_summary'] = csumm
    (RES / 'gen806.json').write_text(json.dumps(out), encoding='utf-8')
    bf = [r for r in out['runs'] if r['label'] == 'B'][0]['full']
    log = [f"check: pi=1 reproduces PHASE_805 page rho=0 corpus token for token: {same805}",
           'B full: ' + ', '.join(f"{k} {bf[k]:.3f}" for k in ALL7 + ('near_exact',)),
           'B half-sample band (2.5-97.5%; median): ' + ', '.join(
               f"{k} [{band[k][0]:.3f}, {band[k][1]:.3f}; {band[k][2]:.3f}]" for k in ALL7 + ('near_exact',))]
    for label in labels:
        gi = [out['gen_info'].get(f'{label} s{sd}', {}) for sd in SEEDS]
        cn = sum(g.get('coined', 0) for g in gi)
        pg = sum(g.get('src_page', 0) for g in gi)
        log.append(line(label, summ[label]) + (f" | coined {cn / sum(g['tokens'] for g in gi):.3f}, page-sourced "
                                               f"{pg / cn:.2f}" if cn else ''))
    if repro:
        log.append('confirmation (seeds 806/807):')
        for label in csumm:
            s = csumm[label]
            log.append('  ' + line(label, s) + (' CONFIRMED' if s['reproduces'] else ' UNCONFIRMED')
                       + (' held-out CONFIRMED' if s['held_out'] else ' held-out NOT confirmed'))
    else:
        mixed = [s[0] for s in settings() if s[5] == 'mixed']
        best = min(mixed, key=lambda l: summ[l]['distance5'])
        log.append(f"no mixed setting REPRODUCES; closest mixed: {best} (distance {summ[best]['distance5']:.2f})")
    log.append(f"runtime {time.time() - t_start:.0f}s")
    print('\n'.join(log), flush=True)
    (RES / 'log_gen806.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
