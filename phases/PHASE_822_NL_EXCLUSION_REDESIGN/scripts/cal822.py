"""PHASE_822 calibration (PRE_REGISTRATION section 6-7). NL texts and plants only; B is never loaded here.

Panel: PHASE_821's decisive texts (classes L, N; its built JSONs and hashes) plus PHASE_822's class S
(results/build822_report.json 'decisive_S'). Writes results/cal822.json, cal822_log.txt and cal822_reps.jsonl.gz.
Usage: PYTHONHASHSEED=0 python cal822.py [--smoke] [--workers 4]
"""
from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

if sys.flags.hash_randomization and __name__ == '__main__':
    sys.exit('refused: run with PYTHONHASHSEED=0')

HERE = Path(__file__).resolve().parent
PH = HERE.parent
RES = PH / 'results'
ROOT = PH.parents[1]
P821 = ROOT / 'phases/PHASE_821_NL_EXCLUSION_BASIS'

spec = importlib.util.spec_from_file_location('g822', HERE / 'g822.py')
G = importlib.util.module_from_spec(spec)
sys.modules['g822'] = G
spec.loader.exec_module(G)

R_MAIN, R_CTRL, R_CURVE, R_HOST, R_C4 = 1000, 200, 100, 200, 400
P_GRID = (0.05, 0.1, 0.2, 0.4, 1.0)
HOST_SEEDS = 3
HOST_LEVELS = {'p0.4': (0.4, 0.4), 'p1.0': (1.0, 1.0), 'p_B': (0.14, 0.20)}
PURE_RUNON = {'ren_spieghel', 'ren_veckinchusen', 'syr_onb1_gospels'}
ARM = {'main': 0, 'c1': 1, 'c2': 2, 'c4': 3, 'curve': 10, 'host': 100}
LOG = None


def log(msg):
    line = f'[{time.strftime("%H:%M:%S")}] {msg}'
    print(line, flush=True)
    if LOG is not None:
        LOG.write(line + '\n'); LOG.flush()


# ------------------------------------------------------------------------------------------------ helpers
def variant(built, fold=False, drop_fillers=False):
    out = {k: v for k, v in built.items() if k != 'pages'}
    pages = []
    for pg in built['pages']:
        lines = []
        for ln in pg['lines']:
            toks = list(ln['tokens'])
            if drop_fillers and ln.get('filler_idx'):
                fi = set(ln['filler_idx']); toks = [t for i, t in enumerate(toks) if i not in fi]
            if fold:
                toks = [t.lower() if isinstance(t, str) else t for t in toks]
            lines.append({**ln, 'tokens': toks})
        pages.append({'page': pg['page'], 'lines': lines})
    out['pages'] = pages
    return out


class Plant:
    """Fixed per-type line-initial / line-final variants applied to edge tokens with probability p_init / p_fin."""

    def __init__(self, p_init, p_fin):
        self.pi, self.pf = p_init, p_fin

    def __call__(self, units, rng):
        out = []
        for u in units:
            nu = []
            for ln in u:
                ln = list(ln)
                if self.pi and rng.random() < self.pi and ln[0] is not None:
                    ln[0] = ln[0] + '⁩I'
                if self.pf and rng.random() < self.pf and ln[-1] is not None:
                    ln[-1] = ln[-1] + '⁩F'
                nu.append(ln)
            out.append(nu)
        return out


def relabel(pages, rng):
    types, seen = [], set()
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


def task(args):
    """Worker: (key, pages, N, text_index, R, arm, plant_tuple or None) -> (key, records)."""
    key, pages, N, idx, R, arm, pl = args
    plant = Plant(*pl) if pl else None
    return key, G.run_text(pages, N, idx, R, arm=arm, plant=plant)


def summ(recs):
    return {k: G.summarise(recs, k) for k in ('G', 'Gn', 'e_init', 'e_fin', 'en_init', 'en_fin')}


# ------------------------------------------------------------------------------------------------ panel
def load_panel(smoke):
    if smoke:
        rng = np.random.default_rng(822)
        panel = []
        for k in range(15):
            V, a = (2500, 1.05) if k % 2 else (12000, 0.92)
            p = 1 / np.arange(1, V + 1) ** a; p /= p.sum()
            pages = [(f'p{pg}', [[f'w{int(i)}' for i in rng.choice(V, size=int(rng.integers(5, 11)), p=p)]
                                 for _ in range(20)]) for pg in range(30)]
            panel.append({'text_id': f'SYN{k}', 'index': k + 1, 'lang': f'lang{k % 5}', 'cls': 'LNS'[k % 3],
                          'pure_runon': k % 3 == 1, 'pages': pages, 'built': None})
        return panel, 1500
    r1 = json.loads((P821 / 'results/build821_report.json').read_text(encoding='utf-8'))
    meta1 = {t['text_id']: t for t in r1['texts']}
    panel = []
    for tid in r1['decisive_final']:
        built = json.loads((P821 / 'data/built' / f'{tid}.json').read_text(encoding='utf-8'))
        panel.append({'text_id': tid, 'lang': meta1[tid]['language'], 'cls': meta1[tid]['class'],
                      'pure_runon': tid in PURE_RUNON, 'built': built})
    r2 = json.loads((RES / 'build822_report.json').read_text(encoding='utf-8'))
    meta2 = {t['text_id']: t for t in r2['texts']}
    for tid in r2['decisive_S']:
        built = json.loads((PH / 'data/built' / f'{tid}.json').read_text(encoding='utf-8'))
        panel.append({'text_id': tid, 'lang': meta2[tid]['language'], 'cls': 'S', 'pure_runon': False, 'built': built})
    for k, t in enumerate(panel, start=1):          # text_index = position in the frozen list (B = 0)
        t['index'] = k
        t['pages'] = G.retain(t['built'])[0]
    N = int(r1['proposed_N']['N'])
    return panel, N


def freeze_guard():
    if subprocess.run(['git', 'rev-parse', '-q', '--verify', 'refs/tags/phase822-freeze'], cwd=ROOT,
                      capture_output=True).returncode != 0:
        sys.exit('refused: tag phase822-freeze not found')
    if (RES / 'cal822.json').exists() or (RES / 'cal822_log.txt').exists():
        sys.exit('refused: calibration outputs exist (run once)')
    if subprocess.run(['git', 'diff', '--quiet', 'phase822-freeze', '--', str(HERE), str(PH / 'PRE_REGISTRATION.md')],
                      cwd=ROOT).returncode != 0:
        sys.exit('refused: scripts or PRE_REGISTRATION.md changed since phase822-freeze')
    for base, hf in ((P821, P821 / 'results/build821_hashes.json'), (PH, RES / 'build822_hashes.json')):
        h = json.loads(hf.read_text(encoding='utf-8'))
        for k, v in h['built_json'].items():
            if hashlib.sha256((base / k).read_bytes()).hexdigest() != v:
                sys.exit(f'refused: {k} differs from its frozen hash')


# ------------------------------------------------------------------------------------------------ main
def main(smoke=False, workers=4):
    global LOG
    RES.mkdir(exist_ok=True)
    if not smoke:
        freeze_guard()
    tag = '_smoke' if smoke else ''
    LOG = open(RES / f'cal822{tag}_log.txt', 'w', encoding='utf-8')
    T0 = time.time()
    panel, N = load_panel(smoke)
    R1, Rc, Rcv, Rh, R4 = (60, 40, 30, 40, 40) if smoke else (R_MAIN, R_CTRL, R_CURVE, R_HOST, R_C4)
    log(f'panel {len(panel)} texts (L {sum(t["cls"] == "L" for t in panel)}, N {sum(t["cls"] == "N" for t in panel)}, '
        f'S {sum(t["cls"] == "S" for t in panel)}), N {N}, workers {workers}, smoke {smoke}')
    out = {'smoke': smoke, 'N': N, 'R': {'main': R1, 'ctrl': Rc, 'curve': Rcv, 'host': Rh, 'c4': R4}, 'texts': {},
           'gates': {}}
    byid = {t['text_id']: t for t in panel}
    rep_out = gzip.open(RES / f'cal822{tag}_reps.jsonl.gz', 'wt', encoding='utf-8')

    tasks = [(('main', t['text_id']), t['pages'], N, t['index'], R1, ARM['main'], None) for t in panel]
    by_size = sorted(panel, key=lambda t: (G.n_tokens(t['pages']), t['index']))
    ctrl = [by_size[0], by_size[len(by_size) // 2], by_size[-1]]
    for t in ctrl:
        rng = np.random.default_rng(np.random.SeedSequence([t['index'], 0, 901]))
        tasks.append((('c1', t['text_id']), permuted_copy(t['pages'], rng), N, t['index'], Rc, ARM['c1'], None))
    for t in panel:
        for ai, arm in enumerate(('init', 'fin', 'both')):
            for j, p in enumerate(P_GRID):
                pl = (p if arm != 'fin' else 0.0, p if arm != 'init' else 0.0)
                tasks.append((('curve', t['text_id'], arm, p), t['pages'], N, t['index'], Rcv,
                              ARM['curve'] + 5 * ai + j, pl))
    for t in panel:
        if t['cls'] != 'L' and not t['pure_runon']:
            continue
        pg = t['pages'] if smoke else G.retain(variant(t['built'], fold=True, drop_fillers=True))[0]
        tasks.append((('c4', t['text_id']), pg, N, t['index'], R4, ARM['c4'], None))

    results = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for key, recs in ex.map(task, tasks, chunksize=1):
            results[key] = recs
            if key[0] == 'main':
                for r in recs:
                    rep_out.write(json.dumps({'text_id': key[1], **r}) + '\n')
                s = summ(recs)
                t = byid[key[1]]
                t['summ'] = s
                out['texts'][key[1]] = {'lang': t['lang'], 'cls': t['cls'], 'index': t['index'],
                                        'tokens': G.n_tokens(t['pages']), **s,
                                        's_init_median': float(np.median([r['s_init'] for r in recs])),
                                        's_fin_median': float(np.median([r['s_fin'] for r in recs]))}
                log(f"{key[1]} [{t['cls']}]: G_EB {s['G']['median']:+.4f} [{s['G']['lo']:+.4f}, {s['G']['hi']:+.4f}] "
                    f"Gn {s['Gn']['median']:+.4f}")
    rep_out.close()

    # C1, C2 (code checks)
    c1 = {}
    for t in ctrl:
        s = G.summarise(results[('c1', t['text_id'])], 'G')
        c1[t['text_id']] = {**s, 'covers_0': bool(s['lo'] <= 0 <= s['hi'])}
    out['gates']['C1'] = {'per_text': c1, 'pass': all(v['covers_0'] for v in c1.values())}
    c2 = {}
    for t in ctrl:
        rng = np.random.default_rng(np.random.SeedSequence([t['index'], 0, 902]))
        a = G.run_text(t['pages'], N, t['index'], 10, arm=ARM['c2'])
        b = G.run_text(relabel(t['pages'], rng), N, t['index'], 10, arm=ARM['c2'])
        c2[t['text_id']] = all(x['G'] == y['G'] and x['Gn'] == y['Gn'] for x, y in zip(a, b))
    out['gates']['C2'] = {'per_text': c2, 'pass': all(c2.values())}
    log(f"C1 {out['gates']['C1']['pass']}  C2 {out['gates']['C2']['pass']}")

    # power curves (report) and the p = 1.0 both-arm code check (planted median above unplanted median)
    curves, p1_ok = {}, True
    for t in panel:
        hi, med = t['summ']['G']['hi'], t['summ']['G']['median']
        cv = {}
        for arm in ('init', 'fin', 'both'):
            rates = {}
            for p in P_GRID:
                recs = results[('curve', t['text_id'], arm, p)]
                rates[str(p)] = float(np.mean([r['G'] > hi for r in recs]))
                if arm == 'both' and p == 1.0 and not np.median([r['G'] for r in recs]) > med:
                    p1_ok = False
            cv[arm] = {'rates': rates, 'p80': next((p for p in P_GRID if rates[str(p)] >= 0.8), None)}
        curves[t['text_id']] = cv
    out['power_curves'] = curves
    out['gates']['P1_code_check'] = p1_ok
    log(f'power curves done; p=1.0 code check {p1_ok}')

    # rule selection per class (plants only)
    texts_summ = [{'text_id': t['text_id'], 'cls': t['cls'], 'lang': t['lang'], **t['summ']} for t in panel]
    host_tasks, hosts = [], {}
    for c in sorted(set(t['cls'] for t in panel)):
        tc = [t for t in panel if t['cls'] == c]
        cm = float(np.median([t['summ']['G']['median'] for t in tc]))
        hosts[c] = [t for t in tc if t['summ']['G']['median'] <= cm]
        for h in hosts[c]:
            for li, (lev, pl) in enumerate(HOST_LEVELS.items()):
                for sd in range(HOST_SEEDS):
                    host_tasks.append((('host', c, h['text_id'], lev, sd), h['pages'], N, h['index'], Rh,
                                       ARM['host'] + 10 * li + sd, pl))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for key, recs in ex.map(task, host_tasks, chunksize=1):
            results[key] = recs
    selection = {}
    for c, hs in hosts.items():
        power = {lev: {r: [] for r in G.RULES} for lev in HOST_LEVELS}
        size = {r: [] for r in G.RULES}
        for h in hs:
            rest = [x for x in texts_summ if x['text_id'] != h['text_id']]
            for lev in HOST_LEVELS:
                for sd in range(HOST_SEEDS):
                    recs = results[('host', c, h['text_id'], lev, sd)]
                    bs = {'G': G.summarise(recs, 'G'), 'Gn': G.summarise(recs, 'Gn')}
                    parts = {k: G.rule_parts(bs[k], rest, k) for k in ('G', 'Gn')}
                    for r in G.RULES:
                        power[lev][r].append(G.rule_holds(parts['G'][c], r) and G.rule_holds(parts['Gn'][c], r))
            bs0 = {'G': h['summ']['G'], 'Gn': h['summ']['Gn']}
            parts0 = {k: G.rule_parts(bs0[k], rest, k) for k in ('G', 'Gn')}
            for r in G.RULES:
                size[r].append(G.rule_holds(parts0['G'][c], r) and G.rule_holds(parts0['Gn'][c], r))
        pw = {lev: {r: float(np.mean(power[lev][r])) for r in G.RULES} for lev in HOST_LEVELS}
        sz = {r: float(np.mean(size[r])) for r in G.RULES}
        chosen = next((r for r in G.RULES if pw['p0.4'][r] >= 0.80 and sz[r] <= 0.05), None)
        low_power = False
        if chosen is None:                      # fallback: capability at p = 1.0, flagged low-power
            chosen = next((r for r in G.RULES if pw['p1.0'][r] >= 0.80 and sz[r] <= 0.05), None)
            low_power = chosen is not None
        tc = [t for t in panel if t['cls'] == c]
        callable_ = len(tc) >= 5 and len(set(t['lang'] for t in tc)) >= 3
        selection[c] = {'hosts': [h['text_id'] for h in hs], 'power': pw, 'size': sz,
                        'selected': chosen if callable_ else None, 'low_power': low_power, 'callable': callable_,
                        'n_texts': len(tc), 'n_langs': len(set(t['lang'] for t in tc))}
        log(f'class {c}: power {pw} size {sz} -> selected {selection[c]["selected"]}')
    out['rule_selection'] = selection

    # C4 floor check (gate)
    c4 = {}
    for t in panel:
        if ('c4', t['text_id']) in results:
            c4[t['text_id']] = {'cls': t['cls'], 'pure_runon': t['pure_runon'],
                                'G': G.summarise(results[('c4', t['text_id'])], 'G')}
    medL = float(np.median([v['G']['median'] for v in c4.values() if v['cls'] == 'L']))
    runon = [v['G']['median'] for v in c4.values() if v['pure_runon']]
    medR = float(np.median(runon)) if runon else float('nan')
    out['gates']['C4'] = {'per_text': c4, 'median_L': medL, 'median_pure_runon': medR, 'pass': bool(medL > medR)}
    log(f'C4 median L {medL:+.4f} vs pure run-on {medR:+.4f}: {out["gates"]["C4"]["pass"]}')

    any_selected = any(v['selected'] for v in selection.values())
    out['gates']['feasibility'] = {'any_class_selected': any_selected}
    out['all_gates_pass'] = bool(out['gates']['C1']['pass'] and out['gates']['C2']['pass'] and p1_ok
                                 and out['gates']['C4']['pass'] and any_selected)
    out['runtime_s'] = time.time() - T0
    (RES / f'cal822{tag}.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    log(f'ALL GATES PASS {out["all_gates_pass"]}; runtime {out["runtime_s"]:.0f} s')


if __name__ == '__main__':
    w = 4
    if '--workers' in sys.argv:
        w = int(sys.argv[sys.argv.index('--workers') + 1])
    main(smoke='--smoke' in sys.argv, workers=w)
