#!/usr/bin/env python3
"""PHASE_820 v2 shared helpers (no work at import beyond importing PHASE_819's locked pos819 unedited).

- A: PHASE_819's arm A library, phases/PHASE_819_LM_PROBE_RETESTS/scripts/pos819.py (locked at phase819-lock; never
  edited). Its corpus directory is the module constant DATA810; use_data() points it at one of PHASE_820's folders
  (the only override). Everything else (D_rot, R, seeds, bootstrap, KMAX rule, pair intervals, call_a, raw U,
  like-for-like, descriptives) is pos819's own.
- Data: data/ (PRIMARY: PHASE_810's corpora with GER-BR1500 repaired in place), data_ref/ (GER-BR1500 reference:
  PHASE_810's lines with the same exclusions), data_redrawn/ (descriptive: the re-drawn rebuild).
- The consequence table is PHASE_819's pre-registered 3x2 table (PHASE_819 PRE_REGISTRATION §7), copied as text.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
P819 = ROOT / 'phases' / 'PHASE_819_LM_PROBE_RETESTS'
P810 = ROOT / 'phases' / 'PHASE_810_GLYPH_UNIT_COMPRESSION'
DATA820 = PH / 'data'
DATA_REF = PH / 'data_ref'
DATA_REDRAWN = PH / 'data_redrawn'
REPORT = PH / 'results' / 'build820_report.json'
REPAIR = PH / 'results' / 'inplace_repair820.json'
POS819 = P819 / 'scripts' / 'pos819.py'
CHECKSUMS819 = P819 / 'results' / 'input_checksums819.json'
RUN819 = P819 / 'results' / 'run819.json'
if str(P819 / 'scripts') not in sys.path:
    sys.path.insert(0, str(P819 / 'scripts'))
import pos819 as A  # noqa: E402  locked at phase819-lock; imported unedited

PATTERN = r'[\-¬=]\s*\n\s*'          # the re-drawn build's rejoin pattern, pre-registered (§2)
CHANGED = 'GER-BR1500'
UNCHANGED = ('VOY-ALL', 'VOY-ALL__B', 'LAT-691', 'ENG-691', 'LAT-EBEN', 'LAT-PICC', 'ITA-DANTE')
EXPECTED_CHANGED_LINES = 23           # from build_corpora820 (inplace_repair820.json), pre-registered (§2)
Z_G2 = 1.96                            # one corpus, two-sided 0.05
REPRO_TOL = 1e-9


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT.resolve())).replace('\\', '/')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def use_data(d=DATA820):
    """The single override: pos819's corpus directory."""
    A.DATA810 = Path(d)
    return A.DATA810


def load_from(d, name):
    return json.load(open(Path(d) / f'{name}.json', encoding='utf-8'))['lines']


def pos819_matches_lock():
    locked = json.loads(CHECKSUMS819.read_text(encoding='utf-8'))
    return bool(locked.get(rel(POS819)) == sha(POS819))


def identity(data_dir=DATA820):
    locked = json.loads(CHECKSUMS819.read_text(encoding='utf-8'))
    out = {}
    for n in UNCHANGED + (CHANGED,):
        new, old = Path(data_dir) / f'{n}.json', P810 / 'data' / f'{n}.json'
        h = sha(new) if new.exists() else None
        out[n] = {'sha256': h, 'identical_to_810': bool(h is not None and old.exists() and h == sha(old)),
                  'identical_to_819_lock': bool(h is not None and h == locked.get(rel(old)))}
    return out


def inplace_check():
    """The in-place GER-BR1500 against PHASE_810's: same line count, units and splits in order (no exclusions), and
    its words differ exactly on the recorded lines; the reference equals PHASE_810's file when nothing is excluded."""
    rec = json.loads(REPAIR.read_text(encoding='utf-8'))
    excl = rec['record']['excluded_from_scoring_both_versions']
    old = load_from(P810 / 'data', CHANGED)
    new = load_from(DATA820, CHANGED)
    keep = [k for k in range(len(old)) if k not in set(excl)]
    old_k = [old[k] for k in keep]
    same_shape = len(new) == len(old_k) and all(a['unit'] == b['unit'] and a['split'] == b['split']
                                                for a, b in zip(new, old_k))
    diff_lines = [keep[i] for i, (a, b) in enumerate(zip(new, old_k)) if a['words'] != b['words']]
    recorded = sorted(c['line'] for c in rec['changed_lines'])
    ref_ok = (sha(DATA_REF / f'{CHANGED}.json') == sha(P810 / 'data' / f'{CHANGED}.json')) if not excl else \
        [r for r in load_from(DATA_REF, CHANGED)] == old_k
    return {'line_count': len(new), 'line_count_810': len(old), 'excluded': excl,
            'same_count_units_splits': bool(same_shape and not excl and len(new) == len(old)),
            'differing_lines': len(diff_lines), 'differing_equals_record': diff_lines == recorded,
            'differing_equals_expected': len(diff_lines) == EXPECTED_CHANGED_LINES, 'reference_ok': bool(ref_ok)}


def env_fingerprint():
    return f"python {sys.version.split()[0]}; numpy {np.__version__}"


def mem_snapshot():
    import psutil
    mi = psutil.Process().memory_info()
    d = {'rss_mb': mi.rss / 2 ** 20}
    if getattr(mi, 'peak_wset', None):
        d['peak_rss_mb'] = mi.peak_wset / 2 ** 20
    return {k: round(v, 1) for k, v in d.items()}


def consequence(call, raw_u_holds):
    """PHASE_819's pre-registered 3x2 table (its PRE_REGISTRATION §7), applied to PHASE_820's call."""
    if call == 'SURVIVES':
        return ('C2016 Tier 2, restated to the D_rot measurement only; the U figure stays Tier 3' if not raw_u_holds else
                'C2016 Tier 2, restated to the D_rot measurement; the equal-fit U figure reported beside it')
    if call == 'PARTIAL':
        return ('C2016 stays Tier 3 as a whole (D_rot result recorded as the route back)' if not raw_u_holds else
                'C2016 Tier 2, restated to the equal-fit U figure, with a scope note naming the unseparated texts')
    return ('C2016 stays Tier 3 as a whole' if not raw_u_holds else
            'C2016 Tier 2, restated to the equal-fit U figure ("U holds, D_rot does not"); line-position clause Tier 3')


def attribution(rep, ref, b_rep, b_ref):
    """Repaired minus unrepaired GER-BR1500 (same lines, units, splits and seeds): D_rot and U_pool differences with
    paired bootstrap intervals (the same unit draws: same name, same units)."""
    d = np.asarray(b_rep['D']) - np.asarray(b_ref['D'])
    u = np.asarray(b_rep['U']) - np.asarray(b_ref['U'])
    ci = A.pct(d)
    return {'delta_D_rot': rep['D_rot'] - ref['D_rot'], 'delta_D_rot_ci': ci, 'delta_D_rot_sd': float(d.std(ddof=1)),
            'delta_U_pool': rep['U_pool'] - ref['U_pool'], 'delta_U_pool_ci': A.pct(u),
            'label': ('fragments were adding to D_rot' if ci[1] < 0 else 'fragments were lowering D_rot' if ci[0] > 0
                      else 'no detectable fragment contribution'),
            'note': 'repaired minus unrepaired: a negative value means the fragments were adding to D_rot'}


def reproduction(res_line, ref_ger=None):
    """Unchanged corpora (and the unrepaired GER-BR1500 reference, when nothing is excluded) must reproduce PHASE_819's
    stored arm A values to 1e-9 (same code, data and seeds)."""
    ref = json.loads(RUN819.read_text(encoding='utf-8'))['armA_line']
    keys = ('D_rot', 'U_pool', 'rot_term', 'D_masked', 'D_rot_w20')
    rows = {n: res_line[n] for n in UNCHANGED}
    if ref_ger is not None:
        rows[CHANGED + ' (reference)'] = ref_ger
    out = {}
    for n, r in rows.items():
        x = ref[n.split(' ')[0]]
        diffs = {k: abs(r[k] - x[k]) for k in keys}
        diffs['D_rot_ci'] = max(abs(a - b) for a, b in zip(r['D_rot_ci'], x['D_rot_ci']))
        out[n] = {'ok': bool(all(v <= REPRO_TOL for v in diffs.values())), 'max_abs_diff': max(diffs.values())}
    return {'all_ok': all(v['ok'] for v in out.values()), 'rows': out}
