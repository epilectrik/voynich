"""PHASE_823 locked run (PRE_REGISTRATION v1, section 5.5).

Stages (each stage's output JSON is written and its sha256 logged to run/run823_stage_hashes.jsonl before the next):
  R1  certification: C1 size (G-EDGE, G-EDGE2 primary; R2aL device), C2 power (R2L), C3 B-side plant (R2aL windows),
      C4 code checks. Gate: C1, C2 and C4 must pass or the run STOPS; C3 failing makes the Q2 labels descriptive.
  R2  decisive natural texts: labelled texts (>= N pairs primary and orth) W windows primary + W windows orth;
      every decisive text: full-text values and secondaries.
  R3  B: primary skeleton full (K_FULL), W windows, folio bootstrap (N_BOOT x W_BOOT windows, K_BOOT); Q1 skeleton
      full (K_FULL); secondaries.
  R4  B-null (5.6), Q2 labels (5.2), class labels, independent certification (5.3).
  R5  rivals vi 18 / 24 (M = 2 x 1,000; their regeneration check runs in R1), Q1 labels (5.4); placement-only
      generators (Naibbe GV1 STREAM/P-REC/sr0/V0, Timm-Schinner, PHASE_815 A/P-REC), M = 200 each.
  R6  descriptives: Currier A, Gaskell-Bowern sets with matched B chunk sets, B on ZL, B in EVA.

Usage:
  PYTHONHASHSEED=0 python scripts/run823.py --freeze            # write freeze823_hashes.json (before the lock commit)
  PYTHONHASHSEED=0 python scripts/run823.py --bench             # timings on controls / a pilot text only (no B)
  PYTHONHASHSEED=0 python scripts/run823.py --workers 6         # the run (verifies the freeze first; resumable)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import kstest, norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pilot823 as P  # noqa: E402  (module setup only; its log/main are not called)

G, GEN, g821 = P.G, P.GEN, P.g821
PH = HERE.parent
ROOT = PH.parents[1]
RES = PH / 'results'
OUTD = RES / 'run'
CACHE = OUTD / 'cache'
LOGF = OUTD / 'run823_log.txt'
HASHF = OUTD / 'run823_stage_hashes.jsonl'
FREEZE = PH / 'freeze823_hashes.json'
P757 = ROOT / 'phases/PHASE_757_NAIBBE_RIVAL_PANEL/scripts'
P778 = ROOT / 'phases/PHASE_778_GRILLE_RIVAL_PANEL'
P779 = ROOT / 'phases/PHASE_779_MINIMAL_DEVICE'
P815 = ROOT / 'phases/PHASE_815_POSITIONAL_CIPHER_MODEL'
P764 = ROOT / 'phases/PHASE_764_HUMAN_GIBBERISH_CONTROL/scripts'

# ------------------------------------------------------------------------------------------------ frozen settings (v1)
SEED = 823_700_000
LEVEL = 'S4'                      # P2
N = 8000                          # P1
K_FULL, K_WIN, K_BOOT, K_RIVAL, K_SEC = 1000, 200, 100, 200, 200
M_SIZE, M_POW, M_C3 = 200, 200, 100
P_GRID_C3 = (0.05, 0.06, 0.07, 0.08, 0.1)
TARGET_R = 0.010
W, W_BOOT, N_BOOT = 200, 50, 200
SURVIVORS = (18, 24)
M_RIVAL, OFFSETS = 1000, (0, 5_000_000)
M_PLACE = 200
N_REGEN, N_REGEN_RERUN = 20, 5
Z_STAR = float(norm.ppf(1 - 0.0005 / 2))        # 3.48: two-sided 0.001 over the family of two survivors
C1_CHECKS = 12                                   # 3 controls x {R, R_coarse, Rxv, Rxv_coarse}
C1_Z = float(norm.ppf(1 - 0.05 / (2 * C1_CHECKS)))   # 2.87 (amendment A2: Bonferroni over the 12 checks)
C1_KS = 0.05 / C1_CHECKS                         # 0.0042
CONTROLS = ('G-EDGE', 'G-EDGE2', 'R2aL')
SIZE_STATS = (('R', 'p'), ('R_coarse', 'p_coarse'), ('Rxv', 'Rxv_p'), ('Rxv_coarse', 'Rxv_coarse_p'))
REQ = {'R': ('R', 'Rn', 'R_coarse', 'R_len3', 'R_x30', 'R_orth'), 'Rxv': ('Rxv', 'Rxv_coarse', 'Rxv_orth')}
WIN_KEYS = ('R', 'Rn', 'R_coarse', 'Rxv', 'Rxv_coarse', 'R_len3', 'R_x30', 'p', 'Rxv_p')
DIAG_KEYS = ('singleton_share', 'n_strata', 'n_len3', 'n_x30')          # reported (confirmation findings 4, 12)
SS_BAND = 0.10                                                          # singleton-share band for the descriptive
NAIBBE_VARIANT = ('GV1', 'P-REC', 'STREAM', 0, 'V0')
P815_VARIANT = 'A/P-REC'
MIN_CLASS = 8
_W = {}

# smoke mode (code paths only): pilot texts stand in for the decisive panel, a G-EDGE member for B, the already
# exposed PUBLISHED variants vi 40/41 for the survivors; tiny sizes; separate output folder; no lock check.
import os  # noqa: E402
SMOKE = os.environ.get('PHASE823_SMOKE') == '1'
if SMOKE:
    OUTD = RES / 'smoke_run'
    CACHE, LOGF, HASHF = OUTD / 'cache', OUTD / 'run823_log.txt', OUTD / 'run823_stage_hashes.jsonl'
    K_FULL, K_WIN, K_BOOT, K_RIVAL, K_SEC = 40, 20, 20, 20, 20
    M_SIZE, M_POW, M_C3 = 4, 3, 3
    W, W_BOOT, N_BOOT = 4, 3, 8
    SURVIVORS, M_RIVAL, N_REGEN, N_REGEN_RERUN, M_PLACE = (40, 41), 3, 2, 0, 2


# ================================================================================================ plumbing
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a)
    print(s, flush=True)
    with open(LOGF, 'a', encoding='utf-8') as f:
        f.write(s + '\n')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def idle():
    P.idle()


def freeze_inputs():
    d1, d2, r1, r2 = P.decisive_ids()
    files = [HERE / f for f in ('g823.py', 'gen823.py', 'pilot823.py', 'run823.py', 'counts823.py')]
    files += [PH / 'PRE_REGISTRATION.md', RES / 'pilot823.json', RES / 'decisive_counts823.json',
              ROOT / 'data/transcriptions/interlinear_full_words.txt', ROOT / 'scripts/voynich.py',
              P.P821 / 'scripts/g821.py', P.P821 / 'results/build821_report.json',
              P.P822 / 'results/build822_report.json',
              P757 / 'naibbe_harness.py', P757 / 'panel_stats.py', P757 / 'panel_run.py',
              P778 / 'scripts/grille778.py', P778 / 'scripts/fit778.py', P778 / 'scripts/run778.py',
              P778 / 'results/fit778.json', P778 / 'results/panel_raw778_offset0.npz',
              P778 / 'results/panel_raw778_offset5000000.npz',
              P779 / 'scripts/mind779.py', P779 / 'results/fidelity779.json',
              P815 / 'scripts/lsq815.py', P815 / 'scripts/run815.py', P815 / 'results/fit815.json',
              P764 / 'g764.py']
    cnt = json.load(open(RES / 'decisive_counts823.json', encoding='utf-8'))
    files += [Path(t['path']) for t in cnt['texts']]
    sel, _ = P.pilot_selection()
    files += [Path(t['path']) for t in sel[:5]]                         # C4's pilot windows
    files += [ROOT / 'data/transcriptions/reference/ZL_official.txt',  # B on ZL (descriptive)
              ROOT / 'phases/PHASE_761_SPACING_ROBUSTNESS/scripts/spacing_check.py',
              ROOT / 'external/gaskell-bowern/data/gibberish_transcriptions.zip',
              ROOT / 'external/gaskell-bowern/data/meaningful.zip',
              ROOT / 'external/naibbe-cipher/naibbe.py', ROOT / 'external/naibbe-cipher/references/naibbe_tables.csv',
              ROOT / 'phases/PHASE_757_NAIBBE_RIVAL_PANEL/results/noise_model.json',
              ROOT / 'sources/codicillus/codicillus_complete_latin.txt',
              P815 / 'results/input_checksums815.json']
    c815 = json.load(open(P815 / 'results/input_checksums815.json', encoding='utf-8'))
    files += [ROOT / rel for rel in c815]                                # PHASE_815's own inputs
    seen, out = set(), []
    for f in files:
        k = str(Path(f).resolve())
        if k not in seen:
            seen.add(k)
            out.append(f)
    return out


def do_freeze():
    out = {'files': {}}
    for f in freeze_inputs():
        out['files'][str(Path(f).resolve().relative_to(ROOT)).replace('\\', '/')] = sha(f)
    out['settings'] = settings()
    json.dump(out, open(FREEZE, 'w', encoding='utf-8'), indent=1)
    print('froze', len(out['files']), 'files ->', FREEZE)


def settings():
    return {'SEED': SEED, 'LEVEL': LEVEL, 'N': N, 'K_FULL': K_FULL, 'K_WIN': K_WIN, 'K_BOOT': K_BOOT,
            'K_RIVAL': K_RIVAL, 'K_SEC': K_SEC, 'M_SIZE': M_SIZE, 'M_POW': M_POW, 'M_C3': M_C3,
            'P_GRID_C3': P_GRID_C3, 'TARGET_R': TARGET_R, 'W': W, 'W_BOOT': W_BOOT, 'N_BOOT': N_BOOT,
            'SURVIVORS': SURVIVORS, 'M_RIVAL': M_RIVAL, 'OFFSETS': OFFSETS, 'M_PLACE': M_PLACE, 'Z_STAR': Z_STAR,
            'C1_Z': C1_Z, 'C1_KS': C1_KS, 'NAIBBE_VARIANT': NAIBBE_VARIANT, 'P815_VARIANT': P815_VARIANT}


def verify_freeze():
    fr = json.load(open(FREEZE, encoding='utf-8'))
    bad = []
    for rel, h in fr['files'].items():
        p = ROOT / rel
        if not p.exists() or sha(p) != h:
            bad.append(rel)
    if fr['settings'] != json.loads(json.dumps(settings())):
        bad.append('settings')
    return bad


def stage_out(name):
    return OUTD / f'run823_{name}.json'


def finish_stage(name, obj):
    f = stage_out(name)
    f.write_text(json.dumps(obj, indent=1, default=float), encoding='utf-8')
    h = sha(f)
    with open(HASHF, 'a', encoding='utf-8') as fo:
        fo.write(json.dumps({'stage': name, 'file': f.name, 'sha256': h, 'time': time.strftime('%Y-%m-%d %H:%M:%S')})
                 + '\n')
    log(f'stage {name} written, sha256 {h[:16]}')


def run_tasks(stage, fn, tasks, need, workers, chunksize=2):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f'{stage}.jsonl'
    done = {}
    if f.exists():
        for line in f.read_text(encoding='utf-8').splitlines():
            if line.strip():
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue                       # a partial last line from an interrupted write
                done[d['key']] = d['res']
    keys = [json.dumps(list(t)) for t in tasks]
    todo = [t for t, k in zip(tasks, keys) if k not in done]
    log(f'  {stage}: {len(tasks)} tasks, {len(done)} cached, {len(todo)} to run')
    if todo:
        t0 = time.time()
        with Pool(workers, initializer=init_worker, initargs=(need,)) as pool, open(f, 'a', encoding='utf-8') as fo:
            for i, (t, r) in enumerate(pool.imap_unordered(_keyed, [(fn, t) for t in todo], chunksize=chunksize)):
                k = json.dumps(list(t))
                done[k] = r
                fo.write(json.dumps({'key': k, 'res': r}, default=float) + chr(10))
                fo.flush()
                if (i + 1) % max(1, len(todo) // 20) == 0:
                    log(f'  {stage} {i + 1}/{len(todo)} ({time.time() - t0:.0f}s)')
    return [done[k] for k in keys]


def _keyed(arg):
    fn, t = arg
    return t, globals()[fn](t)


# ================================================================================================ workers / corpora
def init_worker(need):
    idle()
    _W['corp'] = {}
    _W['boot'] = None
    if 'controls' in need:
        GEN.init_controls()
    if 'device' in need:
        GEN.init_device()
    if 'grille' in need:
        GEN.init_grille()
    if 'naibbe' in need:
        init_naibbe()
    if 'p815' in need:
        init_p815()


def tables(C):
    T = G.pair_table(C)
    return T, G.coarse_maps(T)


def nl_corpus(path, mode='prim'):
    built = json.load(open(path, encoding='utf-8'))
    raw, _ = G.nl_raw(built, g821.retain)
    fn = {'prim': G.units_nl, 'orth': lambda w: G.units_nl(w, orth=True),
          'strip': lambda w: G.units_nl(w, strip_diacritics=True)}[mode]
    return G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], fn)


def smoke_b_raw():
    GEN.init_controls()
    return GEN.control_member('G-EDGE', SEED + 777)


def b_primary_raw():
    return smoke_b_raw() if SMOKE else G.b_primary_raw()


def b_primary_corpus(unit_fn=None):
    raw = b_primary_raw()
    return G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], unit_fn or G.units_glyph)


def b_q1_corpus():
    raw = smoke_b_raw() if SMOKE else GEN.b_q1_raw()
    return G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph)


def get_corpus(key):
    """key: ('nl', path, mode) | ('B', 'prim') | ('B', 'q1')."""
    if key not in _W['corp']:
        if key[0] == 'nl':
            C = nl_corpus(key[1], key[2])
        elif key == ('B', 'prim'):
            C = b_primary_corpus()
        elif key == ('B', 'q1'):
            C = b_q1_corpus()
        else:
            raise KeyError(key)
        _W['corp'][key] = (C,) + tables(C)
    return _W['corp'][key]


def boot_corpus(rep):
    """Folio half-sampling replicate of B (amendment A3): floor(F/2) of B's F folios drawn WITHOUT replacement, kept in
    manuscript order with each folio's line order. The v0.2 with-replacement draw duplicated folios, and the plug-in
    CMI of duplicated triples against a page-stratified null inflated R (smoke: +0.006 to +0.009 bits on a G-EDGE
    stand-in whose own windows give 0.0001). Half-sampling never duplicates a folio, but its windows mix sections, so
    the CI is used only together with B's own window interval (5.2; hscheck823). A replicate with no feasible N-pair
    window is redrawn (next draw of the same rng)."""
    if _W.get('boot') and _W['boot'][0] == rep:
        return _W['boot'][1:]
    if 'braw' not in _W:
        _W['braw'] = b_primary_raw()
    raw = _W['braw']
    folios = list(dict.fromkeys(raw['page']))
    by = defaultdict(list)
    for li, f in enumerate(raw['page']):
        by[f].append(li)
    rng = np.random.default_rng([SEED, 31, rep])
    while True:
        pick = np.sort(rng.choice(len(folios), size=len(folios) // 2, replace=False))
        lines, page, ltype = [], [], []
        for fi in pick:
            f = folios[fi]
            for li in by[f]:
                lines.append(raw['lines'][li])
                page.append(f)
                ltype.append(raw['ltype'][li])
        C = G.corpus_from_lines(lines, page, ltype, G.units_glyph)
        T, cm = tables(C)
        if len(G.window_starts(T, N)) > 0:
            break
    _W['boot'] = (rep, T, cm)
    return T, cm


# ================================================================================================ statistics
def window_values(T, cm, s, K, rng, n=N):
    idx = np.arange(s, s + n)
    Tw = G.take(T, idx)
    cw = {k: v[idx] for k, v in cm.items()}
    r = G.window_stats(Tw, cw, LEVEL, K, rng, variants=('base', 'len3', 'x30'))
    b = r['base']
    return {'R': b['R'], 'Rn': b['Rn'], 'R_coarse': b['R_coarse'], 'Rxv': b['Rxv'], 'Rxv_coarse': b['Rxv_coarse'],
            'R_len3': r['len3']['R'], 'R_x30': r['x30']['R'], 'p': b['p'], 'Rxv_p': b['Rxv_p'],
            'n_strata': b['n_strata'], 'singleton_share': b['singleton_share'],
            'n_len3': r['len3']['n_pairs'], 'n_x30': r['x30']['n_pairs']}


def window_base(T, cm, s, K, rng, n=N):
    idx = np.arange(s, s + n)
    Tw = G.take(T, idx)
    b = G.stats_block(Tw, LEVEL, K, rng, {k: v[idx] for k, v in cm.items()}, True)
    return {'R': b['R'], 'R_coarse': b['R_coarse'], 'Rxv': b['Rxv'], 'Rxv_coarse': b['Rxv_coarse'], 'p': b['p'],
            'Rxv_p': b['Rxv_p']}


def full_values(T, cm, K, rng):
    r = G.window_stats(T, cm, LEVEL, K, rng, variants=('base', 'len3', 'x30'))
    out = dict(r['base'])
    out['R_len3'], out['p_len3'] = r['len3']['R'], r['len3']['p']
    out['R_x30'], out['p_x30'] = r['x30']['R'], r['x30']['p']
    return out


def secondaries(T, cm, K, rng):
    """Section 4.5 (reported only): R_F2, R by pair zone, edge-trimmed, top-20-pair share."""
    out = {}
    f2 = G.stats_block(T, LEVEL, K, rng, None, False, target='F2n')
    out['R_F2'], out['p_F2'] = f2['R'], f2['p']
    for z, name in ((0, 'first'), (1, 'interior'), (2, 'last')):
        Ts, cs = G.subset(T, cm, T['zone'] == z)
        if Ts['n'] >= 200:
            b = G.stats_block(Ts, LEVEL, K, rng, cs, False)
            out[f'R_zone_{name}'], out[f'n_zone_{name}'] = b['R'], int(Ts['n'])
    out['R_edge_trimmed'] = out.get('R_zone_interior')      # each line's first and last pair dropped = interior zone
    pairs = Counter(zip(T['pred'].tolist(), T['succ'].tolist()))
    top = {k for k, _ in pairs.most_common(20)}
    keep = np.array([(a, b) not in top for a, b in zip(T['pred'].tolist(), T['succ'].tolist())])
    Ts, _ = G.subset(T, cm, keep)
    b0 = G.stats_block(T, LEVEL, K, rng, None, False)
    b1 = G.stats_block(Ts, LEVEL, K, rng, None, False)
    out['R_all'], out['R_minus_top20'] = b0['R'], b1['R']
    out['top20_share'] = (b0['R'] - b1['R']) / b0['R'] if b0['R'] != 0 else None
    return out


def size_check(vals, ps):
    vals, ps = np.asarray(vals, float), np.asarray(ps, float)
    se = vals.std(ddof=1) / math.sqrt(len(vals))
    ks = kstest(ps, 'uniform').pvalue
    return {'mean': float(vals.mean()), 'se': float(se), 'z': float(vals.mean() / se) if se > 0 else 0.0,
            'mean_ok': bool(abs(vals.mean()) < C1_Z * se), 'ks_p': float(ks), 'ks_ok': bool(ks > C1_KS),
            'share_p_lt_0.05': float((ps < 0.05).mean()), 'pass': bool(abs(vals.mean()) < C1_Z * se and ks > C1_KS)}


# ================================================================================================ tasks: R1
def t_size(args):
    kind, m = args
    seed = SEED + {'G-EDGE': 100_000, 'G-EDGE2': 200_000, 'R2aL': 300_000, 'R2L': 400_000}[kind] + m
    raw = GEN.control_member(kind, seed)
    T, cm = tables(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph))
    b = G.stats_block(T, LEVEL, K_FULL, np.random.default_rng([seed, 7]), cm, True)
    return {k: b[k] for k in ('R', 'p', 'R_coarse', 'p_coarse', 'Rxv', 'Rxv_p', 'Rxv_coarse', 'Rxv_coarse_p',
                              'singleton_share')}


def t_c3(args):
    m, p = args
    seed = SEED + 500_000 + m
    raw = GEN.control_member('R2aL', seed)
    C = G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph)
    T = G.pair_table(C)
    rng = np.random.default_rng([seed, 1])
    starts = G.window_starts(T, N)
    s = int(starts[rng.integers(len(starts))])
    sub = P.window_lines(C, T, s, N)
    mp, pool = P.make_plant(C, [seed, 2])
    lines = P.plant_lines(sub['lines'], mp, pool, p, np.random.default_rng([seed, int(round(p * 1000))])) \
        if p > 0 else sub['lines']
    Ts = G.pair_table({'lines': lines, 'page': sub['page'], 'ltype': sub['ltype']})
    b = G.stats_block(G.take(Ts, np.arange(0, N)), LEVEL, K_WIN, np.random.default_rng([seed, 3]), None, True)
    return {'R': b['R'], 'p': b['p'], 'Rxv': b['Rxv'], 'Rxv_p': b['Rxv_p']}


def code_check(T, what, rng):
    st = G.strata(T, LEVEL)
    base, perm = G.repairings(st, 40, rng)
    Fn = G.apply_perm(T['F1n'], base, perm)
    ra = G.r_stat(T['L1'], T['L2'], T['F1n'], Fn)
    cref = G.cmi_reference(T['L1'], T['L2'], T['F1n'])
    nref = G.null_reference(T['L1'], T['L2'], T['F1n'], st, 40, rng)
    masks = G.vocab_splits(T['pred'], rng, 1)
    xa = float(G.rxv_rows(T['L1'], T['L2'], T['F1n'][None, :], masks)[0])
    xr = float(G.rxv_reference(T['L1'], T['L2'], T['F1n'], masks[0]))
    se = math.sqrt(np.var(nref, ddof=1) / len(nref) + ra['null_sd'] ** 2 / 40)
    z = (ra['null_mean'] - nref.mean()) / se if se > 0 else 0.0
    d = {'what': what, 'cmi_diff': abs(ra['cmi'] - cref), 'rxv_diff': abs(xa - xr), 'null_mean_z': float(z)}
    d['pass'] = bool(d['cmi_diff'] < 1e-10 and d['rxv_diff'] < 1e-10 and abs(z) < 4)
    return d


def stage_R1(workers):
    log('R1 certification')
    out = {}
    # C4 code checks (5 pilot windows, 5 control members)
    sel, _ = P.pilot_selection()
    rng = np.random.default_rng(SEED + 9)
    rows = []
    for t in sel[:5]:
        C = nl_corpus(t['path'])
        T = G.pair_table(C)
        starts = G.window_starts(T, 2000)
        s = int(starts[rng.integers(len(starts))])
        rows.append(code_check(G.take(T, np.arange(s, s + 2000)), f"text:{t['text_id']}", rng))
    GEN.init_controls()
    for m in range(5):
        raw = GEN.control_member('G-EDGE2', SEED + 900_000 + m)
        T = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph))
        rows.append(code_check(T, f'G-EDGE2:{m}', rng))
    a = G.stats_block(T, LEVEL, 50, np.random.default_rng(1), None, True)
    b = G.stats_block(T, LEVEL, 50, np.random.default_rng(1), None, True)
    repro = bool(a['R'] == b['R'] and a['Rxv'] == b['Rxv'])
    out['C4'] = {'rows': rows, 'reproducible': repro, 'pass': bool(all(r['pass'] for r in rows) and repro)}
    log('C4', out['C4']['pass'], [(r['what'], f"{r['cmi_diff']:.1e}", f"{r['rxv_diff']:.1e}",
                                   round(r['null_mean_z'], 2)) for r in rows])
    # survivor regeneration check (3.4; moved here by diff check D1)
    out['regeneration'] = regeneration_check(workers)
    # C1 / C2
    tasks = [(k, m) for k in CONTROLS for m in range(M_SIZE)] + [('R2L', m) for m in range(M_POW)]
    res = run_tasks('R1_size', 't_size', tasks, {'controls', 'device'}, workers)
    by = defaultdict(list)
    for t, r in zip(tasks, res):
        by[t[0]].append(r)
    out['C1'] = {k: {s: size_check([r[s] for r in by[k]], [r[p] for r in by[k]]) for s, p in SIZE_STATS}
                 for k in CONTROLS}
    out['C1']['pass'] = bool(all(out['C1'][k][s]['pass'] for k in CONTROLS for s, _ in SIZE_STATS))
    out['C2'] = {s: float(np.mean([r[p] < 0.01 for r in by['R2L']])) for s, p in SIZE_STATS}
    out['C2']['pass'] = bool(out['C2']['R'] >= 0.95)
    log('C1', out['C1']['pass'], {k: {s: (round(out['C1'][k][s]['z'], 2), round(out['C1'][k][s]['ks_p'], 3))
                                      for s, _ in SIZE_STATS} for k in CONTROLS})
    log('C2', out['C2'])
    # C3 (B-side plant on R2aL windows)
    tasks = [(m, p) for m in range(M_C3) for p in (0.0,) + P_GRID_C3]
    res = run_tasks('R1_c3', 't_c3', tasks, {'device'}, workers)
    d = {(t[0], t[1]): r for t, r in zip(tasks, res)}
    base = [d[(m, 0.0)] for m in range(M_C3)]
    grid = {}
    for p in P_GRID_C3:
        pl = [d[(m, p)] for m in range(M_C3)]
        grid[str(p)] = {'eqR_median': float(np.median([a['R'] - b['R'] for a, b in zip(pl, base)])),
                        'eqRxv_median': float(np.median([a['Rxv'] - b['Rxv'] for a, b in zip(pl, base)])),
                        'detect_R': float(np.mean([a['p'] < 0.01 for a in pl])),
                        'detect_Rxv': float(np.mean([a['Rxv_p'] < 0.01 for a in pl]))}
    p_star = min(P_GRID_C3, key=lambda p: abs(grid[str(p)]['eqR_median'] - TARGET_R))
    bd = float(np.mean([b['p'] < 0.01 for b in base]))
    out['C3'] = {'grid': grid, 'p_star': p_star, 'base_detect_R': bd,
                 'base_detect_Rxv': float(np.mean([b['Rxv_p'] < 0.01 for b in base])),
                 'power_R': grid[str(p_star)]['detect_R'], 'power_Rxv': grid[str(p_star)]['detect_Rxv'],
                 'pass': bool(grid[str(p_star)]['detect_R'] >= 0.80 and bd <= 0.05)}
    log('C3', {k: v for k, v in out['C3'].items() if k != 'grid'})
    out['gate'] = {'continue': bool(out['C1']['pass'] and out['C2']['pass'] and out['C4']['pass']
                                    and out['regeneration']['pass']),
                   'q2_labels_callable': bool(out['C3']['pass'])}
    finish_stage('R1', out)
    return out


# ================================================================================================ tasks: R2 / R3
def t_text_window(args):
    tid, path, mode, w, ti = args
    C, T, cm = get_corpus(('nl', path, mode))
    rng = np.random.default_rng([SEED, 11 if mode == 'prim' else 12, ti, w])
    starts = G.window_starts(T, N)
    s = int(starts[rng.integers(len(starts))])
    return window_values(T, cm, s, K_WIN, rng) if mode == 'prim' else window_base(T, cm, s, K_WIN, rng)


def t_text_full(args):
    tid, path, ti = args
    out = {}
    for mode in ('prim', 'orth', 'strip'):
        C = nl_corpus(path, mode)
        T, cm = tables(C)
        rng = np.random.default_rng([SEED, 13, ti, {'prim': 0, 'orth': 1, 'strip': 2}[mode]])
        if mode == 'prim':
            out['full'] = full_values(T, cm, K_SEC, rng)
            out['secondary'] = secondaries(T, cm, K_SEC, rng)
            out['pairs'] = int(T['n'])
        else:
            b = G.stats_block(T, LEVEL, K_SEC, rng, cm, True)
            out[f'full_{mode}'] = {k: b[k] for k in ('R', 'p', 'R_coarse', 'Rxv', 'Rxv_p', 'Rxv_coarse')}
            out[f'pairs_{mode}'] = int(T['n'])
    return out


def t_b_window(args):
    (w,) = args
    C, T, cm = get_corpus(('B', 'prim'))
    rng = np.random.default_rng([SEED, 21, w])
    starts = G.window_starts(T, N)
    s = int(starts[rng.integers(len(starts))])
    return window_values(T, cm, s, K_WIN, rng)


def t_boot(args):
    rep, w = args
    T, cm = boot_corpus(rep)
    rng = np.random.default_rng([SEED, 32, rep, w])
    starts = G.window_starts(T, N)
    s = int(starts[rng.integers(len(starts))])
    return window_values(T, cm, s, K_BOOT, rng)


def t_b_full(args):
    (which,) = args
    C, T, cm = get_corpus(('B', which))
    rng = np.random.default_rng([SEED, 22, {'prim': 0, 'q1': 1}[which]])
    out = {'full': full_values(T, cm, K_FULL, rng), 'pairs': int(T['n'])}
    if which == 'prim':
        out['secondary'] = secondaries(T, cm, K_SEC, np.random.default_rng([SEED, 23]))
    return out


def decisive_table():
    if SMOKE:
        sel, _ = P.pilot_selection()
        rows = [{'text_id': t['text_id'], 'panel': 'pilot', 'lang': t['lang'], 'cls': t['cls'], 'pairs': t['pairs'],
                 'pairs_orth': t['pairs'], 'path': t['path']} for t in sel[::4][:6]]
        rows[-1]['pairs'] = rows[-1]['pairs_orth'] = 100      # one unlabelled text to exercise that path
    else:
        rows = json.load(open(RES / 'decisive_counts823.json', encoding='utf-8'))['texts']
    rows = sorted(rows, key=lambda r: r['text_id'])
    for i, r in enumerate(rows):
        r['ti'] = i
        r['labelled'] = bool(min(r['pairs'], r['pairs_orth']) >= N)
    return rows


def qtrip(v):
    v = np.asarray(v, float)
    return [float(np.percentile(v, 2.5)), float(np.median(v)), float(np.percentile(v, 97.5))]


def stage_R2(workers):
    log('R2 decisive natural texts')
    rows = decisive_table()
    lab = [r for r in rows if r['labelled']]
    tasks = [(r['text_id'], r['path'], mode, w, r['ti']) for r in lab for mode in ('prim', 'orth') for w in range(W)]
    res = run_tasks('R2_windows', 't_text_window', tasks, set(), workers, chunksize=10)
    win = defaultdict(lambda: defaultdict(list))
    for t, r in zip(tasks, res):
        tid, mode = t[0], t[2]
        for k, v in r.items():
            if k in WIN_KEYS or (mode == 'prim' and k in DIAG_KEYS):
                win[tid][k if mode == 'prim' else f'{k}_orth'].append(v)
    tasks_f = [(r['text_id'], r['path'], r['ti']) for r in rows]
    resf = run_tasks('R2_full', 't_text_full', tasks_f, set(), workers, chunksize=1)
    out = {'texts': []}
    for r, f in zip(rows, resf):
        e = {k: r[k] for k in ('text_id', 'panel', 'lang', 'cls', 'pairs', 'pairs_orth', 'labelled')}
        e.update(f)
        if r['labelled']:
            e['windows_q'] = {k: qtrip(v) for k, v in win[r['text_id']].items()}
            e['windows_detect'] = {'R': float(np.mean(np.asarray(win[r['text_id']]['p']) < 0.01)),
                                   'Rxv': float(np.mean(np.asarray(win[r['text_id']]['Rxv_p']) < 0.01))}
        out['texts'].append(e)
    finish_stage('R2', out)
    return out


def stage_R3(workers):
    log('R3 B')
    full = run_tasks('R3_full', 't_b_full', [('prim',), ('q1',)], set(), workers, chunksize=1)
    wins = run_tasks('R3_windows', 't_b_window', [(w,) for w in range(W)], set(), workers, chunksize=10)
    btasks = [(rep, w) for rep in range(N_BOOT) for w in range(W_BOOT)]
    boots = run_tasks('R3_boot', 't_boot', btasks, set(), workers, chunksize=W_BOOT)
    rep_vals = defaultdict(lambda: defaultdict(list))
    for (rep, w), r in zip(btasks, boots):
        for k in WIN_KEYS:
            rep_vals[rep][k].append(r[k])
    rep_med = {k: [float(np.median(rep_vals[rep][k])) for rep in range(N_BOOT)] for k in WIN_KEYS}
    out = {'full_primary': full[0], 'full_q1': full[1],
           'windows_q': {k: qtrip([r[k] for r in wins]) for k in WIN_KEYS},
           'windows_diag': {k: qtrip([r[k] for r in wins]) for k in DIAG_KEYS},
           'windows_detect': {'R': float(np.mean([r['p'] < 0.01 for r in wins])),
                              'Rxv': float(np.mean([r['Rxv_p'] < 0.01 for r in wins]))},
           'boot_ci': {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in rep_med.items()},
           'boot_replicate_medians': rep_med}
    finish_stage('R3', out)
    return out


# ================================================================================================ R4 labels
def q2_label(bmed, bci, tq, meta, need_classes=True, bwin=None):
    """5.2 (v1 after the confirmation pass): ABOVE needs B's CI lower bound AND B's own window 2.5% quantile above
    every labelled text's 97.5% window quantile; BELOW mirrors it. The half-sample CI mixes sections and can sit off
    B's contiguous-window median (hscheck823); B's window interval treats B exactly like a text, so a miscentred CI
    cannot by itself produce ABOVE or BELOW. Whether B's median lies inside its CI is returned as a flag."""
    if not tq:
        return 'NO-TEXTS', [], None
    lo, hi = bci
    inside_ci = bool(lo <= bmed <= hi)
    wlo, whi = (bwin[0], bwin[2]) if bwin is not None else (lo, hi)
    tmax, tmin = max(q[2] for q in tq.values()), min(q[0] for q in tq.values())
    if lo > tmax and wlo > tmax:
        return 'ABOVE', [], inside_ci
    if hi < tmin and whi < tmin:
        return 'BELOW', [], inside_ci
    ins = [t for t, q in tq.items() if q[0] <= bmed <= q[2]]
    langs = {meta[t]['lang'] for t in ins}
    classes = {meta[t]['cls'] for t in ins}
    ok = len(ins) >= 2 and len(langs) >= 2 and (len(classes) >= 2 or not need_classes)
    return ('INSIDE' if ok else 'EDGE'), ins, inside_ci


def agree(labels):
    labs = set(labels)
    return labs.pop() if len(labs) == 1 else 'SCALE-DEPENDENT'


def stage_R4(r1, r2, r3):
    log('R4 B-null, Q2 labels, certification')
    bp = r3['full_primary']['full']
    bnull = {'R': {'p': bp['p'], 'discriminator': bool(bp['p'] <= 0.01)},
             'Rxv': {'p': bp['Rxv_p'], 'discriminator': bool(bp['Rxv_p'] <= 0.01)}}
    texts = [t for t in r2['texts'] if t['labelled']]
    meta = {t['text_id']: t for t in texts}
    bq, bci = r3['windows_q'], r3['boot_ci']

    def b_of(var):
        base = var.replace('_orth', '')
        return bq[base][1], bci[base]

    def labels_for(subset, need_classes):
        per = {}
        for var in REQ['R']:
            tq = {t['text_id']: t['windows_q'][var] for t in subset if var in t['windows_q']}
            bmed, ci = b_of(var)
            lab, ins, inci = q2_label(bmed, ci, tq, meta, need_classes, bq[var.replace('_orth', '')])
            per[var] = {'label': lab, 'inside_texts': ins, 'B_median': bmed, 'B_ci': ci, 'B_median_inside_ci': inci,
                        'B_window_q': bq[var.replace('_orth', '')]}
        return {'per_variant': per, 'label': agree([v['label'] for v in per.values()])}

    callable_ = r1['gate']['q2_labels_callable']
    status = 'LABEL' if callable_ and bnull['R']['discriminator'] else 'DESCRIPTIVE'
    panel = {'R': labels_for(texts, True)}
    panel['R']['status'] = status
    # R_xv: descriptive in Q2 (A9): B's values and where they fall, no label
    rx = {}
    for var in REQ['Rxv']:
        tq = {t['text_id']: t['windows_q'][var] for t in texts if var in t['windows_q']}
        bmed, ci = b_of(var)
        rx[var] = {'B_median': bmed, 'B_window_q': bq[var.replace('_orth', '')], 'B_ci': ci,
                   'texts_containing_B_median': [t for t, q in tq.items() if q[0] <= bmed <= q[2]],
                   'texts_range': [min(q[0] for q in tq.values()), max(q[2] for q in tq.values())] if tq else None}
    panel['Rxv'] = {'status': 'DESCRIPTIVE (LOW-RESOLUTION, A9)', 'per_variant': rx}
    by_cls = defaultdict(list)
    for t in texts:
        by_cls[t['cls']].append(t)
    classes = {}
    for c, v in by_cls.items():
        if len(v) >= MIN_CLASS:
            classes[c] = labels_for(v, False)
            classes[c]['status'] = status
        else:
            classes[c] = {'descriptive': True, 'n': len(v)}
    cert = {'R': bool(panel['R']['label'] == 'INSIDE' and bnull['R']['discriminator'])}
    # operating characteristic on the decisive texts (no B): each labelled text, its window median and window
    # interval standing for B's median and CI, placed among the others under every required R variant
    oc = {'per_variant': defaultdict(lambda: defaultdict(int)), 'joint': defaultdict(int), 'per_text': {}}
    for t in texts:
        others = [u for u in texts if u['text_id'] != t['text_id']]
        labs = []
        for var in REQ['R']:
            tq = {u['text_id']: u['windows_q'][var] for u in others}
            q = t['windows_q'][var]
            lab, _, _ = q2_label(q[1], [q[0], q[2]], tq, meta, True, q)
            oc['per_variant'][var][lab] += 1
            labs.append(lab)
        j = agree(labs)
        oc['joint'][j] += 1
        oc['per_text'][t['text_id']] = j
    oc = {'per_variant': {k: dict(v) for k, v in oc['per_variant'].items()}, 'joint': dict(oc['joint']),
          'per_text': oc['per_text'], 'n': len(texts)}
    # descriptive: B's R among labelled texts with a similar singleton share (confirmation finding 4)
    b_ss = r3['windows_diag']['singleton_share'][1]
    near = [t for t in texts if abs(t['windows_q']['singleton_share'][1] - b_ss) <= SS_BAND]
    tq = {t['text_id']: t['windows_q']['R'] for t in near}
    matched = {'B_singleton_share': b_ss, 'texts': [t['text_id'] for t in near],
               'placement': (q2_label(bq['R'][1], bci['R'], tq, meta, True, bq['R'])[0] if tq else 'NO-TEXTS'),
               'note': 'descriptive, no label'}
    out = {'B_null': bnull, 'Q2_panel': panel, 'Q2_classes': classes, 'independently_certified': cert,
           'n_labelled': len(texts), 'labelled_by_class': {c: len(v) for c, v in by_cls.items()},
           'C3_pass': callable_, 'operating_characteristic': oc, 'singleton_share_matched': matched,
           'diagnostics': {'B': r3['windows_diag'],
                           'texts': {t['text_id']: {k: t['windows_q'][k] for k in DIAG_KEYS} for t in texts}}}
    log('B-null', bnull)
    log('Q2 R', panel['R']['label'], panel['R']['status'], 'certified', cert, 'OC joint', oc['joint'])
    finish_stage('R4', out)
    return out


# ================================================================================================ R5 rivals
def init_naibbe():
    H = GEN._imp('naibbe_harness', P757 / 'naibbe_harness.py')
    X = GEN._imp('grille778', P778 / 'scripts/grille778.py')
    sk = H.load_skeleton()
    gsk = X.skeleton()
    assert sk['B'] == gsk['lines'] and sk['folio'] == gsk['folio']
    v = NAIBBE_VARIANT
    m = H.load_version(v[0])
    _W['naibbe'] = {'H': H, 'sk': sk, 'm': m, 'pt': H.plaintext(v[1], m), 'par': gsk['par_initial'],
                    'timm': H.Timm(sk['B'], sk['folio']), 'noise': H.noise_model()}


def naibbe_vi():
    import itertools
    vs = list(itertools.product(['GV1', 'GV2'], ['P-REC', 'P-PHA', 'P-ITA', 'P-NH'], ['STREAM', 'WRAP'], [0, 3],
                                ['V0', 'V1']))
    return vs.index(NAIBBE_VARIANT)


def init_p815():
    sys.path.insert(0, str(P815 / 'scripts'))
    import lsq815 as L
    import run815 as R815
    cip = L.Cipher()
    sk = L.S.skeleton()
    gsk = GEN._imp('grille778', P778 / 'scripts/grille778.py').skeleton()
    assert sk['lines'] == gsk['lines'] and sk['folio'] == gsk['folio'], 'PHASE_815 skeleton differs from Q1'
    vs = [v for v in R815.variants() if v['family'] == 'BASE' or v['fit']['verification_pass']]
    vi = next(i for i, v in enumerate(vs) if v['name'] == P815_VARIANT)
    _W['p815'] = {'L': L, 'cip': cip, 'sk': sk, 'sl': L.slots(sk), 'conv': L.Conventions(L.b_tables(sk)),
                  'pt': L.H.plaintext(vs[vi]['plaintext'], cip.m)[0], 'noise': L.H.noise_model(), 'v': vs[vi],
                  'vi': vi, 'seed': R815.SEED}


def score_lines(lines, page, ltype, rng):
    T, cm = tables(G.corpus_from_lines(lines, page, ltype, G.units_glyph))
    b = G.stats_block(T, LEVEL, K_RIVAL, rng, cm, True)
    return {k: b[k] for k in ('R', 'p', 'R_coarse', 'Rxv', 'Rxv_p', 'Rxv_coarse', 'n_pairs')}


def t_regen(args):
    vi, m, off = args
    return {'D': [float(x) for x in GEN.grille_member(vi, m, off, with_stats=True)['D']]}


def t_rival(args):
    vi, m, off = args
    raw = GEN.grille_member(vi, m, off)
    return score_lines(raw['lines'], raw['page'], raw['ltype'], np.random.default_rng([SEED, 51, vi, m, off]))


def t_place(args):
    gen, m = args
    rng = np.random.default_rng([SEED, 61, {'naibbe': 0, 'timm': 1, 'p815': 2}[gen], m])
    if gen in ('naibbe', 'timm'):
        Z = _W['naibbe']
        H, sk = Z['H'], Z['sk']
        if gen == 'naibbe':
            seed = 757_000_000 + 10_000 * naibbe_vi() + m
            toks, _ = H.gen_stream(Z['m'], Z['pt'], seed, sk['n_certain'], bool(NAIBBE_VARIANT[3]))
            lines = H.pour(toks, sk['B'])
        else:
            lines = Z['timm'].generate(sk['B'], np.random.default_rng(757_930_000 + m))
        return score_lines(lines, sk['folio'], Z['par'], rng)
    Q = _W['p815']
    L, v = Q['L'], Q['v']
    enc = L.Encoder(Q['cip'], Q['conv'], v['lam'], v['nu'], v['null_kind'])
    lines, _, _, _ = L.encode(enc, Q['sk'], Q['sl'], Q['pt'], np.random.default_rng([Q['seed'], Q['vi'], m]), sr=v['sr'])
    lines = L.H.apply_noise(lines, Q['noise'], np.random.default_rng([Q['seed'], Q['vi'], m, 1]))
    return score_lines(lines, Q['sk']['folio'], Q['sk']['par_initial'], rng)


def place(b, vals):
    vals = np.asarray(vals, float)
    sd = vals.std(ddof=1)
    z = (b - vals.mean()) / sd if sd > 0 else float('inf') * np.sign(b - vals.mean())
    beyond = bool(b < vals.min() or b > vals.max())
    return {'B': float(b), 'mean': float(vals.mean()), 'sd': float(sd), 'min': float(vals.min()),
            'max': float(vals.max()), 'z_B': float(z), 'rank_B': int((vals < b).sum()), 'n': int(len(vals)),
            'beyond': beyond, 'outside': bool(beyond and abs(z) > Z_STAR)}


def regeneration_check(workers):
    """3.4 / edit 12: survivors' D2-D6 (already exposed in PHASE_778) must reproduce the stored panels. Runs in stage
    R1 (diff check D1) so that a mismatch stops the phase before any B value exists."""
    npz = {0: np.load(P778 / 'results/panel_raw778_offset0.npz')['D'],
           5_000_000: np.load(P778 / 'results/panel_raw778_offset5000000.npz')['D']}
    tasks = [(vi, m, 0) for vi in SURVIVORS for m in range(N_REGEN)] + \
            [(vi, m, 5_000_000) for vi in SURVIVORS for m in range(N_REGEN_RERUN)]
    res = run_tasks('R1_regen', 't_regen', tasks, {'grille'}, workers, chunksize=1)
    rows = []
    for (vi, m, off), r in zip(tasks, res):
        a, b = np.asarray(r['D'], float), np.asarray(npz[off][vi, m], float)
        same_nan = bool(np.array_equal(np.isnan(a), np.isnan(b)))
        d = float(np.nanmax(np.abs(a - b))) if (~np.isnan(a)).any() else 0.0
        rows.append({'vi': vi, 'm': m, 'offset': off, 'same_nan': same_nan, 'max_abs_diff': d,
                     'ok': bool(same_nan and d <= 1e-9)})
    regen_ok = all(r['ok'] for r in rows)
    log('regeneration check', regen_ok, 'max |diff|', max(r['max_abs_diff'] for r in rows))
    return {'pass': regen_ok, 'max_abs_diff': max(r['max_abs_diff'] for r in rows), 'n': len(rows), 'rows': rows}


def stage_R5(workers, r3, r4):
    log('R5 rivals')
    out = {}
    bq1 = r3['full_q1']['full']
    tasks = [(vi, m, off) for vi in SURVIVORS for off in OFFSETS for m in range(M_RIVAL)]
    res = run_tasks('R5_rivals', 't_rival', tasks, {'grille'}, workers, chunksize=5)
    labels_on = {s: r4['B_null'][s]['discriminator'] for s in ('R', 'Rxv')}
    cert = r4['independently_certified']
    GEN.init_grille()                                   # variant names in the main process
    q1 = {}
    for vi in SURVIVORS:
        rr = [r for t, r in zip(tasks, res) if t[0] == vi]
        pl = {s: place(bq1[s], [r[s] for r in rr]) for s in ('R', 'Rxv', 'R_coarse', 'Rxv_coarse')}
        name = GEN._S['variants'][vi]['name']
        e = {'name': name, 'placement': pl,
             'members_p_lt_0.01': {s: float(np.mean([r[p] < 0.01 for r in rr])) for s, p in (('R', 'p'),
                                                                                             ('Rxv', 'Rxv_p'))}}
        if not (labels_on['R'] and labels_on['Rxv']):
            e['label'] = 'PLACEMENT ONLY (B-null on ' + ', '.join(s for s in labels_on if not labels_on[s]) + ')'
        else:
            dirs = {s: ('rival above B' if pl[s]['B'] < pl[s]['mean'] else 'rival below B') for s in ('R', 'Rxv')}
            if pl['R']['outside'] and pl['Rxv']['outside'] and dirs['R'] == dirs['Rxv']:
                yes = 'yes' if cert['R'] else 'no'
                e['label'] = f"OUTSIDE ON R AND R_xv ({dirs['R']}; R independently certified: {yes})"
            else:
                e['label'] = (f"NOT OUTSIDE (R: {'outside' if pl['R']['outside'] else 'not outside'}; "
                              f"R_xv: {'outside' if pl['Rxv']['outside'] else 'not outside'}; "
                              f"directions {dirs['R']} / {dirs['Rxv']})")
        q1[str(vi)] = e
        log('Q1', vi, e['label'], {s: (round(pl[s]['z_B'], 2), pl[s]['rank_B']) for s in ('R', 'Rxv')})
    out['Q1'] = q1
    out['B_q1'] = {s: bq1[s] for s in ('R', 'p', 'Rxv', 'Rxv_p', 'R_coarse', 'Rxv_coarse')}
    ptasks = [(g, m) for g in ('naibbe', 'timm', 'p815') for m in range(M_PLACE)]
    pres = run_tasks('R5_place', 't_place', ptasks, {'naibbe', 'p815'}, workers, chunksize=5)
    out['placement_only'] = {}
    for g in ('naibbe', 'timm', 'p815'):
        rr = [r for t, r in zip(ptasks, pres) if t[0] == g]
        out['placement_only'][g] = {s: {k: v for k, v in place(bq1[s], [r[s] for r in rr]).items()
                                        if k != 'outside'} for s in ('R', 'Rxv')}
    out['placement_only']['variants'] = {'naibbe': '/'.join(map(str, NAIBBE_VARIANT)), 'p815': P815_VARIANT,
                                         'timm': 'PHASE_757 Timm (SELF_CITATION fit)'}
    finish_stage('R5', out)
    return out


# ================================================================================================ R6 descriptives
def pseudo_pages(segs):
    page, ntok, blk = [], 0, 0
    for s in segs:
        page.append(f'p{blk}')
        ntok += len(s)
        if ntok >= G.PSEUDO_PAGE:
            blk, ntok = blk + 1, 0
    return page


def t_gb(args):
    kind, name = args
    G7 = GEN._imp('g764', P764 / 'g764.py')
    segs = (G7.load_gibberish() if kind == 'gib' else G7.load_meaningful())[name]
    lines = [[''.join(w) for w in s] for s in segs]
    C = G.corpus_from_lines(lines, pseudo_pages(segs), [i == 0 for i in range(len(segs))], G.units_nl)
    T, cm = tables(C)
    if T['n'] < 20:
        return {'pairs': int(T['n'])}
    b = G.stats_block(T, LEVEL, K_FULL, np.random.default_rng([SEED, 71, hash_name(kind + name)]), cm, True)
    return {'pairs': int(T['n']), **{k: b[k] for k in ('R', 'p', 'Rxv', 'Rxv_p', 'R_coarse')}}


def hash_name(s):
    return int(hashlib.sha256(s.encode('utf-8')).hexdigest()[:8], 16)


def t_bchunk(args):
    rep, kind, name, P_ = args
    C, T, cm = get_corpus(('B', 'prim'))
    rng = np.random.default_rng([SEED, 72, rep, hash_name(kind + name)])
    starts = G.window_starts(T, P_)
    s = int(starts[rng.integers(len(starts))])
    idx = np.arange(s, s + P_)
    Tw = G.take(T, idx)
    b = G.stats_block(Tw, LEVEL, K_SEC, rng, None, False)
    return {'R': b['R'], 'pairs': P_}


def t_desc(args):
    (what,) = args
    rng = np.random.default_rng([SEED, 81, hash_name(what)])
    if what == 'currier_A':
        raw = G.currier_a_raw()
        C = G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph)
    elif what == 'B_EVA':
        C = b_primary_corpus(G.units_eva)
    elif what == 'B_ZL':
        G7 = GEN._imp('g764', P764 / 'g764.py')
        lines, page, ltype = [], [], []
        for folio, segs in G7.load_b_zl(True):
            for s in segs:
                lines.append([''.join(u) for u in s])
                page.append(folio)
                ltype.append(0)
        C = G.corpus_from_lines(lines, page, ltype, G.units_glyph)
    T, cm = tables(C)
    return {'pairs': int(T['n']), 'full': full_values(T, cm, K_FULL, rng)}


def stage_R6(workers):
    log('R6 descriptives')
    out = {}
    what = ('B_EVA',) if SMOKE else ('currier_A', 'B_EVA', 'B_ZL')       # smoke: never real A or real B (ZL)
    res = run_tasks('R6_desc', 't_desc', [(w_,) for w_ in what], set(), workers, chunksize=1)
    out.update({k: r for k, r in zip(what, res)})
    G7 = GEN._imp('g764', P764 / 'g764.py')
    names = [('gib', n) for n in G7.load_gibberish()] + [('mean', n) for n in G7.load_meaningful()]
    if SMOKE:
        names = names[:3] + names[-3:]
    gb = run_tasks('R6_gb', 't_gb', names, set(), workers, chunksize=4)
    sets = {}
    for kind in ('gib', 'mean'):
        rr = [(n, r) for (k, n), r in zip(names, gb) if k == kind and 'R' in r]
        w = np.array([r['pairs'] for _, r in rr], float)
        sets[kind] = {'n_samples': len(rr), 'pairs': int(w.sum()),
                      'R_pair_weighted': float(np.sum(w * np.array([r['R'] for _, r in rr])) / w.sum()),
                      'samples': {n: r for n, r in rr}}
    ctasks = [(rep, kind, n, sets[kind]['samples'][n]['pairs']) for rep in range(20) for kind in ('gib', 'mean')
              for n in sets[kind]['samples']]
    cres = run_tasks('R6_bchunks', 't_bchunk', ctasks, set(), workers, chunksize=20)
    for kind in ('gib', 'mean'):
        means = []
        for rep in range(20):
            rr = [r for t, r in zip(ctasks, cres) if t[0] == rep and t[1] == kind]
            w = np.array([r['pairs'] for r in rr], float)
            means.append(float(np.sum(w * np.array([r['R'] for r in rr])) / w.sum()))
        sets[kind]['B_matched_set_means'] = means
    out['gaskell_bowern'] = sets
    finish_stage('R6', out)
    return out


# ================================================================================================ bench / main
def bench():
    """Timings on controls and one pilot text only (never B, a decisive text or a survivor)."""
    idle()
    _W['corp'] = {}
    t = {}
    sel, _ = P.pilot_selection()
    C = nl_corpus(sel[4]['path'])
    T, cm = tables(C)
    s = int(G.window_starts(T, N)[0])
    t0 = time.time(); window_values(T, cm, s, K_WIN, np.random.default_rng(1)); t['text_window_K200_all'] = time.time() - t0
    t0 = time.time(); window_values(T, cm, s, K_BOOT, np.random.default_rng(1)); t['text_window_K100_all'] = time.time() - t0
    t0 = time.time(); window_base(T, cm, s, K_WIN, np.random.default_rng(1)); t['text_window_K200_base'] = time.time() - t0
    GEN.init_controls()
    raw = GEN.control_member('G-EDGE', SEED + 999)
    Tc, cmc = tables(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph))
    s = int(G.window_starts(Tc, N)[0])
    t0 = time.time(); window_values(Tc, cmc, s, K_BOOT, np.random.default_rng(1)); t['ctrl_window_K100_all'] = time.time() - t0
    t0 = time.time(); G.stats_block(Tc, LEVEL, K_FULL, np.random.default_rng(1), cmc, True); t['ctrl_full_K1000'] = time.time() - t0
    t0 = time.time(); G.stats_block(Tc, LEVEL, K_RIVAL, np.random.default_rng(1), cmc, True); t['ctrl_full_K200'] = time.time() - t0
    GEN.init_grille()
    t0 = time.time(); raw = GEN.grille_member(40, 0, 0); t['grille_gen'] = time.time() - t0
    print(json.dumps({k: round(v, 2) for k, v in t.items()}, indent=1))
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--freeze', action='store_true')
    ap.add_argument('--bench', action='store_true')
    ap.add_argument('--stages', default='R1,R2,R3,R4,R5,R6')
    a = ap.parse_args()
    if a.freeze:
        do_freeze()
        return
    if a.bench:
        bench()
        return
    idle()
    if not SMOKE:
        assert os.environ.get('PYTHONHASHSEED') == '0', 'run with PYTHONHASHSEED=0'
    OUTD.mkdir(parents=True, exist_ok=True)
    bad = [] if SMOKE else verify_freeze()
    if bad:
        log('LOCK CHECK FAILED', bad)
        return
    log('=== run823 start; lock check passed;', settings())
    stages = a.stages.split(',')
    ld = lambda n: json.loads(stage_out(n).read_text(encoding='utf-8')) if stage_out(n).exists() else None  # noqa
    r1 = stage_R1(a.workers) if 'R1' in stages else ld('R1')
    if not r1['gate']['continue']:
        log('STOP after R1: certification failed', r1['gate'])
        if not SMOKE:                                   # smoke K cannot reach p < 0.01; continue to exercise code
            return
    r2 = stage_R2(a.workers) if 'R2' in stages else ld('R2')
    r3 = stage_R3(a.workers) if 'R3' in stages else ld('R3')
    r4 = stage_R4(r1, r2, r3) if 'R4' in stages else ld('R4')
    if 'R5' in stages:
        stage_R5(a.workers, r3, r4)
    if 'R6' in stages:
        stage_R6(a.workers)
    log('=== run823 done')


if __name__ == '__main__':
    main()
