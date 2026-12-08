# -*- coding: utf-8 -*-
"""PHASE_807: are the folio-level effects of C932 (RARE MIDDLEs early in the folio) and C933 (te/pch/tch/lch tokens
early in the folio) carried by paragraph first lines, or by the folio's first line?

PHASE_796 replicated both in their original form against a within-folio permutation of whole lines:
- F8 folios (at least 8 lines, labels excluded);
- lines in numeric order, the registered parser deciding;
- position = li / (n - 1) over the folio's n lines.
This phase recomputes the same statistics with lines taken out:
- S1: the folio's first line removed;
- S2: every paragraph first line removed (the folio's first line included);
- S3 (descriptive): paragraph first lines only;
- SN: all lines, with a stratified null. Paragraph first lines are permuted among the folio's paragraph-first slots
  and the other lines among its other slots. SN asks whether the placement of paragraph first lines explains the
  folio effect. It was added after the power run showed S2 below power for C932's size, and before any S1-S3 or SN
  statistic was computed.
Removed lines leave their slots empty. Every retained line keeps its folio position. The null permutes the retained
lines (each with all its tokens) among the retained slots of their own folio.

Modes:
  --check   reproduces PHASE_796's folio-level values (S0) in both arms and checks the loader against PHASE_796's.
            Structural counts only; no S1-S3 statistic is computed.
  --power   null distributions only. They do not depend on the observed line order. Gives detectable sizes per
            configuration; no observed S1-S3 statistic is computed.
  --locked  the locked run.
Reading rule: PLAN.md. Outputs: results/ (statistics only).
"""
import os
for _v in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import sys, io, json, time, argparse, contextlib, importlib.util
from collections import Counter
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent
RES = PHASE / 'results'
ROOT = HERE.parents[2]
P796 = ROOT / 'phases' / 'PHASE_796_GRADIENT_ORDER_RETEST'

_spec = importlib.util.spec_from_file_location('p807_o796', P796 / 'scripts' / 'order796.py')
L = importlib.util.module_from_spec(_spec)
sys.modules['p807_o796'] = L
_spec.loader.exec_module(L)

SEED = 807
R = 10000
ARMS = ('registered', 'current')          # registered decides
BAR, ALPHA_WI = 0.01, 0.05                 # PHASE_796's bar for the original-measure statistics
CONFIGS = ('S0', 'S1', 'S2', 'S3', 'SN')     # order fixes the RNG streams
STATS = ('rare_tok', 'prep_mid', 'prep_pfx', 'rare_r_q')
SIDE = {'rare_tok': 'two', 'prep_mid': 'lower', 'prep_pfx': 'lower', 'rare_r_q': 'two'}
# PHASE_796 registered arm, S0 effect toward early (null mean - observed): the power references
REF = {'rare_tok': 0.0414, 'prep_mid': 0.0810, 'prep_pfx': 0.0246}
PREP_MIDS = ('te', 'pch', 'tch', 'lch')
LOCKED796 = P796 / 'results' / 'locked' / 'phase796_results.json'
KEY796 = {'rare_tok': 'T2f.rare_tok', 'rare_r_q': 'T2f.rare_r_q', 'prep_mid': 'T3f.prep_mid',
          'prep_pfx': 'T3f.prep_pfx'}


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


# ============================================================================================== loading

def load(arm):
    """F8 folio line lists with a paragraph-first flag, built exactly as order796.load_arm builds folio_lines."""
    parser = arm
    if parser == 'registered':
        assert L.sha256(L.REG_LIB) == L.REG_LIB_SHA, 'registered library copy changed'
    cA, cB = L.centroids(parser)
    L.set_parser(parser)
    with contextlib.redirect_stdout(io.StringIO()):
        L.check_loader()
        spread = L.gd.build_folio_spread()
    folios, tokens = L.load_folios('numeric')
    key = L.line_key('numeric')
    out = {}
    for folio, plist in folios.items():
        fl = []
        for para in plist:
            for j, (ln, lt) in enumerate(para):
                f = L.line_feat([L.tok_rec(t, spread) for t in lt], cA, cB)
                ex = {'rare_pf': sum(1 for t in lt if t['middle']
                                     and L.gd.classify_rarity(t['middle'], spread) == 'RARE'
                                     and ('p' in t['word'] or 'f' in t['word'])),
                      'prep_by_mid': Counter(t['middle'] for t in lt if t['middle'] in L.PREP),
                      'par_initial': bool(lt[0]['par_initial'])}
                assert sum(ex['prep_by_mid'].values()) == f['prep_mid']
                fl.append((ln, f, j == 0, ex))
        fl.sort(key=lambda x: key(x[0]))
        if len(fl) >= L.MIN_FOLIO_LINES:
            out[folio] = fl
    # the same lines and features as PHASE_796's loader
    with contextlib.redirect_stdout(io.StringIO()):
        ref = L.load_arm(arm)['folio_lines']
    assert sorted(ref) == sorted(out), 'folio set differs from PHASE_796'
    for folio, fl in out.items():
        assert len(fl) == len(ref[folio])
        for (ln, f, h, ex), g in zip(fl, ref[folio]):
            for k in ('rare', 'nmid', 'prep_mid', 'prep_pfx', 'n_toks'):
                assert f[k] == g[k], (folio, ln, k)
    return out


def arrays(fl_by_folio):
    cols = {k: [] for k in ('fid', 'li', 'pos', 'q', 'rare', 'nmid', 'pm', 'pp', 'ntok', 'hdr', 'first', 'rare_pf',
                            'pinit') + PREP_MIDS}
    for fi, folio in enumerate(sorted(fl_by_folio)):
        fl = fl_by_folio[folio]
        n = len(fl)
        for li, (ln, f, hdr, ex) in enumerate(fl):
            cols['fid'].append(fi)
            cols['li'].append(li)
            cols['pos'].append(li / (n - 1))
            cols['q'].append(min(int(5 * li / n), 4))        # C932's quintile rule
            cols['rare'].append(f['rare'])
            cols['nmid'].append(f['nmid'])
            cols['pm'].append(f['prep_mid'])
            cols['pp'].append(f['prep_pfx'])
            cols['ntok'].append(f['n_toks'])
            cols['hdr'].append(hdr)
            cols['first'].append(li == 0)
            cols['rare_pf'].append(ex['rare_pf'])
            cols['pinit'].append(ex['par_initial'])
            for m in PREP_MIDS:
                cols[m].append(ex['prep_by_mid'].get(m, 0))
    a = {k: np.array(v) for k, v in cols.items()}
    for k in ('pos', 'rare', 'nmid', 'pm', 'pp', 'ntok', 'rare_pf') + PREP_MIDS:
        a[k] = a[k].astype(float)
    a['hdr'] = a['hdr'].astype(bool)
    a['first'] = a['first'].astype(bool)
    a['pinit'] = a['pinit'].astype(bool)
    return a


def mask_of(a, cfg):
    if cfg == 'S0':
        return np.ones(len(a['li']), bool)
    if cfg == 'S1':
        return ~a['first']
    if cfg == 'S2':
        return ~a['hdr']
    if cfg == 'S3':
        return a['hdr'].copy()
    if cfg == 'SN':
        return np.ones(len(a['li']), bool)
    raise ValueError(cfg)


# ============================================================================================== statistics

def stat_vec(pos, q, rare, nmid, pm, pp):
    """PHASE_796's T2f.rare_tok, T2f.rare_r_q, T3f.prep_mid, T3f.prep_pfx (order796.stats_c1259, folio block)."""
    def wmean(w):
        s = w.sum()
        return float((w * pos).sum() / s) if s else 0.5
    out = {'rare_tok': wmean(rare) - wmean(nmid), 'prep_mid': wmean(pm), 'prep_pfx': wmean(pp)}
    num = np.bincount(q, weights=rare, minlength=5)
    den = np.bincount(q, weights=nmid, minlength=5)
    rq = np.where(den > 0, num / np.where(den > 0, den, 1), 0.0)
    out['rare_r_q'] = float(np.corrcoef(np.arange(5), rq)[0, 1]) if np.std(rq) >= 1e-10 else 0.0
    return out, rq


def observed(a, cfg):
    m = mask_of(a, cfg)
    return stat_vec(a['pos'][m], a['q'][m], a['rare'][m], a['nmid'][m], a['pm'][m], a['pp'][m])


def null_draws(a, cfg, rng, R_):
    m = mask_of(a, cfg)
    pos, q, fid = a['pos'][m], a['q'][m], a['fid'][m]
    C = np.stack([a['rare'][m], a['nmid'][m], a['pm'][m], a['pp'][m]])
    N = len(pos)
    if cfg == 'SN':
        strat = fid * 2 + a['hdr'][m].astype(np.int64)  # (folio, paragraph-first or not)
        slots = np.lexsort((np.arange(N), strat))         # each stratum's slots, in their own order
    out = np.empty((R_, len(STATS)))
    for r in range(R_):
        if cfg == 'SN':
            idx = np.empty(N, np.int64)
            idx[slots] = np.lexsort((rng.random(N), strat))   # each slot gets a random line of its own stratum
        else:
            idx = np.lexsort((rng.random(N), fid))          # a random order inside each folio block
        c = C[:, idx]
        s, _ = stat_vec(pos, q, c[0], c[1], c[2], c[3])
        out[r] = [s[k] for k in STATS]
    return out


def p_emp(real, null, side):          # run796.p_emp
    null = null[~np.isnan(null)]
    n = len(null)
    up = (1 + np.sum(null >= real - 1e-12)) / (1 + n)
    lo = (1 + np.sum(null <= real + 1e-12)) / (1 + n)
    if side == 'upper':
        return float(up)
    if side == 'lower':
        return float(lo)
    return float(min(1.0, 2 * min(up, lo)))


def label(p):                         # run796.label at the original-measure bar
    return 'EXCEEDS' if p <= BAR else ('WITHIN' if p > ALPHA_WI else 'MARGINAL')


def mde80(null, side):                # run796.mde80
    null = null[~np.isnan(null)]
    mu, sd = float(np.mean(null)), float(np.std(null))
    if side == 'upper':
        return float(np.quantile(null, 1 - BAR) - mu + 0.84 * sd)
    if side == 'lower':
        return float(mu - np.quantile(null, BAR) + 0.84 * sd)
    return float(max(np.quantile(null, 1 - BAR / 2) - mu, mu - np.quantile(null, BAR / 2)) + 0.84 * sd)


def rng_for(arm, cfg):
    return np.random.default_rng([SEED, ARMS.index(arm), CONFIGS.index(cfg)])


# ============================================================================================== reading rule

def call(row, stat):
    """S1/S2 reading (PLAN.md). row: p, label, early (null mean - observed; > 0 = early), mde80."""
    if row['label'] == 'EXCEEDS':
        return 'SURVIVES' if row['early'] > 0 else 'REVERSES'
    if row['label'] == 'WITHIN':
        return 'NOT DETECTED (powered)' if row['mde80'] <= REF[stat] else 'NOT DETECTED (below power)'
    return 'MARGINAL'


VERDICT = {
    'SN': {'SURVIVES': 'NOT EXPLAINED BY PARAGRAPH FIRST LINES',
           'REVERSES': 'REVERSES BEYOND THE PLACEMENT OF PARAGRAPH FIRST LINES',
           'NOT DETECTED (powered)': 'CARRIED BY PARAGRAPH FIRST LINES',
           'NOT DETECTED (below power)': 'UNRESOLVED (not detected beyond paragraph first lines, below power)',
           'MARGINAL': 'UNRESOLVED (marginal beyond paragraph first lines)'},
    'S2': {'SURVIVES': 'PRESENT WITHOUT PARAGRAPH FIRST LINES', 'REVERSES': 'REVERSES WITHOUT PARAGRAPH FIRST LINES',
           'NOT DETECTED (powered)': 'CARRIED BY PARAGRAPH FIRST LINES',
           'NOT DETECTED (below power)': 'UNRESOLVED (not detected without paragraph first lines, below power)',
           'MARGINAL': 'UNRESOLVED (marginal without paragraph first lines)'},
    'S1': {'SURVIVES': "PRESENT WITHOUT THE FOLIO'S FIRST LINE", 'REVERSES': "REVERSES WITHOUT THE FOLIO'S FIRST LINE",
           'NOT DETECTED (powered)': "CARRIED BY THE FOLIO'S FIRST LINE",
           'NOT DETECTED (below power)': "UNRESOLVED (not detected without the folio's first line, below power)",
           'MARGINAL': "UNRESOLVED (marginal without the folio's first line)"},
}


def verdicts(rows):
    """rows[cfg][stat] for one arm (the registered arm decides).
    Headers (SN decides; S2 and S3 locate): an SN 'CARRIED' with an S2 'SURVIVES' on the same statistic reads
    UNRESOLVED. Folio first line: S1. C933 combines its two token sets: one call if they agree, else MIXED."""
    def one(stat):
        r = {}
        sn, s2 = call(rows['SN'][stat], stat), call(rows['S2'][stat], stat)
        r['headers'] = VERDICT['SN'][sn]
        if sn == 'NOT DETECTED (powered)' and s2 == 'SURVIVES':
            r['headers'] = 'UNRESOLVED (SN not detected, but body lines alone show an early gradient)'
        r['body_lines'] = VERDICT['S2'][s2]
        r['folio_first_line'] = VERDICT['S1'][call(rows['S1'][stat], stat)]
        return r
    out = {'C932': one('rare_tok')}
    cm, cp = one('prep_mid'), one('prep_pfx')
    out['C933'] = {k: (cm[k] if cm[k] == cp[k] else f'MIXED (MIDDLE-exact: {cm[k]}; PREFIX: {cp[k]})') for k in cm}
    out['C933_by_set'] = {'MIDDLE-exact': cm, 'PREFIX': cp}
    return out


# ============================================================================================== descriptive

def structure(a):
    """Counts that carry no rare-token or prep-token value."""
    hdr, first, q = a['hdr'], a['first'], a['q']
    d = {'folios': int(a['fid'].max() + 1), 'lines': int(len(hdr)), 'tokens': int(a['ntok'].sum()),
         'paragraph_first_lines': int(hdr.sum()), 'folio_first_lines': int(first.sum()),
         'folio_first_with_par_initial_flag': int((first & a['pinit']).sum()),
         'tokens_on_paragraph_first_lines': int(a['ntok'][hdr].sum()),
         'tokens_on_folio_first_lines': int(a['ntok'][first].sum()),
         'header_line_share_by_quintile': [round(float(hdr[q == k].mean()), 4) for k in range(5)],
         'header_token_share_by_quintile': [round(float(a['ntok'][(q == k) & hdr].sum() / a['ntok'][q == k].sum()),
                                                  4) for k in range(5)],
         'other_header_line_share_by_quintile': [round(float((hdr & ~first)[q == k].mean()), 4) for k in range(5)]}
    return d


def line_classes(a):
    out = {}
    cls = {'folio first line': a['first'], 'other paragraph first lines': a['hdr'] & ~a['first'],
           'body lines': ~a['hdr']}
    for name, m in cls.items():
        nm, nt, rr = a['nmid'][m].sum(), a['ntok'][m].sum(), a['rare'][m].sum()
        out[name] = {'lines': int(m.sum()), 'tokens': int(nt), 'middle_tokens': int(nm),
                     'rare_share': float(rr / nm), 'rare_with_p_or_f_share_of_rare': float(a['rare_pf'][m].sum() / rr)
                     if rr else None,
                     'prep_mid_per_100_middle': float(100 * a['pm'][m].sum() / nm),
                     'prep_pfx_per_100_tokens': float(100 * a['pp'][m].sum() / nt),
                     'prep_mid_counts': {k: int(a[k][m].sum()) for k in PREP_MIDS}}
    return out


def write(name, obj):
    def _np(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(type(o))
    (RES / name).write_text(json.dumps(obj, indent=1, default=_np), encoding='utf-8')


# ============================================================================================== modes

def mode_check():
    ref = json.loads(LOCKED796.read_text(encoding='utf-8'))
    out, log = {}, []
    for arm in ARMS:
        a = arrays(load(arm))
        s0, _ = observed(a, 'S0')
        reg = ref['arms'][arm]['real']
        match = {k: abs(s0[k] - reg[KEY796[k]]) < 1e-9 for k in STATS}
        out[arm] = {'S0': s0, 'phase796': {k: reg[KEY796[k]] for k in STATS}, 'match': match,
                    'structure': structure(a)}
        log.append(f"{arm}: S0 reproduces PHASE_796 {match}; structure {out[arm]['structure']}")
        print(log[-1], flush=True)
        assert all(match.values()), 'S0 does not reproduce PHASE_796'
    write('check807.json', out)
    (RES / 'log_check807.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


def mode_power():
    out, log = {}, []
    for arm in ARMS:
        a = arrays(load(arm))
        out[arm] = {}
        for cfg in CONFIGS:
            m = mask_of(a, cfg)
            nd = null_draws(a, cfg, rng_for(arm, cfg), R)
            row = {'lines': int(m.sum()), 'middle_tokens': int(a['nmid'][m].sum()),
                   'rare_tokens': int(a['rare'][m].sum()), 'prep_mid_tokens': int(a['pm'][m].sum()),
                   'prep_pfx_tokens': int(a['pp'][m].sum())}
            for j, st in enumerate(STATS):
                row[st] = {'null_sd': float(nd[:, j].std()), 'mde80': mde80(nd[:, j], SIDE[st])}
                if cfg != 'SN':
                    row[st]['null_mean'] = float(nd[:, j].mean())
                if st in REF:
                    row[st]['powered_for_ref'] = row[st]['mde80'] <= REF[st]
            out[arm][cfg] = row
            line = (f"{arm} {cfg}: lines {row['lines']}, MIDDLE tokens {row['middle_tokens']}, RARE {row['rare_tokens']}"
                    f", prep MIDDLE {row['prep_mid_tokens']}, prep PREFIX {row['prep_pfx_tokens']} | " +
                    ' | '.join(f"{st} mde80 {row[st]['mde80']:.4f}" + (f" (ref {REF[st]}, "
                               f"{'powered' if row[st]['powered_for_ref'] else 'below power'})" if st in REF else '')
                               for st in STATS))
            log.append(line)
            print(line, flush=True)
    write('power807.json', out)
    (RES / 'log_power807.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


def mode_locked():
    t0 = time.time()
    out, log = {'R': R, 'seed': SEED, 'arms': {}}, []
    for arm in ARMS:
        a = arrays(load(arm))
        rows = {}
        quint = {}
        for cfg in CONFIGS:
            obs, rq = observed(a, cfg)
            quint[cfg] = [round(float(x), 4) for x in rq]
            nd = null_draws(a, cfg, rng_for(arm, cfg), R)
            rows[cfg] = {}
            for j, st in enumerate(STATS):
                null = nd[:, j]
                p = p_emp(obs[st], null, SIDE[st])
                rows[cfg][st] = {'observed': obs[st], 'null_mean': float(null.mean()), 'null_sd': float(null.std()),
                                 'early': float(null.mean() - obs[st]), 'p': p, 'label': label(p),
                                 'mde80': mde80(null, SIDE[st])}
            line = f"{arm} {cfg}: " + ' | '.join(
                f"{st} {rows[cfg][st]['observed']:+.4f} (null {rows[cfg][st]['null_mean']:+.4f}, early "
                f"{rows[cfg][st]['early']:+.4f}, p {rows[cfg][st]['p']:.4f} {rows[cfg][st]['label']}, mde80 "
                f"{rows[cfg][st]['mde80']:.4f})" for st in STATS) + f" | RARE share by quintile {quint[cfg]}"
            log.append(line)
            print(line, flush=True)
            out['arms'][arm] = {'rows': rows, 'quintile_rare_share': quint}
            write('hdr807.json', out)
        out['arms'][arm]['calls'] = {cfg: {st: call(rows[cfg][st], st) for st in REF} for cfg in ('S1', 'S2', 'SN')}
        # descriptive decomposition of S0's early shift: the part header placement predicts (SN null mean minus the
        # plain null mean) and the rest (observed minus SN null mean)
        out['arms'][arm]['decomposition'] = {st: {
            'S0_early': rows['S0'][st]['early'],
            'predicted_by_header_placement': rows['S0'][st]['null_mean'] - rows['SN'][st]['null_mean'],
            'beyond_header_placement': rows['SN'][st]['early']} for st in REF}
        log.append(f"{arm} decomposition: {json.dumps(out['arms'][arm]['decomposition'])}")
        out['arms'][arm]['verdicts'] = verdicts(rows)
        out['arms'][arm]['structure'] = structure(a)
        out['arms'][arm]['line_classes'] = line_classes(a)
        log.append(f"{arm} verdicts: {json.dumps(out['arms'][arm]['verdicts'])}")
        log.append(f"{arm} line classes: {json.dumps(out['arms'][arm]['line_classes'])}")
        log.append(f"{arm} structure: {json.dumps(out['arms'][arm]['structure'])}")
        print('\n'.join(log[-4:]), flush=True)
        write('hdr807.json', out)
    out['decides'] = 'registered'
    out['runtime_s'] = round(time.time() - t0, 1)
    log.append(f"decides: registered arm. runtime {out['runtime_s']}s")
    write('hdr807.json', out)
    (RES / 'log_hdr807.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    print(log[-1], flush=True)


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--check', action='store_true')
    g.add_argument('--power', action='store_true')
    g.add_argument('--locked', action='store_true')
    args = ap.parse_args()
    idle()
    RES.mkdir(exist_ok=True)
    if args.check:
        mode_check()
    elif args.power:
        mode_power()
    else:
        mode_locked()


if __name__ == '__main__':
    main()
