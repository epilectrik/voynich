"""PHASE_795 library (v2): are the suffix modes of C1229/C1231 and the mode tracks of C1258 beyond random lines?

The three original phase scripts are imported (not run), so their loaders, suffix categories and centroid rule are
used unchanged. Each statistic is re-implemented without rounding and checked against the original output on the real
data (registered parser).

Part 1 nulls (within one paragraph's body; line lengths kept):
  N0    tokens shuffled among the lines;
  N0f   tokens shuffled only among slots of the same PREFIX family (qo / ch,sh / o-initial / none / other);
  N0int the same as N0 on the interior body lines (first and last body line removed).
Part 1 plants: lines refilled from the paragraph's own tokens; each line has a log-odds shift u for drawing a
terminal-suffix token. Two-type plant: u = +log w (type A, share 0.40) or -log w (type B). Continuous plant: u ~
Normal(mu, sigma). Optional position stratification: first, last and interior slots are filled from their own pools.
Part 2 (C1258) nulls (within one paragraph; the lines C1258 uses):
  N0    whole-token shuffle (mode labels re-derived);
  N1c   tokens shuffled only among slots of the same C1258 suffix category (mode labels unchanged);
  N1    tokens shuffled only among slots with the same suffix string (mode labels unchanged).
Part 2 nearness plant (certification only): N0-shuffled paragraphs in which each token of line i is replaced, with
probability c, by a copy of a random token of line i-1.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, io, re, contextlib, importlib.util, warnings
from collections import defaultdict
from pathlib import Path
import numpy as np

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


flt = _load('p795_flt', 'phases/APPARATUS_TRANSITION_DETECTION/scripts/fractional_line_test.py')   # C1229
ect = _load('p795_ect', 'phases/EXTRACTION_CYCLING_VALIDATION/scripts/extraction_cycling_test.py')  # C1231
pmt = _load('p795_pmt', 'phases/SEQUENTIAL_CONTENT_PREDICTION/scripts/parallel_mode_tracks_test.py')  # C1258

from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

Q_TYPE_A = 0.40          # share of type-A lines in a plant (C1341: 777 of 1,927 lines are Mode A)
K_INNER = 100            # label shuffles per data set for C1258's label-shuffle expectation
T6S_EDGES = [0.0, 0.1, 0.2, 0.3, np.inf]   # bins of suffix-category profile distance for T6s

REGISTERED_LIB = Path(__file__).resolve().parent / 'voynich_registered_90ddca37.py'   # git 90ddca37, 2026-02-24
DATA_PATH = ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt'


def set_parser(arm):
    """'registered': Transcript and Morphology as when C1229/C1231/C1258 were registered (before C1957,
    2026-04-05). 'current': today's scripts/voynich.py."""
    if arm == 'registered':
        old = _load('p795_vreg', REGISTERED_LIB.relative_to(ROOT).as_posix())
        T = lambda: old.Transcript(DATA_PATH)
        Mo = old.Morphology
    elif arm == 'current':
        from scripts.voynich import Transcript as T, Morphology as Mo
    else:
        raise ValueError(arm)
    for mod in (flt, ect, pmt):
        mod.Transcript = T
        mod.Morphology = Mo


def family(prefix):
    p = prefix or ''
    if p == '':
        return 'none'
    if p == 'qo':
        return 'qo'
    if p in ('ch', 'sh'):
        return 'chsh'
    if p.startswith('o'):
        return 'o'
    return 'other'

# =============================================================================================== loading

def _load_1229_tokens():
    """Replica of flt.load_paragraphs keeping each token's (suffix, PREFIX family). Checked against flt."""
    tx, morph = flt.Transcript(), flt.Morphology()
    line_tokens, folio_lines, meta = defaultdict(list), defaultdict(list), {}
    for token in tx.currier_b():
        w = token.word.strip()
        if not w or '*' in w:
            continue
        key = (token.folio, token.line)
        m = morph.extract(w)
        line_tokens[key].append((m.suffix or '', family(m.prefix)))
        if key not in meta:
            meta[key] = {'par_initial': False, 'par_final': False}
            folio_lines[token.folio].append(key)
        if token.par_initial:
            meta[key]['par_initial'] = True
        if token.par_final:
            meta[key]['par_final'] = True
    paragraphs = []
    for folio, keys in folio_lines.items():
        cur = []
        for key in keys:
            if meta[key]['par_initial'] and cur:
                paragraphs.append(cur); cur = []
            cur.append(key)
            if meta[key]['par_final']:
                paragraphs.append(cur); cur = []
        if cur:
            paragraphs.append(cur)
    out = []
    for keys in paragraphs:
        if len(keys) < 2:
            continue
        recs = [line_tokens[k] for k in keys if line_tokens[k]]
        if len(recs) < 2:
            continue
        out.append(recs[1:])
    return out


def _line_key(s):
    m = re.match(r'(\d+)(.*)', str(s))
    return (int(m.group(1)), m.group(2)) if m else (10 ** 9, str(s))


def load_data_sorted():
    """pmt.load_data with lines in numeric order (the original sorts line numbers as text: '10' < '2')."""
    tx, morph = pmt.Transcript(), pmt.Morphology()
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
        ftoks.sort(key=lambda t: _line_key(t['line']))          # stable: token order within a line is kept
        lines_dict = defaultdict(list)
        for tok in ftoks:
            lines_dict[tok['line']].append(tok)
        paragraphs, cur = [], []
        for ln in sorted(lines_dict.keys(), key=_line_key):
            lt = lines_dict[ln]
            if lt[0]['par_initial'] and cur:
                paragraphs.append(cur); cur = []
            cur.append((ln, lt))
        if cur:
            paragraphs.append(cur)
        folios[folio] = paragraphs
    return folios


def load_all(arm):
    """Parent only. arm: 'registered', 'current' (Part 1 and Part 2, corrected line order) or 'registered_textsort'
    (Part 2 only, the original line order, for replication). C1258's centroids: registered values in the registered
    arms; in the current arm, the centroids C1231's procedure gives under the current parser."""
    parser = 'current' if arm == 'current' else 'registered'
    set_parser(parser)
    out = {'arm': arm}
    if arm != 'registered_textsort':
        toks = [p for p in _load_1229_tokens() if len(p) >= flt.MIN_BODY_CLUSTER]
        ref = [[list(ln['suffixes']) for ln in p['body']] for p in flt.load_paragraphs()
               if p['n_body'] >= flt.MIN_BODY_CLUSTER]
        assert [[[s for s, f in l] for l in p] for p in toks] == ref, 'C1229 replica loader differs from flt'
        out['p1229'] = toks
        b = ect.load_paragraphs()
        out['p1231'] = [[list(zip(ln['suffixes'], [family(x) for x in ln['prefixes']])) for ln in p['body']]
                        for p in b if p['n_body'] >= ect.MIN_BODY_CLUSTER]
    if arm == 'registered_textsort':
        with contextlib.redirect_stdout(io.StringIO()):
            folios = pmt.load_data()
    else:
        folios = load_data_sorted()
    paras = pmt.build_paragraph_line_data(folios, min_body_lines=4)
    if arm == 'current':
        s = stats_1231(sfx_only(out['p1231']), return_centroids=True)
        cA, cB = s['cA'], s['cB']
    else:
        cA, cB = pmt.MODE_A_CENTROID.copy(), pmt.MODE_B_CENTROID.copy()
    out['p1258'] = build_1258(paras, cA, cB)
    out['cA'], out['cB'] = list(map(float, cA)), list(map(float, cB))
    return out


def _cat1258(sfx):
    if sfx in pmt.TERMINAL_SUFFIXES:
        return 0
    if sfx in pmt.CONNECTOR_SUFFIXES:
        return 1
    if sfx in pmt.ITERATE_SUFFIXES:
        return 2
    return 3


def build_1258(paras, cA, cB):
    """Per paragraph: C1258's usable lines (not the last body line, >= 3 tokens) as token arrays. A line's mode is
    None only when it has fewer than 3 tokens, so usability does not depend on the centroids."""
    out = []
    cA, cB = np.asarray(cA, dtype=float), np.asarray(cB, dtype=float)
    for para in paras:
        usable = [l for l in para['lines'] if not l['is_terminal'] and l['mode'] is not None]
        if len(usable) < 3:
            continue
        toks = [t for l in usable for t in l['toks']]
        out.append({
            'cA': cA, 'cB': cB,
            'lens': [len(l['toks']) for l in usable],
            'cat': np.array([_cat1258(t['suffix']) for t in toks], dtype=np.int8),
            'sfx': [t['suffix'] or '' for t in toks],
            'mid': [t['middle'] for t in toks],
            'kern': np.array([[c in t['kernels'] for c in pmt.KERNEL_CHARS] for t in toks], dtype=float),
            'fl': np.array([pmt.FL_STAGES.index(pmt.FL_MIDDLES[t['middle']]) if t['middle'] in pmt.FL_MIDDLES
                            else -1 for t in toks], dtype=np.int16),
            'modes_orig': [l['mode'] for l in usable],
        })
    return out

# =============================================================================================== Part 1 helpers

def sfx_only(paras):
    return [[[s for s, f in l] for l in p] for p in paras]


def interior(paras):
    return [p[1:-1] for p in paras]


def _flat(p):
    return [x for l in p for x in l], [len(l) for l in p]


def _split(seq, lens):
    out, i = [], 0
    for n in lens:
        out.append(seq[i:i + n]); i += n
    return out


def shuffle_p1(paras, rng, how='N0'):
    """how: 'N0' all tokens; 'N0f' within PREFIX family; 'N0pos' within slot position class (first/last/inner)."""
    out = []
    for p in paras:
        pool, lens = _flat(p)
        if how == 'N0':
            perm = rng.permutation(len(pool))
            out.append(_split([pool[i] for i in perm], lens))
            continue
        if how == 'N0f':
            keys = [t[1] for t in pool]
        elif how == 'N0pos':
            keys = [_pos_class(j, n) for n in lens for j in range(n)]
        else:
            raise ValueError(how)
        order = np.arange(len(pool))
        groups = defaultdict(list)
        for i, k in enumerate(keys):
            groups[k].append(i)
        for idx in groups.values():
            idx = np.array(idx)
            order[idx] = idx[rng.permutation(len(idx))]
        out.append(_split([pool[i] for i in order], lens))
    return out


def _pos_class(j, n):
    if n == 1:
        return 'single'
    return 'first' if j == 0 else ('last' if j == n - 1 else 'inner')


def _is_term(tok):
    return flt.classify_suffix(tok[0]) == 'TERMINAL'


def plant(paras, rng, shift_fn, stratify_pos=False):
    """Refill each paragraph's lines from its own tokens. shift_fn(L, rng) -> (per-line log-odds shift for drawing a
    terminal token, per-line type or None). Returns (planted paragraphs, mean achieved A-B gap or nan)."""
    out, gaps = [], []
    for p in paras:
        pool, lens = _flat(p)
        u, types = shift_fn(len(lens), rng)
        lines = [[None] * n for n in lens]
        if stratify_pos:
            classes = sorted(set(_pos_class(j, n) for n in lens for j in range(n)))
            pos_of = [_pos_class(j, n) for n in lens for j in range(n)]
        else:
            classes = ['all']
            pos_of = ['all'] * len(pool)
        slots_all = [(li, j) for li, n in enumerate(lens) for j in range(n)]
        for cl in classes:
            idx = [i for i, c in enumerate(pos_of) if c == cl]
            term = [pool[i] for i in idx if _is_term(pool[i])]
            other = [pool[i] for i in idx if not _is_term(pool[i])]
            term = [term[i] for i in rng.permutation(len(term))]
            other = [other[i] for i in rng.permutation(len(other))]
            slots = [slots_all[i] for i in idx]
            slots = [slots[i] for i in rng.permutation(len(slots))]
            for li, j in slots:
                nT, nN = len(term), len(other)
                a = np.exp(u[li])
                pT = a * nT / (a * nT + nN) if (nT + nN) else 0.0
                if nT and (not nN or rng.random() < pT):
                    lines[li][j] = term.pop()
                else:
                    lines[li][j] = other.pop()
        out.append(lines)
        if types is not None and types.any() and (~types).any():
            sh = np.array([sum(_is_term(x) for x in l) / len(l) for l in lines])
            gaps.append(float(sh[types].mean() - sh[~types].mean()))
    return out, (float(np.mean(gaps)) if gaps else float('nan'))


def two_type(w, q=Q_TYPE_A):
    lw = np.log(w)

    def f(L, rng):
        types = rng.random(L) < q
        return np.where(types, lw, -lw), types
    return f


def continuous(mu, sigma):
    def f(L, rng):
        return rng.normal(mu, sigma, L), None
    return f

# =============================================================================================== Part 1 statistics

def dispersion(paras):
    """D: mean over paragraphs of X^2/(L-1) for lines x {terminal, other}; V: mean variance of the lines' terminal
    share; KURT: excess kurtosis of the pooled standardised line residuals (descriptive shape statistic)."""
    ds, vs, res = [], [], []
    for p in paras:
        t = np.array([sum(flt.classify_suffix(x) == 'TERMINAL' for x in s) for s in p], dtype=float)
        n = np.array([len(s) for s in p], dtype=float)
        pp = t.sum() / n.sum()
        vs.append(float(np.var(t / n)))
        if 0 < pp < 1 and len(p) > 1:
            z = (t - n * pp) / np.sqrt(n * pp * (1 - pp))
            ds.append(float(np.sum(z ** 2)) / (len(p) - 1))
            res.extend(z.tolist())
    r = np.array(res)
    kurt = float(np.mean((r - r.mean()) ** 4) / np.var(r) ** 2 - 3) if len(r) > 3 else float('nan')
    return float(np.mean(ds)), float(np.mean(vs)), kurt


def stats_1229(paras):
    """C1229 T4 (k=2 part), unrounded."""
    sils = []
    for p in paras:
        X = np.array([flt.suffix_vec(flt.suffix_profile(s)) for s in p])
        if len(X) < 4:
            continue
        km = KMeans(n_clusters=2, n_init=10, random_state=42).fit(X)
        sils.append(silhouette_score(X, km.labels_) if len(set(km.labels_)) > 1 else -1)
    sils = np.array(sils)
    return {'S1229_sil': float(sils.mean()), 'S1229_win': float(np.mean(sils > 0.3)), 'n1229': int(len(sils))}


def stats_1231(paras, return_centroids=False):
    """C1231 T6 after assign_modes, unrounded."""
    a_c, b_c, X_all, lab_all = [], [], [], []
    for p in paras:
        X = np.array([ect.suffix_vec(ect.suffix_profile(s)) for s in p])
        if len(X) < 4:
            continue
        km = KMeans(n_clusters=2, n_init=10, random_state=42).fit(X)
        labels = km.labels_
        sil = silhouette_score(X, labels) if len(set(labels)) > 1 else -1
        if sil < 0.3:
            continue
        c0 = np.mean([X[i][0] for i in range(len(labels)) if labels[i] == 0])
        c1 = np.mean([X[i][0] for i in range(len(labels)) if labels[i] == 1])
        a_lab = 0 if c0 >= c1 else 1
        a_c.append(km.cluster_centers_[a_lab]); b_c.append(km.cluster_centers_[1 - a_lab])
        X_all.extend(X.tolist()); lab_all.extend([0 if l == a_lab else 1 for l in labels])
    nan = float('nan')
    if len(a_c) < 2:
        out = {'S1231_F': nan, 'S1231_gsil': nan, 'S1231_refit': nan, 'S1231_gap': nan, 'n1231': len(a_c),
               'lines1231': len(X_all)}
        if return_centroids:
            out['cA'] = out['cB'] = None
        return out
    a_c, b_c = np.array(a_c), np.array(b_c)
    within = (float(np.mean(np.var(a_c, axis=0))) + float(np.mean(np.var(b_c, axis=0)))) / 2
    ga, gb = a_c.mean(axis=0), b_c.mean(axis=0)
    between = float(np.mean((ga - gb) ** 2))
    X_all, lab_all = np.array(X_all), np.array(lab_all)
    gsil = silhouette_score(X_all, lab_all) if len(set(lab_all)) > 1 else -1
    kmg = KMeans(n_clusters=2, n_init=10, random_state=42).fit(X_all)
    rsil = silhouette_score(X_all, kmg.labels_) if len(set(kmg.labels_)) > 1 else -1
    out = {'S1231_F': between / within if within > 0 else 0.0, 'S1231_gsil': float(gsil),
           'S1231_refit': float(rsil), 'S1231_gap': float(ga[0] - gb[0]), 'n1231': int(len(a_c)),
           'lines1231': int(len(X_all))}
    if return_centroids:
        out['cA'], out['cB'] = ga, gb
    return out


def part1_full(p1229, p1231):
    """Full-body statistics. Inputs: paragraphs of (suffix, family) tokens."""
    s1229 = sfx_only(p1229)
    out = stats_1229(s1229)
    out['D'], out['V'], out['KURT'] = dispersion(s1229)
    out.update(stats_1231(sfx_only(p1231)))
    return out


def part1_int(p1229i, p1231i):
    """Interior-line statistics (first and last body line removed)."""
    s = sfx_only(p1229i)
    D, V, K = dispersion(s)
    t = stats_1231(sfx_only(p1231i))
    return {'D_int': D, 'refit_int': t['S1231_refit'], 'gap_int': t['S1231_gap'], 'sil_int': stats_1229(s)['S1229_sil']}

# =============================================================================================== Part 2 (C1258)

def order_n0(p, rng):
    return rng.permutation(len(p['cat']))


def _order_within(keys, rng):
    order = np.arange(len(keys))
    groups = defaultdict(list)
    for i, k in enumerate(keys):
        groups[k].append(i)
    for idx in groups.values():
        if len(idx) > 1:
            idx = np.array(idx)
            order[idx] = idx[rng.permutation(len(idx))]
    return order


def order_n1(p, rng):
    return _order_within(p['sfx'], rng)


def order_n1c(p, rng):
    return _order_within(list(p['cat']), rng)


def apply_order(p, order):
    q = dict(p)
    q['cat'], q['kern'], q['fl'] = p['cat'][order], p['kern'][order], p['fl'][order]
    q['sfx'] = [p['sfx'][i] for i in order]
    q['mid'] = [p['mid'][i] for i in order]
    return q


def nearness_plant(p, c, rng):
    """N0-shuffle, then line by line (from the second usable line on) replace each token, with probability c, by a
    copy of a random token of the (already planted) previous line."""
    q = apply_order(p, order_n0(p, rng))
    starts = np.cumsum([0] + p['lens'][:-1])
    cat, kern, fl = q['cat'].copy(), q['kern'].copy(), q['fl'].copy()
    sfx, mid = list(q['sfx']), list(q['mid'])
    for li in range(1, len(p['lens'])):
        s0, n0 = starts[li - 1], p['lens'][li - 1]
        s, n = starts[li], p['lens'][li]
        for j in range(s, s + n):
            if rng.random() < c:
                k = s0 + rng.integers(n0)
                cat[j], kern[j], fl[j], sfx[j], mid[j] = cat[k], kern[k], fl[k], sfx[k], mid[k]
    q['cat'], q['kern'], q['fl'], q['sfx'], q['mid'] = cat, kern, fl, sfx, mid
    return q


def _mode(vec, p):
    return 'A' if np.linalg.norm(vec - p['cA']) < np.linalg.norm(vec - p['cB']) else 'B'


def line_features(p):
    """C1258's per-line features, plus half-line (odd/even slot) modes and MIDDLE sets for T6h."""
    feats, i = [], 0
    for n in p['lens']:
        cat = p['cat'][i:i + n]
        c = np.bincount(cat, minlength=4) / n
        mids_l = p['mid'][i:i + n]
        mids = frozenset(m for m in mids_l if m)
        kp = p['kern'][i:i + n].sum(axis=0) / n
        f = p['fl'][i:i + n]
        f = f[f >= 0]
        fv = np.bincount(f, minlength=len(pmt.FL_STAGES)).astype(float)
        if len(f):
            fv /= len(f)
        halves = []
        for h in (0, 1):
            hc = cat[h::2]
            halves.append((_mode(np.bincount(hc, minlength=4) / len(hc), p) if len(hc) else None,
                           frozenset(m for m in mids_l[h::2] if m)))
        feats.append({'mode': _mode(c, p), 'mids': mids, 'kp': kp, 'fv': fv, 'cvec': c, 'halves': halves})
        i += n
    return feats


def _cos(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return float(np.dot(a, b) / (na * nb)) if na > 0 and nb > 0 else np.nan


def _jac(a, b):
    if not a and not b:
        return 0.0
    u = len(a | b)
    return len(a & b) / u if u else 0.0


def _next_same(modes):
    pairs = []
    for i in range(len(modes)):
        for j in range(i + 1, len(modes)):
            if modes[j] == modes[i]:
                pairs.append((i, j, modes[i]))
                break
    return pairs


def _within_means(mats, modes_list):
    acc = {(m, s): [] for m in 'AB' for s in 'JKF'}
    for (J, K, F), modes in zip(mats, modes_list):
        for i, j, m in _next_same(modes):
            acc[(m, 'J')].append(J[i, j])
            if not np.isnan(K[i, j]):
                acc[(m, 'K')].append(K[i, j])
            if not np.isnan(F[i, j]):
                acc[(m, 'F')].append(F[i, j])
    out = {}
    for m in 'AB':
        nJ = len(acc[(m, 'J')])
        out[f'J{m}'] = float(np.mean(acc[(m, 'J')])) if nJ else 0.0
        out[f'K{m}'] = float(np.mean(acc[(m, 'K')])) if nJ >= 5 and acc[(m, 'K')] else 0.0
        out[f'F{m}'] = float(np.mean(acc[(m, 'F')])) if nJ >= 5 and acc[(m, 'F')] else 0.0
        out[f'n{m}'] = nJ
    return out


def _kcorr(x, y):
    if len(x) < 10:
        return 0.0
    x, y = np.array(x), np.array(y)
    rh = []
    for d in range(3):
        if np.std(x[:, d]) > 1e-10 and np.std(y[:, d]) > 1e-10:
            rh.append(float(np.corrcoef(x[:, d], y[:, d])[0, 1]))
    return float(np.mean(rh)) if rh else 0.0


def _mean(a):
    return float(np.mean(a)) if len(a) else float('nan')


def adjacent_stats(feats_list):
    """T6 family and descriptives from adjacent (and distance-2) pairs only; no label shuffles."""
    same, cross, sameA, sameB = [], [], [], []
    bins = [([], []) for _ in range(len(T6S_EDGES) - 1)]
    half_same, half_cross = [[], []], [[], []]
    d2_same_across, d2_cross = [], []
    allj = []
    ab_x, ab_y, ba_x, ba_y, ss_x, ss_y = [], [], [], [], [], []
    for feats in feats_list:
        for i in range(len(feats) - 1):
            a, b = feats[i], feats[i + 1]
            j = _jac(a['mids'], b['mids'])
            allj.append(j)
            if a['mode'] == b['mode']:
                same.append(j)
                (sameA if a['mode'] == 'A' else sameB).append(j)
                ss_x.append(a['kp']); ss_y.append(b['kp'])
            else:
                cross.append(j)
                if a['mode'] == 'A':
                    ab_x.append(a['kp']); ab_y.append(b['kp'])
                else:
                    ba_x.append(a['kp']); ba_y.append(b['kp'])
            dist = float(np.linalg.norm(a['cvec'] - b['cvec']))
            k = int(np.searchsorted(T6S_EDGES, dist, side='right') - 1)
            bins[k][0 if a['mode'] == b['mode'] else 1].append(j)
            for h in (0, 1):     # mode from half h, vocabulary from the other half
                ma, mb = a['halves'][h][0], b['halves'][h][0]
                jj = _jac(a['halves'][1 - h][1], b['halves'][1 - h][1])
                (half_same if ma == mb else half_cross)[h].append(jj)
        for i in range(len(feats) - 2):
            a, m, b = feats[i], feats[i + 1], feats[i + 2]
            j = _jac(a['mids'], b['mids'])
            if a['mode'] == b['mode'] and m['mode'] != a['mode']:
                d2_same_across.append(j)
            elif a['mode'] != b['mode']:
                d2_cross.append(j)
    cr = _mean(cross)
    num = den = 0.0
    for s, c in bins:
        if len(s) >= 5 and len(c) >= 5:
            h = len(s) * len(c) / (len(s) + len(c))
            num += h * (np.mean(s) - np.mean(c)); den += h
    t6h = [(_mean(half_same[h]) - _mean(half_cross[h])) for h in (0, 1)]
    return {'T6': _mean(same) - cr, 'T6A': _mean(sameA) - cr, 'T6B': _mean(sameB) - cr,
            'T6s': (num / den) if den else float('nan'), 'T6h': float(np.nanmean(t6h)),
            'T7': _mean(d2_same_across) - _mean(d2_cross), 'ADJ': _mean(allj),
            'T4AB': _kcorr(ab_x, ab_y), 'T4BA': _kcorr(ba_x, ba_y), 'T4SAME': _kcorr(ss_x, ss_y),
            'adj_cross_J': cr, 'n_adj_same': len(same), 'n_adj_cross': len(cross)}


def stats_1258(feats_list, rng, k_inner=K_INNER):
    """C1258 T1-T5 effects (T1-T3 minus their label-shuffle expectation) and the adjacent-pair statistics."""
    mats, modes_list = [], []
    for feats in feats_list:
        L = len(feats)
        J = np.zeros((L, L)); K = np.full((L, L), np.nan); F = np.full((L, L), np.nan)
        for i in range(L):
            for j in range(i + 1, L):
                J[i, j] = J[j, i] = _jac(feats[i]['mids'], feats[j]['mids'])
                K[i, j] = K[j, i] = _cos(feats[i]['kp'], feats[j]['kp'])
                F[i, j] = F[j, i] = _cos(feats[i]['fv'], feats[j]['fv'])
        mats.append((J, K, F)); modes_list.append([f['mode'] for f in feats])
    obs = _within_means(mats, modes_list)
    perm = {k: [] for k in ('JA', 'JB', 'KA', 'KB', 'FA', 'FB')}
    for _ in range(k_inner):
        sm = [list(np.array(m)[rng.permutation(len(m))]) for m in modes_list]
        r = _within_means(mats, sm)
        for k in perm:
            perm[k].append(r[k])
    out = {}
    test_no = {'J': 1, 'K': 2, 'F': 3}      # T1 vocabulary, T2 kernel letters, T3 FL stage
    for k in perm:
        out['T%d%s' % (test_no[k[0]], k[1])] = obs[k] - float(np.mean(perm[k])) if k_inner else float('nan')
        out[f'raw_{k}'] = obs[k]
    adj = adjacent_stats(feats_list)
    nw = obs['nA'] + obs['nB']
    within_mean = (obs['JA'] * obs['nA'] + obs['JB'] * obs['nB']) / nw if nw else 0.0
    out['T5'] = within_mean - adj['adj_cross_J']
    out.update(adj)
    out['n_withinA'], out['n_withinB'] = obs['nA'], obs['nB']
    out['n_lines_A'] = sum(m.count('A') for m in modes_list)
    out['n_lines_B'] = sum(m.count('B') for m in modes_list)
    return out


def registered_fields(p1258):
    """Replication of the registered C1258 values only (no T6, no null): within-mode Jaccards and pair counts."""
    feats_list = [line_features(p) for p in p1258]
    mats, modes_list, ncross = [], [], 0
    for feats in feats_list:
        L = len(feats)
        J = np.zeros((L, L))
        for i in range(L):
            for j in range(i + 1, L):
                J[i, j] = J[j, i] = _jac(feats[i]['mids'], feats[j]['mids'])
        modes = [f['mode'] for f in feats]
        mats.append((J, np.full((L, L), np.nan), np.full((L, L), np.nan))); modes_list.append(modes)
        ncross += sum(modes[i] != modes[i + 1] for i in range(L - 1))
    o = _within_means(mats, modes_list)
    return {'raw_JA': o['JA'], 'raw_JB': o['JB'], 'n_withinA': o['nA'], 'n_withinB': o['nB'], 'n_cross': ncross}


def null_order(p, rng, null):
    if null is None:
        return np.arange(len(p['cat']))
    return {'N0': order_n0, 'N1': order_n1, 'N1c': order_n1c}[null](p, rng)


def part2(p1258, rng, null=None, k_inner=K_INNER):
    feats_list = [line_features(apply_order(p, null_order(p, rng, null))) for p in p1258]
    return stats_1258(feats_list, rng, k_inner)


def part2_fast(p1258, rng, null=None):
    """Adjacent-pair statistics only (certification)."""
    return adjacent_stats([line_features(apply_order(p, null_order(p, rng, null))) for p in p1258])
