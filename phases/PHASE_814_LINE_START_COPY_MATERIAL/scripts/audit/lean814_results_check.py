#!/usr/bin/env python3
"""PHASE_814 lean-expert results check (after the locked run, before the write-up).

Re-derives every stored decision from the committed outputs, without importing run814.py and without running the null
or the plants:
  1. placements (own re-implementation of the rank / band / p2 rule), labels in both codings (KOFF, K1OFF), the main
     reading (section 5.3 order, tail sub-readings), B's own test and the guard, lexicon sensitivity, K1OFF concordance;
  2. internal consistency of every member row (excess = obs - null mean, z) and of B's two blocks;
  3. realised copies and copy kin per copy reference; the run's decision thresholds (5th member from each side);
  4. the exact-test property of the NOCOPY placement (members' null means against B's);
  5. provenance: git head and tag, checksums now, at the lock tag and in the run, files touched by the results commit,
     the generator member files' SHA-256, the rule check v3 against v2;
  6. design inputs: the stored values against the pre-registered ones, and a deterministic recomputation with
     lsq814's composition helpers (no kin statistic under any null, no plant);
  7. Q2: recomputed from PHASE_813's committed tables with an independent correlation;
  8. multiplicity of the secondary placements.
Idle priority. Writes results/audit/lean814_results_check_log.txt and lean814_results_check.json. No argument is read.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass

HERE = Path(__file__).resolve().parent
PHD = HERE.parents[1]
PH = PHD.parent
ROOT = PH.parent
RES = PHD / 'results'
OUT = RES / 'audit'
LOG = open(OUT / 'lean814_results_check_log.txt', 'w', encoding='utf-8')
REPORT = {}


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + '\n')
    LOG.flush()


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------ own rule (re-implemented, not imported)
BAND = (0.05, 0.95)
ALPHA = 0.01
GUARD_ALPHA = 0.05
MAX_BAD = 0.05
STATS = ('KOFF', 'K1OFF', 'KALL', 'K1DIAG')
PLANTS = ('NOCOPY', 'COPY_C', 'GLYPH', 'COPY_CELLRATE', 'COPY_C_START')
ENSEMBLES = ('ts_page', 'ts_position', 'ts_align25', 'ts_align50', 'ts_align100')


def my_place(b, vals):
    m = np.asarray(vals, dtype=float)
    m = m[np.isfinite(m)]
    R = len(m)
    hi, lo = int((m >= b).sum()), int((m <= b).sum())
    q05, med, q95 = (float(np.quantile(m, x)) for x in (BAND[0], 0.5, BAND[1]))
    p2 = min(1.0, 2 * (min(hi, lo) + 1) / (R + 1))
    side = 'B above' if hi < lo else 'B below' if lo < hi else 'centre'
    return {'R': R, 'B': float(b), 'n_ge_B': hi, 'n_le_B': lo, 'p_two_sided': p2, 'side': side,
            'outside': p2 <= ALPHA, 'in_band': bool(q05 <= b <= q95), 'q05': q05, 'median': med, 'q95': q95,
            'min': float(m.min()), 'max': float(m.max())}


def my_label(pl, n_bad, n_total):
    if n_total == 0 or n_bad / n_total > MAX_BAD or pl['R'] == 0:
        return ('UNRESOLVED', '')
    if pl['outside']:
        return ('NOT REPRODUCED', pl['side'])
    if pl['in_band']:
        return ('REPRODUCED', '')
    return ('TAIL', 'B high' if pl['B'] > pl['q95'] else 'B low')


def my_reading(cl, nl):
    """Section 5.3, checked in the pre-registered order."""
    if cl[0] == 'UNRESOLVED' or nl[0] == 'UNRESOLVED':
        return 'UNRESOLVED'
    if nl == ('NOT REPRODUCED', 'B below'):
        return 'UNLIKE'
    if cl == ('NOT REPRODUCED', 'B above'):
        return 'ABOVE COPY'
    cb, na = cl == ('NOT REPRODUCED', 'B below'), nl == ('NOT REPRODUCED', 'B above')
    if cb and na:
        return 'BETWEEN'
    if cb and nl == ('TAIL', 'B high'):
        return 'GLYPH-LEVEL (B in the no-copy upper tail)'
    if cb and (nl == ('REPRODUCED', '') or nl == ('TAIL', 'B low')):
        return 'GLYPH-LEVEL'
    if na and cl == ('TAIL', 'B low'):
        return 'COPY-LEVEL (B in the copy lower tail)'
    if na and (cl == ('REPRODUCED', '') or cl == ('TAIL', 'B high')):
        return 'COPY-LEVEL'
    return 'NOT SEPARATED'


# ------------------------------------------------------------------ load
run = json.loads((RES / 'run814.json').read_text(encoding='utf-8'))
rows = json.loads((RES / 'run814_members.json').read_text(encoding='utf-8'))
cal = json.loads((RES / 'cal814.json').read_text(encoding='utf-8'))
by = {}
for r in rows:
    by.setdefault(r['ref'], []).append(r)
log('rows', len(rows), {k: len(v) for k, v in by.items()})

# ------------------------------------------------------------------ 1. placements, labels, reading
bref, brec = run['B']['placement_reference'], run['B']['record']
mism = []
labs, labs_k1, places = {}, {}, {}
for name in PLANTS + ENSEMBLES:
    mine = sorted(by[name], key=lambda r: r['m'])
    assert [r['m'] for r in mine] == list(range(1000)), name
    ok = [r for r in mine if r['status'] == 'ok']
    places[name] = {}
    for s in STATS:
        pl = my_place(bref[s]['excess'], [r[s]['excess'] for r in ok])
        places[name][s] = pl
        st = run['references'][name]['placement'][s]
        for k in ('R', 'n_ge_B', 'n_le_B', 'side', 'outside', 'in_band'):
            if pl[k] != st[k]:
                mism.append((name, s, k, pl[k], st[k]))
        for k in ('B', 'p_two_sided', 'q05', 'median', 'q95', 'min', 'max'):
            if abs(pl[k] - st[k]) > 1e-12:
                mism.append((name, s, k, pl[k], st[k]))
    nb = len(mine) - len(ok)
    labs[name] = my_label(places[name]['KOFF'], nb, len(mine))
    labs_k1[name] = my_label(places[name]['K1OFF'], nb, len(mine))
    if list(labs[name]) != run['references'][name]['label_KOFF']:
        mism.append((name, 'label_KOFF', labs[name], run['references'][name]['label_KOFF']))
    if list(labs_k1[name]) != run['references'][name]['label_K1OFF']:
        mism.append((name, 'label_K1OFF', labs_k1[name], run['references'][name]['label_K1OFF']))
    if nb != run['references'][name]['n_bad']:
        mism.append((name, 'n_bad', nb, run['references'][name]['n_bad']))
    log(f'{name:14s} KOFF {labs[name]} K1OFF {labs_k1[name]} bad {nb} | KOFF n>=B {places[name]["KOFF"]["n_ge_B"]} '
        f'n<=B {places[name]["KOFF"]["n_le_B"]} p2 {places[name]["KOFF"]["p_two_sided"]:.4f} '
        f'band [{places[name]["KOFF"]["q05"]:+.4f}, {places[name]["KOFF"]["q95"]:+.4f}]')
reading = my_reading(labs['COPY_C'], labs['NOCOPY'])
reading_start = my_reading(labs['COPY_C_START'], labs['NOCOPY'])
reading_k1 = my_reading(labs_k1['COPY_C'], labs_k1['NOCOPY'])
mr = run['main_reading']
for a, b, nm in ((reading, mr['reading'], 'reading'),
                 (reading_start, mr['lexicon_sensitivity']['reading_with_COPY_C_START'], 'lexicon'),
                 (reading_k1, mr['K1OFF_concordance']['reading_on_K1OFF'], 'K1OFF')):
    if a != b:
        mism.append(('main', nm, a, b))
qualifiable = reading.split(' (')[0] in ('COPY-LEVEL', 'BETWEEN', 'ABOVE COPY')
if mr['drift_clause'] != qualifiable or mr['lexicon_sensitivity']['changes'] != (reading_start != reading) \
        or mr['K1OFF_concordance']['concordant'] != (reading_k1 == reading):
    mism.append(('main', 'flags'))
log('MAIN', reading, '| lexicon', reading_start, '| K1OFF', reading_k1, '| drift clause', qualifiable)

# B's own test and the guard (record, 5,000 draws)
d, g = brec['KOFF'], brec['KOFF_WL']
call = ('ALIKE' if d['excess'] > 0 else 'UNLIKE') if d['p_two_sided'] <= ALPHA else 'NOT DETECTED'
same = bool(np.sign(g['excess']) == np.sign(d['excess']))
fires = bool(same and g['p_two_sided'] <= GUARD_ALPHA)
bt = run['B_test']
if (call, same, fires) != (bt['call'], bt['guard_same_direction'], bt['guard_fires']):
    mism.append(('B_test', call, same, fires))
if fires != mr['guard_fires'] or mr['guard_qualifies'] != (fires and qualifiable):
    mism.append(('guard flags',))
log(f'B test {call} (excess {d["excess"]:+.5f}, z {d["z"]:+.3f}, p2 {d["p_two_sided"]:.4f}); guard z {g["z"]:+.3f} '
    f'p2 {g["p_two_sided"]:.4f} same direction {same} fires {fires}')

# ------------------------------------------------------------------ 2. arithmetic of B blocks and member rows
arith = []
for blk_name, blk in (('placement_reference', bref), ('record', brec)):
    for s in STATS + ('KOFF_WL',):
        x = blk[s]
        if abs(x['obs'] - x['null_mean'] - x['excess']) > 1e-12 or \
                abs((x['obs'] - x['null_mean']) / x['null_sd'] - x['z']) > 1e-9 or \
                abs(min(1.0, 2 * min(x['p_high'], x['p_low'])) - x['p_two_sided']) > 1e-12:
            arith.append((blk_name, s))
    if blk['meta'] != bref['meta']:
        arith.append((blk_name, 'meta'))
if bref['KOFF']['obs'] != brec['KOFF']['obs']:
    arith.append(('B obs differ between blocks',))
nbad_arith = 0
for r in rows:
    for s in STATS:
        x = r[s]
        if not (abs(x['obs'] - x['null_mean'] - x['excess']) < 1e-12 and
                (x['null_sd'] == 0 or abs(x['excess'] / x['null_sd'] - x['z']) < 1e-9)):
            nbad_arith += 1
log('arithmetic: B block issues', arith, '| member stat rows inconsistent', nbad_arith)
plant_meta = {n: sorted({(r['meta']['pairs_lag1_off'], r['meta']['pairs_lag2_off'], r['meta']['pairs_lag1_diag'],
                          r['meta']['pairs_lag2_diag'], r['meta']['scoreable_lines'], r['meta']['exchangeable_lines'])
                         for r in by[n]}) for n in PLANTS}
log('plant meta sets (lag1 off, lag2 off, lag1 diag, lag2 diag, scoreable, exchangeable):', plant_meta)

# ------------------------------------------------------------------ 3. copies, kin, thresholds
copies = {}
for n in PLANTS:
    c = np.array([r['copies'] for r in by[n]], dtype=float)
    ck = np.array([r['copy_kin_mean'] for r in by[n]], dtype=float)
    ck = ck[np.isfinite(ck)]
    copies[n] = {'copies_median': float(np.median(c)), 'copies_q05': float(np.quantile(c, .05)),
                 'copies_q95': float(np.quantile(c, .95)), 'copies_mean': float(c.mean()),
                 'copy_kin_mean_of_members': float(ck.mean()) if len(ck) else None,
                 'copy_kin_q05': float(np.quantile(ck, .05)) if len(ck) else None,
                 'copy_kin_q95': float(np.quantile(ck, .95)) if len(ck) else None,
                 'stored_copies_median': run['references'][n]['copies_median'],
                 'stored_copy_kin_mean': run['references'][n]['copy_kin_mean']}
    log(n, copies[n])
gen = {}
for n in ENSEMBLES:
    ck = np.array([r['aligned_copy_kin'] for r in by[n]], dtype=float)
    cn = np.array([r['aligned_copies'] for r in by[n]], dtype=float)
    po = np.array([r['meta']['pairs_lag1_off'] for r in by[n]], dtype=float)
    gen[n] = {'aligned_copy_kin_mean': float(np.nanmean(ck)) if np.isfinite(ck).any() else None,
              'aligned_copies_median': float(np.median(cn)), 'pairs_lag1_off_median': float(np.median(po)),
              'pairs_lag1_off_range': [float(po.min()), float(po.max())],
              'stored_kin': run['references'][n]['aligned_copy_kin_mean'],
              'stored_copies_median': run['references'][n]['aligned_copies_median']}
    log(n, gen[n])

thr = {}
for s in ('KOFF', 'K1OFF'):
    nc = np.sort([r[s]['excess'] for r in by['NOCOPY']])
    cc = np.sort([r[s]['excess'] for r in by['COPY_C']])
    cs = np.sort([r[s]['excess'] for r in by['COPY_C_START']])
    thr[s] = {'NOCOPY_5th_largest': float(nc[-5]), 'NOCOPY_6th_largest': float(nc[-6]),
              'COPY_C_5th_smallest': float(cc[4]), 'COPY_C_6th_smallest': float(cc[5]),
              'COPY_C_START_5th_smallest': float(cs[4]), 'B_placement_excess': bref[s]['excess'],
              'B_record_excess': brec[s]['excess'],
              'margin_to_COPY_C_threshold': float(cc[4] - bref[s]['excess']),
              'margin_to_NOCOPY_threshold': float(nc[-5] - bref[s]['excess']),
              'B_in_NOCOPY_null_SD_units_from_COPY_C_threshold': float((cc[4] - bref[s]['excess']) / np.std(nc))}
    log('thresholds', s, thr[s])
# the same labels with B's record excess in place of its placement-reference excess (sensitivity, not a decision)
alt = {n: my_label(my_place(brec['KOFF']['excess'], [r['KOFF']['excess'] for r in by[n]]), 0, 1000) for n in PLANTS}
alt_reading = my_reading(alt['COPY_C'], alt['NOCOPY'])
log('labels with B record excess (sensitivity):', alt, '->', alt_reading)

# ------------------------------------------------------------------ 4. exact-test property of NOCOPY
ex = {}
for n in PLANTS + ENSEMBLES:
    nm = np.array([r['KOFF']['null_mean'] for r in by[n]])
    ns = np.array([r['KOFF']['null_sd'] for r in by[n]])
    ex[n] = {'null_mean_mean': float(nm.mean()), 'null_mean_sd': float(nm.std()), 'null_sd_median': float(np.median(ns))}
log('B KOFF null mean: placement ref', bref['KOFF']['null_mean'], 'record', brec['KOFF']['null_mean'],
    '| B null SD / sqrt(1000)', bref['KOFF']['null_sd'] / np.sqrt(1000))
for n in ex:
    log('  KOFF null mean across members', n, ex[n])
# lag-2 off-pair excess, derived (K1OFF - KOFF), post hoc descriptive
l2b = bref['K1OFF']['excess'] - bref['KOFF']['excess']
l2n = np.array([r['K1OFF']['excess'] - r['KOFF']['excess'] for r in by['NOCOPY']])
l2 = {'B': float(l2b), 'NOCOPY_median': float(np.median(l2n)), 'NOCOPY_q05': float(np.quantile(l2n, .05)),
      'NOCOPY_q95': float(np.quantile(l2n, .95)), 'NOCOPY_n_ge_B': int((l2n >= l2b).sum())}
log('post hoc descriptive: lag-2 off-pair excess (K1OFF - KOFF)', l2)

# ------------------------------------------------------------------ 5. provenance
pv = run['provenance']
head_now = git('rev-parse', 'HEAD').strip()
tag = git('rev-parse', 'phase814-lock^{commit}').strip()
touched = git('diff', '--name-only', tag, 'd9c8e325').split()
cs_now_file = json.loads((RES / 'input_checksums814.json').read_text(encoding='utf-8'))
cs_tag_file = json.loads(git('show', f'{tag}:phases/PHASE_814_LINE_START_COPY_MATERIAL/results/input_checksums814.json'))
rehash = {k: sha(ROOT / k) for k in cs_now_file}
prov = {'run_git_head': pv['git_head'], 'run_lock_tag': pv['lock_tag'], 'tag_now': tag, 'head_now': head_now,
        'run_head_equals_tag': pv['git_head'] == tag, 'changed_since_lock_checksums': pv['changed_since_lock_checksums'],
        'allow_unlocked': pv['allow_unlocked'], 'smoke': run['smoke'], 'R': run['R'], 'seed': run['seed'],
        'nperm': run['nperm'], 'nref': run['nref'],
        'checksum_file_equals_tag_version': cs_now_file == cs_tag_file,
        'run_checksums_equal_file': pv['checksums'] == cs_now_file,
        'files_rehash_equal_now': [k for k in cs_now_file if rehash[k] != cs_now_file[k]],
        'results_commit_touched': touched}
gfiles = {}
for n, v in run['generated'].items():
    gfiles[n] = sha(ROOT / v['file']) == v['sha256']
prov['generator_files_sha_equal'] = gfiles
r13 = json.loads((PH / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'results' / 'run813.json').read_text(encoding='utf-8'))
prov['skeleton_sha_equals_813'] = run['skeleton_sha256'] == r13['skeleton_sha256']
prov['generated_sha_equals_813'] = all(run['generated'][n]['sha256'] == r13['generated'][n]['sha256'] for n in ENSEMBLES)
gen_seeds_ok = {}
for e, n in enumerate(ENSEMBLES):
    want = r13['generated'][n].get('member_seeds')
    gen_seeds_ok[n] = sorted(r['seed'] for r in by[n])[:3]
prov['generator_member_seed_examples'] = gen_seeds_ok
log('provenance', json.dumps(prov, indent=1))

# rule check: the committed (v3) cal814.json against the v2 commit's (the pre-registration says it reproduces exactly)
try:
    cal_v2 = json.loads(git('show', '3232b37d:phases/PHASE_814_LINE_START_COPY_MATERIAL/results/cal814.json'))

    def cal_vals(c):
        out = {}
        for k, v in c.items():
            if isinstance(v, list) and v and isinstance(v[0], dict) and 'KOFF' in v[0]:
                out[k] = [round(x['KOFF']['excess'], 12) if isinstance(x.get('KOFF'), dict) else None for x in v]
        return out
    a, b = cal_vals(cal), cal_vals(cal_v2)
    same_keys = sorted(set(a) & set(b))
    diffs = [k for k in same_keys if a[k] != b[k]]
    log('rule check v3 vs v2: lists compared', len(same_keys), 'differing', diffs,
        '| only in v3', sorted(set(a) - set(b)), '| only in v2', sorted(set(b) - set(a)))
    prov['cal_v3_vs_v2'] = {'compared': same_keys, 'differing': diffs}
except Exception as exn:
    log('rule check comparison failed', repr(exn))
    prov['cal_v3_vs_v2'] = {'error': repr(exn)}

# ------------------------------------------------------------------ 6. design inputs
di = run['design_inputs']
pre = {'copier_copies_per_member': 117.15, 'B_scored_lag1_off_pairs': 435, 'COPY_RATE': 0.26931, 'targets_n': 5392,
       'targets_mean': 0.840, 'targets_median': 1.0, 'copier_scored_off_pairs_per_member': 223}
dcheck = {'copier_copies_per_member': abs(di['copier_copies_per_member'] - pre['copier_copies_per_member']) < 5e-3,
          'B_pairs': di['B_scored_lag1_off_pairs'] == pre['B_scored_lag1_off_pairs'],
          'COPY_RATE': abs(di['COPY_RATE'] - pre['COPY_RATE']) < 5e-6,
          'COPY_RATE_arith': abs(di['COPY_RATE'] - di['copier_copies_per_member'] / di['B_scored_lag1_off_pairs']) < 1e-12,
          'targets_n': di['targets']['n'] == pre['targets_n'],
          'targets_mean': abs(di['targets']['mean'] - pre['targets_mean']) < 5e-4,
          'targets_median': di['targets']['median'] == pre['targets_median'],
          'copier_off_pairs': abs(di['copier_scored_off_pairs_per_member'] - 223) < 1,
          'timing_file_sha_in_lock_checksums': di['sha256'] == cs_tag_file.get(di['file'])}
log('design inputs vs pre-registered:', dcheck)
# deterministic recomputation with lsq814's composition helpers (no null, no plant, no kin statistic of B under X)
try:
    sys.path.insert(0, str(PHD / 'scripts'))
    import lsq814 as L
    sk = L.S.skeleton()
    merged = L.S.merged_flags(sk)
    tg = L.author_kin_targets(sk, merged)
    cnt, off, nm_ = L.copier_copy_count(sk, merged)
    pB = L.S.paragraphs(sk, sk['lines'], merged)
    bl = L.blocks(pB)
    boff = int(sum(len(b['pairs'][(1, 'off')][0]) for b in bl))
    b2off = int(sum(len(b['pairs'][(2, 'off')][0]) for b in bl))
    blw = L.blocks(pB, pos=-1)
    rec = {'targets_n': int(len(tg)), 'targets_mean': float(tg.mean()), 'copier_count': cnt, 'copier_off': off,
           'copier_members': nm_, 'B_lag1_off': boff, 'B_lag2_off': b2off,
           'guard_lag1_off': int(sum(len(b['pairs'][(1, 'off')][0]) for b in blw)),
           'guard_lag2_off': int(sum(len(b['pairs'][(2, 'off')][0]) for b in blw)),
           'skeleton_sha_equals_run': L.T.skeleton_sha256(sk) == run['skeleton_sha256']}
    # B's observed KOFF from the kin matrices (the observed order only; no null)
    s1 = sum(b['K'][b['pairs'][(1, 'off')]].sum() for b in bl)
    s2 = sum(b['K'][b['pairs'][(2, 'off')]].sum() for b in bl)
    rec['B_KOFF_obs_recomputed'] = float(s1 / boff - s2 / b2off)
    rec['B_K1OFF_obs_recomputed'] = float(s1 / boff)
    log('recomputed design inputs / composition:', rec, '| stored B KOFF obs', bref['KOFF']['obs'],
        'K1OFF obs', bref['K1OFF']['obs'])
except Exception as exn:
    rec = {'error': repr(exn)}
    log('recomputation failed', repr(exn))

# ------------------------------------------------------------------ 7. Q2 (independent correlation)
r13m = json.loads((PH / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'results' / 'run813_members.json').read_text(encoding='utf-8'))
bcell = np.array(r13['B']['cell_excess'], dtype=float)
offm = ~np.eye(bcell.shape[0], dtype=bool)


def pearson(x, y):
    x, y = x - x.mean(), y - y.mean()
    return float((x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum()))


q2 = {}
for e, n in enumerate(ENSEMBLES):
    X = np.array([np.array(r['cell_excess'], dtype=float)[offm] for r in r13m if r['e'] == e and 'cell_excess' in r])
    tot = X.sum(0)
    loo = np.array([pearson(x, (tot - x) / (len(X) - 1)) for x in X])
    rb = pearson(bcell[offm], tot / len(X))
    st = run['Q2_cells_descriptive'][n]
    q2[n] = {'B_r': rb, 'median': float(np.median(loo)), 'q05': float(np.quantile(loo, .05)),
             'q95': float(np.quantile(loo, .95)), 'n_le_B': int((loo <= rb).sum()), 'R': len(loo),
             'matches_run': abs(rb - st['B_r']) < 1e-9 and int((loo <= rb).sum()) == st['n_le_B']
                            and abs(float(np.median(loo)) - st['members_r_median']) < 1e-9}
    log('Q2', n, q2[n])

# ------------------------------------------------------------------ 8. secondary placements: multiplicity
sec = []
for n in PLANTS + ENSEMBLES:
    for s in STATS:
        if n in ('NOCOPY', 'COPY_C') and s == 'KOFF':
            continue
        sec.append((n, s, places[n][s]['p_two_sided'], places[n][s]['side'], places[n][s]['outside'],
                    places[n][s]['in_band']))
log('secondary placements:', len(sec), '| p2 <= 0.05 among no-copy-type references (NOCOPY, GLYPH, ts_page, ts_position):',
    [x for x in sec if x[0] in ('NOCOPY', 'GLYPH', 'ts_page', 'ts_position') and x[2] <= 0.05])
log('K1DIAG placements:', [(x[0], round(x[2], 4), x[3], x[5]) for x in sec if x[1] == 'K1DIAG'])

REPORT.update(mismatches=mism, arithmetic=arith, member_rows_inconsistent=nbad_arith, reading=reading,
              reading_start=reading_start, reading_k1=reading_k1, labels_KOFF=labs, labels_K1OFF=labs_k1,
              B_test={'call': call, 'guard_same_direction': same, 'guard_fires': fires}, copies=copies,
              generators=gen, thresholds=thr, labels_with_record_excess=alt, reading_with_record_excess=alt_reading,
              nocopy_exact=ex, lag2_off_excess_posthoc=l2, provenance=prov, design_inputs_check=dcheck,
              recomputed=rec, q2=q2, secondary=sec)
(OUT / 'lean814_results_check.json').write_text(json.dumps(REPORT, indent=1, default=str), encoding='utf-8')
log('MISMATCHES:', len(mism), mism[:20])
LOG.close()
