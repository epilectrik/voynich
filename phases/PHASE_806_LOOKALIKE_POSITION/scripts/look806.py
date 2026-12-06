# -*- coding: utf-8 -*-
"""PHASE_806 Part A: where in the word do same-page look-alikes differ? B (80-token windows and whole folios), Currier
A herbal, the PHASE_800 real books, Aberdeen Bestiary and Gaskell-Bowern gibberish. Reading rule: PLAN.md.
Output: results/look806.json, results/log_look806.txt (statistics only; no corpus text).
"""
import importlib.util
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
RES = HERE.parents[1] / 'results'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))
import pos806 as P  # noqa: E402

SEED = 806
WIN, MIN_ENT, MAX_ENT, MIN_PAGES = 80, 40, 95, 20
NBOOT = 2000


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def windows(pages, rng, L=WIN):
    out = []
    for pg in pages:
        if len(pg) <= L:
            out.append(list(pg))
        else:
            s = int(rng.integers(0, len(pg) - L + 1))
            out.append(list(pg[s:s + L]))
    return out


def entries_rule(ents, rng):
    """PHASE_801 f4: entries >= 40 tokens cut to their first 80; at most 95, sampled."""
    b = [e[:WIN] for e in ents if len(e) >= MIN_ENT]
    if len(b) > MAX_ENT:
        keep = sorted(rng.choice(len(b), MAX_ENT, replace=False))
        b = [b[i] for i in keep]
    return b


def profile(pages, units, rng):
    la = P.LookAlikes(pages, units)
    n, same, other = la.page_sums()
    return P.bootstrap(n, same, other, P.CLASSES, rng, NBOOT)


def fmt(name, r):
    q = r['Q']
    s = (f"{name:34s} pages {r['n_pages']:3d} priv {r['n_private']:5d} | near_all {r['all'][0]:.2f} "
         f"[{r['all'][1]:.2f},{r['all'][2]:.2f}] | FRONT {r['FRONT'][0]:.2f} [{r['FRONT'][1]:.2f},{r['FRONT'][2]:.2f}]"
         f" BACK {r['BACK'][0]:.2f} [{r['BACK'][1]:.2f},{r['BACK'][2]:.2f}] | Q {q[0]:.2f} [{q[1]:.2f},{q[2]:.2f}]"
         f" | FIRST {r['FIRST'][0]:.2f} INNER {r['INNER'][0]:.2f} LAST {r['LAST'][0]:.2f} MID {r['MID'][0]:.2f}"
         f" | SUB {r['SUB'][0]:.2f} INDEL {r['INDEL'][0]:.2f} | FREQP {r['FREQP'][0]:.2f} RAREP {r['RAREP'][0]:.2f}"
         f" | rates F {r['rate_FRONT'][0]:.3f}/{r['rate_FRONT'][1]:.3f} B {r['rate_BACK'][0]:.3f}/"
         f"{r['rate_BACK'][1]:.3f}")
    return s


def call(q):
    lo, hi = q[1], q[2]
    return 'BACK-carried' if lo > 1 else 'FRONT-carried' if hi < 1 else 'BALANCED'


def main():
    t0 = time.time()
    idle()
    rng = np.random.default_rng(SEED)
    out, log = {'texts': {}}, []
    # ---- Voynich
    f7 = _load('p806_f7', ROOT / 'phases' / 'PHASE_801_HEAD_ECHO' / 'scripts' / 'f7_generators.py')
    sk = f7.load_harness().load_skeleton()
    bfull = f7.by_folio(sk['B'], sk['folio'])
    texts = [('B-80 (folio windows)', windows(bfull, rng), P.glyph_units, 'voynich'),
             ('B-full (folios)', bfull, P.glyph_units, 'voynich')]
    p801 = _load('p806_p801', ROOT / 'phases' / 'PHASE_801_HEAD_ECHO' / 'scripts' / 'probe801.py')
    folios, _ = p801.voynich_units()
    texts.append(('A-H-80 (folio windows)', windows(folios[('A', 'H')], rng), P.glyph_units, 'voynich'))
    # ---- line controls (Aberdeen, gibberish)
    sys.path.insert(0, str(ROOT / 'phases' / 'PHASE_802_HT_FREQUENCY_AUDIT' / 'scripts'))   # b4 imports common802
    b4 = _load('p806_b4', ROOT / 'phases' / 'PHASE_802_HT_FREQUENCY_AUDIT' / 'scripts' / 'b4_ht_rows.py')
    ctl = b4.line_controls()
    for name in ('Aberdeen Bestiary (pages)', 'Gaskell-Bowern gibberish (blocks)'):
        pages = [[w for ln in blk for w in ln if w] for blk in ctl[name]]
        texts.append((name, entries_rule(pages, rng), P.letter_units, 'control'))
    # ---- PHASE_800 real books
    s1 = _load('p806_s1', ROOT / 'phases' / 'PHASE_800_ENTRY_ORGANIZATION_GENRE' / 'scripts' / 'stage1_800.py')
    works = s1.load_works(heading='none')
    _, ok, _ = s1.stocking(works)
    for w in ok:
        ents = [[t for t in e if t != '<num>'] for e in w['entries']]
        b = entries_rule(ents, rng)
        if len(b) < MIN_PAGES:
            continue
        texts.append((f"{w['genre']} {w['language']} {w['work_id']}"[:60], b, P.letter_units, 'real'))
    for name, pages, units, kind in texts:
        t1 = time.time()
        r = profile(pages, units, rng)
        r['kind'] = kind
        r['call'] = call(r['Q'])
        out['texts'][name] = r
        line = fmt(name[:34], r) + f" | {r['call']} ({time.time() - t1:.0f}s)"
        print(line, flush=True)
        log.append(line)
        (RES / 'look806.json').write_text(json.dumps(out), encoding='utf-8')
    # ---- reading
    real = {k: v for k, v in out['texts'].items() if v['kind'] == 'real'}
    qs = np.array([v['Q'][0] for v in real.values()])
    summ = {'n_real': len(real), 'real_Q_gt1': int((qs > 1).sum()),
            'real_Q_min': float(qs.min()), 'real_Q_median': float(np.median(qs)), 'real_Q_max': float(qs.max()),
            'real_calls': {c: sum(v['call'] == c for v in real.values())
                           for c in ('BACK-carried', 'BALANCED', 'FRONT-carried')}}
    for name in [k for k, v in out['texts'].items() if v['kind'] != 'real']:
        r = out['texts'][name]
        q = r['Q'][0]
        place = 'below all real' if q < qs.min() else 'above all real' if q > qs.max() else \
            f"inside real range (rank {int((qs < q).sum()) + 1} of {len(qs) + 1} from the bottom)"
        sides = ('FRONT>1' if r['FRONT'][1] > 1 else 'FRONT not >1') + ', ' + \
                ('BACK>1' if r['BACK'][1] > 1 else 'BACK not >1')
        summ[name] = {'Q': r['Q'], 'call': r['call'], 'placement': place, 'sides': sides}
    out['summary'] = summ
    # by language, real books
    bylang = defaultdict(list)
    for k, v in real.items():
        bylang[k.split()[1]].append(v['Q'][0])
    summ['real_Q_by_language'] = {l: [round(x, 3) for x in sorted(v)] for l, v in sorted(bylang.items())}
    reading = [f"real books: {summ['n_real']}; Q > 1 in {summ['real_Q_gt1']}; Q min {summ['real_Q_min']:.2f}, "
               f"median {summ['real_Q_median']:.2f}, max {summ['real_Q_max']:.2f}; calls {summ['real_calls']}",
               'real Q by language: ' + '; '.join(f"{l} {v}" for l, v in summ['real_Q_by_language'].items())]
    for name in [k for k, v in out['texts'].items() if v['kind'] != 'real']:
        s = summ[name]
        reading.append(f"{name}: Q {s['Q'][0]:.2f} [{s['Q'][1]:.2f}, {s['Q'][2]:.2f}] -> {s['call']}; "
                       f"{s['sides']}; {s['placement']}")
    reading.append(f"runtime {time.time() - t0:.0f}s")
    log += reading
    print('\n'.join(reading), flush=True)
    (RES / 'look806.json').write_text(json.dumps(out), encoding='utf-8')
    (RES / 'log_look806.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
