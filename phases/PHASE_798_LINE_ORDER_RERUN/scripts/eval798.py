# -*- coding: utf-8 -*-
"""PHASE_798 evaluator: apply the locked decision rules to arms A and B (or C, for the self-test) leg by leg.

Usage:
  python eval798.py --merge          merge results/legmap/part_*.json into results/leg_map798.json (before the lock)
  python eval798.py --selftest       evaluate with arm C standing in for B (C equals A; every evaluable leg must be
                                     ORDER-ROBUST or DESCRIPTIVE ONLY)
  python eval798.py --final          evaluate arm B (after the locked run) -> results/eval798.json

Rules (PRE_REGISTRATION.md, decision rules 1-4 and the coded criteria below, fixed at the lock):
- Replication comes from the leg map (arm A against the registered value). Only REPRODUCED and
  REPRODUCED_LAST_DIGIT legs get an order verdict; NOT_REPRODUCED, SOURCE_MISMATCH and NOT_COVERED legs are reported.
- Invariant legs must be equal in A, B and C, else every leg of that script is NOT EVALUABLE.
- Script verdicts: the decision locator's value in A against B. Row criteria: the coded rule ROW_RULES applied to each
  arm. None: DESCRIPTIVE ONLY, plus the sign check for legs registered as nonzero effects.
- ORDER-SENSITIVE: decision differs, or a nonzero-effect leg changes sign. SEED-UNCERTAIN: a Monte Carlo decision
  that flips with the A or B p within 2*sqrt(a(1-a)/N) of alpha.
- Guards: C1398 zone legs are matched by centroid correlation (permutation maximising the summed Pearson r of the
  k centroids; a matched pair with r < 0.5, or a different best_k, makes that zone's legs NOT EVALUABLE). C1400 legs
  that depend on zone identity are NOT EVALUABLE if P510's best_k differs between arms. C690/C691 per-record legs are
  NOT EVALUABLE if the selected records differ (line-id padding stripped).
- Row: ORDER-SENSITIVE if any evaluable leg is; ORDER-ROBUST only if coverage is full and every registered leg is
  reproduced, evaluable and robust (descriptive legs count as robust only for the row rule's coverage, not as
  evidence); otherwise PARTIAL.
"""
import itertools
import json
import math
import re
import sys
from pathlib import Path

PH = Path(__file__).resolve().parents[1]
RES = PH / 'results'
RUNS = RES / 'runs'


# ------------------------------------------------------------------------------------------------ value access
def run_dir(script, commit):
    return RUNS / f'{Path(script).stem}__{commit}'


def json_get(obj, path):
    cur = obj
    for part in [p for p in re.split(r'/', path) if p != '']:
        m = re.fullmatch(r'\[(\d+)\]', part)
        if m:
            cur = cur[int(m.group(1))]
        elif isinstance(cur, list) and part.isdigit():
            cur = cur[int(part)]
        else:
            cur = cur[part]
    return cur


_cache = {}


def load_json(d, arm, rel):
    key = (str(d), arm, rel)
    if key not in _cache:
        p = d / f'arm{arm}' / rel
        _cache[key] = json.load(open(p, encoding='utf-8')) if p.exists() else None
    return _cache[key]


def stdout_lines(d, arm):
    key = (str(d), arm, 'stdout')
    if key not in _cache:
        p = d / f'arm{arm}_stdout.txt'
        _cache[key] = p.read_text(encoding='utf-8', errors='replace').split('\n') if p.exists() else None
    return _cache[key]


def num(x):
    if isinstance(x, (int, float)) or x is None:
        return x
    try:
        return float(x) if re.fullmatch(r'-?\d+(\.\d+)?([eE]-?\d+)?', str(x).strip()) else x
    except Exception:
        return x


class Missing(Exception):
    pass


def resolve(loc, d, arm, commit):
    if loc is None:
        raise Missing('no locator')
    t = loc.get('type')
    if 'run_script' in loc:
        d = run_dir(loc['run_script'], commit)
    if t == 'json':
        j = load_json(d, arm, loc['file'])
        if j is None:
            raise Missing(f"file {loc['file']}")
        try:
            return json_get(j, loc['path'])
        except (KeyError, IndexError, TypeError):
            raise Missing(f"path {loc['path']}")
    if t == 'json_multi':
        return {k: resolve({'type': 'json', 'file': loc['file'], 'path': p}, d, arm, commit)
                for k, p in loc['paths'].items()}
    if t in ('stdout', 'stdout_block', 'stdout_presence'):
        lines = stdout_lines(d, arm)
        if lines is None:
            raise Missing('stdout')
        if t == 'stdout_block':
            inside, block = False, []
            for ln in lines:
                if not inside and re.search(loc['start'], ln):
                    inside = True
                    continue
                if inside and re.search(loc['end'], ln):
                    break
                if inside:
                    block.append(ln)
            lines = block
        hits = [re.search(loc['regex'], ln) for ln in lines]
        hits = [h for h in hits if h]
        if t == 'stdout_presence':
            return 'printed' if hits else 'not printed'
        if not hits:
            if 'zero_match_value' in loc:
                return loc['zero_match_value']
            raise Missing(f"regex {loc['regex']}")
        return num(hits[0].group(loc.get('group', 1)))
    if t == 'derived':
        env = {}
        if 'components' in loc:
            for k, c in loc['components'].items():
                env[k] = resolve(c, d, arm, commit)
        else:
            for k, p in loc['paths'].items():
                env[k] = resolve({'type': 'json', 'file': loc['file'], 'path': p}, d, arm, commit)
        return eval(loc['formula'], {'sum': sum, 'max': max, 'min': min, 'len': len, 'sorted': sorted, 'str': str,
                                     'abs': abs, 'round': round}, env)
    raise Missing(f'unknown locator type {t}')


# ------------------------------------------------------------------------------------------------ coded rules
def lbl_ratio(x):
    return 'alternates' if x > 1 else ('persists' if x < 1 else 'indifferent')


ROW_RULES = {  # leg_id -> f(value, decision_value) -> label  (fixed at the lock)
    'C1031.endpoint_rho_narrow': lambda v, d: 'not significant' if d >= 0.05 else 'significant',
    'C1031.mean_gap_equals_null_broad': lambda v, d: 'equal' if round(d['mean'], 3) == round(d['null'], 3) else 'differ',
    'C1031.mean_gap_equals_null_narrow': lambda v, d: 'equal' if round(d['mean'], 3) == round(d['null'], 3) else 'differ',
    'C1342.prefix_dominant': lambda v, d: 'largest' if d['PREFIX'] > max(d['environment'], d['position'], d['opener'])
    else 'not largest',
    'C1344.mid_peak': lambda v, d: 'MID highest' if d['MID'] > d['EARLY'] and d['MID'] > d['LATE'] else 'not',
    'C1344.spearman_rho': lambda v, d: str(d < 0.001),
    'C1346.mi_rank_order': lambda v, d: 'order holds' if d['PREFIX'] > d['environment'] > d['position'] > d['opener']
    else 'order differs',
    'C1212.TI_rank_by_z': lambda v, d: f'rank {int(v)}',
    'C1212.MM_rank_by_raw_mi': lambda v, d: f'rank {int(v)}',
    'C1212.MM_rank_by_z': lambda v, d: f'rank {int(v)}',
    'C1212.crossline_mi_ratio': lambda v, d: 'not weaker' if v >= 1 else 'weaker',
    'C1200.t6a_perm_p': lambda v, d: 'significant' if d < 0.001 else 'not significant',
    'C1200.t6c_kdom_alternation': lambda v, d: lbl_ratio(d),
    'C1200.t6c_edom_persistence': lambda v, d: lbl_ratio(d),
    'C1200.t6d_within_carryover': lambda v, d: 'significant' if d < 0.001 else 'not significant',
    'C1400.zero_of_8_after_disambiguation': lambda v, d: str(int(v)),
    'C1387.r_strongest_anticycling': lambda v, d: str(v),
}


def sign(x):
    return 0 if x == 0 else (1 if x > 0 else -1)


def norm_dec(x):
    return re.sub(r'\s+', ' ', str(x)).strip()


# ------------------------------------------------------------------------------------------------ guards
def c1398_matching(arm_b):
    """Match arm-B P510 zones to arm-A zones by centroid correlation. Returns (mapping A->B, per-zone r) or None."""
    import numpy as np
    d = run_dir('phases/PARAGRAPH_PROGRAM_TYPING/scripts/paragraph_program_typing.py', '402c5df9')
    f = 'phases/PARAGRAPH_PROGRAM_TYPING/results/paragraph_program_typing.json'
    ja, jb = load_json(d, 'A', f), load_json(d, arm_b, f)
    if ja is None or jb is None or ja['T1_clustering']['best_k'] != jb['T1_clustering']['best_k']:
        return None
    # centroids are {zone: {feature: raw mean}}; standardise each feature across the 2k centroids of both arms
    ka, kb = ja['T1_clustering']['centroids'], jb['T1_clustering']['centroids']
    feats = sorted(ka['0'])
    k = len(ka)
    M = np.array([[ka[str(i)][f] for f in feats] for i in range(k)] +
                 [[kb[str(i)][f] for f in feats] for i in range(k)], float)
    sd = M.std(axis=0)
    M = (M - M.mean(axis=0)) / np.where(sd > 0, sd, 1)
    ca, cb = M[:k], M[k:]
    r = np.array([[np.corrcoef(ca[i], cb[j])[0, 1] for j in range(k)] for i in range(k)])
    best = max(itertools.permutations(range(k)), key=lambda p: sum(r[i, p[i]] for i in range(k)))
    return {i: best[i] for i in range(k)}, {i: float(r[i, best[i]]) for i in range(k)}


def remap_c1398(leg, mapping):
    """Rewrite zone indices in a C1398 zone leg's locators to the matched arm-B zone."""
    m = re.match(r'C1398\.zone(\d+)_', leg['leg_id'])
    if not m:
        return leg, None
    za = int(m.group(1))
    zb = mapping[za]
    s = json.dumps({'locator': leg['locator'], 'decision': leg.get('decision')})
    s = re.sub(rf'/(cluster_sizes|T2_interpretation)/{za}\b', rf'/\1/{zb}', s)
    s = re.sub(rf'/contingency/([A-Za-z_0-9]+)/{za}"', rf'/contingency/\1/{zb}"', s)
    o = json.loads(s)
    nl = dict(leg)
    nl['locator'], nl['decision'] = o['locator'], o['decision']
    return nl, za


def c1398_sig_decision(leg, d, arm, commit, zone):
    """Signature legs: is the named feature in the matched zone's enriched list."""
    feat = leg['leg_id'].split('_sig_', 1)[1]
    j = load_json(d, arm, 'phases/PARAGRAPH_PROGRAM_TYPING/results/paragraph_program_typing.json')
    lst = j['T2_interpretation'][str(zone)]['enriched']
    return 'enriched' if feat in [e['feature'] for e in lst] else 'not enriched'


def records_equal(arm_b):
    d = run_dir('phases/A_RECORD_B_FILTERING/scripts/instance_trace_analysis.py', 'd51d6942')
    f = 'phases/A_RECORD_B_FILTERING/results/instance_trace_analysis.json'
    ja, jb = load_json(d, 'A', f), load_json(d, arm_b, f)
    if ja is None or jb is None:
        return False
    strip = lambda s: re.sub(r':0+(\d)', r':\1', str(s))
    return {k: strip(v) for k, v in ja['metadata']['selected_records'].items()} == \
        {k: strip(v) for k, v in jb['metadata']['selected_records'].items()}


# ------------------------------------------------------------------------------------------------ evaluation
def evaluate(arm_b):
    legs = json.load(open(RES / 'leg_map798.json', encoding='utf-8'))
    rows_meta = {o['row']: o for o in legs if 'leg_id' not in o}
    legs = [o for o in legs if 'leg_id' in o]
    # invariants per script
    bad_scripts, unchecked = {}, []
    for lg in legs:
        if not lg.get('invariant'):
            continue
        if lg.get('locator') is None:   # e.g. C1387 lines-with-mode: not printed by the script; arm C covers it
            unchecked.append(lg['leg_id'])
            continue
        d = run_dir(lg['script'], lg['commit'])
        try:
            va, vb, vc = (resolve(lg['locator'], d, a, lg['commit']) for a in ('A', arm_b, 'C'))
        except Missing as ex:
            bad_scripts.setdefault(lg['script'], []).append(f"{lg['leg_id']}: missing {ex}")
            continue
        if not (va == vb == vc):
            bad_scripts.setdefault(lg['script'], []).append(f"{lg['leg_id']}: A={va} B={vb} C={vc}")
    c1398 = c1398_matching(arm_b)
    rec_ok = records_equal(arm_b)
    p510_k_equal = {}
    for script in ('state_dependent_ordering', 'thermal_disambiguation'):
        d = RUNS / f'{script}__639a025f'
        f = 'phases/PARAGRAPH_PROGRAM_TYPING/results/paragraph_program_typing.json'
        ja, jb = load_json(d, 'A', f), load_json(d, arm_b, f)
        p510_k_equal[script] = bool(ja and jb and ja['T1_clustering']['best_k'] == jb['T1_clustering']['best_k'])
    out = []
    for lg in legs:
        if lg.get('invariant'):
            continue
        rec = {'row': lg['row'], 'leg_id': lg['leg_id'], 'replication': lg['replication'],
               'registered': lg.get('registered_text'), 'effect': lg.get('effect_registered_as'),
               'order_dependent_per_797': lg.get('order_dependent_per_797')}
        if lg['replication'] == 'NOT_COVERED' or not lg.get('script') or lg.get('locator') is None:
            rec['label'] = 'NOT COVERED' if lg['replication'] == 'NOT_COVERED' else 'NOT EVALUABLE'
            out.append(rec)
            continue
        d = run_dir(lg['script'], lg['commit'])
        leg = lg
        zone_b = None
        if lg['row'] == 'C1398' and re.match(r'C1398\.zone\d+_', lg['leg_id']):
            if c1398 is None:
                rec['label'] = 'NOT EVALUABLE'
                rec['why'] = 'P510 best_k differs (zone matching impossible)'
                out.append(rec)
                continue
            mapping, rs = c1398
            leg, za = remap_c1398(lg, mapping)
            zone_b = mapping[za]
            rec['zone_match'] = {'A': za, 'B': zone_b, 'r': round(rs[za], 3)}
            if rs[za] < 0.5:
                rec['label'] = 'NOT EVALUABLE'
                rec['why'] = f'matched zone centroid r {rs[za]:.2f} < 0.5'
                out.append(rec)
                continue
        try:
            va = resolve(lg['locator'], d, 'A', lg['commit']) if lg['locator'] else None
            vb = resolve(leg['locator'], d, arm_b, lg['commit']) if leg['locator'] else None
        except Missing as ex:
            rec['label'] = 'NOT EVALUABLE'
            rec['why'] = f'value missing in arm {arm_b}: {ex}'
            out.append(rec)
            continue
        rec['A'], rec['B'] = va, vb
        if lg['replication'] not in ('REPRODUCED', 'REPRODUCED_LAST_DIGIT'):
            rec['label'] = lg['replication'].replace('_', ' ')
            out.append(rec)
            continue
        if lg['script'] in bad_scripts:
            rec['label'] = 'NOT EVALUABLE'
            rec['why'] = 'invariant differs: ' + '; '.join(bad_scripts[lg['script']])[:300]
            out.append(rec)
            continue
        if lg['row'] in ('C690', 'C691') and not rec_ok and 'pairings' in json.dumps(lg['locator']):
            rec['label'] = 'NOT EVALUABLE'
            rec['why'] = 'selected A records differ between arms'
            out.append(rec)
            continue
        if lg['row'] == 'C1400' and lg.get('depends_on_zone_identity') and \
                not p510_k_equal.get(Path(lg['script']).stem, False):
            rec['label'] = 'NOT EVALUABLE'
            rec['why'] = 'P510 best_k differs and the leg depends on zone identity'
            out.append(rec)
            continue
        dec = lg.get('decision') or {}
        kind = dec.get('kind')
        try:
            if lg['row'] == 'C1398' and '_sig_' in lg['leg_id']:
                za = int(re.match(r'C1398\.zone(\d+)_', lg['leg_id']).group(1))
                da = c1398_sig_decision(lg, d, 'A', lg['commit'], za)
                db = c1398_sig_decision(lg, d, arm_b, lg['commit'], zone_b)
            elif lg['leg_id'] in ROW_RULES:
                ra = resolve(dec['locator'], d, 'A', lg['commit']) if dec.get('locator') else None
                rb = resolve(leg['decision']['locator'], d, arm_b, lg['commit']) if dec.get('locator') else None
                da, db = ROW_RULES[lg['leg_id']](va, ra), ROW_RULES[lg['leg_id']](vb, rb)
                rec['decision_values'] = {'A': ra, 'B': rb}
            elif kind == 'script_verdict':
                da = norm_dec(resolve(dec['locator'], d, 'A', lg['commit']))
                db = norm_dec(resolve(leg['decision']['locator'], d, arm_b, lg['commit']))
            else:
                da = db = None
        except Missing as ex:
            rec['label'] = 'NOT EVALUABLE'
            rec['why'] = f'decision value missing: {ex}'
            out.append(rec)
            continue
        rec['decision_A'], rec['decision_B'] = da, db
        sign_flip = (lg.get('effect_registered_as') == 'nonzero' and isinstance(num(va), (int, float))
                     and isinstance(num(vb), (int, float)) and sign(num(va)) != 0 and sign(num(va)) != sign(num(vb)))
        if da is None:
            rec['label'] = 'ORDER-SENSITIVE' if sign_flip else 'DESCRIPTIVE ONLY'
            if sign_flip:
                rec['why'] = 'nonzero effect changes sign'
        elif da != db or sign_flip:
            rec['label'] = 'ORDER-SENSITIVE'
            rec['why'] = 'decision changed' if da != db else 'nonzero effect changes sign'
            # SEED-UNCERTAIN: Monte Carlo p within 2 SE of alpha
            alpha, n = lg.get('alpha'), lg.get('n_draws')
            pa, pb = rec.get('decision_values', {}).get('A'), rec.get('decision_values', {}).get('B')
            if da != db and lg.get('stat_kind') == 'monte_carlo' and alpha and n and \
                    isinstance(pa, (int, float)) and isinstance(pb, (int, float)):
                band = 2 * math.sqrt(alpha * (1 - alpha) / n)
                if abs(pa - alpha) <= band or abs(pb - alpha) <= band:
                    rec['label'] = 'SEED-UNCERTAIN'
        else:
            rec['label'] = 'ORDER-ROBUST'
        out.append(rec)
    # rows
    rows = {}
    for r in sorted({o['row'] for o in out}, key=lambda s: int(s[1:])):
        L = [o for o in out if o['row'] == r]
        meta = rows_meta.get(r, {})
        labels = [o['label'] for o in L]
        if 'ORDER-SENSITIVE' in labels:
            verdict = 'ORDER-SENSITIVE'
        elif meta.get('coverage') == 'full' and all(l in ('ORDER-ROBUST', 'DESCRIPTIVE ONLY') for l in labels):
            verdict = 'ORDER-ROBUST' if 'ORDER-ROBUST' in labels else 'DESCRIPTIVE ONLY'
        else:
            verdict = 'PARTIAL'
        rows[r] = {'verdict': verdict, 'coverage': meta.get('coverage'),
                   'counts': {l: labels.count(l) for l in sorted(set(labels))},
                   'sensitive_legs': [o['leg_id'] for o in L if o['label'] == 'ORDER-SENSITIVE']}
    return {'arm_compared': arm_b, 'invariant_failures': bad_scripts, 'invariants_unchecked': unchecked,
            'c1398_zone_match': c1398,
            'c690_records_equal': rec_ok, 'p510_best_k_equal': p510_k_equal, 'rows': rows, 'legs': out}


def merge():
    allo = []
    for k in range(1, 6):
        allo += json.load(open(RES / 'legmap' / f'part_{k}.json', encoding='utf-8'))
    ids = [o['leg_id'] for o in allo if 'leg_id' in o]
    assert len(ids) == len(set(ids)), 'duplicate leg ids'
    (RES / 'leg_map798.json').write_text(json.dumps(allo, indent=1), encoding='utf-8')
    print('merged', len(ids), 'legs,', sum(1 for o in allo if 'leg_id' not in o), 'row objects')


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else '--selftest'
    if mode == '--merge':
        merge()
        return
    arm = 'C' if mode == '--selftest' else 'B'
    res = evaluate(arm)
    name = 'eval798_selftest.json' if arm == 'C' else 'eval798.json'
    (RES / name).write_text(json.dumps(res, indent=1, default=str), encoding='utf-8')
    from collections import Counter
    print('legs', Counter(o['label'] for o in res['legs']))
    print('invariant failures', res['invariant_failures'])
    for r, v in res['rows'].items():
        print(r, v['verdict'], v['coverage'], v['counts'], v['sensitive_legs'][:5])


if __name__ == '__main__':
    main()
