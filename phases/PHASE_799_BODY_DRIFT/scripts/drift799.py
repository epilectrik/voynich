# -*- coding: utf-8 -*-
"""PHASE_799 v2: does line composition drift through Currier B paragraph bodies, and where does the drift live?

Usage (one parser per process; set_parser patches library modules):
  python drift799.py --check --arm current|registered   structure counts, no statistics
  python drift799.py --compare                          compare the two --check dumps (terminal status by token)
  python drift799.py --dry                              one surrogate run (machinery only)
  python drift799.py --calib                            pre-lock calibration on surrogates: plant worlds and length-only
  python drift799.py --locked --arm current|registered  locked run

See PRE_REGISTRATION.md (v2) for the tests and rules. Summary:
  P   within-paragraph partial correlation of feature and body position, given len and 1/len (centred within
      paragraph); nulls: EXCH (line order permuted within paragraph) and REV (each paragraph's order reversed with
      probability 1/2, keeps serial structure). Arms: full, interior (PI: first and last body line dropped), line-edge
      trimmed (shares on tokens 2..n-1, lines with >= 3 tokens).
  F   folio position of paragraph means (partial on mean len and mean 1/len, centred within folio); nulls: EXCH (whole
      paragraphs permuted within folio) and REV (folio's paragraph order reversed with probability 1/2).
      Sensitivities: without each folio's first paragraph; with nbody as covariate; means without the last body line.
  R   per-line slopes on one paragraph set (>= 3 body lines, folios with >= 2 such): beta_w within paragraphs, beta_b
      across paragraph means against mean folio line index with (nbody-1)/2 as covariate; folio bootstrap; labels
      issued only if the plant calibration allows them.
"""
import contextlib
import importlib.util
import io
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
PH = Path(__file__).resolve().parents[1]
OUT = PH / 'results'
R_PERM, B_BOOT = 20000, 2000
MIN_BODY_P, MIN_BODY_F, MIN_BODY_R = 4, 2, 3
ALPHA = 0.05 / 8
FEATURES = ('term', 'qo', 'chsh', 'len')
SHARES = ('term', 'qo', 'chsh')
REF = {'term': 0.08, 'qo': 0.16, 'chsh': 0.10, 'len': 0.107}   # P reference (len: PI reference, C2111 w/o last line)
LEN_MERGE = 16
PLANT_TARGET = 0.10
CAL_DRAWS, CAL_R, CAL_B, LEN_DRAWS = 100, 1000, 200, 200
ATTR_MAX_FALSE = 0.10


# ================================================================================================ loading
def load_o796():
    p = ROOT / 'phases' / 'PHASE_796_GRADIENT_ORDER_RETEST' / 'scripts' / 'order796.py'
    spec = importlib.util.spec_from_file_location('p799_o796', p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['p799_o796'] = mod
    spec.loader.exec_module(mod)
    return mod


def feats_of(recs, o, cA, cB, ich, ish):
    f = o.line_feat(recs, cA, cB)
    n = f['n_toks']
    return (f['terminal_frac'], f['qo_frac'], (f['pfx'][ich] + f['pfx'][ish]) / n, float(n))


def load(parser, dump_terms=False):
    o = load_o796()
    cA, cB = o.centroids(parser)
    o.set_parser(parser)
    with contextlib.redirect_stdout(io.StringIO()):
        spread = o.gd.build_folio_spread()
    folios, tokens = o.load_folios('numeric')
    ich, ish = o.PFX_IDX['ch'], o.PFX_IDX['sh']
    section, file_order = {}, defaultdict(list)
    for t in o.gd.Transcript().currier_b():
        section.setdefault(t.folio, t.section)
        if t.line not in file_order[t.folio]:
            file_order[t.folio].append(t.line)
    out, terms = [], []
    for folio, plist in folios.items():
        paras = []
        for para in plist:
            recs = [[o.tok_rec(t, spread) for t in lt] for ln, lt in para]
            body = [feats_of(r, o, cA, cB, ich, ish) for r in recs[1:]]
            trim = [feats_of(r[1:-1], o, cA, cB, ich, ish) if len(r) >= 3 else (np.nan,) * 4 for r in recs[1:]]
            if dump_terms:
                for (ln, lt), r in zip(para, recs):
                    terms += [[folio, ln, i, int(x[0] == 0)] for i, x in enumerate(r)]
            paras.append({'n_lines': len(para), 'lines': [ln for ln, lt in para],
                          'body': {f: np.array([b[k] for b in body], float) for k, f in enumerate(FEATURES)},
                          'trim': {f: np.array([b[k] for b in trim], float) for k, f in enumerate(FEATURES)}})
        out.append({'folio': folio, 'section': section.get(folio, '?'), 'paras': paras,
                    'file_order': file_order[folio]})
    return out, len(tokens), terms


# ================================================================================================ views
def view(folios, kind):
    """'full': body; 'trim': line-edge-trimmed shares (lines with < 3 tokens dropped); 'nolast': last body line
    dropped from each paragraph's body (positions in the folio keep their n_lines)."""
    out = []
    for fo in folios:
        paras = []
        for p in fo['paras']:
            if kind == 'full':
                b = p['body']
            elif kind == 'trim':
                keep = ~np.isnan(p['trim']['len'])
                b = {f: v[keep] for f, v in p['trim'].items()}
            elif kind == 'nolast':
                b = {f: v[:-1] for f, v in p['body'].items()}
            paras.append({'n_lines': p['n_lines'], 'body': b})
        out.append({'folio': fo['folio'], 'section': fo['section'], 'paras': paras})
    return out


# ================================================================================================ helpers
def centre(x, gid, ng):
    s = np.bincount(gid, weights=x, minlength=ng)
    c = np.bincount(gid, minlength=ng)
    return x - (s / np.maximum(c, 1))[gid]


def ranks_within(keys, gid):
    order = np.lexsort((keys, gid))
    g = gid[order]
    first = np.r_[0, np.flatnonzero(np.diff(g)) + 1]
    sizes = np.diff(np.r_[first, len(g)])
    rk = np.arange(len(g)) - np.repeat(first, sizes)
    out = np.empty(len(g), float)
    out[order] = rk / np.repeat(np.maximum(sizes - 1, 1), sizes)
    return out


def resid(x, Z):
    if Z is None:
        return x
    return x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]


def pr(a_res, b, Z):
    b = resid(b, Z)
    den = np.sqrt((a_res @ a_res) * (b @ b))
    return float(a_res @ b / den) if den > 0 else 0.0


def p_two(obs, null):
    R = len(null)
    return min(1.0, 2 * min((1 + int((null >= obs).sum())) / (1 + R), (1 + int((null <= obs).sum())) / (1 + R)))


def mde(null):
    from scipy.stats import norm
    return float((norm.ppf(1 - ALPHA / 2) + 0.8416) * null.std())


def lab(p):
    return 'EXCEEDS' if p <= ALPHA else ('WITHIN' if p > 0.05 else 'MARGINAL')


# ================================================================================================ P
def build_P(folios, interior):
    ys = {f: [] for f in FEATURES}
    gid, n = [], 0
    for fo in folios:
        for p in fo['paras']:
            nb = len(p['body']['len'])
            if nb < MIN_BODY_P:
                continue
            sl = slice(1, nb - 1) if interior else slice(0, nb)
            for f in FEATURES:
                ys[f].append(p['body'][f][sl])
            gid += [n] * len(p['body']['len'][sl])
            n += 1
    return {f: np.concatenate(v) for f, v in ys.items()}, np.array(gid), n


def test_P(folios, interior, rng, R, nulls=('EXCH', 'REV')):
    ys, gid, ng = build_P(folios, interior)
    nl = len(gid)
    Z = np.c_[centre(ys['len'], gid, ng), centre(1.0 / ys['len'], gid, ng)]
    yres = {f: resid(centre(ys[f], gid, ng), None if f == 'len' else Z) for f in FEATURES}
    Zf = {f: None if f == 'len' else Z for f in FEATURES}
    pos0 = ranks_within(np.arange(nl, dtype=float), gid)
    obs = {f: pr(yres[f], centre(pos0, gid, ng), Zf[f]) for f in FEATURES}
    res = {'n_paragraphs': int(ng), 'n_lines': int(nl)}
    nd = {}
    for nul in nulls:
        nd[nul] = {f: np.empty(R) for f in FEATURES}
        for r in range(R):
            if nul == 'EXCH':
                pp = ranks_within(rng.random(nl), gid)
            else:
                flip = rng.random(ng) < 0.5
                pp = np.where(flip[gid], 1.0 - pos0, pos0)
            pc = centre(pp, gid, ng)
            for f in FEATURES:
                nd[nul][f][r] = pr(yres[f], pc, Zf[f])
    for f in FEATURES:
        d = {'obs': obs[f]}
        for nul in nulls:
            d[f'p_{nul}'] = p_two(obs[f], nd[nul][f])
            d[f'null_sd_{nul}'] = float(nd[nul][f].std())
            d[f'mde80_{nul}'] = mde(nd[nul][f])
        d['label'] = combine(d, nulls)
        res[f] = d
    return res


def combine(d, nulls):
    ps = [d[f'p_{n}'] for n in nulls]
    if all(p <= ALPHA for p in ps):
        return 'EXCEEDS'
    if d[f'p_{nulls[0]}'] > 0.05:
        return 'WITHIN'
    return 'MARGINAL'


# ================================================================================================ F
def build_F(folios, drop_first=False):
    out = []
    for fo in folios:
        blocks = [p['n_lines'] for p in fo['paras']]
        qual = [i for i, p in enumerate(fo['paras']) if len(p['body']['len']) >= MIN_BODY_F]
        if drop_first:
            qual = [i for i in qual if i != 0]
        if len(qual) < 2:
            continue
        out.append({'blocks': np.array(blocks), 'qual': np.array(qual),
                    'means': {f: np.array([fo['paras'][i]['body'][f].mean() for i in qual]) for f in FEATURES},
                    'inv': np.array([(1.0 / fo['paras'][i]['body']['len']).mean() for i in qual]),
                    'nbody': np.array([len(fo['paras'][i]['body']['len']) for i in qual], float),
                    'N': int(sum(blocks)), 'section': fo['section']})
    return out


def q_positions(fo, order):
    b = fo['blocks'][order]
    starts = np.r_[0, np.cumsum(b)[:-1]]
    start_of = np.empty(len(b), int)
    start_of[order] = starts
    s = start_of[fo['qual']]
    return (s + 1 + (fo['nbody'] - 1) / 2) / max(fo['N'] - 1, 1)


def f_prepare(F, nbody_cov):
    gid = np.concatenate([np.full(len(fo['qual']), i) for i, fo in enumerate(F)])
    ng = len(F)
    cols = [centre(np.concatenate([fo['means']['len'] for fo in F]), gid, ng),
            centre(np.concatenate([fo['inv'] for fo in F]), gid, ng)]
    if nbody_cov:
        cols.append(centre(np.concatenate([fo['nbody'] for fo in F]), gid, ng))
    Z = np.c_[tuple(cols)]
    Zlen = np.c_[cols[2]] if nbody_cov else None
    yres = {f: resid(centre(np.concatenate([fo['means'][f] for fo in F]), gid, ng),
                     Z if f != 'len' else Zlen) for f in FEATURES}
    return gid, ng, Z, Zlen, yres


def test_F(folios, rng, R, nulls=('EXCH', 'REV'), drop_first=False, nbody_cov=False):
    F = build_F(folios, drop_first)
    gid, ng, Z, Zlen, yres = f_prepare(F, nbody_cov)
    Zf = {f: (Z if f != 'len' else Zlen) for f in FEATURES}

    def stat(orders):
        qc = centre(np.concatenate([q_positions(fo, o) for fo, o in zip(F, orders)]), gid, ng)
        return {f: pr(yres[f], qc, Zf[f]) for f in FEATURES}

    ident = [np.arange(len(fo['blocks'])) for fo in F]
    obs = stat(ident)
    res = {'n_folios': len(F), 'n_paragraphs': int(sum(len(fo['qual']) for fo in F))}
    nd = {}
    for nul in nulls:
        nd[nul] = {f: np.empty(R) for f in FEATURES}
        for r in range(R):
            if nul == 'EXCH':
                orders = [rng.permutation(len(fo['blocks'])) for fo in F]
            else:
                orders = [o[::-1] if rng.random() < 0.5 else o for o in ident]
            s = stat(orders)
            for f in FEATURES:
                nd[nul][f][r] = s[f]
    for f in FEATURES:
        d = {'obs': obs[f]}
        for nul in nulls:
            d[f'p_{nul}'] = p_two(obs[f], nd[nul][f])
            d[f'null_sd_{nul}'] = float(nd[nul][f].std())
            d[f'mde80_{nul}'] = mde(nd[nul][f])
        d['label'] = combine(d, nulls)
        res[f] = d
    return res


# ================================================================================================ R
def r_rows(folios, drop_last=False):
    """Per folio: list of paragraphs (>= 3 body lines) with body arrays and folio line offsets."""
    out = []
    for fo in folios:
        start, ps = 0, []
        for p in fo['paras']:
            nb = len(p['body']['len'])
            if nb >= MIN_BODY_R:
                b = {f: (v[:-1] if drop_last else v) for f, v in p['body'].items()}
                ps.append({'body': b, 'start': start, 'nbody': nb})
            start += p['n_lines']
        if len(ps) >= 2:
            out.append({'paras': ps, 'section': fo['section']})
    return out


def slopes(RR, idx):
    out = {}
    for f in FEATURES:
        yw, xw, Zw, gw, yb, xb, Zb, gb = [], [], [], [], [], [], [], []
        g = 0
        for k, i in enumerate(idx):
            for p in RR[i]['paras']:
                b = p['body']
                n = len(b['len'])
                yw.append(b[f]); xw.append(np.arange(n, dtype=float))
                Zw.append(np.c_[b['len'], 1.0 / b['len']]); gw += [g] * n
                g += 1
                yb.append(b[f].mean())
                xb.append(p['start'] + 1 + (n - 1) / 2)
                Zb.append([b['len'].mean(), (1.0 / b['len']).mean(), (p['nbody'] - 1) / 2])
                gb.append(k)
        gw, gb = np.array(gw), np.array(gb)
        _, gb = np.unique(gb, return_inverse=True)
        nw, nbb = gw.max() + 1, gb.max() + 1
        y = centre(np.concatenate(yw), gw, nw)
        x = centre(np.concatenate(xw), gw, nw)
        Zw_ = np.vstack(Zw)
        Zc = np.c_[centre(Zw_[:, 0], gw, nw), centre(Zw_[:, 1], gw, nw)]
        A = np.c_[x] if f == 'len' else np.c_[x, Zc]
        bw = float(np.linalg.lstsq(A, y, rcond=None)[0][0])
        Zb_ = np.array(Zb)
        yb_, xb_ = centre(np.array(yb), gb, nbb), centre(np.array(xb), gb, nbb)
        Zbc = np.c_[tuple(centre(Zb_[:, j], gb, nbb) for j in range(3))]
        A = np.c_[xb_, Zbc[:, 2]] if f == 'len' else np.c_[xb_, Zbc]
        coef = np.linalg.lstsq(A, yb_, rcond=None)[0]
        out[f] = {'w': bw, 'b': float(coef[0]), 'nbody_coef': float(coef[-1])}
    return out


def test_R(folios, rng, B, drop_last=False):
    RR = r_rows(folios, drop_last)
    n = len(RR)
    obs = slopes(RR, range(n))
    boot = {f: {k: np.empty(B) for k in ('w', 'b', 'nbody_coef')} for f in FEATURES}
    for r in range(B):
        s = slopes(RR, rng.integers(0, n, n))
        for f in FEATURES:
            for k in ('w', 'b', 'nbody_coef'):
                boot[f][k][r] = s[f][k]
    ci = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
    excl = lambda c: c[0] > 0 or c[1] < 0
    res = {'n_folios': n, 'n_paragraphs': int(sum(len(x['paras']) for x in RR))}
    for f in FEATURES:
        w, b = boot[f]['w'], boot[f]['b']
        cw, cb, cd = ci(w), ci(b), ci(w - b)
        sig_w = excl(cw)
        eq = cd[0] >= -0.5 * abs(obs[f]['w']) and cd[1] <= 0.5 * abs(obs[f]['w'])
        if sig_w and excl(cd) and (not excl(cb) or np.sign(obs[f]['b']) != np.sign(obs[f]['w'])):
            label = 'BETWEEN-PARAGRAPH SLOPE BELOW WITHIN (RESET OR PARTIAL)'
        elif sig_w and excl(cb) and np.sign(obs[f]['b']) == np.sign(obs[f]['w']) and eq:
            label = 'CONTINUOUS ACROSS PARAGRAPHS'
        else:
            label = 'UNRESOLVED'
        res[f] = {'beta_w': obs[f]['w'], 'beta_b': obs[f]['b'], 'nbody_coef': obs[f]['nbody_coef'],
                  'ci_w': cw, 'ci_b': cb, 'ci_diff': cd, 'ci_nbody_coef': ci(boot[f]['nbody_coef']),
                  'label': label}
    # per-section point estimates (descriptive)
    secs = defaultdict(list)
    for i, x in enumerate(RR):
        secs[x['section']].append(i)
    res['by_section'] = {s: {'n_folios': len(ix), **{f: v for f, v in slopes(RR, ix).items()}}
                         for s, ix in secs.items() if len(ix) >= 3}
    return res


# ================================================================================================ run
def surrogate(folios, rng):
    out = []
    for fo in folios:
        paras = []
        for i in rng.permutation(len(fo['paras'])):
            p = fo['paras'][i]
            perm = rng.permutation(len(p['body']['len']))
            paras.append({'n_lines': p['n_lines'], 'body': {f: v[perm] for f, v in p['body'].items()},
                          'trim': {f: v[perm] for f, v in p['trim'].items()}})
        out.append({'folio': fo['folio'], 'section': fo['section'], 'paras': paras})
    return out


def run_main(folios, ss, R, B):
    g = [np.random.default_rng(s) for s in ss.spawn(12)]
    full, trim, nolast = view(folios, 'full'), view(folios, 'trim'), view(folios, 'nolast')
    res = {'P': test_P(full, False, g[0], R), 'PI': test_P(full, True, g[1], R),
           'P_trim': test_P(trim, False, g[2], R), 'F': test_F(full, g[3], R),
           'F_trim': test_F(trim, g[4], R), 'F_nolast': test_F(nolast, g[5], R),
           'F_nofirst': test_F(full, g[6], R, drop_first=True), 'F_nbody': test_F(full, g[7], R, nbody_cov=True),
           'R': test_R(full, g[8], B), 'R_nolast': test_R(full, g[9], B, drop_last=True)}
    return res


def verdicts(res, calib):
    out = {}
    issuable = calib['issuable_labels'] if calib else {}
    k_att = calib['K_ATT'] if calib else {}
    len_ok = calib['length_control_pass'] if calib else {}
    for f in FEATURES:
        Pt = res['PI'] if f == 'len' else res['P']          # len decided on PI (paragraph ends mid-line)
        Ft = res['F_nolast'] if f == 'len' else res['F']
        lp, lf = Pt[f]['label'], Ft[f]['label']
        if lp == 'EXCEEDS' or lf == 'EXCEEDS':
            det = 'DRIFT DETECTED'
        elif lp == 'WITHIN' and lf == 'WITHIN':
            det = 'NO DRIFT DETECTED' + (' (below power for the reference)'
                                         if Pt[f]['mde80_EXCH'] > REF[f] else '')
        else:
            det = 'UNRESOLVED'
        att = None
        if det == 'DRIFT DETECTED':
            Rt = res['R_nolast'] if f == 'len' else res['R']
            L = Rt[f]['label']
            att = L if (L != 'UNRESOLVED' and issuable.get(f, {}).get(L, False)) else 'ATTRIBUTION UNRESOLVED'
        quals = []
        if f != 'len' and res['P'][f]['label'] == 'EXCEEDS':
            pi = res['PI'][f]
            same = np.sign(pi['obs']) == np.sign(res['P'][f]['obs'])
            if pi['label'] == 'EXCEEDS' and same:
                quals.append('SURVIVES WITHOUT FIRST AND LAST BODY LINES')
            elif pi['label'] == 'WITHIN' and pi['mde80_EXCH'] <= k_att.get(f, 1.0) * abs(res['P'][f]['obs']):
                quals.append('CARRIED BY FIRST/LAST BODY LINES')
            else:
                quals.append('INTERIOR UNRESOLVED')
            tr = res['P_trim'][f]
            if tr['label'] == 'EXCEEDS' and np.sign(tr['obs']) == np.sign(res['P'][f]['obs']):
                quals.append('SURVIVES LINE-EDGE TRIM')
            elif tr['label'] == 'WITHIN' and tr['mde80_EXCH'] <= abs(res['P'][f]['obs']):
                quals.append('CARRIED BY LINE-EDGE TOKENS')
            else:
                quals.append('LINE-EDGE UNRESOLVED')
            if not len_ok.get(f, False):
                quals.append('LENGTH CONTROL NOT CERTIFIED (no "beyond length")')
        out[f] = {'detection': det, 'P_label': lp, 'F_label': lf, 'attribution': att, 'qualifiers': quals,
                  'direction_P': 'falls' if Pt[f]['obs'] < 0 else 'rises',
                  'direction_F': 'falls' if Ft[f]['obs'] < 0 else 'rises'}
    return out


# ================================================================================================ calibration
def plant(folios, world, beta):
    out = []
    for fo in folios:
        start, paras = 0, []
        for p in fo['paras']:
            nb = len(p['body']['len'])
            idx = np.arange(nb, dtype=float)
            if world == 'null':
                add = np.zeros(nb)
            elif world == 'continuous':
                add = start + 1 + idx
            elif world == 'start':
                add = idx
            else:
                add = idx - (nb - 1) / 2
            body = {f: (v + beta[f] * add if f in beta else v) for f, v in p['body'].items()}
            paras.append({'n_lines': p['n_lines'], 'body': body, 'trim': p['trim']})
            start += p['n_lines']
        out.append({'folio': fo['folio'], 'section': fo['section'], 'paras': paras})
    return out


def p_obs_only(folios, interior=False):
    ys, gid, ng = build_P(folios, interior)
    Z = np.c_[centre(ys['len'], gid, ng), centre(1.0 / ys['len'], gid, ng)]
    pos = centre(ranks_within(np.arange(len(gid), dtype=float), gid), gid, ng)
    return {f: pr(resid(centre(ys[f], gid, ng), None if f == 'len' else Z), pos, None if f == 'len' else Z)
            for f in FEATURES}


def find_beta(base_draws):
    """beta per feature such that mean P (start world; within-paragraph slope is the same in every world) ~ 0.10 in
    magnitude, negative direction (falls)."""
    beta = {}
    for f in FEATURES:
        grid = np.array([0, 1, 2, 4, 8]) * {'term': 0.004, 'qo': 0.004, 'chsh': 0.004, 'len': 0.08}[f]
        vals = []
        for bta in grid:
            vals.append(np.mean([p_obs_only(plant(b, 'start', {f: -bta}))[f] for b in base_draws]))
        vals = np.array(vals)
        target = -PLANT_TARGET
        k = np.searchsorted(-vals, -target)
        k = min(max(k, 1), len(grid) - 1)
        b0, b1, v0, v1 = grid[k - 1], grid[k], vals[k - 1], vals[k]
        beta[f] = -(b0 + (target - v0) * (b1 - b0) / (v1 - v0)) if v1 != v0 else -grid[-1]
    return beta


def calib_draw(args):
    folios, seed, world, beta = args
    rng = np.random.default_rng(seed)
    g = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(6)]
    base = surrogate(folios, rng)
    w = plant(base, world, beta)
    full, nolast = view(w, 'full'), view(w, 'nolast')
    P = test_P(full, False, g[0], CAL_R)
    F = test_F(full, g[1], CAL_R)
    Rr = test_R(full, g[2], CAL_B)
    Rn = test_R(full, g[3], CAL_B, drop_last=True)
    pobs, piobs = p_obs_only(full), p_obs_only(full, interior=True)
    return {'world': world, 'P': {f: (P[f]['label'], P[f]['obs']) for f in FEATURES},
            'F': {f: (F[f]['label'], F[f]['obs']) for f in FEATURES},
            'R': {f: Rr[f]['label'] for f in FEATURES}, 'R_nolast': {f: Rn[f]['label'] for f in FEATURES},
            'PI_over_P': {f: (piobs[f] / pobs[f] if pobs[f] else np.nan) for f in FEATURES}}


def length_only_draw(args):
    folios, seed = args
    rng = np.random.default_rng(seed)
    pool = defaultdict(list)
    for fo in folios:
        for p in fo['paras']:
            for i in range(len(p['body']['len'])):
                L = int(min(p['body']['len'][i], LEN_MERGE))
                pool[L].append(tuple(p['body'][f][i] for f in SHARES))
    out = []
    for fo in folios:
        paras = []
        for p in fo['paras']:
            body = {f: v.copy() for f, v in p['body'].items()}
            for i in range(len(body['len'])):
                L = int(min(body['len'][i], LEN_MERGE))
                d = pool[L][rng.integers(len(pool[L]))]
                for k, f in enumerate(SHARES):
                    body[f][i] = d[k]
            paras.append({'n_lines': p['n_lines'], 'body': body, 'trim': p['trim']})
        out.append({'folio': fo['folio'], 'section': fo['section'], 'paras': paras})
    g = [np.random.default_rng(s) for s in np.random.SeedSequence(seed + 1).spawn(3)]
    P = test_P(out, False, g[0], CAL_R, nulls=('EXCH',))
    PI = test_P(out, True, g[1], CAL_R, nulls=('EXCH',))
    F = test_F(out, g[2], CAL_R, nulls=('EXCH',))
    z = lambda T, f: T[f]['obs'] / T[f]['null_sd_EXCH']
    return {t: {f: (z(T, f), T[f]['p_EXCH']) for f in SHARES} for t, T in (('P', P), ('PI', PI), ('F', F))}


def _idle_init():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def calibrate(folios):
    from multiprocessing import Pool
    base_draws = [surrogate(folios, np.random.default_rng(7000 + i)) for i in range(5)]
    beta = find_beta(base_draws)
    print('beta', beta, flush=True)
    jobs = [(folios, 71000 + 1000 * wi + d, world, beta)
            for wi, world in enumerate(('null', 'continuous', 'start', 'centre')) for d in range(CAL_DRAWS)]
    ljobs = [(folios, 81000 + d) for d in range(LEN_DRAWS)]
    with Pool(3, initializer=_idle_init) as pool:
        draws = pool.map(calib_draw, jobs, chunksize=4)
        ldraws = pool.map(length_only_draw, ljobs, chunksize=4)
    # confusion matrices
    conf = {}
    for key in ('R', 'R_nolast'):
        conf[key] = {f: {w: dict(Counter(d[key][f] for d in draws if d['world'] == w))
                         for w in ('null', 'continuous', 'start', 'centre')} for f in FEATURES}
    intended = {'BETWEEN-PARAGRAPH SLOPE BELOW WITHIN (RESET OR PARTIAL)': ('start', 'centre'),
                'CONTINUOUS ACROSS PARAGRAPHS': ('continuous',)}
    issuable = {}
    for f in FEATURES:
        key = 'R_nolast' if f == 'len' else 'R'
        issuable[f] = {}
        for L, own in intended.items():
            ok = all(conf[key][f][w].get(L, 0) / CAL_DRAWS <= ATTR_MAX_FALSE
                     for w in ('null', 'continuous', 'start', 'centre') if w not in own)
            issuable[f][L] = bool(ok)
    k_att = {f: float(np.nanmean([d['PI_over_P'][f] for d in draws if d['world'] == 'start'])) for f in FEATURES}
    detect = {f: {w: float(np.mean([d['P'][f][0] == 'EXCEEDS' or d['F'][f][0] == 'EXCEEDS'
                                     for d in draws if d['world'] == w]))
                  for w in ('null', 'continuous', 'start', 'centre')} for f in FEATURES}
    p_mean = {f: {w: float(np.mean([d['P'][f][1] for d in draws if d['world'] == w]))
                  for w in ('null', 'continuous', 'start', 'centre')} for f in FEATURES}
    f_mean = {f: {w: float(np.mean([d['F'][f][1] for d in draws if d['world'] == w]))
                  for w in ('null', 'continuous', 'start', 'centre')} for f in FEATURES}
    lc = {}
    for f in SHARES:
        lc[f] = {}
        for t in ('P', 'PI', 'F'):
            zs = np.array([d[t][f][0] for d in ldraws])
            ps = np.array([d[t][f][1] for d in ldraws])
            lc[f][t] = {'mean_z': float(zs.mean()), 'reject_rate_05': float((ps <= 0.05).mean())}
        lc[f]['pass'] = all(abs(lc[f][t]['mean_z']) <= 0.5 and lc[f][t]['reject_rate_05'] <= 0.10
                            for t in ('P', 'PI', 'F'))
    return {'beta': beta, 'confusion': conf, 'issuable_labels': issuable, 'K_ATT': k_att,
            'detection_rate': detect, 'P_mean': p_mean, 'F_mean': f_mean, 'length_only': lc,
            'length_control_pass': {f: lc[f]['pass'] for f in SHARES}, 'draws_per_world': CAL_DRAWS,
            'R': CAL_R, 'B': CAL_B}


# ================================================================================================ main
def structure(folios, ntok):
    fullv = view(folios, 'full')
    Pset = [(fo['section'], len(p['body']['len'])) for fo in folios for p in fo['paras']
            if len(p['body']['len']) >= MIN_BODY_P]
    F = build_F(fullv)
    RR = r_rows(fullv)
    nb, qq = [], []
    for fo in F:
        q = q_positions(fo, np.arange(len(fo['blocks'])))
        nb += list(fo['nbody'] - fo['nbody'].mean())
        qq += list(q - q.mean())
    lettered = sum(1 for fo in folios for p in fo['paras'] for ln in p['lines'][1:] if not ln.isdigit())
    differ = [fo['folio'] for fo in folios
              if [ln for p in fo['paras'] for ln in p['lines']] != [ln for ln in fo['file_order']
                                                                     if any(ln in p['lines'] for p in fo['paras'])]]
    trim_drop = sum(int(np.isnan(p['trim']['len']).sum()) for fo in folios for p in fo['paras'])
    return {'tokens': ntok, 'folios': len(folios), 'paragraphs_all': sum(len(fo['paras']) for fo in folios),
            'P_paragraphs': len(Pset), 'P_body_lines': int(sum(n for s, n in Pset)),
            'P_by_section': dict(Counter(s for s, n in Pset)),
            'F_folios': len(F), 'F_paragraphs': int(sum(len(fo['qual']) for fo in F)),
            'F_by_section_paragraphs': dict(Counter(fo['section'] for fo in F for _ in fo['qual'])),
            'R_folios': len(RR), 'R_paragraphs': int(sum(len(x['paras']) for x in RR)),
            'R_by_section_paragraphs': dict(Counter(x['section'] for x in RR for _ in x['paras'])),
            'corr_nbody_folio_position_within_folio': float(np.corrcoef(nb, qq)[0, 1]),
            'lettered_body_lines': lettered, 'folios_numeric_order_differs_from_file_order': differ,
            'body_lines_dropped_in_trim_arm': trim_drop}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else '--check'
    OUT.mkdir(parents=True, exist_ok=True)
    arm = sys.argv[sys.argv.index('--arm') + 1] if '--arm' in sys.argv else 'current'
    if mode == '--check':
        fol, ntok, terms = load(arm, dump_terms=True)
        s = structure(fol, ntok)
        (OUT / f'check799_{arm}.json').write_text(json.dumps(s, indent=1), encoding='utf-8')
        (OUT / f'terms799_{arm}.json').write_text(json.dumps(terms), encoding='utf-8')
        print(arm, json.dumps(s, indent=1), flush=True)
        return
    if mode == '--compare':
        a = {tuple(x[:3]): x[3] for x in json.load(open(OUT / 'terms799_current.json'))}
        b = {tuple(x[:3]): x[3] for x in json.load(open(OUT / 'terms799_registered.json'))}
        common = set(a) & set(b)
        diff = sum(1 for k in common if a[k] != b[k])
        r = {'tokens_compared': len(common), 'terminal_status_differs': diff,
             'share': diff / max(len(common), 1), 'only_current': len(set(a) - set(b)),
             'only_registered': len(set(b) - set(a))}
        (OUT / 'compare799.json').write_text(json.dumps(r, indent=1), encoding='utf-8')
        print(r)
        return
    if mode == '--dry':
        fol, _, _ = load('current')
        sur = surrogate(fol, np.random.default_rng(799))
        res = run_main(sur, np.random.SeedSequence(7990), 1000, 100)
        summ = {t: {f: res[t][f]['label'] for f in FEATURES} for t in res if t not in ('R', 'R_nolast')}
        summ['R'] = {f: res['R'][f]['label'] for f in FEATURES}
        summ['mde80_P'] = {f: round(res['P'][f]['mde80_EXCH'], 4) for f in FEATURES}
        summ['mde80_PI'] = {f: round(res['PI'][f]['mde80_EXCH'], 4) for f in FEATURES}
        summ['mde80_F'] = {f: round(res['F'][f]['mde80_EXCH'], 4) for f in FEATURES}
        (OUT / 'dryrun').mkdir(exist_ok=True)
        (OUT / 'dryrun' / 'dry799_summary.json').write_text(json.dumps(summ, indent=1), encoding='utf-8')
        print(json.dumps(summ, indent=1), flush=True)
        return
    if mode == '--calib':
        fol, _, _ = load('current')
        t0 = time.time()
        c = calibrate(fol)
        c['runtime_s'] = round(time.time() - t0, 1)
        (OUT / 'calib').mkdir(exist_ok=True)
        (OUT / 'calib' / 'calib799.json').write_text(json.dumps(c, indent=1), encoding='utf-8')
        print(json.dumps({k: c[k] for k in ('beta', 'issuable_labels', 'K_ATT', 'detection_rate',
                                             'length_control_pass')}, indent=1), flush=True)
        return
    if mode == '--locked':
        calib = json.load(open(OUT / 'calib' / 'calib799.json'))
        fol, ntok, _ = load(arm)
        t0 = time.time()
        res = run_main(fol, np.random.SeedSequence(79900 if arm == 'current' else 79901), R_PERM, B_BOOT)
        res['verdicts'] = verdicts(res, calib)
        res['arm'], res['n_tokens'], res['runtime_s'] = arm, ntok, round(time.time() - t0, 1)
        (OUT / 'locked').mkdir(exist_ok=True)
        (OUT / 'locked' / f'phase799_{arm}.json').write_text(json.dumps(res, indent=1, default=float),
                                                             encoding='utf-8')
        print(json.dumps(res['verdicts'], indent=1), flush=True)
        return
    raise SystemExit('unknown mode')


if __name__ == '__main__':
    main()
