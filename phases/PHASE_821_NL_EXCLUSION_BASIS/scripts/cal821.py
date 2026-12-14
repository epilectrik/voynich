"""PHASE_821 calibration (PRE_REGISTRATION v2 section 6). NL texts and controls only; B is never loaded here.

Reads the frozen decisive list and N from results/build821_report.json and the built texts from data/built/.
Writes results/cal821.json, results/cal821_log.txt and per-replicate logs results/cal821_reps/<text_id>.jsonl.
Usage: python cal821.py [--smoke]   (smoke: synthetic texts only, small R)
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

if sys.flags.hash_randomization and __name__ == '__main__':          # audit S1: launch with PYTHONHASHSEED=0
    sys.exit('refused: run with PYTHONHASHSEED=0')

HERE = Path(__file__).resolve().parent
PH = HERE.parent
RES = PH / 'results'
ROOT = PH.parents[1]

spec = importlib.util.spec_from_file_location('g821', HERE / 'g821.py')
G = importlib.util.module_from_spec(spec)
sys.modules['g821'] = G
spec.loader.exec_module(G)

R_MAIN, R_CTRL, R_PLANT = 1000, 100, 200
P_GRID = (0.05, 0.1, 0.2, 0.4, 1.0)
P_B = {'init': 0.14, 'fin': 0.20}
POWER_SEEDS = 5
MARK_I, MARK_F = '⁩I', '⁩F'
PURE_RUNON = {'ren_spieghel', 'ren_veckinchusen', 'syr_onb1_gospels'}   # PRE_REGISTRATION section 6 C4
ARM = {'main': 0, 'c1': 1, 'c2': 2, 'c4': 3, 'plant': 10, 'power': 50}

LOG = None


def log(msg):
    line = f'[{time.strftime("%H:%M:%S")}] {msg}'
    print(line, flush=True)
    if LOG is not None:
        LOG.write(line + '\n'); LOG.flush()


# ------------------------------------------------------------------------------------------------ variants and plants
def variant(built, fold=False, drop_fillers=False):
    out = {k: v for k, v in built.items() if k != 'pages'}
    pages = []
    for pg in built['pages']:
        lines = []
        for ln in pg['lines']:
            toks = list(ln['tokens'])
            if drop_fillers and ln.get('filler_idx'):
                fi = set(ln['filler_idx'])
                toks = [t for i, t in enumerate(toks) if i not in fi]
            if fold:
                toks = [t.lower() if isinstance(t, str) else t for t in toks]
            lines.append({**ln, 'tokens': toks})
        pages.append({'page': pg['page'], 'lines': lines})
    out['pages'] = pages
    return out


def make_plant(p_init, p_fin):
    def plant(units, rng):
        out = []
        for u in units:
            nu = []
            for ln in u:
                ln = list(ln)
                if p_init and rng.random() < p_init and ln[0] is not None:
                    ln[0] = ln[0] + MARK_I
                if p_fin and rng.random() < p_fin and ln[-1] is not None:
                    ln[-1] = ln[-1] + MARK_F
                nu.append(ln)
            out.append(nu)
        return out
    return plant


def relabel(pages, rng):
    types = []
    seen = set()
    for _, lines in pages:
        for ln in lines:
            for t in ln:
                if t is not None and t not in seen:
                    seen.add(t); types.append(t)
    perm = rng.permutation(len(types))
    mp = {t: f'u{int(perm[i])}' for i, t in enumerate(types)}
    return [(pid, [[None if t is None else mp[t] for t in ln] for ln in lines]) for pid, lines in pages]


def permuted_copy(pages, rng):
    return [(pid, [G.permute_line(ln, rng) for ln in lines]) for pid, lines in pages]


def freeze_guard():
    """S2: calibration runs once, after phase821-freeze, on built files matching the frozen hashes."""
    import hashlib
    import subprocess
    if subprocess.run(['git', 'rev-parse', '-q', '--verify', 'refs/tags/phase821-freeze'], cwd=ROOT,
                      capture_output=True).returncode != 0:
        sys.exit('refused: tag phase821-freeze not found')
    if (RES / 'cal821.json').exists() or (RES / 'cal821_log.txt').exists():
        sys.exit('refused: calibration outputs exist (run once)')
    if subprocess.run(['git', 'diff', '--quiet', 'phase821-freeze', '--', str(HERE), str(PH / 'PRE_REGISTRATION.md')],
                      cwd=ROOT).returncode != 0:
        sys.exit('refused: scripts or PRE_REGISTRATION.md changed since phase821-freeze')
    h = json.loads((RES / 'build821_hashes.json').read_text(encoding='utf-8'))
    bad = [k for k, v in h['built_json'].items() if hashlib.sha256((PH / k.split('PHASE_821_NL_EXCLUSION_BASIS/')[-1]
                                                                     if 'PHASE_821' in k else PH / k).read_bytes()).hexdigest() != v]
    if bad:
        sys.exit(f'refused: built files differ from frozen hashes: {bad[:5]}')


# ------------------------------------------------------------------------------------------------ main
def load_panel(smoke):
    if smoke:
        rng = np.random.default_rng(821)
        V = 2500
        p = 1 / np.arange(1, V + 1) ** 1.05; p /= p.sum()
        panel = []
        for k in range(12):
            pages = []
            for pg in range(40):
                lines = []
                for _ in range(20):
                    L = int(rng.integers(5, 12))
                    lines.append([f'w{int(i)}' for i in rng.choice(V, size=L, p=p)])
                pages.append((f'p{pg}', lines))
            panel.append({'text_id': f'SYN{k}', 'index': k + 1, 'lang': f'lang{k % 6}', 'cls': 'L' if k % 2 else 'N',
                          'pure_runon': k % 4 == 0, 'pages': pages, 'built': None})
        return panel, 1500
    rep = json.loads((RES / 'build821_report.json').read_text(encoding='utf-8'))
    meta = {t['text_id']: t for t in rep['texts']}
    panel = []
    for k, tid in enumerate(rep['decisive_final'], start=1):      # text_index = position in the frozen list (B = 0)
        t = meta[tid]
        built = json.loads((PH / 'data/built' / f'{tid}.json').read_text(encoding='utf-8'))
        pages, _ = G.retain(built)
        panel.append({'text_id': tid, 'index': k, 'lang': t['language'], 'cls': t['class'],
                      'pure_runon': tid in PURE_RUNON, 'pages': pages, 'built': built})
    return panel, int(rep['proposed_N']['N'])


def summarise_all(recs):
    return {key: G.summarise(recs, key) for key in ('G', 'Gn', 'e_init', 'e_fin', 'en_init', 'en_fin')}


def main(smoke=False):
    global LOG
    RES.mkdir(exist_ok=True)
    if not smoke:
        freeze_guard()
    tag = '_smoke' if smoke else ''
    LOG = open(RES / f'cal821{tag}_log.txt', 'w', encoding='utf-8')
    reps_dir = RES / f'cal821{tag}_reps'
    reps_dir.mkdir(exist_ok=True)
    T0 = time.time()
    panel, N = load_panel(smoke)
    R1, Rc, Rp = (60, 30, 40) if smoke else (R_MAIN, R_CTRL, R_PLANT)
    log(f'panel {len(panel)} texts, N {N}, R {R1}/{Rc}/{Rp}, smoke {smoke}')
    out = {'smoke': smoke, 'N': N, 'R': {'main': R1, 'ctrl': Rc, 'plant': Rp}, 'texts': {}, 'gates': {}}

    # NL results (decisive): recorded at calibration
    for t in panel:
        recs = G.run_text(t['pages'], N, t['index'], R1, arm=ARM['main'])
        with open(reps_dir / f"{t['text_id']}.jsonl", 'w', encoding='utf-8') as f:
            for r in recs:
                f.write(json.dumps(r) + '\n')
        t['summ'] = summarise_all(recs)
        out['texts'][t['text_id']] = {'lang': t['lang'], 'cls': t['cls'], 'index': t['index'],
                                      'tokens': G.n_tokens(t['pages']), **t['summ']}
        log(f"{t['text_id']}: G {t['summ']['G']['median']:+.4f} [{t['summ']['G']['lo']:+.4f}, {t['summ']['G']['hi']:+.4f}]"
            f"  Gn {t['summ']['Gn']['median']:+.4f}")

    # class bounds from NL alone (the bar B must clear)
    bounds = {}
    for key in ('G', 'Gn'):
        y = [t['summ'][key]['median'] for t in panel]
        s2 = [t['summ'][key]['var'] for t in panel]
        b, info = G.prediction_bounds(y, [t['lang'] for t in panel], [t['cls'] for t in panel], s2)
        med_hw = float(np.median([t['summ'][key]['hi'] - t['summ'][key]['median'] for t in panel]))
        maxU = {c: max(max(t['summ'][key]['hi'], t['summ'][key]['median'] + med_hw) for t in panel if t['cls'] == c)
                for c in b}
        bounds[key] = {'bound': b, 'reml': info, 'max_U': maxU, 'median_half_width': med_hw}
        log(f'{key}: class bounds {b}; max U {maxU}')
    out['bounds'] = bounds

    # three control texts: smallest, median-size, largest by analysable tokens
    by_size = sorted(panel, key=lambda t: (G.n_tokens(t['pages']), t['index']))
    ctrl = [by_size[0], by_size[len(by_size) // 2], by_size[-1]]

    # C1 permuted copy covers 0 (code check)
    c1 = {}
    for t in ctrl:
        rng = np.random.default_rng(np.random.SeedSequence([t['index'], 0, 901]))
        recs = G.run_text(permuted_copy(t['pages'], rng), N, t['index'], Rc, arm=ARM['c1'])
        s = G.summarise(recs, 'G')
        c1[t['text_id']] = {**s, 'covers_0': bool(s['lo'] <= 0 <= s['hi'])}
    out['gates']['C1'] = {'per_text': c1, 'pass': all(v['covers_0'] for v in c1.values())}
    log(f"C1 {out['gates']['C1']['pass']}")

    # C2 invariance (code check)
    c2 = {}
    for t in ctrl:
        rng = np.random.default_rng(np.random.SeedSequence([t['index'], 0, 902]))
        a = G.run_text(t['pages'], N, t['index'], 20, arm=ARM['c2'])
        b = G.run_text(relabel(t['pages'], rng), N, t['index'], 20, arm=ARM['c2'])
        c2[t['text_id']] = all(x['G'] == y['G'] and x['Gn'] == y['Gn'] for x, y in zip(a, b))
    out['gates']['C2'] = {'per_text': c2, 'pass': all(c2.values())}
    log(f"C2 {out['gates']['C2']['pass']}")

    # C3 positional-code sweep (reports only; p = 1.0 must be detected everywhere)
    c3 = {}
    p1_all = True
    for t in panel:
        hi = t['summ']['G']['hi']
        res = {}
        for arm_name, (pi, pf) in (('init', (1, 0)), ('fin', (0, 1)), ('both', (1, 1))):
            rates = {}
            for j, p in enumerate(P_GRID):
                plant = make_plant(p * pi, p * pf)
                recs = G.run_text(t['pages'], N, t['index'], Rp, arm=ARM['plant'] + 3 * j + ('init', 'fin', 'both').index(arm_name),
                                  plant=plant)
                rates[str(p)] = float(np.mean([r['G'] > hi for r in recs]))
            p80 = next((p for p in P_GRID if rates[str(p)] >= 0.8), None)
            res[arm_name] = {'rates': rates, 'p80': p80}
            if arm_name == 'both' and rates['1.0'] < 0.8:     # B1: code check on the both arm only
                p1_all = False
        c3[t['text_id']] = res
        log(f"C3 {t['text_id']}: p80 init {res['init']['p80']} fin {res['fin']['p80']} both {res['both']['p80']}")
    out['gates']['C3'] = {'per_text': c3, 'p1_detected_everywhere': p1_all,
                          'p_B': P_B, 'share_detect_0.4_both': float(np.mean([c3[k]['both']['rates']['0.4'] >= 0.8 for k in c3]))}

    # full-rule power check: plant into each class's median text, judge against the rest
    power = {}
    for c in sorted(set(t['cls'] for t in panel)):
        tc = sorted([t for t in panel if t['cls'] == c], key=lambda t: t['summ']['G']['median'])
        host = tc[len(tc) // 2]
        rest = [t for t in panel if t is not host]
        res = {}
        for level, (pi, pf) in (('p_B', (P_B['init'], P_B['fin'])), ('0.4', (0.4, 0.4))):
            labels = []
            for s in range(POWER_SEEDS):
                recs = G.run_text(host['pages'], N, host['index'], R1, arm=ARM['power'] + 10 * s + (0 if level == 'p_B' else 1),
                                  plant=make_plant(pi, pf))
                bsum = {k: G.summarise(recs, k) for k in ('G', 'Gn')}
                per = {}
                for key in ('G', 'Gn'):
                    y = [t['summ'][key]['median'] for t in rest]
                    s2 = [t['summ'][key]['var'] for t in rest]
                    bnd, _ = G.prediction_bounds(y, [t['lang'] for t in rest], [t['cls'] for t in rest], s2)
                    texts = [{'cls': t['cls'], 'lang': t['lang'], key: t['summ'][key]} for t in rest]
                    per[key] = G.class_labels(bsum[key], texts, key, bnd)
                lab = G.overall(per)
                labels.append(lab['classes'].get(c))
            res[level] = {'labels': labels, 'outside_rate': float(np.mean([l == 'OUTSIDE' for l in labels]))}
        power[c] = {'host': host['text_id'], **res}
        log(f"power class {c} host {host['text_id']}: {res}")
    out['power_check'] = power

    # C4 floor check (gate): case-folded, fillers dropped; L median > pure run-on median
    c4 = {}
    for t in panel:
        if t['cls'] != 'L' and not t['pure_runon']:
            continue
        pages = t['pages'] if smoke else G.retain(variant(t['built'], fold=True, drop_fillers=True))[0]
        recs = G.run_text(pages, N, t['index'], R1, arm=ARM['c4'])
        c4[t['text_id']] = {'cls': t['cls'], 'pure_runon': t['pure_runon'], **summarise_all(recs)}
    medL = float(np.median([v['G']['median'] for v in c4.values() if v['cls'] == 'L']))
    runon = [v['G']['median'] for v in c4.values() if v['pure_runon']]
    medR = float(np.median(runon)) if runon else float('nan')
    out['gates']['C4'] = {'per_text': c4, 'median_L': medL, 'median_pure_runon': medR, 'pass': bool(medL > medR)}
    log(f"C4 median L {medL:+.4f} vs pure run-on {medR:+.4f}: {out['gates']['C4']['pass']}")

    # feasibility re-check (counts from the frozen report; C1-C3 remove nothing)
    out['gates']['feasibility_texts'] = len(panel)
    out['gates']['feasibility_langs'] = len(set(t['lang'] for t in panel))
    out['all_gates_pass'] = bool(out['gates']['C1']['pass'] and out['gates']['C2']['pass'] and p1_all
                                 and out['gates']['C4']['pass'])
    out['runtime_s'] = time.time() - T0
    (RES / f'cal821{tag}.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    log(f"ALL GATES PASS {out['all_gates_pass']}; runtime {out['runtime_s']:.0f} s")


if __name__ == '__main__':
    main(smoke='--smoke' in sys.argv)
