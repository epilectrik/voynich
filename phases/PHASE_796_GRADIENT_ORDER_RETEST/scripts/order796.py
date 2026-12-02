"""PHASE_796 library (v2): C1259 (gradient decomposition by suffix mode) and C1260 (Mode B state tracking) re-tested
with the lines of each folio in numeric order, against exact permutation nulls.

The two original scripts (phases/GRADIENT_DECOMPOSITION/scripts) are imported, not run. Their loaders sort line ids
as text, so '10' comes before '2'. Every statistic is re-implemented here and checked against the original output in
text order under the registered parser (git 90ddca37; PHASE_795's stored copy). C965's own method (PREFIX-based
kernels; its own paragraph population; OLS-residual partial Spearman) is re-implemented from
phases/PARAGRAPH_STATE_COLLAPSE/scripts/07_kernel_diversity_collapse.py (not imported: it runs at import).

Nulls (all within one unit; nothing moves between paragraphs or folios except in F):
  P    the order of a paragraph's body lines is permuted; each line keeps its tokens and its mode label. The order of
       a folio's lines (T7 and the folio-level C932/C933 measures) and of C965's body lines is permuted the same way.
  PI   P on the interior body lines only (first and last body lines fixed), for the interior-only statistics.
  PS   P among lines of the same label: A among A slots, B among B slots, short (unlabelled) lines among their own
       slots. For C1260 this is a random order of each paragraph's B subsequence.
  N0   tokens shuffled among a paragraph's body lines, line lengths kept; labels, FL ends, PREFIX profiles recomputed.
  N1   PREFIX (and everything derived from it) permuted among the tokens of a paragraph body that carry the same
       suffix string; suffixes, labels and the token-level PREFIX-suffix pairing are kept exactly.
  F    C1260 only: B lines permuted among the B slots of all P4 paragraphs of the same folio.
  G    C1260 S2's own null (the second member of each pair shuffled across all pairs); registered form only.
"""
import os
for _v in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import sys, io, json, hashlib, contextlib, importlib.util, warnings
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

warnings.filterwarnings('ignore')
ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load(name, rel):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


m795 = _load('p796_m795', 'phases/PHASE_795_SUFFIX_MODES_NULL/scripts/modes795.py')
gd = _load('p796_gd', 'phases/GRADIENT_DECOMPOSITION/scripts/gradient_decomposition.py')     # C1259
mbt = _load('p796_mbt', 'phases/GRADIENT_DECOMPOSITION/scripts/mode_b_state_tracking.py')    # C1260

REG_LIB = ROOT / 'phases' / 'PHASE_795_SUFFIX_MODES_NULL' / 'scripts' / 'voynich_registered_90ddca37.py'
REG_LIB_SHA = '485deee7098cf04efe811ac579d68fb3dda1d66466c251849448a38d3d6079f0'
REG_RESULTS = ROOT / 'phases' / 'GRADIENT_DECOMPOSITION' / 'results'
C965_RESULTS = ROOT / 'phases' / 'PARAGRAPH_STATE_COLLAPSE' / 'results' / '07_kernel_diversity_collapse.json'

TERM, CONN, ITER = gd.TERMINAL_SUFFIXES, gd.CONNECTOR_SUFFIXES, gd.ITERATE_SUFFIXES
EFAM, PREP = gd.E_FAMILY_SUFFIXES, gd.PREP_MIDDLES
PFX_FAMS = ('qo', 'da', 'ot', 'ch', 'sh', 'ol', 'ok', 'ct', 'other', 'none')
PFX_IDX = {f: i for i, f in enumerate(PFX_FAMS)}
RARITY = {'UNIQUE': 1, 'RARE': 2, 'COMMON': 3, 'UNIVERSAL': 4}
ENERGY = ('e_frac', 'ke_ratio', 'qo_frac', 'k_frac')
SEQ_VARS = ENERGY + ('terminal_frac', 'bare_frac', 'mean_fl')
ORD_VARS = ENERGY + ('terminal_frac', 'bare_frac', 'mean_fl', 'n_toks')
MIN_BODY = {'P8': 8, 'P6': 6, 'P3': 3, 'P4': 4}
MIN_FOLIO_LINES = 8
C965_MIN_LINES = 5

# token record layout
I_CAT, I_BARE, I_QO, I_PFX, I_FL, I_K, I_E, I_H, I_PREPM, I_EFAM, I_RAR, I_PREPP, I_PK, I_SFX = range(14)
PREFIX_DERIVED = (I_QO, I_PFX, I_PREPP, I_PK)

ARMS = {  # arm: (parser, line order)
    'registered_text': ('registered', 'text'),      # the registered evidence
    'registered': ('registered', 'numeric'),         # decides
    'current': ('current', 'numeric'),
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def set_parser(parser):
    m795.set_parser(parser)
    for mod in (gd, mbt):
        mod.Transcript = m795.flt.Transcript
        mod.Morphology = m795.flt.Morphology


def line_key(order):
    if order == 'text':
        return lambda s: s
    if order == 'numeric':
        return m795._line_key
    raise ValueError(order)


# =============================================================================================== loading

def load_folios(order):
    """gd.load_data with the chosen line sort ('text' as registered, or 'numeric')."""
    key = line_key(order)
    tx, morph = gd.Transcript(), gd.Morphology()
    tokens = []
    for t in tx.currier_b():
        if t.placement.startswith('L'):
            continue
        if '*' in t.word or not t.word.strip():
            continue
        m = morph.extract(t.word)
        tokens.append({'folio': t.folio, 'line': t.line, 'word': t.word,
                       'middle': m.middle if m else '', 'suffix': m.suffix if m else '',
                       'prefix': m.prefix if m else '', 'par_initial': t.par_initial, 'par_final': t.par_final,
                       'kernels': [c for c in 'khe' if c in (m.middle if m else '')]})
    folio_tokens = defaultdict(list)
    for tok in tokens:
        folio_tokens[tok['folio']].append(tok)
    folios = {}
    for folio, ftoks in folio_tokens.items():
        ftoks.sort(key=lambda t: key(t['line']))           # stable: token order within a line is kept
        lines_dict = defaultdict(list)
        for tok in ftoks:
            lines_dict[tok['line']].append(tok)
        paragraphs, cur = [], []
        for ln in sorted(lines_dict.keys(), key=key):
            lt = lines_dict[ln]
            if lt[0]['par_initial'] and cur:
                paragraphs.append(cur)
                cur = []
            cur.append((ln, lt))
        if cur:
            paragraphs.append(cur)
        folios[folio] = paragraphs
    return folios, tokens


def _shape(folios):
    return {f: [[(ln, [t['word'] for t in lt]) for ln, lt in para] for para in paras] for f, paras in folios.items()}


def check_loader():
    """Text order must equal both original loaders exactly (current parser state)."""
    mine, toks = load_folios('text')
    ref, rtoks = gd.load_data()
    assert mine == ref, 'loader differs from gradient_decomposition.load_data'
    assert len(toks) == len(rtoks)
    ref2 = mbt.load_data()
    assert _shape(mine) == _shape(ref2), 'loader differs from mode_b_state_tracking.load_data'
    return True


def c965_kernel(prefix, middle):
    """C965's classify_kernel: 1 k, 2 h, 3 e, 0 unclassifiable."""
    if prefix is not None:
        if 'k' in prefix:
            return 1
        if 'ch' in prefix or 'sh' in prefix:
            return 2
        return 3
    if middle is not None and middle != '':
        return 3
    return 0


def load_c965(order):
    """C965's own population: every Currier B token (no filter, as in the original), lines in the chosen order
    ('transcript' = first-seen, as the original; 'text'; 'numeric'), paragraphs split on par_initial and par_final,
    paragraphs of >= 5 lines, header dropped. Per body line: (k, h, e, classifiable) kernel counts."""
    tx, morph = gd.Transcript(), gd.Morphology()
    line_words, meta, folio_lines = defaultdict(list), {}, defaultdict(list)
    for t in tx.currier_b():
        key = (t.folio, t.line)
        line_words[key].append(t.word)
        if key not in meta:
            meta[key] = [False, False]
            folio_lines[t.folio].append(key)
        if t.par_initial:
            meta[key][0] = True
        if t.par_final:
            meta[key][1] = True
    cache = {}

    def kern(w):
        if w not in cache:
            m = morph.extract(w)
            cache[w] = c965_kernel(m.prefix, m.middle)
        return cache[w]

    paras = []
    for folio, keys in folio_lines.items():
        if order != 'transcript':
            k = line_key(order)
            keys = sorted(keys, key=lambda x: k(x[1]))
        cur = []
        for key in keys:
            if meta[key][0] and cur:
                paras.append(cur)
                cur = []
            cur.append(key)
            if meta[key][1]:
                paras.append(cur)
                cur = []
        if cur:
            paras.append(cur)
    out = []
    for p in paras:
        if len(p) < C965_MIN_LINES:
            continue
        body = []
        for key in p[1:]:
            c = np.bincount([kern(w) for w in line_words[key]], minlength=4)
            body.append((int(c[1]), int(c[2]), int(c[3]), int(c[1] + c[2] + c[3])))
        out.append({'folio': p[0][0], 'lines': [k[1] for k in p[1:]], 'body': body})
    return out, len(paras), {f: [k[1] for k in ks] for f, ks in folio_lines.items()}


def _sfx_cat(s):
    if s in TERM:
        return 0
    if s in CONN:
        return 1
    if s in ITER:
        return 2
    return 3


_SFX_ID = {}


def tok_rec(tok, spread):
    mid, pfx, sfx = tok['middle'], tok['prefix'], tok['suffix']
    st = gd.FL_MIDDLES.get(mid)
    fam = gd.PREFIX_FAMILIES.get(pfx, 'other' if pfx else 'none')
    rar = RARITY[gd.classify_rarity(mid, spread)] if mid else 0
    sid = _SFX_ID.setdefault(sfx or '', len(_SFX_ID))
    return (_sfx_cat(sfx), 0 if sfx else 1, 1 if pfx == 'qo' else 0, PFX_IDX[fam],
            gd.FL_RANK[st] if st else -1, 1 if 'k' in tok['kernels'] else 0, 1 if 'e' in tok['kernels'] else 0,
            1 if 'h' in tok['kernels'] else 0, 1 if mid in PREP else 0, 1 if sfx in EFAM else 0, rar,
            1 if pfx in PREP else 0, c965_kernel(pfx, mid), sid)


def line_feat(recs, cA, cB):
    n = len(recs)
    a = np.asarray(recs, dtype=np.int64)
    cats = np.bincount(a[:, I_CAT], minlength=4)
    if n < 3:
        mode = None
    else:
        v = cats / n
        mode = 'A' if np.linalg.norm(v - cA) < np.linalg.norm(v - cB) else 'B'
    fl = a[:, I_FL]
    flv = fl[fl >= 0]
    k, e, h = int(a[:, I_K].sum()), int(a[:, I_E].sum()), int(a[:, I_H].sum())
    rc = a[:, I_RAR]
    return {'n_toks': n, 'mode': mode, 'terminal_frac': cats[0] / n, 'bare_frac': a[:, I_BARE].sum() / n,
            'qo_frac': a[:, I_QO].sum() / n, 'efam_frac': a[:, I_EFAM].sum() / n,
            'k_frac': k / n, 'e_frac': e / n, 'h_frac': h / n, 'ke_ratio': k / max(e, 1),
            'prep_mid': int(a[:, I_PREPM].sum()), 'prep_pfx': int(a[:, I_PREPP].sum()),
            'nmid': int((rc > 0).sum()), 'rare': int((rc == 2).sum()), 'univ': int((rc == 4).sum()),
            'first_fl_rank': int(flv[0]) if len(flv) else -1, 'last_fl_rank': int(flv[-1]) if len(flv) else -1,
            'mean_fl': float(flv.mean()) if len(flv) else -1.0,
            'pfx': np.bincount(a[:, I_PFX], minlength=len(PFX_FAMS)).astype(float)}


def centroids(parser):
    """Registered arms: C1231's registered centroids (as in gd and mbt). Current arm: the centroids C1231's own
    procedure gives under the current parser (PHASE_795)."""
    assert np.array_equal(gd.MODE_A_CENTROID, mbt.MODE_A_CENTROID)
    assert np.array_equal(gd.MODE_B_CENTROID, mbt.MODE_B_CENTROID)
    assert np.array_equal(gd.MODE_A_CENTROID, m795.pmt.MODE_A_CENTROID)
    assert TERM == m795.pmt.TERMINAL_SUFFIXES and CONN == m795.pmt.CONNECTOR_SUFFIXES
    assert ITER == m795.pmt.ITERATE_SUFFIXES
    if parser == 'registered':
        return gd.MODE_A_CENTROID.copy(), gd.MODE_B_CENTROID.copy()
    with contextlib.redirect_stdout(io.StringIO()):
        out = m795.load_all('current')
    return np.array(out['cA']), np.array(out['cB'])


def load_arm(arm):
    """Parent only. Paragraph bodies (token records and line features), folio line lists, C965's population and the
    paragraph index sets for one arm."""
    parser, order = ARMS[arm]
    if parser == 'registered':
        assert sha256(REG_LIB) == REG_LIB_SHA, 'registered library copy changed'
    cA, cB = centroids(parser)
    set_parser(parser)
    with contextlib.redirect_stdout(io.StringIO()):
        check_loader()
        spread = gd.build_folio_spread()
    folios, tokens = load_folios(order)
    key = line_key(order)
    paras, folio_lines = [], {}
    for folio, plist in folios.items():
        fl = []
        for para in plist:
            recs_lines = [[tok_rec(t, spread) for t in lt] for ln, lt in para]
            feats = [line_feat(r, cA, cB) for r in recs_lines]
            fl.extend(zip([ln for ln, lt in para], feats))
            if len(para) < 2:
                continue
            paras.append({'folio': folio, 'lines': [ln for ln, lt in para[1:]],
                          'recs': recs_lines[1:], 'feats': feats[1:]})
        fl.sort(key=lambda x: key(x[0]))
        if len(fl) >= MIN_FOLIO_LINES:
            folio_lines[folio] = [f for ln, f in fl]
    sets = {name: [i for i, p in enumerate(paras) if len(p['feats']) >= mb] for name, mb in MIN_BODY.items()}
    c965, n_c965_all, _ = load_c965(order)
    return {'arm': arm, 'parser': parser, 'order': order, 'cA': cA, 'cB': cB, 'paras': paras,
            'folio_lines': folio_lines, 'sets': sets, 'c965': [p['body'] for p in c965],
            'c965_meta': {'n_paragraphs_all': n_c965_all, 'n_big': len(c965),
                          'n_body_lines_classifiable': sum(1 for p in c965 for ln in p['body'] if ln[3] > 0)},
            'n_tokens': len(tokens), 'n_folios': len(folios)}


# =============================================================================================== small stats

def _rank_corr(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def _pear(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.std(x) < 1e-10 or np.std(y) < 1e-10:
        return 0.0
    return float(np.corrcoef(x, y)[0, 1])


def _partial_spear_gd(x, y, z):
    """gd's partial Spearman (C1259 T4), reproduced exactly (np.cov ddof 1 over np.var ddof 0)."""
    xr, yr, zr = rankdata(x), rankdata(y), rankdata(z)
    zm, zv = np.mean(zr), np.var(zr)
    if zv < 1e-10:
        return _rank_corr(x, y)
    xres = xr - (np.cov(xr, zr)[0, 1] / zv) * (zr - zm)
    yres = yr - (np.cov(yr, zr)[0, 1] / zv) * (zr - zm)
    return _pear(xres, yres)


def _ols_resid(x, z):
    A = np.column_stack([z, np.ones(len(z))])
    return x - A @ np.linalg.lstsq(A, x, rcond=None)[0]


def _partial_spear_c965(x, y, z):
    """C965's partial Spearman: OLS residuals of the raw values on the confound, then Spearman."""
    x, y, z = np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)
    return _rank_corr(_ols_resid(x, z), _ols_resid(y, z))


def _jsd_rows(P, Q):
    """gd's Jensen-Shannon divergence (log2, 1e-10 floors) for rows of count matrices."""
    p = P / P.sum(1, keepdims=True)
    q = Q / Q.sum(1, keepdims=True)
    m = np.maximum((p + q) / 2, 1e-10)
    p, q = np.maximum(p, 1e-10), np.maximum(q, 1e-10)
    return 0.5 * (np.sum(p * np.log2(p / m), 1) + np.sum(q * np.log2(q / m), 1))


def _wmean(w, pos):
    s = w.sum()
    return float((w * pos).sum() / s) if s else 0.5


# =============================================================================================== C1259

def _body_positions(bodies, idx, interior):
    pos, F = [], []
    for i in idx:
        b = bodies[i][1:-1] if interior else bodies[i]
        nb = len(b)
        for li, f in enumerate(b):
            pos.append(li / (nb - 1))
            F.append(f)
    return np.array(pos), F


def _col(F, k):
    return np.array([f[k] for f in F], float)


def _position_block(pos, F, tag, out):
    """Statistics computed on full bodies (tag 'T') and on interior lines only (tag 'Ti')."""
    mode = np.array([f['mode'] if f['mode'] else '' for f in F])
    lab = mode != ''
    out[f'{tag}1.rho_isA'] = _rank_corr(pos[lab], (mode[lab] == 'A').astype(float))
    out[f'{tag}1.rho_term'] = _rank_corr(pos, _col(F, 'terminal_frac'))
    rare, nmid = _col(F, 'rare'), _col(F, 'nmid')
    out[f'{tag}2.rare_tok'] = _wmean(rare, pos) - _wmean(nmid, pos)
    for nm in ('mid', 'pfx'):
        out[f'{tag}3.prep_{nm}'] = _wmean(_col(F, 'prep_' + nm), pos)
    return mode


def stats_c965(cbodies, interior=False):
    pos, h, e, ln = [], [], [], []
    for b in cbodies:
        if interior:
            b = b[1:-1]
        nb = len(b)
        if nb < 2:
            continue
        for i, (kk, hh, ee, nv) in enumerate(b):
            if nv == 0:
                continue
            pos.append(i / (nb - 1))
            h.append(hh / nv)
            e.append(ee / nv)
            ln.append(nv)
    return _partial_spear_c965(pos, h, ln), _partial_spear_c965(pos, e, ln)


def stats_c1259(bodies, folio_lines, sets, cbodies):
    out = {}
    # ---- P8: T1-T4 (positions within the body), full and interior
    pos, F = _body_positions(bodies, sets['P8'], False)
    mode = _position_block(pos, F, 'T', out)
    posi, Fi = _body_positions(bodies, sets['P8'], True)
    _position_block(posi, Fi, 'Ti', out)
    lab = mode != ''
    isA = (mode == 'A').astype(float)
    quint = np.minimum((pos * 5).astype(int), 4)
    qf = []
    for q in range(5):
        s = lab & (quint == q)
        qf.append(isA[s].mean() if s.any() else 0.0)
    out['T1.quint_rho'] = _rank_corr(np.arange(5), qf)
    ntok, bare = _col(F, 'n_toks'), _col(F, 'bare_frac')
    nmid, rare, univ = _col(F, 'nmid'), _col(F, 'rare'), _col(F, 'univ')
    hm = nmid > 0
    out['T2.rare_rho'] = _rank_corr(pos[hm], rare[hm] / nmid[hm])
    out['T2.univ_rho'] = _rank_corr(pos[hm], univ[hm] / nmid[hm])
    rq, uq = [], []
    for q in range(5):
        s = quint == q
        d = nmid[s].sum()
        rq.append(rare[s].sum() / d if d else 0.0)
        uq.append(univ[s].sum() / d if d else 0.0)
    out['T2.rare_r_q'] = _pear(np.arange(5), rq) if len(set(rq)) > 1 else 0.0
    out['T2.univ_r_q'] = _pear(np.arange(5), uq) if len(set(uq)) > 1 else 0.0
    out['T2.ntok_rho'] = _rank_corr(pos, ntok)
    out['T2.bare_rho'] = _rank_corr(pos, bare)
    for nm in ('mid', 'pfx'):
        pr = _col(F, 'prep_' + nm)
        out[f'T3.prep_{nm}_B'] = _wmean(pr * (mode == 'B'), pos)
        out[f'T3.prep_{nm}_shareA'] = float((pr * (mode == 'A')).sum() / pr.sum()) if pr.sum() else 0.0
    hf, ef = _col(F, 'h_frac'), _col(F, 'e_frac')
    out['T4.h_prho'] = _partial_spear_gd(pos, hf, ntok)
    out['T4.e_prho'] = _partial_spear_gd(pos, ef, ntok)
    for lab_ in ('B', 'A'):
        s = mode == lab_
        out[f'T4.h_prho_{lab_}'] = _partial_spear_gd(pos[s], hf[s], ntok[s]) if s.sum() >= 20 else 0.0
    # ---- C965's own statistic on C965's population
    out['T4c.h'], out['T4c.e'] = stats_c965(cbodies)
    out['T4ci.h'], out['T4ci.e'] = stats_c965(cbodies, interior=True)
    # ---- P6: T5 FL regression by mode pair (adjacent body lines)
    cnt = {k: [0, 0] for k in ('BB', 'AB', 'BA', 'AA')}
    for i in sets['P6']:
        b = bodies[i]
        for c, nx in zip(b[:-1], b[1:]):
            if not c['mode'] or not nx['mode']:
                continue
            if c['last_fl_rank'] < 0 or nx['first_fl_rank'] < 0:
                continue
            k = c['mode'] + nx['mode']
            cnt[k][0] += nx['first_fl_rank'] < c['last_fl_rank']
            cnt[k][1] += 1
    rate = {k: (v[0] / v[1] if v[1] else 0.0) for k, v in cnt.items()}
    cross = [rate[k] for k in ('AB', 'BA') if cnt[k][1] > 0]
    out['T5.diff'] = rate['BB'] - (float(np.mean(cross)) if cross else 0.0)
    tot = sum(v[1] for v in cnt.values())
    out['T5.agg_rate'] = sum(v[0] for v in cnt.values()) / tot if tot else 0.0
    for k in cnt:
        out[f'T5.rate_{k}'] = rate[k]
    # ---- P3: T6 PREFIX JSD, within- vs cross-mode adjacent pairs
    Pm, Qm, same = [], [], []
    for i in sets['P3']:
        b = bodies[i]
        for c, nx in zip(b[:-1], b[1:]):
            if not c['mode'] or not nx['mode']:
                continue
            Pm.append(c['pfx'])
            Qm.append(nx['pfx'])
            same.append(c['mode'] == nx['mode'])
    j = _jsd_rows(np.array(Pm), np.array(Qm))
    same = np.array(same)
    out['T6.within'] = float(j[same].mean())
    out['T6.cross'] = float(j[~same].mean())
    out['T6.diff'] = out['T6.cross'] - out['T6.within']
    # ---- folio level: T7 trajectory; C932/C933 in their original (folio-block) form
    tp, tq, tf = [], [], []
    for folio, fl in folio_lines.items():
        n = len(fl)
        for li, f in enumerate(fl):
            tp.append(li / (n - 1))
            tq.append(min(int(5 * li / n), 4))          # C932's quintile rule
            tf.append(f)
    tp, tq = np.array(tp), np.array(tq)
    tm = np.array([f['mode'] if f['mode'] else '' for f in tf])
    for k, nm in (('bare_frac', 'bare'), ('qo_frac', 'qo'), ('efam_frac', 'efam')):
        v = np.array([f[k] for f in tf])
        out[f'T7.{nm}_rho'] = _rank_corr(tp, v)
        sB = tm == 'B'
        out[f'T7.{nm}_rho_B'] = _rank_corr(tp[sB], v[sB])
    frare, fnmid = _col(tf, 'rare'), _col(tf, 'nmid')
    out['T2f.rare_tok'] = _wmean(frare, tp) - _wmean(fnmid, tp)
    rq = []
    for q in range(5):
        s = tq == q
        d = fnmid[s].sum()
        rq.append(frare[s].sum() / d if d else 0.0)
    out['T2f.rare_r_q'] = _pear(np.arange(5), rq) if len(set(rq)) > 1 else 0.0
    for nm in ('mid', 'pfx'):
        out[f'T3f.prep_{nm}'] = _wmean(_col(tf, 'prep_' + nm), tp)
    return out


# =============================================================================================== C1260

def _bseq(bodies, sets, drop_last=False):
    """B subsequences of P4 bodies: lists of (slot, features)."""
    seqs = []
    for i in sets['P4']:
        b = bodies[i][:-1] if drop_last else bodies[i]
        s = [(j, f) for j, f in enumerate(b) if f['mode'] == 'B']
        if len(s) >= 2:
            seqs.append(s)
    return seqs


def _valid(v, x):
    return not (v == 'mean_fl' and x < 0)


def _lag_pairs(seqs, v, lag, min_len=3, gap=None):
    """gap None: all pairs at this lag; 'adj': slots physically adjacent; 'sep': other lines in between."""
    x, y = [], []
    for s in seqs:
        if len(s) < min_len:
            continue
        for (ja, a), (jb, b) in zip(s[:-lag], s[lag:]):
            if gap == 'adj' and jb - ja != 1:
                continue
            if gap == 'sep' and jb - ja == 1:
                continue
            if _valid(v, a[v]) and _valid(v, b[v]):
                x.append(a[v])
                y.append(b[v])
    return x, y


def stats_c1260(bodies, sets):
    out = {}
    seqs = _bseq(bodies, sets)
    for v in SEQ_VARS:
        out[f'B1.r_{v}'] = _pear(*_lag_pairs(seqs, v, 1))                       # S5 form (sequences >= 3)
        out[f'B6.d_{v}'] = out[f'B1.r_{v}'] - _pear(*_lag_pairs(seqs, v, 2))
    for v in ENERGY:
        out[f'B1a.r_{v}'] = _pear(*_lag_pairs(seqs, v, 1, gap='adj'))
        out[f'B1s.r_{v}'] = _pear(*_lag_pairs(seqs, v, 1, gap='sep'))
    out['B1.rs_ke_ratio'] = _rank_corr(*_lag_pairs(seqs, 'ke_ratio', 1))
    for v in ENERGY + ('terminal_frac', 'bare_frac'):
        out[f'B2.r_{v}'] = _pear(*_lag_pairs(seqs, v, 1, min_len=2))           # S2/S3 form (all B->B pairs)
    x, y = [], []
    for s in seqs:
        for (ja, a), (jb, b) in zip(s[:-1], s[1:]):
            if a['last_fl_rank'] >= 0 and b['first_fl_rank'] >= 0:
                x.append(a['last_fl_rank'])
                y.append(b['first_fl_rank'])
    out['B3.fl_rho'] = _rank_corr(x, y)
    for tag, sq in (('', seqs), ('x', _bseq(bodies, sets, drop_last=True))):
        pos, vals = [], {v: [] for v in ORD_VARS}
        for s in sq:
            n = len(s)
            if n < 3:
                continue
            for i, (j, f) in enumerate(s):
                pos.append(i / (n - 1))
                for v in ORD_VARS:
                    vals[v].append(f[v] if _valid(v, f[v]) else np.nan)
        pos = np.array(pos)
        for v in (ORD_VARS if tag == '' else ('n_toks',)):
            a = np.array(vals[v], float)
            mk = ~np.isnan(a)
            out[f'B4{tag}.rho_{v}'] = _rank_corr(pos[mk], a[mk])
    for v in ENERGY + ('terminal_frac', 'bare_frac'):                             # B5: no labels
        xs, ys = [], []
        for i in sets['P4']:
            b = [f for f in bodies[i] if f['mode']]
            for a, c in zip(b[:-1], b[1:]):
                xs.append(a[v])
                ys.append(c[v])
        out[f'B5.r_{v}'] = _pear(xs, ys)
    return out


# =============================================================================================== nulls

def _perm(lst, rng):
    return [lst[j] for j in rng.permutation(len(lst))]


def _perm_interior(lst, rng):
    if len(lst) <= 3:
        return list(lst)
    mid = lst[1:-1]
    return [lst[0]] + [mid[j] for j in rng.permutation(len(mid))] + [lst[-1]]


def null_P(data, rng):
    bodies = [_perm(p['feats'], rng) for p in data['paras']]
    folio_lines = {f: _perm(fl, rng) for f, fl in data['folio_lines'].items()}
    cb = [_perm(b, rng) for b in data['c965']]
    return bodies, folio_lines, cb


def null_PI(data, rng):
    return ([_perm_interior(p['feats'], rng) for p in data['paras']], data['folio_lines'],
            [_perm_interior(b, rng) for b in data['c965']])


def null_PS(data, rng):
    bodies = []
    for p in data['paras']:
        b = list(p['feats'])
        for lab in ('A', 'B', None):
            idx = [j for j, f in enumerate(p['feats']) if f['mode'] == lab]
            if len(idx) > 1:
                for j, s in zip(idx, rng.permutation(idx)):
                    b[j] = p['feats'][s]
        bodies.append(b)
    return bodies


def _rebuild(p, flat, cA, cB):
    out, k = [], 0
    for recs in p['recs']:
        n = len(recs)
        out.append(line_feat(flat[k:k + n], cA, cB))
        k += n
    return out


def null_N0(data, rng, only):
    only = set(only)
    bodies = []
    for i, p in enumerate(data['paras']):
        if i not in only:
            bodies.append(p['feats'])
            continue
        flat = [r for recs in p['recs'] for r in recs]
        flat = [flat[j] for j in rng.permutation(len(flat))]
        bodies.append(_rebuild(p, flat, data['cA'], data['cB']))
    return bodies


def null_N1(data, rng, only):
    """PREFIX-derived fields permuted among tokens with the same suffix string, within the paragraph body."""
    only = set(only)
    bodies = []
    for i, p in enumerate(data['paras']):
        if i not in only:
            bodies.append(p['feats'])
            continue
        flat = [list(r) for recs in p['recs'] for r in recs]
        groups = defaultdict(list)
        for t, r in enumerate(flat):
            groups[r[I_SFX]].append(t)
        for idx in groups.values():
            if len(idx) < 2:
                continue
            pf = [tuple(flat[t][q] for q in PREFIX_DERIVED) for t in idx]
            for t, s in zip(idx, rng.permutation(len(idx))):
                for q, val in zip(PREFIX_DERIVED, pf[s]):
                    flat[t][q] = val
        bodies.append(_rebuild(p, [tuple(r) for r in flat], data['cA'], data['cB']))
    return bodies


def null_F(data, rng):
    bodies = [list(p['feats']) for p in data['paras']]
    by_folio = defaultdict(list)
    for i in data['sets']['P4']:
        for j, f in enumerate(data['paras'][i]['feats']):
            if f['mode'] == 'B':
                by_folio[data['paras'][i]['folio']].append((i, j))
    for slots in by_folio.values():
        feats = [data['paras'][i]['feats'][j] for i, j in slots]
        for (i, j), s in zip(slots, rng.permutation(len(slots))):
            bodies[i][j] = feats[s]
    return bodies


def real_bodies(data):
    return [p['feats'] for p in data['paras']]


# =============================================================================================== replication

def _np_default(o):
    if isinstance(o, (np.bool_, np.integer)):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def _rt(x):
    return json.loads(json.dumps(x, default=_np_default))


def replicate_registered():
    """Run the original test functions (registered parser, text order, RNG seed 42 as in their main()) and compare
    with the committed JSON field by field. Nothing is written to the original results folder."""
    set_parser('registered')
    assert sha256(REG_LIB) == REG_LIB_SHA
    reg_gd = json.load(open(REG_RESULTS / 'gradient_decomposition.json'))
    reg_mb = json.load(open(REG_RESULTS / 'mode_b_state_tracking.json'))
    with contextlib.redirect_stdout(io.StringIO()):
        gd.RNG = np.random.RandomState(42)
        folios, toks = gd.load_data()
        spread = gd.build_folio_spread()
        p8 = gd.build_annotated_paragraphs(folios, min_body_lines=8)
        res = {'T1': gd.t1_mode_proportion_gradient(p8), 'T2': gd.t2_vocabulary_rarity(p8, spread),
               'T3': gd.t3_prep_verb_position(p8), 'T4': gd.t4_kernel_composition(p8),
               'T5': gd.t5_fl_reset(folios, min_body=6), 'T6': gd.t6_prefix_switch(folios, min_body=3),
               'T7': gd.t7_morphological_trajectory(folios)}
        mbt.RNG = np.random.RandomState(42)
        mf = mbt.load_data()
        pairs, seqs = mbt.extract_bb_pairs(mf, min_body=4)
        res_mb = {'S1': mbt.s1_fl_propagation(pairs), 'S2': mbt.s2_energy_balance(pairs),
                  'S3': mbt.s3_suffix_state(pairs), 'S4': mbt.s4_ordinal_progression(seqs),
                  'S5': mbt.s5_lag_autocorrelation(seqs)}
    diffs = []
    # T3's perm_p is not a test: its "permutation" re-averages the same 21 values, so the mean differs from the real
    # one only by rounding (|d| < 1e-15) and the p counts rounding outcomes (0.639 registered; numpy-dependent).
    # It is recorded, and every other T3 field must match.
    t3_mine = _rt(res['T3'])
    summary_t3 = {'perm_p_registered': reg_gd['T3']['perm_p'], 'perm_p_now': t3_mine['perm_p']}
    t3_mine['perm_p'] = reg_gd['T3']['perm_p']
    res['T3'] = t3_mine
    for k, v in res.items():
        if _rt(v) != reg_gd[k]:
            diffs.append(('gd', k))
    for k, v in res_mb.items():
        if _rt(v) != reg_mb[k]:
            diffs.append(('mbt', k))
    summary = {'gd_n_tokens': len(toks), 'gd_n_par8': len(p8), 'mbt_n_pairs': len(pairs), 'mbt_n_seqs': len(seqs),
               't3_broken_perm': summary_t3}
    return diffs, summary, reg_gd, reg_mb


def replicate_c965():
    """C965's statistic in transcript order under the registered parser against its committed JSON. Only match
    flags and counts are returned (the values themselves are C965's registered values when they match)."""
    set_parser('registered')
    reg = json.load(open(C965_RESULTS))
    c965, n_all, fl_order = load_c965('transcript')
    h, e = stats_c965([p['body'] for p in c965])
    n_lines = sum(1 for p in c965 for ln in p['body'] if ln[3] > 0)
    out = {'counts_match': (n_all, len(c965), n_lines) == (reg['counts']['total_paragraphs'],
                                                           reg['counts']['big_paragraphs'], reg['counts']['body_lines']),
           'counts': [n_all, len(c965), n_lines],
           'h_match_6dp': round(h, 6) == round(reg['h_fraction']['partial_rho'], 6),
           'e_match_6dp': round(e, 6) == round(reg['e_fraction']['partial_rho'], 6)}
    # is the transcript's own line order the numeric order?
    out['folios_transcript_order_not_numeric'] = sum(
        1 for f, ls in fl_order.items() if [m795._line_key(x) for x in ls] != sorted(m795._line_key(x) for x in ls))
    out['folios'] = len(fl_order)
    return out


def check_reimplementation(data, reg_gd, reg_mb):
    """My statistics in the registered text-order arm against the original values (rounded as registered)."""
    s = stats_c1259(real_bodies(data), data['folio_lines'], data['sets'], data['c965'])
    s.update(stats_c1260(real_bodies(data), data['sets']))
    r4 = lambda x: round(float(x), 4)
    T, S = reg_gd, reg_mb
    pairs = [
        ('T1.rho_isA', T['T1']['line_level_rho']), ('T1.quint_rho', T['T1']['quintile_rho']),
        ('T2.rare_r_q', T['T2']['aggregate']['rare_r']), ('T2.univ_r_q', T['T2']['aggregate']['universal_r']),
        ('T3.prep_mid_B', T['T3']['mode_b_combined_mean_pos']),
        ('T4.h_prho', T['T4']['aggregate']['h_rho']), ('T4.e_prho', T['T4']['aggregate']['e_rho']),
        ('T4.h_prho_B', T['T4']['mode_b']['h_rho']), ('T4.h_prho_A', T['T4']['mode_a']['h_rho']),
        ('T5.agg_rate', T['T5']['aggregate_regression_rate']),
        ('T5.diff', -T['T5']['diff']),
        ('T6.within', T['T6']['within_mode_mean_jsd']), ('T6.cross', T['T6']['cross_mode_mean_jsd']),
        ('T7.bare_rho', T['T7']['aggregate']['bare_rho']), ('T7.qo_rho', T['T7']['aggregate']['qo_rho']),
        ('T7.efam_rho', T['T7']['aggregate']['e_fam_rho']), ('T7.bare_rho_B', T['T7']['mode_b']['bare_rho']),
        ('B3.fl_rho', S['S1']['rho']),
    ]
    for k in ('BB', 'AB', 'BA', 'AA'):
        pairs.append((f'T5.rate_{k}', T['T5']['by_mode_pair'][k]['regression_rate']))
    for v in ENERGY:
        pairs.append((f'B2.r_{v}', S['S2']['variables'][v]['rho']))
    for v in ('terminal_frac', 'bare_frac'):
        pairs.append((f'B2.r_{v}', S['S3']['variables'][v]['rho']))
    for v in ORD_VARS:
        pairs.append((f'B4.rho_{v}', S['S4']['variables'][v]['rho']))
    for v in SEQ_VARS:
        if 'autocorr' in S['S5']['variables'][v]:
            pairs.append((f'B1.r_{v}', S['S5']['variables'][v]['autocorr']))
    bad = [(k, r4(s[k]), ref) for k, ref in pairs if abs(r4(s[k]) - ref) > 1.01e-4]
    # T3 MIDDLE-based per-token pooling over all P8 lines vs the registered per-MIDDLE counts
    det = T['T3']['detail']
    n_prep = sum(det[m]['n_all'] for m in det)
    n_prep_B = sum(det[m]['n_mode_b'] for m in det)
    F = [f for i in data['sets']['P8'] for f in data['paras'][i]['feats']]
    mine_n = sum(f['prep_mid'] for f in F)
    mine_nB = sum(f['prep_mid'] for f in F if f['mode'] == 'B')
    if (mine_n, mine_nB) != (n_prep, n_prep_B):
        bad.append(('T3 prep token counts', (mine_n, mine_nB), (n_prep, n_prep_B)))
    return bad, len(pairs) + 1, s
