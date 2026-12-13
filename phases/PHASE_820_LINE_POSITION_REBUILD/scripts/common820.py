#!/usr/bin/env python3
"""PHASE_820 v3 shared helpers (no work at import beyond importing PHASE_819's locked pos819 and repair820, unedited).

- A: PHASE_819's arm A library (pos819.py, locked at phase819-lock; never edited). Its corpus directory is the module
  constant DATA810; use_data() points it at PHASE_820's data/ (the only override).
- Data: data/ (PRIMARY: PHASE_810's corpora; GER-BR1500 with every detected line-end word break repaired in place),
  data_ref/ (unrepaired GER-BR1500), data_marked/ (v2's marked-only repair; descriptive), data_redrawn/ (v1's re-drawn
  rebuild; descriptive).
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
DATA_MARKED = PH / 'data_marked'
DATA_REDRAWN = PH / 'data_redrawn'
REPORT = PH / 'results' / 'build820_report.json'
REPAIR = PH / 'results' / 'inplace_repair820.json'
MANIFEST = PH / 'results' / 'data_manifest820.json'
PRECISION = PH / 'results' / 'precision820_judgements.json'
POS819 = P819 / 'scripts' / 'pos819.py'
CHECKSUMS819 = P819 / 'results' / 'input_checksums819.json'
RUN819 = P819 / 'results' / 'run819.json'
if str(P819 / 'scripts') not in sys.path:
    sys.path.insert(0, str(P819 / 'scripts'))
import pos819 as A  # noqa: E402  locked at phase819-lock; imported unedited
sys.path.insert(0, str(HERE))
import repair820 as RP  # noqa: E402

PATTERN = r'[\-¬=]\s*\n\s*'          # the re-drawn build's rejoin pattern, pre-registered (§2)
CHANGED = 'GER-BR1500'
MARKED_KEY = CHANGED + ' (marked only, descriptive)'
UNCHANGED = ('VOY-ALL', 'VOY-ALL__B', 'LAT-691', 'ENG-691', 'LAT-EBEN', 'LAT-PICC', 'ITA-DANTE')
EXPECTED = {'lines_changed': 765, 'test_lines_changed': 65, 'marked_lines_changed': 23}   # pre-registered (§2)
Z_G2 = 2.69                            # PHASE_819's rule (Bonferroni over its 7 corpora), design audit D2
REPRO_TOL = 1e-9
MIRROR_TOL = 1e-12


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


def _replay(key, data_dir):
    """Content invariant: PHASE_810's lines with the recorded moves applied must equal the repaired file exactly."""
    rec = json.loads(REPAIR.read_text(encoding='utf-8'))[key]
    old = load_from(P810 / 'data', CHANGED)
    new = load_from(data_dir, CHANGED)
    exp = [list(r['words']) for r in old]
    bad = 0
    for b in rec['breaks']:
        if b['from_line'] is not None:
            if not exp[b['from_line']] or exp[b['from_line']][0] != b['f']:
                bad += 1
                continue
            exp[b['from_line']].pop(0)
        if b['to_line'] is not None:
            exp[b['to_line']][-1] += b['f']
    shape = len(new) == len(old) and all(a['unit'] == o['unit'] and a['split'] == o['split'] for a, o in zip(new, old))
    diff = [i for i, (a, o) in enumerate(zip(new, old)) if a['words'] != o['words']]
    return {'same_count_units_splits': bool(shape), 'line_count': len(new),
            'replay_equals_file': bool(bad == 0 and [r['words'] for r in new] == exp), 'replay_mismatches': bad,
            'lines_changed': len(diff), 'test_lines_changed': sum(1 for i in diff if old[i]['split'] == 'test'),
            'emptied': sum(1 for r in new if not r['words']), 'record_lines_changed': rec['record']['lines_changed']}


def inplace_checks():
    full = _replay(CHANGED, DATA820)
    marked = _replay(MARKED_KEY, DATA_MARKED)
    ref_ok = sha(DATA_REF / f'{CHANGED}.json') == sha(P810 / 'data' / f'{CHANGED}.json')
    ok = (full['same_count_units_splits'] and full['replay_equals_file'] and full['emptied'] == 0
          and full['lines_changed'] == EXPECTED['lines_changed'] and full['test_lines_changed'] == EXPECTED['test_lines_changed']
          and marked['same_count_units_splits'] and marked['replay_equals_file']
          and marked['lines_changed'] == EXPECTED['marked_lines_changed'] and ref_ok)
    return {'ok': bool(ok), 'full': full, 'marked': marked, 'reference_is_810_file': bool(ref_ok)}


def offset_alignment():
    """Zero-bit check (design audit D7, D8): under the locked rotation seeds (819500, r 0..9) and G2's rot0 seed
    (819600, 0), the offsets drawn for the reference and the repaired GER-BR1500 agree on every line whose word count
    is unchanged."""
    ref, rep = load_from(DATA_REF, CHANGED), load_from(DATA820, CHANGED)
    seeds = [(A.name_seed(A.SEED_ROT, CHANGED), r) for r in range(A.R_ROT)] + [(A.name_seed(A.SEED_GATE_ROT0, CHANGED), 0)]
    checked = mism = 0
    for sd in seeds:
        ra = A.rotate_lines(ref, np.random.default_rng(sd))
        rb = A.rotate_lines(rep, np.random.default_rng(sd))
        for x, y, a, b in zip(ref, rep, ra, rb):
            if len(x['words']) == len(y['words']):
                checked += 1
                ka = len(x['words']) - a['jn'] if a['jn'] else 0
                kb = len(y['words']) - b['jn'] if b['jn'] else 0
                mism += ka != kb
    return {'ok': mism == 0, 'lines_checked': checked, 'mismatches': mism, 'seeds': len(seeds)}


def manifest_ok():
    man = json.loads(MANIFEST.read_text(encoding='utf-8'))
    bad = [k for k, v in man.items() if not (ROOT / k).exists() or sha(ROOT / k) != v]
    return {'ok': not bad, 'files': len(man), 'mismatched': bad}


def quality():
    """Recall, precision (manual judgements, checked against the seeded sample), residual estimate, Voynich count."""
    rep = json.loads(REPORT.read_text(encoding='utf-8'))
    cen = rep['lexical_census']
    rec_ger = cen[CHANGED]['recall']['recall']
    prec = json.loads(PRECISION.read_text(encoding='utf-8'))
    drawn = RP.precision_sample(RP.audit_pairs(CHANGED))
    complete = (prec['n'] == len(drawn) == RP.N_PRECISION and
                [(r['raw_line'], r['l'], r['f']) for r in prec['rows']] == [(d['raw_line'], d['l'], d['f']) for d in drawn]
                and all(r['judgement'] in ('break', 'probable', 'not a break') for r in prec['rows']))
    rr = rep['repair_records'][CHANGED]
    resid = RP.residual_estimate(rr['touching_corpus']['lexical'], prec['precision_strict'], rec_ger)
    if resid:
        resid['test_share_of_changed_lines'] = rr['lines_changed_by_split']['test'] / max(rr['lines_changed'], 1)
    return {'complete': bool(complete), 'recall_by_corpus': {n: c['recall'] for n, c in cen.items()},
            'flags_by_corpus': {n: {'unmarked_flagged': c['flagged'].get('none', 0), 'unmarked_candidates':
                                    c['candidates'].get('none', 0)} for n, c in cen.items()},
            'precision_strict': prec['precision_strict'], 'precision_inclusive': prec['precision_inclusive'],
            'precision_counts': {k: prec[k] for k in ('breaks', 'probable', 'not_breaks', 'n')},
            'residual_estimate_in_window': resid, 'voynich_descriptive': RP.voynich_descriptive()}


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


def unit_pipeline(name, lines, R):
    """Mirror of pos819.d_rot's fits with per-unit bin sums kept (pos819's own functions and seeds)."""
    real = A.score_corpus(lines, 'line', kmax_rule=True)
    uu = sorted({u for u, _ in real['lines']})
    S0 = A.unit_bins(real, uu)
    Sr = [A.unit_bins(A.score_corpus(A.rotate_lines(lines, np.random.default_rng((A.name_seed(A.SEED_ROT, name), r))),
                                     'line', kmax_rule=True), uu) for r in range(R)]
    return uu, S0, Sr


def d_rot_on(uu, S0, Sr, keep):
    idx = [i for i, u in enumerate(uu) if u in keep]
    if not idx:
        return None
    return float(A.U_of(S0[idx].sum(0)) - np.mean([A.U_of(s[idx].sum(0)) for s in Sr]))


def selection(rep, ref):
    """(K, beta, KMAX) of the real fit and of each rotation, reference against repaired (design audit D3)."""
    a = [[ref['K'], ref['beta'], ref['kmax']]] + [x[:3] for x in ref['rotations_k_beta_kmax_ceiling']]
    b = [[rep['K'], rep['beta'], rep['kmax']]] + [x[:3] for x in rep['rotations_k_beta_kmax_ceiling']]
    diff = [i for i, (x, y) in enumerate(zip(a, b)) if list(x) != list(y)]
    return {'reference': a, 'repaired': b, 'fits_differing': diff, 'selection_changed': bool(diff)}


def attribution(rep, ref, b_rep, b_ref, mirror=None):
    """Repaired minus unrepaired GER-BR1500: a point descriptive (D3), with the paired-draw spread, the refit component
    (D_rot restricted to test units with no changed test line, repaired minus reference, from the mirror) and the
    selection record. Rule: if any fit's (K, beta, KMAX) differs, every reading of the change names model selection as
    a route beside fragment content."""
    d = np.asarray(b_rep['D']) - np.asarray(b_ref['D'])
    out = {'delta_D_rot': rep['D_rot'] - ref['D_rot'], 'delta_U_pool': rep['U_pool'] - ref['U_pool'],
           'paired_draw_spread_95': A.pct(d), 'selection': selection(rep, ref),
           'note': 'repaired minus unrepaired; negative = the repair lowered GER-BR1500\'s D_rot'}
    if mirror:
        out.update(mirror)
    out['reading_names_model_selection'] = out['selection']['selection_changed']
    return out


def reproduction(res_line, ref_ger=None):
    """Unchanged corpora (and the unrepaired reference) must reproduce PHASE_819's run819.json to 1e-9."""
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
