"""PHASE_796 runner (v2).

  --check   replication of the registered C1259/C1260 output (registered parser, text order), of C965's own
            statistic (transcript order; match flags only) and structural counts for every arm. No numeric-order
            statistic is printed or written.
  --dry     the whole pipeline on surrogate data (line order permuted, then tokens shuffled within each body; folio
            and C965 line orders permuted), R=100.
  --locked  the locked run, R=2000, three arms in parallel at Idle priority.

The corpus is loaded once per arm in the parent; workers receive the loaded data.
"""
import os
for _v in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import sys, json, time, argparse
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import order796 as L

PHASE = HERE.parent
RES = PHASE / 'results'
SEED = 796
R_LOCKED = 2000
R_DRY = 100
NULL_DRAWS = ('P', 'PI', 'PS', 'N0', 'N1', 'F')
ALPHA_WI = 0.05
BAR = {'primary': 0.01, 'co-primary': 0.005, 'family': 0.0025}

# reference effect sizes for the power gate (PRE_REGISTRATION.md, 'Power gate')
REF = {'T1': 0.10, 'C932': 0.028, 'C933': 0.08, 'C965.h': 0.1005, 'C965.e': 0.0863, 'C1227': 0.091,
       'C1228': 0.026, 'C676': 0.072, 'B3': 0.10, 'B4': 0.10, 'B4n': 0.243}
REG_KE_AUTOCORR = 0.2498      # C1260 S5, registered
REG_E_S2 = 0.3761             # C1260 S2 e_frac, registered (power reference for the F-null wording)

E = L.ENERGY
T = []   # (statistic, null, side, role, leg)
T += [('T1.rho_isA', 'P', 'two', 'co-primary', 'C1259-T1'), ('T1.rho_term', 'P', 'two', 'co-primary', 'C1259-T1'),
      ('Ti1.rho_isA', 'PI', 'two', 'interior', 'C1259-T1'), ('Ti1.rho_term', 'PI', 'two', 'interior', 'C1259-T1'),
      ('T1.quint_rho', 'P', 'two', 'descriptive', 'C1259-T1')]
T += [('T2.rare_tok', 'P', 'two', 'primary', 'C932'), ('Ti2.rare_tok', 'PI', 'two', 'interior', 'C932'),
      ('T2f.rare_tok', 'P', 'two', 'original-measure', 'C932')] + \
     [(s, 'P', 'two', 'descriptive', 'C932') for s in ('T2.rare_rho', 'T2.rare_r_q', 'T2.univ_rho', 'T2.univ_r_q',
                                                       'T2.ntok_rho', 'T2.bare_rho', 'T2f.rare_r_q')]
for nm in ('mid', 'pfx'):
    T += [(f'T3.prep_{nm}', 'P', 'lower', 'co-primary', 'C933'), (f'T3.prep_{nm}', 'PS', 'lower', 'mode-check', 'C933'),
          (f'Ti3.prep_{nm}', 'PI', 'lower', 'interior', 'C933'),
          (f'T3f.prep_{nm}', 'P', 'lower', 'original-measure', 'C933'),
          (f'T3.prep_{nm}_B', 'PS', 'lower', 'descriptive', 'C933')]
T += [('T4c.h', 'P', 'two', 'co-primary', 'C965'), ('T4c.e', 'P', 'two', 'co-primary', 'C965'),
      ('T4ci.h', 'PI', 'two', 'interior', 'C965'), ('T4ci.e', 'PI', 'two', 'interior', 'C965'),
      ('T4.h_prho', 'P', 'two', 'descriptive', 'C965'), ('T4.e_prho', 'P', 'two', 'descriptive', 'C965')]
T += [('T5.diff', 'P', 'upper', 'primary', 'C1227-leg'), ('T5.diff', 'N0', 'upper', 'secondary', 'C1227-leg'),
      ('T5.agg_rate', 'P', 'two', 'descriptive', 'C1227-leg')]
T += [('T6.diff', 'N1', 'upper', 'primary', 'C1228-leg'), ('T6.diff', 'N0', 'upper', 'secondary', 'C1228-leg'),
      ('T6.diff', 'P', 'upper', 'secondary', 'C1228-leg'),
      ('T6.within', 'N1', 'two', 'descriptive', 'C1228-leg'), ('T6.cross', 'N1', 'two', 'descriptive', 'C1228-leg')]
T += [('T7.bare_rho_B', 'P', 'two', 'primary', 'C676-leg')] + \
     [(s, 'P', 'two', 'descriptive', 'C676-leg') for s in ('T7.bare_rho', 'T7.qo_rho', 'T7.efam_rho')]
T += [('B1.omni', 'PS', 'upper', 'primary', 'C1260-carryover')] + \
     [(f'B1.r_{v}', 'PS', 'upper', 'family', 'C1260-carryover') for v in E] + \
     [(f'B1.r_{v}', 'PS', 'upper', 'descriptive', 'C1260-carryover') for v in ('terminal_frac', 'bare_frac', 'mean_fl')] + \
     [(f'B1a.r_{v}', 'PS', 'upper', 'descriptive', 'C1260-carryover') for v in E] + \
     [(f'B1s.r_{v}', 'PS', 'upper', 'descriptive', 'C1260-carryover') for v in E] + \
     [('B1.rs_ke_ratio', 'PS', 'upper', 'descriptive', 'C1260-carryover')]
T += [('B2F.omni', 'F', 'upper', 'secondary', 'C1260-homogeneity')] + \
     [(f'B2.r_{v}', n, s, 'descriptive', 'C1260-S2-form') for v in E + ('terminal_frac', 'bare_frac')
      for n, s in (('G', 'two'), ('PS', 'upper'), ('F', 'upper'))]
T += [('B3.fl_rho', 'PS', 'two', 'primary', 'C1260-FL')]
T += [(f'B4.rho_{v}', 'PS', 'two', 'family', 'C1260-ordinal') for v in E] + \
     [('B4.rho_n_toks', 'PS', 'two', 'primary', 'C1260-shortening'),
      ('B4x.rho_n_toks', 'PS', 'two', 'interior', 'C1260-shortening')] + \
     [(f'B4.rho_{v}', 'PS', 'two', 'descriptive', 'C1260-ordinal') for v in ('terminal_frac', 'bare_frac', 'mean_fl')]
T += [(f'B5.r_{v}', 'P', 'upper', 'descriptive', 'C1260-labelfree') for v in E + ('terminal_frac', 'bare_frac')]
T += [(f'B6.d_{v}', 'PS', 'upper', 'descriptive', 'C1260-lag2') for v in E]
TESTS = T


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def all_stats(bodies, folio_lines, sets, cbodies):
    s = L.stats_c1259(bodies, folio_lines, sets, cbodies)
    s.update(L.stats_c1260(bodies, sets))
    return s


def g_pairs(bodies, sets):
    seqs = L._bseq(bodies, sets)
    return {v: tuple(np.array(a, float) for a in L._lag_pairs(seqs, v, 1, min_len=2))
            for v in E + ('terminal_frac', 'bare_frac')}


def surrogate(data, rng):
    """Dry-run data: in every paragraph body the line order is permuted and then the tokens are shuffled among the
    lines (so neither line lengths nor contents stay in their slots); folio and C965 line orders are permuted."""
    d = dict(data)
    paras = []
    for p in data['paras']:
        recs0 = L._perm(p['recs'], rng)
        flat = [r for recs in recs0 for r in recs]
        flat = [flat[j] for j in rng.permutation(len(flat))]
        recs, k = [], 0
        for r0 in recs0:
            n = len(r0)
            recs.append(flat[k:k + n])
            k += n
        paras.append(dict(p, recs=recs, feats=[L.line_feat(r, data['cA'], data['cB']) for r in recs]))
    d['paras'] = paras
    d['folio_lines'] = {f: L._perm(fl, rng) for f, fl in data['folio_lines'].items()}
    d['c965'] = [L._perm(b, rng) for b in data['c965']]
    return d


def run_arm(args):
    """Worker: all nulls for one arm. Writes the draws to an .npz (interim every 100) and returns the real values."""
    arm, data, R, seed_words, out_dir = args
    idle()
    ss = np.random.SeedSequence(seed_words)
    rngs = dict(zip(NULL_DRAWS + ('G',), [np.random.default_rng(s) for s in ss.spawn(len(NULL_DRAWS) + 1)]))
    sets = data['sets']
    real = all_stats(L.real_bodies(data), data['folio_lines'], sets, data['c965'])
    keys = sorted(real)
    draws = {n: np.full((R, len(keys)), np.nan) for n in NULL_DRAWS}
    t0 = time.time()
    for r in range(R):
        b, fl, cb = L.null_P(data, rngs['P'])
        s = all_stats(b, fl, sets, cb)
        draws['P'][r] = [s[k] for k in keys]
        b, fl, cb = L.null_PI(data, rngs['PI'])
        s = L.stats_c1259(b, fl, sets, cb)
        draws['PI'][r] = [s.get(k, np.nan) for k in keys]
        b = L.null_PS(data, rngs['PS'])
        s = all_stats(b, data['folio_lines'], sets, data['c965'])
        draws['PS'][r] = [s[k] for k in keys]
        b = L.null_N0(data, rngs['N0'], only=sets['P3'])
        s = L.stats_c1259(b, data['folio_lines'], sets, data['c965'])
        draws['N0'][r] = [s.get(k, np.nan) for k in keys]
        b = L.null_N1(data, rngs['N1'], only=sets['P3'])
        s = L.stats_c1259(b, data['folio_lines'], sets, data['c965'])
        draws['N1'][r] = [s.get(k, np.nan) for k in keys]
        b = L.null_F(data, rngs['F'])
        s = L.stats_c1260(b, sets)
        draws['F'][r] = [s.get(k, np.nan) for k in keys]
        if (r + 1) % 100 == 0:
            print(f'[{arm}] {r + 1}/{R} replicates, {time.time() - t0:.0f}s', flush=True)
            np.savez_compressed(out_dir / f'draws_{arm}.npz', keys=np.array(keys), done=r + 1,
                                **{n: a[:r + 1] for n, a in draws.items()})
    gp = g_pairs(L.real_bodies(data), sets)
    gkeys = [f'B2.r_{v}' for v in gp]
    gdr = np.full((R, len(gkeys)), np.nan)
    for r in range(R):
        for j, v in enumerate(gp):
            x, y = gp[v]
            gdr[r, j] = L._pear(x, rngs['G'].permutation(y))
    np.savez_compressed(out_dir / f'draws_{arm}.npz', keys=np.array(keys), done=R, gkeys=np.array(gkeys), G=gdr,
                        **draws)
    return arm, real


def p_emp(real, null, side):
    null = null[~np.isnan(null)]
    R = len(null)
    up = (1 + np.sum(null >= real - 1e-12)) / (1 + R)
    lo = (1 + np.sum(null <= real + 1e-12)) / (1 + R)
    if side == 'upper':
        return up
    if side == 'lower':
        return lo
    return min(1.0, 2 * min(up, lo))


def bar_of(role):
    return BAR.get(role, 0.01)


def label(p, bar):
    return 'EXCEEDS' if p <= bar else ('WITHIN' if p > ALPHA_WI else 'MARGINAL')


def mde80(null, side, bar):
    null = null[~np.isnan(null)]
    mu, sd = float(np.mean(null)), float(np.std(null))
    if side == 'upper':
        return float(np.quantile(null, 1 - bar) - mu + 0.84 * sd)
    if side == 'lower':
        return float(mu - np.quantile(null, bar) + 0.84 * sd)
    return float(max(np.quantile(null, 1 - bar / 2) - mu, mu - np.quantile(null, bar / 2)) + 0.84 * sd)


def _omni(real, dist_mat, idxs, names):
    mu, sd = dist_mat[:, idxs].mean(0), dist_mat[:, idxs].std(0)
    r = float(np.max((np.array([real[n] for n in names]) - mu) / sd))
    return r, np.max((dist_mat[:, idxs] - mu) / sd, axis=1)


def evaluate_arm(real, npz):
    keys = list(npz['keys'])
    idx = {k: i for i, k in enumerate(keys)}
    nd = {n: npz[n] for n in NULL_DRAWS}
    gkeys = list(npz['gkeys'])
    real = dict(real)
    b1 = [f'B1.r_{v}' for v in E]
    real['B1.omni'], omni_ps = _omni(real, nd['PS'], [idx[k] for k in b1], b1)
    b2 = [f'B2.r_{v}' for v in E]
    real['B2F.omni'], omni_f = _omni(real, nd['F'], [idx[k] for k in b2], b2)
    rows = []
    for stat, null, side, role, leg in TESTS:
        if stat == 'B1.omni':
            dist = omni_ps
        elif stat == 'B2F.omni':
            dist = omni_f
        elif null == 'G':
            dist = npz['G'][:, gkeys.index(stat)]
        else:
            dist = nd[null][:, idx[stat]]
        bar = bar_of(role)
        p = p_emp(real[stat], dist, side)
        row = {'stat': stat, 'null': null, 'side': side, 'role': role, 'leg': leg, 'bar': bar,
               'real': float(real[stat]), 'null_mean': float(np.nanmean(dist)), 'null_sd': float(np.nanstd(dist)),
               'q01': float(np.nanquantile(dist, 0.01)), 'q99': float(np.nanquantile(dist, 0.99)),
               'p': float(p), 'label': label(p, bar), 'R': int(np.sum(~np.isnan(dist)))}
        row['mde80'] = None if stat.endswith('omni') else mde80(dist, side, bar)
        rows.append(row)
    return rows, real


def _get(rows, stat, null):
    for r in rows:
        if r['stat'] == stat and r['null'] == null:
            return r
    raise KeyError((stat, null))


def dispositions(rows, refs):
    """The pre-registered rules (PRE_REGISTRATION.md, 'Rules'), applied to one arm's rows. refs: the C1260 power
    references computed from the text arm ('ke': registered ke lag-1 minus its PS null mean; 'e_F': registered S2
    e_frac minus its F null mean)."""
    g = lambda s, n: _get(rows, s, n)
    lab = lambda s, n: g(s, n)['label']
    sgn = lambda s, n: int(np.sign(g(s, n)['real'] - g(s, n)['null_mean']))
    under = lambda s, n, ref: g(s, n)['mde80'] is not None and g(s, n)['mde80'] > ref
    d = {}

    def interior(stat, null, istat, inull):
        """'yes': interior EXCEEDS with the same sign; 'edge': interior WITHIN and powered for the full statistic's
        observed excess; 'unres': anything else (interior MARGINAL, opposite, or WITHIN but underpowered)."""
        want = sgn(stat, null)
        il = lab(istat, inull)
        if il == 'EXCEEDS' and sgn(istat, inull) == want:
            return 'yes'
        excess = abs(g(stat, null)['real'] - g(stat, null)['null_mean'])
        if il == 'WITHIN' and not under(istat, inull, excess):
            return 'edge'
        return 'unres'

    INNER_TXT = {'yes': '', 'edge': ', CARRIED BY BODY BOUNDARY LINES', 'unres': '; INTERIOR UNRESOLVED'}

    def directional(stat, null, want, ref, istat, inull, yes, no):
        """Returns (category, text). category: present / opposite / within / marginal."""
        lb = lab(stat, null)
        if lb == 'EXCEEDS':
            if sgn(stat, null) != want:
                return 'opposite', 'OPPOSITE DIRECTION'
            inner = interior(stat, null, istat, inull) if istat else 'yes'
            return 'present', yes + INNER_TXT[inner]
        if lb == 'WITHIN':
            return 'within', no + (' (below power for the registered size)' if under(stat, null, ref) else '')
        return 'marginal', 'UNRESOLVED'

    # ---- C1259 T1: co-primaries rho_isA and rho_term (0.005 each)
    co = ('T1.rho_isA', 'T1.rho_term')
    ex = [s for s in co if lab(s, 'P') == 'EXCEEDS']
    if ex:
        parts = []
        for s in ex:
            inner = interior(s, 'P', s.replace('T1.', 'Ti1.'), 'PI')
            parts.append(f"{s}: GRADIENT PRESENT{INNER_TXT[inner]} "
                         f"({'positive' if sgn(s, 'P') > 0 else 'negative'})")
        d['C1259-T1'] = '; '.join(parts)
    elif all(lab(s, 'P') == 'WITHIN' for s in co):
        d['C1259-T1'] = ('NO GRADIENT DETECTED (below power for |rho| 0.10)'
                         if any(under(s, 'P', REF['T1']) for s in co) else 'FLAT UPHELD')
    else:
        d['C1259-T1'] = 'FLATNESS NOT ESTABLISHED'

    # ---- C932 (RARE leg)
    _, d['C932'] = directional('T2.rare_tok', 'P', -1, REF['C932'], 'Ti2.rare_tok', 'PI',
                               'BODY RARITY GRADIENT PRESENT', 'NO BODY RARITY GRADIENT DETECTED')
    d['C932-original-measure'] = f"folio-level RARE token position: {lab('T2f.rare_tok', 'P')}"

    # ---- C933: two token sets (0.005 each), combined
    per, cats = {}, {}
    for nm in ('mid', 'pfx'):
        s = f'T3.prep_{nm}'
        lb = lab(s, 'P')
        if lb == 'EXCEEDS':
            inner = interior(s, 'P', f'Ti3.prep_{nm}', 'PI')
            rp, rs = g(s, 'P'), g(s, 'PS')
            absorbed = (rp['null_mean'] - rs['null_mean']) / (rp['null_mean'] - rp['real'])
            if rs['label'] == 'EXCEEDS':
                mode_txt = 'NOT EXPLAINED BY MODE'
            elif rs['label'] == 'WITHIN' and absorbed >= 0.5:
                mode_txt = 'ACCOUNTED FOR BY MODE-SLOT POSITIONS'
            else:
                mode_txt = 'MODE SHARE UNRESOLVED'
            cats[nm] = 'present'
            per[nm] = f"EARLY CONCENTRATION PRESENT{INNER_TXT[inner]}; {mode_txt} (PS absorbs {absorbed:.2f})"
        elif lb == 'WITHIN':
            cats[nm] = 'within'
            per[nm] = 'NO EARLY CONCENTRATION DETECTED' + (
                ' (below power for 0.08)' if under(s, 'P', REF['C933']) else '')
        else:
            cats[nm] = 'marginal'
            per[nm] = 'UNRESOLVED'
        per[nm] += f"; folio-level (original measure): {lab(f'T3f.prep_{nm}', 'P')}"
    names = {'mid': 'MIDDLE-exact', 'pfx': 'PREFIX'}
    pres = [names[k] for k in ('mid', 'pfx') if cats[k] == 'present']
    if pres:
        comb = 'EARLY CONCENTRATION PRESENT (' + ', '.join(pres) + ' tokens)'
        if 'within' in cats.values():
            comb += ' [discordant token sets]'
    elif all(c == 'within' for c in cats.values()):
        comb = 'NO EARLY CONCENTRATION DETECTED'
    else:
        comb = 'UNRESOLVED'
    d['C933'] = {'combined': comb + " (registered parser's token sets)", 'MIDDLE-exact tokens': per['mid'],
                 'PREFIX tokens': per['pfx'],
                 'note': "C1259 T3's permutation p was not a test (rounding of a fixed mean)"}

    # ---- C965: h and e (0.005 each), combined
    res = {v: directional(f'T4c.{v}', 'P', +1 if v == 'h' else -1, REF[f'C965.{v}'], f'T4ci.{v}', 'PI',
                          'REPLICATES', 'NOT REPLICATED') for v in ('h', 'e')}
    c = [res[v][0] for v in ('h', 'e')]
    if c == ['present', 'present']:
        comb = 'REPLICATES (h and e)'
    elif 'present' in c:
        comb = 'PARTIAL: ' + ' and '.join(v for v in ('h', 'e') if res[v][0] == 'present') + ' replicates'
    elif c == ['within', 'within']:
        comb = 'NOT REPLICATED'
    else:
        comb = 'MIXED: see legs'
    d['C965'] = {'combined': comb, 'h': res['h'][1], 'e': res['e'][1]}

    # ---- C1227 leg
    t5 = lab('T5.diff', 'P')
    d['C1227-leg'] = {'EXCEEDS': 'B-B REGRESSION EXCESS BEYOND LINE CONTENT', 'MARGINAL': 'UNRESOLVED',
                      'WITHIN': 'NO SEQUENCE EFFECT DETECTED' + (
                          ' (below power for 0.091)' if under('T5.diff', 'P', REF['C1227']) else '')}[t5]
    if {t5, lab('T5.diff', 'N0')} == {'EXCEEDS', 'WITHIN'}:
        d['C1227-leg'] += f" [discordant: N0 {lab('T5.diff', 'N0')}]"

    # ---- C1228 leg
    r6 = g('T6.diff', 'N1')
    if r6['label'] == 'EXCEEDS':
        t6 = 'LINE-LEVEL PREFIX ASSOCIATION BEYOND TOKEN PAIRING'
    elif r6['label'] == 'WITHIN':
        share = r6['null_mean'] / r6['real'] if r6['real'] > 0 else float('nan')
        powered = not under('T6.diff', 'N1', REF['C1228'])
        if r6['real'] > 0 and share >= 0.5 and powered:
            t6 = f'TOKEN-LEVEL PAIRING ACCOUNTS FOR IT (N1 mean reproduces {share:.2f} of it)'
        else:
            t6 = 'NO EXCESS OVER TOKEN PAIRING DETECTED' + ('' if powered else ' (below power for 0.026)')
    else:
        t6 = 'UNRESOLVED'
    d['C1228-leg'] = t6 + f" [N0 {lab('T6.diff', 'N0')}, P {lab('T6.diff', 'P')}]"

    # ---- C676 leg
    _, d['C676-leg'] = directional('T7.bare_rho_B', 'P', +1, REF['C676'], None, None,
                                   'MODE B TRAJECTORY UPHELD', 'MODE B LEG NOT SUPPORTED')

    # ---- C1260
    fam = [g(f'B4.rho_{v}', 'PS') for v in E]
    om = lab('B1.omni', 'PS')
    ke = g('B1.r_ke_ratio', 'PS')
    ke_under = ke['mde80'] > refs['ke']
    if om == 'EXCEEDS':
        d['C1260-carryover'] = ('LINE-TO-LINE CARRYOVER' if all(r['p'] > ALPHA_WI for r in fam)
                                else 'ORDER DEPENDENCE (carryover vs drift not separated)')
    elif om == 'WITHIN':
        d['C1260-carryover'] = 'NO CARRYOVER DETECTED BEYOND PARAGRAPH EXCHANGEABILITY' + (
            ' (below power for the registered ke_ratio size)' if ke_under else '')
    else:
        d['C1260-carryover'] = 'UNRESOLVED'
    hf = lab('B2F.omni', 'F')
    if hf == 'EXCEEDS':
        d['C1260-homogeneity'] = {
            'WITHIN': 'PARAGRAPH-LEVEL HOMOGENEITY BEYOND FOLIO',
            'EXCEEDS': 'WITHIN-PARAGRAPH ASSOCIATION BEYOND FOLIO (homogeneity and carryover not separated)',
            'MARGINAL': 'WITHIN-PARAGRAPH ASSOCIATION BEYOND FOLIO (carryover unresolved)'}[om]
    elif hf == 'WITHIN':
        d['C1260-homogeneity'] = 'NOT DETECTED BEYOND FOLIO' + (
            ' (below power for the registered e_frac size)' if under('B2.r_e_frac', 'F', refs['e_F']) else '')
    else:
        d['C1260-homogeneity'] = 'UNRESOLVED'
    if ke['p'] <= BAR['family']:
        d['C1260-ke_ratio'] = 'UPHELD'
    elif ke['p'] > ALPHA_WI:
        d['C1260-ke_ratio'] = 'NOT SUPPORTED' + (' (below power for the registered size)' if ke_under else '')
    else:
        d['C1260-ke_ratio'] = 'UNRESOLVED'
    b3 = lab('B3.fl_rho', 'PS')
    d['C1260-FL'] = {'EXCEEDS': 'FL PROPAGATES', 'MARGINAL': 'UNRESOLVED',
                     'WITHIN': ('NOT DETECTED (below power for 0.10)' if under('B3.fl_rho', 'PS', REF['B3'])
                                else 'FL DOES NOT PROPAGATE (UPHELD)')}[b3]
    if min(r['p'] for r in fam) <= BAR['family']:
        d['C1260-ordinal'] = 'ORDINAL PROGRESSION PRESENT'
    elif all(r['p'] > ALPHA_WI for r in fam):
        d['C1260-ordinal'] = ('NONE DETECTED (below power for 0.10)' if any(r['mde80'] > REF['B4'] for r in fam)
                              else 'NO ORDINAL PROGRESSION (UPHELD)')
    else:
        d['C1260-ordinal'] = 'UNRESOLVED'
    cat, txt = directional('B4.rho_n_toks', 'PS', -1, REF['B4n'], 'B4x.rho_n_toks', 'PS',
                           'SHORTENING PRESENT', 'SHORTENING NOT SUPPORTED')
    d['C1260-shortening'] = txt.replace(', CARRIED BY BODY BOUNDARY LINES', ', CARRIED BY THE LAST BODY LINE')
    return d


def structure(data):
    sets, paras = data['sets'], data['paras']
    seqs = L._bseq(L.real_bodies(data), sets)
    F8 = [f for i in sets['P8'] for f in paras[i]['feats']]
    return {'n_tokens': data['n_tokens'], 'n_folios': data['n_folios'], 'n_paragraphs': len(paras),
            **{f'n_{k}': len(v) for k, v in sets.items()},
            'n_body_lines_P8': len(F8), 'prep_tokens_P8': {'mid': sum(f['prep_mid'] for f in F8),
                                                           'pfx': sum(f['prep_pfx'] for f in F8)},
            'rare_tokens_P8': sum(f['rare'] for f in F8),
            'n_folios_T7': len(data['folio_lines']), 'n_bseq': len(seqs),
            'n_bseq3': sum(1 for s in seqs if len(s) >= 3), 'n_b_lines': sum(len(s) for s in seqs),
            'mode_counts': {m: sum(1 for p in paras for f in p['feats'] if f['mode'] == m) for m in ('A', 'B')},
            'c965': data['c965_meta'],
            'cA': [round(float(x), 4) for x in data['cA']], 'cB': [round(float(x), 4) for x in data['cB']]}


def order_changes(text, num):
    """Structure only: text-order paragraphs out of numeric order, and bodies mixing lines of several paragraphs."""
    bad = sum(1 for p in text['paras']
              if [L.m795._line_key(x) for x in p['lines']] != sorted(L.m795._line_key(x) for x in p['lines']))
    home = {(p['folio'], ln): i for i, p in enumerate(num['paras']) for ln in p['lines']}
    mixed = {}
    for name, idx in text['sets'].items():
        m = sum(1 for i in idx
                if len({home.get((text['paras'][i]['folio'], ln), ('header', ln))
                        for ln in text['paras'][i]['lines']}) > 1)
        mixed[name] = {'text_set': len(idx), 'bodies_from_two_or_more_real_paragraphs': m}
    return {'text_paragraphs_out_of_order': bad, 'text_paragraphs': len(text['paras']),
            'numeric_paragraphs': len(num['paras']), 'mixed': mixed}


def main():
    ap = argparse.ArgumentParser()
    gx = ap.add_mutually_exclusive_group(required=True)
    gx.add_argument('--check', action='store_true')
    gx.add_argument('--dry', action='store_true')
    gx.add_argument('--locked', action='store_true')
    a = ap.parse_args()
    idle()
    RES.mkdir(parents=True, exist_ok=True)
    if a.check:
        diffs, summ, reg_gd, reg_mb = L.replicate_registered()
        print('original functions vs committed JSON, differing sections:', diffs, summ, flush=True)
        assert not diffs, diffs
        c965 = L.replicate_c965()
        print('C965 replication (transcript order, registered parser):', c965, flush=True)
        data = {arm: L.load_arm(arm) for arm in L.ARMS}
        bad, n, _ = L.check_reimplementation(data['registered_text'], reg_gd, reg_mb)
        print(f're-implementation vs registered values: {n} compared, {len(bad)} differ: {bad}', flush=True)
        assert not bad, bad
        st = {arm: structure(d) for arm, d in data.items()}
        st['order'] = order_changes(data['registered_text'], data['registered'])
        json.dump({'replication_sections_differing': diffs, 'replication_summary': summ, 'c965_replication': c965,
                   'reimplementation_compared': n, 'reimplementation_differing': bad, 'structure': st},
                  open(RES / 'check796.json', 'w'), indent=1)
        print(json.dumps(st, indent=1), flush=True)
        return
    R = R_DRY if a.dry else R_LOCKED
    out_dir = RES / ('dryrun' if a.dry else 'locked')
    out_dir.mkdir(parents=True, exist_ok=True)
    ss = np.random.SeedSequence(SEED)
    arm_seeds = dict(zip(L.ARMS, ss.spawn(len(L.ARMS))))
    jobs = []
    for k, arm in enumerate(L.ARMS):
        d = L.load_arm(arm)
        if a.dry:
            d = surrogate(d, np.random.default_rng(np.random.SeedSequence([SEED, 99, k])))
        jobs.append((arm, d, R, arm_seeds[arm].generate_state(4).tolist(), out_dir))
        print(f'loaded {arm}', flush=True)
    t0 = time.time()
    from multiprocessing import Pool
    with Pool(len(jobs), initializer=idle) as pool:
        reals = dict(pool.map(run_arm, jobs))
    results = {'phase': 'PHASE_796', 'mode': 'dry' if a.dry else 'locked', 'R': R, 'seed': SEED,
               'runtime_s': round(time.time() - t0, 1), 'arms': {}}
    evals = {}
    for arm in L.ARMS:
        with np.load(out_dir / f'draws_{arm}.npz') as z:
            npz = {k: z[k] for k in z.files}
        evals[arm] = evaluate_arm(reals[arm], npz)
    if a.dry:
        # Only summaries are written. F- and G-null tests are excluded from the share: the surrogate keeps each
        # paragraph's token mix, so those two nulls are not nulls on it. The draws are deleted.
        rows = [r for arm in L.ARMS for r in evals[arm][0]]
        ps = [r['p'] for r in rows if r['null'] not in ('F', 'G')]
        summary = {'phase': 'PHASE_796', 'mode': 'dry', 'R': R, 'runtime_s': results['runtime_s'],
                   'n_tests': len(ps), 'share_p_le_005_excl_F_G': float(np.mean(np.array(ps) <= 0.05)),
                   'share_p_le_001_excl_F_G': float(np.mean(np.array(ps) <= 0.01)),
                   'min_R': int(min(r['R'] for r in rows)),
                   'dispositions_computed': all(isinstance(dispositions(evals[arm][0], {'ke': 0.1, 'e_F': 0.1}),
                                                           dict) for arm in L.ARMS)}
        for arm in L.ARMS:
            (out_dir / f'draws_{arm}.npz').unlink()
        with open(out_dir / 'phase796_dry_summary.json', 'w') as f:
            json.dump(summary, f, indent=1)
        print(f'done in {time.time() - t0:.0f}s', flush=True)
        return
    tx = evals['registered_text'][0]
    refs = {'ke': REG_KE_AUTOCORR - _get(tx, 'B1.r_ke_ratio', 'PS')['null_mean'],
            'e_F': REG_E_S2 - _get(tx, 'B2.r_e_frac', 'F')['null_mean']}
    for arm in L.ARMS:
        rows, real = evals[arm]
        results['arms'][arm] = {'real': real, 'tests': rows, 'dispositions': dispositions(rows, refs)}
    results['power_refs_c1260'] = refs
    reg, cur = results['arms']['registered']['dispositions'], results['arms']['current']['dispositions']
    results['parser_dependent'] = {k: {'registered': reg[k], 'current': cur[k]} for k in reg if reg[k] != cur[k]}
    with open(out_dir / 'phase796_results.json', 'w') as f:
        json.dump(results, f, indent=1, default=L._np_default)
    print(f'done in {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
