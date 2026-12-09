# -*- coding: utf-8 -*-
"""PHASE_808 (v2): locked re-test of C1400. Does a Currier B paragraph's terminal state carry information about the
next paragraph beyond the folio's composition and the paragraphs' positions in the folio?

Usage:
  python state808.py --check    structure counts and order-free figures; the registered construction reproduced.
                                No re-test statistic.
  python state808.py --dry      the locked analysis on one surrogate order per arm (small R). Not a result.
  python state808.py --power    order-free reference effects; routing plants (power, MDE80) and trend plants
                                (certification of the position adjustment). Paragraph adjacency is not used.
  python state808.py --locked   the locked run (both parser arms) and the reading rule.
See ../PRE_REGISTRATION.md (v2).
"""
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[3]
PH = Path(__file__).resolve().parents[1]
OUT = PH / 'results'
sys.path.insert(0, str(ROOT))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


from scripts import voynich as V  # noqa: E402  current library (line_seq, line_key; v7.50 line-order fix)

REG_COMMIT = '639a025f'
REG_LIB = PH / 'scripts' / f'voynich_registered_{REG_COMMIT}.py'   # C1400's commit (2026-03-05); P510's is identical
P510_SRC = ROOT / 'phases' / 'PARAGRAPH_PROGRAM_TYPING' / 'scripts' / 'paragraph_program_typing.py'
P512_SRC = ROOT / 'phases' / 'PARAGRAPH_STATE_DEPENDENT_ORDERING' / 'scripts' / 'state_dependent_ordering.py'
P510_JSON = ROOT / 'phases' / 'PARAGRAPH_PROGRAM_TYPING' / 'results' / 'paragraph_program_typing.json'
P512_JSON = ROOT / 'phases' / 'PARAGRAPH_STATE_DEPENDENT_ORDERING' / 'results' / 'state_dependent_ordering.json'
P512D_JSON = ROOT / 'phases' / 'PARAGRAPH_STATE_DEPENDENT_ORDERING' / 'results' / 'thermal_disambiguation.json'

REG = _load('p808_vreg', REG_LIB)
P510 = _load('p808_p510', P510_SRC)
P512 = _load('p808_p512', P512_SRC)

# ------------------------------------------------------------------------------------------------ locked settings
SEED = 808
ALPHA_STATE = 0.05 / 3           # P1, P2, P3 (the state clause), two-sided, Bonferroni over three
ALPHA_CLAUSE = 0.05              # P0 (shared-environment clause); S1 direction qualifiers
R_LOCK = 20000
R_SEED, SEED_BAND, SEED_BAND_FINAL = 100000, 0.0025, 0.001
R_DESC = 5000
R_CAL = 500                      # permutations per surrogate in the power and trend runs
R_REF = 5000                     # permutations for the null means in the reference effects
CAL_DRAWS = 200
TREND_DRAWS = 200
BETAS = (-6.0, -3.0, -2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0, 3.0, 6.0)
TREND_SIGMAS = (0.5, 1.0, 2.0)
TREND_MAX = 2 * ALPHA_STATE      # an adjusted primary is certified if no trend plant rejects more often than this
POWER_MIN = 0.80
REF_FRACTION = 0.5               # reference effect = half the same-paragraph excess (order-free)
MIN_BODY, MIN_MORPHS = 3, 5      # P510's eligibility (the zone-labelled population C1400 used)
ARMS = ('registered', 'current')  # registered decides
CHUNK = 1000
K_PRIMARY = 4                    # zones: the registered k (C1398's four zones)
K_ZONES = (2, 3, 4)              # 2 and 3: sensitivities (the silhouette choices of the two arms)
PRIMARIES = ('P1', 'P2', 'P3')

F17 = list(P512.CATEGORIES) + ['k_frac', 'e_frac', 'h_frac', 'qo_frac', 'chsh_frac', 'bare_frac',
                               'headless_frac', 'bare_suffix_frac', 'dy_frac']
E_IDX = F17.index('e_frac')
K_IDX = [F17.index(f) for f in ('k_frac', 'e_frac', 'h_frac')]
TAIL5 = ['k_frac', 'e_frac', 'h_frac', 'bare_suffix_frac', 'dy_frac']
TAIL_IDX = [F17.index(f) for f in TAIL5]
F23 = (list(P510.CATEGORIES) + ['headless_frac', 'mode_a_frac', 'prep_prefix_frac', 'k_kernel', 'e_kernel',
                                'h_kernel', 'body_line_count', 'mean_middle_len', 'headless_d_frac',
                                'headless_i_frac', 'headless_c_frac', 'qo_frac', 'chsh_frac', 'bare_frac', 'dy_frac'])
BL_IDX = F23.index('body_line_count')
QO23 = F23.index('qo_frac')
NUISANCE = ('rel', 'rel2', 'first', 'log_ntok')


def log(*a):
    print(*a, flush=True)


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception as e:  # pragma: no cover
        log('could not set idle priority:', e)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def jd(o):
    if isinstance(o, dict):
        return {str(k): jd(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jd(v) for v in o]
    if isinstance(o, np.ndarray):
        return jd(o.tolist())
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def dump(name, obj):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(jd(obj), indent=1), encoding='utf-8')
    log('wrote', OUT / name)


def provenance():
    return {k: sha(p) for k, p in (
        ('transcript', V.DATA_PATH), ('library_current', ROOT / 'scripts' / 'voynich.py'),
        ('library_registered', REG_LIB), ('p510_script', P510_SRC), ('p512_script', P512_SRC),
        ('p510_json', P510_JSON), ('state808', Path(__file__)))}


# ------------------------------------------------------------------------------------------------ parsing, features
class Parser:
    """Morphology of one arm. Words with '*' or empty are skipped and an extract() error skips the word, as in
    P510/P512."""

    def __init__(self, arm):
        self.arm = arm
        self.m = REG.Morphology() if arm == 'registered' else V.Morphology()
        self.cache = {}

    def morphs(self, words):
        out = []
        for w in words:
            w = w.strip()
            if not w or '*' in w:
                continue
            if w not in self.cache:
                try:
                    self.cache[w] = self.m.extract(w)
                except Exception:
                    self.cache[w] = None
            m = self.cache[w]
            if m is not None:
                out.append(m)
        return out


def feat23(morphs, body_lines):
    """P510's 23 paragraph features, as in paragraph_program_typing.py (lines 216-285)."""
    n_m = len(morphs)
    cat_counts = Counter()
    for m in morphs:
        c = P510.assign_category(m.middle)
        if c:
            cat_counts[c] += 1
    cat_total = sum(cat_counts.values()) or 1
    cat_fracs = [cat_counts.get(c, 0) / cat_total for c in P510.CATEGORIES]
    compounds = [m for m in morphs if m.middle and len(m.middle) >= 2]
    n_headless = sum(1 for m in compounds if P510.is_headless(m.middle))
    headless_frac = n_headless / len(compounds) if compounds else 0.0
    mode_a_frac = sum(1 for m in morphs if P510.get_suffix_mode(m.suffix, m.middle) == 'A') / n_m
    prep_frac = sum(1 for m in morphs if m.prefix and m.prefix in P510.PREP_PREFIXES) / n_m
    k = sum(1 for m in morphs if m.middle and 'k' in m.middle) / n_m
    e = sum(1 for m in morphs if m.middle and 'e' in m.middle) / n_m
    h = sum(1 for m in morphs if m.middle and 'h' in m.middle) / n_m
    mid_lens = [len(m.middle) for m in morphs if m.middle]
    mean_mid_len = float(np.mean(mid_lens)) if mid_lens else 0.0
    hl = [m for m in compounds if P510.is_headless(m.middle)]
    n_hl = len(hl) or 1
    hl_d = sum(1 for m in hl if m.middle[0] == 'd') / n_hl if hl else 0.0
    hl_i = sum(1 for m in hl if m.middle[0] == 'i') / n_hl if hl else 0.0
    hl_c = sum(1 for m in hl if m.middle[0] == 'c') / n_hl if hl else 0.0
    qo = sum(1 for m in morphs if m.prefix and m.prefix.startswith('qo')) / n_m
    chsh = sum(1 for m in morphs if m.prefix and (m.prefix.startswith('ch') or m.prefix.startswith('sh'))) / n_m
    bare = sum(1 for m in morphs if not m.prefix) / n_m
    dy = sum(1 for m in morphs if m.middle == 'dy') / n_m
    return cat_fracs + [headless_frac, mode_a_frac, prep_frac, k, e, h, body_lines, mean_mid_len,
                        hl_d, hl_i, hl_c, qo, chsh, bare, dy]


def f17(morphs):
    d = P512.compute_features_for_tokens(morphs)
    return None if d is None else [d[f] for f in F17]


def zones(X23, k_fixed=None, random_state=42):
    """P510's zone procedure (lines 309-342): standardise, k = 2..8 by silhouette (n_init 50), refit (n_init 100).
    With k_fixed the silhouettes are still computed and reported, and the refit uses k_fixed."""
    scaler = StandardScaler().fit(X23)
    Xs = scaler.transform(X23)
    sil, best_k, best = {}, None, -1
    for k in range(2, 9):
        lab = KMeans(n_clusters=k, n_init=50, random_state=42, max_iter=500).fit_predict(Xs)
        sil[k] = float(silhouette_score(Xs, lab))
        if sil[k] > best:
            best, best_k = sil[k], k
    km = KMeans(n_clusters=k_fixed or best_k, n_init=100, random_state=random_state, max_iter=500)
    labels = km.fit_predict(Xs)
    return labels, km.cluster_centers_, scaler, best_k, sil


# ------------------------------------------------------------------------------------------------ constructions
def build_old(tokens):
    """P510/P512 as registered: tokens sorted by line id as text (stable), split at par_initial tokens."""
    folio_tokens = defaultdict(list)
    for t in tokens:
        folio_tokens[t.folio].append(t)
    for f in folio_tokens:
        folio_tokens[f].sort(key=lambda t: (t.line, 0))
    paras = []
    for folio, toks in sorted(folio_tokens.items()):
        idx, cur = 0, []
        for t in toks:
            if t.par_initial and cur:
                paras.append({'folio': folio, 'par_idx': idx, 'tokens': cur, 'section': cur[0].section})
                idx += 1
                cur = [t]
            else:
                cur.append(t)
        if cur:
            paras.append({'folio': folio, 'par_idx': idx, 'tokens': cur, 'section': cur[0].section})
    return paras


def build_new(tokens):
    """Corrected: lines are (placement, line) units in transcript order (Token.line_seq); a paragraph starts at a line
    whose first token carries par_initial."""
    by_folio = defaultdict(list)
    for t in tokens:
        by_folio[t.folio].append(t)
    out = []
    for folio, ft in by_folio.items():
        lines, seq = {}, {}
        for t in ft:
            lines.setdefault(t.line_key, []).append(t)
            seq.setdefault(t.line_key, t.line_seq)
        paras, cur = [], []
        for k in sorted(lines, key=lambda k: seq[k]):
            lt = lines[k]
            if lt[0].par_initial and cur:
                paras.append(cur)
                cur = []
            cur.append(lt)
        if cur:
            paras.append(cur)
        out.append({'folio': folio, 'section': ft[0].section, 'paras': paras})
    return out


def b_tokens(exclude_uncertain):
    return list(V.Transcript().currier_b(exclude_uncertain=exclude_uncertain))


def demean(A, g, ng):
    s = np.zeros((ng, A.shape[1]))
    np.add.at(s, g, A)
    c = np.bincount(g, minlength=ng)[:, None]
    return A - (s / np.maximum(c, 1))[g]


# ------------------------------------------------------------------------------------------------ the re-test data
class Data:
    """Eligible paragraphs of one parser arm. Slot s is paragraph s's position in the manuscript's order, so the
    observed occupancy is the identity."""

    def __init__(self, folios, parser):
        self.arm = parser.arm
        rec = []
        self.n_par_total = 0
        self.excluded = Counter()
        for fi, fo in enumerate(folios):
            npar = len(fo['paras'])
            self.n_par_total += npar
            for pos, para in enumerate(fo['paras']):
                places = sorted({line[0].placement for line in para})
                body = para[1:]
                if not all(p.startswith('P') for p in places):
                    self.excluded['non_P_text'] += 1
                    continue
                if len(places) > 1:
                    self.excluded['spans_blocks'] += 1
                    continue
                if len(body) < MIN_BODY:
                    self.excluded['short'] += 1
                    continue
                allm = parser.morphs([t.word for line in para for t in line])
                if len(allm) < MIN_MORPHS:
                    self.excluded['few_tokens'] += 1
                    continue
                tm = parser.morphs([t.word for line in body[-2:] for t in line])
                im = parser.morphs([t.word for line in body[:2] for t in line])
                ft, fi_ = f17(tm), f17(im)
                if ft is None or fi_ is None:
                    self.excluded['empty_window'] += 1
                    continue
                gap = None
                if len(body) >= 5:
                    ga = f17(parser.morphs([t.word for line in body[0:2] for t in line]))
                    gb = f17(parser.morphs([t.word for line in body[3:5] for t in line]))
                    if ga is not None and gb is not None:
                        gap = (ga, gb)
                rec.append({'folio': fo['folio'], 'fi': fi, 'section': fo['section'], 'pos': pos, 'npar': npar,
                            'rel': pos / (npar - 1) if npar > 1 else 0.0, 'first': pos == 0, 'place': places[0],
                            'term': ft, 'init': fi_, 'x23': feat23(allm, len(body)), 'x23t': feat23(tm, 0.0),
                            'nt': len(tm), 'ni': len(im), 'nbody': len(body), 'gap': gap})
        self.rec = rec
        self.P = len(rec)
        fis = sorted({r['fi'] for r in rec})
        fmap = {f: i for i, f in enumerate(fis)}
        self.nf = len(fis)
        self.FOLIO = np.array([fmap[r['fi']] for r in rec])
        self.TERM = np.array([r['term'] for r in rec], float)
        self.INIT = np.array([r['init'] for r in rec], float)
        self.X23 = np.array([r['x23'] for r in rec], float)
        self.NT = np.array([r['nt'] for r in rec], float)
        self.NI = np.array([r['ni'] for r in rec], float)
        q = self.X23[:, QO23]
        self.QO_Z = (q - q.mean()) / q.std()
        # zones (k fixed at 4; 2 and 3 as sensitivities) and the terminal-state zone
        x23t = np.array([r['x23t'] for r in rec], float)
        keep = [i for i in range(len(F23)) if i != BL_IDX]
        self.ZK = {}
        for k in K_ZONES:
            zl, centers, scaler, self.best_k, self.sil = zones(self.X23, k_fixed=k)
            xt = x23t.copy()
            xt[:, BL_IDX] = scaler.mean_[BL_IDX]
            xs = scaler.transform(xt)
            d = ((xs[:, None, keep] - centers[None, :, keep]) ** 2).sum(-1)
            self.ZK[k] = (np.asarray(zl), d.argmin(1))
        self.ZONE, self.ZHAT = self.ZK[K_PRIMARY]
        ts = StandardScaler().fit_transform(self.TERM[:, TAIL_IDX])
        self.TAIL = KMeans(n_clusters=3, n_init=50, random_state=42).fit_predict(ts)
        # slots (slot s = paragraph s in the manuscript's order)
        self.slot_par = np.arange(self.P)
        self.slot_folio = self.FOLIO.copy()
        self.slot_pos = np.array([r['pos'] for r in rec])
        self.slot_rel = np.array([r['rel'] for r in rec], float)
        self.slot_first = np.array([r['first'] for r in rec], bool)
        self.slot_cls = np.array([0 if r['first'] else (1 if r['rel'] <= 0.5 else 2) for r in rec])
        self.slot_place = np.array([r['place'] for r in rec])
        self.folio_ids = [np.flatnonzero(self.FOLIO == f) for f in range(self.nf)]
        self.groups = {
            'EXCH': [ids for ids in self.folio_ids if len(ids) >= 2],
            'EXCH-F': [g for g in (ids[self.slot_cls[ids] != 0] for ids in self.folio_ids) if len(g) >= 2],
            'EXCH-S': [g for ids in self.folio_ids for c in (1, 2)
                       for g in [ids[self.slot_cls[ids] == c]] if len(g) >= 2]}
        self.pairs = {L: self._pairs(L) for L in (1, 2, 3)}
        self.cross_block_adjacent = int(sum(
            1 for ids in self.folio_ids for a in ids for b in ids
            if self.slot_pos[b] - self.slot_pos[a] == 1 and self.slot_place[a] != self.slot_place[b]))
        # C1400's folio-residualised e: folio mean over both windows of the folio's eligible paragraphs
        fm = np.zeros(self.nf)
        for f in range(self.nf):
            ids = self.folio_ids[f]
            fm[f] = np.mean(np.r_[self.TERM[ids, E_IDX], self.INIT[ids, E_IDX]])
        self.ER_T = (self.TERM[:, E_IDX] - fm[self.FOLIO])[:, None]
        self.ER_I = (self.INIT[:, E_IDX] - fm[self.FOLIO])[:, None]

    def _pairs(self, L):
        out = []
        for ids in self.folio_ids:
            for a in ids:
                for b in ids:
                    if self.slot_pos[b] - self.slot_pos[a] == L and self.slot_place[a] == self.slot_place[b]:
                        out.append((a, b))
        return np.array(out, int).reshape(-1, 2)

    def perms(self, occ_row, rng, R, mode):
        """R occupancies: occ_row's occupants permuted within the groups of the null (EXCH, EXCH-F, EXCH-S)."""
        occ = np.tile(occ_row, (R, 1))
        for ids in self.groups[mode]:
            order = rng.random((R, len(ids))).argsort(1)
            occ[:, ids] = occ_row[ids][order]
        return occ

    def residualize(self, occ_row):
        """Window features minus their position and window-size components (within-folio slopes; folio means kept).
        Computed in slot space: covariates relative position, its square, first paragraph (of the slot) and log
        window size (of the slot's occupant in occ_row), demeaned within folio. Returns the residuals indexed by
        paragraph, the coefficients, and the slot-space hat matrices used by the Freedman-Lane null."""
        # Window size belongs to the paragraph: removed first, at paragraph level (order-free, within-folio slope).
        # Position belongs to the slot: removed in slot space, where the Freedman-Lane null re-applies it.
        X = np.column_stack([self.slot_rel, self.slot_rel ** 2, self.slot_first.astype(float)])
        Xd = demean(X, self.slot_folio, self.nf)
        pinv = np.linalg.pinv(Xd)
        out, coefs = [], {}
        for name, M, n in (('term', self.TERM, self.NT), ('init', self.INIT, self.NI)):
            Ld = demean(np.log(n)[:, None], self.FOLIO, self.nf)
            gamma = np.linalg.lstsq(Ld, demean(M, self.FOLIO, self.nf), rcond=None)[0]
            M1 = M - Ld @ gamma
            Ms = M1[occ_row]
            beta = pinv @ Ms
            Es = Ms - Xd @ beta
            Rp = np.empty_like(M)
            Rp[occ_row] = Es
            out.append(Rp)
            coefs[name] = np.vstack([beta, gamma])
        return out[0], out[1], coefs, Xd, pinv

    def structure(self):
        p1 = self.pairs[1]
        n_elig = Counter(int(len(ids)) for ids in self.folio_ids)
        two = {f for f in range(self.nf) if len(self.folio_ids[f]) == 2}
        fixedS = set(range(self.P)) - {s for g in self.groups['EXCH-S'] for s in g}
        fixedF = set(range(self.P)) - {s for g in self.groups['EXCH-F'] for s in g}
        return {'paragraphs_total': self.n_par_total, 'eligible': self.P, 'excluded': dict(self.excluded),
                'folios_with_eligible': self.nf, 'eligible_per_folio': dict(n_elig),
                'pairs': {L: int(len(v)) for L, v in self.pairs.items()},
                'cross_block_adjacent_excluded': self.cross_block_adjacent,
                'lag1_pairs_from_two_paragraph_folios': int(sum(1 for a, b in p1 if self.slot_folio[a] in two)),
                'lag1_pairs_with_first_paragraph_as_N': int(sum(1 for a, b in p1 if self.slot_first[a])),
                'lag1_pairs_fixed_under_EXCH_F': int(sum(1 for a, b in p1 if a in fixedF and b in fixedF)),
                'lag1_pairs_fixed_under_EXCH_S': int(sum(1 for a, b in p1 if a in fixedS and b in fixedS)),
                'slot_classes': dict(Counter(int(c) for c in self.slot_cls)),
                'k_primary': K_PRIMARY, 'silhouette_best_k': self.best_k, 'silhouettes': self.sil,
                'zone_sizes': dict(Counter(int(z) for z in self.ZONE)),
                'zhat_sizes': dict(Counter(int(z) for z in self.ZHAT)),
                'zhat_self_rate': float(np.mean(self.ZHAT == self.ZONE)),
                'gap_paragraphs': int(sum(1 for r in self.rec if r['gap'] is not None)),
                'sections': dict(Counter(r['section'] for r in self.rec))}


# ------------------------------------------------------------------------------------------------ statistics
def rank_avg(X):
    """Average ranks (ties averaged, 1-based) along axis 1 of a 3-D array; equals scipy.stats.rankdata(X, axis=1)
    (checked in --check), vectorised."""
    n = X.shape[1]
    idx = np.argsort(X, axis=1, kind='stable')
    s = np.take_along_axis(X, idx, axis=1)
    pos = np.broadcast_to(np.arange(n)[None, :, None], s.shape)
    first = np.ones(s.shape, bool)
    first[:, 1:] = s[:, 1:] != s[:, :-1]
    last = np.ones(s.shape, bool)
    last[:, :-1] = s[:, 1:] != s[:, :-1]
    start = np.maximum.accumulate(np.where(first, pos, 0), axis=1)
    end = np.flip(np.minimum.accumulate(np.flip(np.where(last, pos, n), axis=1), axis=1), axis=1)
    out = np.empty(s.shape, float)
    np.put_along_axis(out, idx, (start + end) / 2.0 + 1.0, axis=1)
    return out


def spearman_rows(X, Y):
    """Spearman per row and column: X, Y (R, n, F) -> (R, F); a constant vector gives 0."""
    rx = rank_avg(X)
    ry = rank_avg(Y)
    rx -= rx.mean(axis=1, keepdims=True)
    ry -= ry.mean(axis=1, keepdims=True)
    num = (rx * ry).sum(1)
    den = np.sqrt((rx ** 2).sum(1) * (ry ** 2).sum(1))
    out = np.zeros_like(num)
    ok = den > 0
    out[ok] = num[ok] / den[ok]
    return out


def rho_pairs(A, B, occ, pairs):
    return spearman_rows(A[occ[:, pairs[:, 0]]], B[occ[:, pairs[:, 1]]])


def hits(D, occ, pairs, k=K_PRIMARY):
    zone, zhat = D.ZK[k]
    return (zhat[occ[:, pairs[:, 0]]] == zone[occ[:, pairs[:, 1]]]).sum(1).astype(float)


def fl_null(D, occ_row, TR, IR, Xd, pinv, pairs, rng, R, mode):
    """Freedman-Lane null for the residualised adjacency statistic: residual records permuted among slots (within
    the null's groups), re-residualised on the fixed slot design (hat = Xd @ pinv, rank 3), Spearman per feature
    over the pairs. Returns (R, F)."""
    A, B = pairs[:, 0], pairs[:, 1]
    XA, XB = Xd[A], Xd[B]

    def fn(o):
        ET, EI = TR[o], IR[o]
        return spearman_rows(ET[:, A] - np.matmul(XA, np.matmul(pinv, ET)),
                             EI[:, B] - np.matmul(XB, np.matmul(pinv, EI)))
    return chunked(fn, lambda n: D.perms(occ_row, rng, n, mode), R)


def chi2_rows(a, b, ka, kb):
    R = a.shape[0]
    idx = (np.arange(R)[:, None] * (ka * kb) + a * kb + b).ravel()
    O = np.bincount(idx, minlength=R * ka * kb).reshape(R, ka, kb).astype(float)
    n = O.sum((1, 2), keepdims=True)
    E = O.sum(2, keepdims=True) * O.sum(1, keepdims=True) / n
    with np.errstate(divide='ignore', invalid='ignore'):
        c = np.where(E > 0, (O - E) ** 2 / E, 0.0)
    return c.sum((1, 2))


def chunked(fn, gen, R):
    out, done = [], 0
    while done < R:
        n = min(CHUNK, R - done)
        out.append(fn(gen(n)))
        done += n
    return np.concatenate(out, 0)


def p_two(null, obs):
    m = null.mean()
    return float((1 + np.sum(np.abs(null - m) >= abs(obs - m) - 1e-12)) / (len(null) + 1))


def p_upper(null, obs):
    return float((1 + np.sum(null >= obs - 1e-12)) / (len(null) + 1))


def p_lower(null, obs):
    return float((1 + np.sum(null <= obs + 1e-12)) / (len(null) + 1))


def summ(obs, null, n=None):
    m = float(null.mean())
    ex = float(obs) - m
    return {'obs': float(obs), 'null_mean': m, 'null_sd': float(null.std()),
            'excess': ex / n if n else ex, 'p': p_two(null, float(obs)), 'R': int(len(null))}


def evaluate(D, occ_row, rng, R, want=PRIMARIES, rev=False, pairs=None):
    """The test statistics of one order (occ_row: slot -> paragraph) and their nulls.
    P0: raw windows, EXCH. P1/P3: residualised windows (all 17 / kernel k,e,h), Freedman-Lane under EXCH-S.
    P2: zone hits, EXCH-S.
    rev: S1 direction qualifiers (forward minus crossed) under REV."""
    pairs = D.pairs[1] if pairs is None else pairs
    TR, IR, coefs, Xd, pinv = D.residualize(occ_row)
    obs = occ_row[None, :]
    out = {'coefs': coefs, 'n_pairs': int(len(pairs))}

    def gen(mode):
        return lambda n: D.perms(occ_row, rng, n, mode)
    if 'P0' in want:
        t = rho_pairs(D.TERM, D.INIT, obs, pairs).mean()
        null = chunked(lambda o: rho_pairs(D.TERM, D.INIT, o, pairs).mean(1), gen('EXCH'), R)
        out['P0'] = summ(t, null)
    if 'P1' in want or 'P3' in want:
        rho = rho_pairs(TR, IR, obs, pairs)[0]
        null = fl_null(D, occ_row, TR, IR, Xd, pinv, pairs, rng, R, 'EXCH-S')
        out['P1'] = summ(rho.mean(), null.mean(1))
        out['P1']['per_feature'] = {f: {'rho': float(rho[i]), 'null_mean': float(null[:, i].mean()),
                                        'p': p_two(null[:, i], float(rho[i]))} for i, f in enumerate(F17)}
        out['P3'] = summ(rho[K_IDX].mean(), null[:, K_IDX].mean(1))
    if 'P2' in want:
        h = hits(D, obs, pairs)[0]
        null = chunked(lambda o: hits(D, o, pairs), gen('EXCH-S'), R)
        out['P2'] = summ(h, null, n=len(pairs))
    if rev:
        zone, zhat = D.ZK[K_PRIMARY]

        def dstats(a, b):
            f = spearman_rows(TR[a], IR[b])
            c = spearman_rows(IR[a], TR[b])
            hf = (zhat[a] == zone[b]).sum(1)
            hc = (zhat[b] == zone[a]).sum(1)
            return np.column_stack([f.mean(1) - c.mean(1), f[:, K_IDX].mean(1) - c[:, K_IDX].mean(1),
                                    (hf - hc).astype(float)])

        def revd(n):
            fl = rng.random((n, D.nf)) < 0.5
            o = np.repeat(obs, n, 0)
            a, b = o[:, pairs[:, 0]], o[:, pairs[:, 1]]
            sw = fl[:, D.slot_folio[pairs[:, 0]]]
            return dstats(np.where(sw, b, a), np.where(sw, a, b))
        d_obs = dstats(obs[:, pairs[:, 0]], obs[:, pairs[:, 1]])[0]
        null = chunked(revd, lambda n: n, R)
        out['S1'] = {t: {'obs': float(d_obs[j]), 'null_mean': float(null[:, j].mean()),
                         'p_upper': p_upper(null[:, j], float(d_obs[j])),
                         'p_lower': p_lower(null[:, j], float(d_obs[j]))}
                     for j, t in enumerate(('P1', 'P3', 'P2'))}
    return out


# ------------------------------------------------------------------------------------------------ check
def check():
    t0 = time.time()
    res = {'provenance': provenance()}
    reg_src = subprocess.run(['git', '-C', str(ROOT), 'show', f'{REG_COMMIT}:scripts/voynich.py'],
                             capture_output=True, check=True).stdout
    res['registered_library_equals_git_show'] = hashlib.sha256(reg_src).hexdigest() == sha(REG_LIB)
    tr = np.random.default_rng(1).integers(0, 6, size=(50, 40, 7)).astype(float) / 5.0
    res['rank_avg_equals_scipy'] = bool(np.allclose(rank_avg(tr), rankdata(tr, axis=1)))
    tok_def = b_tokens(True)        # as registered: uncertain tokens excluded by the iterator
    tok_all = b_tokens(False)       # the corrected construction keeps them for structure
    res['tokens'] = {'currier_b_default': len(tok_def), 'currier_b_with_uncertain': len(tok_all)}
    res['par_initial'] = {'tokens': sum(1 for t in tok_all if t.par_initial),
                          'not_line_initial': sum(1 for t in tok_all if t.par_initial and not t.line_initial),
                          'on_uncertain_word': sum(1 for t in tok_all if t.par_initial and '*' in t.word)}
    new = build_new(tok_all)
    old_all = build_old(tok_all)
    old_sets = {frozenset(id(t) for t in p['tokens']) for p in old_all}
    new_sets = [frozenset(id(t) for line in para for t in line) for fo in new for para in fo['paras']]
    res['partition'] = {'old_paragraphs': len(old_all), 'new_paragraphs': len(new_sets),
                        'new_identical_to_an_old_paragraph': sum(1 for s in new_sets if s in old_sets)}
    res['folios_first_line_not_par_initial'] = sum(1 for fo in new if not fo['paras'][0][0][0].par_initial)
    log(json.dumps(jd(res), indent=1))

    # reproduction of the registered construction (registered parser)
    reg = Parser('registered')
    par_old = build_old(tok_def)
    rows, meta = [], []
    for par in par_old:
        lines = sorted(set(t.line for t in par['tokens']))
        body = len(lines) - 1 if len(lines) > 1 else 0
        if body < MIN_BODY:
            continue
        ms = reg.morphs([t.word for t in par['tokens']])
        if len(ms) < MIN_MORPHS:
            continue
        rows.append(feat23(ms, body))
        meta.append((par['folio'], par['par_idx']))
    labels, centers, scaler, best_k, sil = zones(np.array(rows, float))
    p510 = json.loads(P510_JSON.read_text())
    regl = {(d['folio'], d['par_idx']): d['cluster'] for d in p510['paragraph_labels']}
    same = sum(1 for m, l in zip(meta, labels) if regl.get(m) == int(l))
    cen = scaler.inverse_transform(centers)
    rc = p510['T1_clustering']['centroids']
    try:
        regc = np.array([[rc[str(ci)][f] for f in F23] for ci in range(best_k)], float)
        maxdiff = float(np.abs(regc - cen).max())
    except Exception as e:
        maxdiff = f'centroid format not compared: {type(rc).__name__} {e}'
    res['reproduce_p510'] = {'paragraphs': len(meta), 'registered_paragraphs': len(regl), 'best_k': best_k,
                             'registered_best_k': p510['T1_clustering']['best_k'],
                             'labels_equal': same, 'centroid_max_abs_diff': maxdiff}
    log('P510 reproduction:', res['reproduce_p510'])

    folio_pars = defaultdict(list)
    for par in par_old:
        z = regl.get((par['folio'], par['par_idx']))
        if z is None:
            continue
        lines = sorted(set(t.line for t in par['tokens']))
        if len(lines) < 2:
            continue
        body = lines[1:]
        tl = set(body[-2:]) if len(body) >= 2 else set(body[-1:])
        il = set(body[:2]) if len(body) >= 2 else set(body[:1])
        tm = reg.morphs([t.word for t in par['tokens'] if t.line in tl])
        im = reg.morphs([t.word for t in par['tokens'] if t.line in il])
        ft, fi_ = P512.compute_features_for_tokens(tm), P512.compute_features_for_tokens(im)
        if ft is None:
            continue
        folio_pars[par['folio']].append({'idx': par['par_idx'], 'zone': z, 'ft': ft, 'fi': fi_})
    pairs = []
    for f, pl in sorted(folio_pars.items()):
        pl.sort(key=lambda p: p['idx'])
        for i in range(len(pl) - 1):
            if pl[i + 1]['fi'] is not None:
                pairs.append((f, pl[i], pl[i + 1]))
    from scipy.stats import spearmanr
    rho = spearmanr([a['ft']['e_frac'] for _, a, b in pairs], [b['fi']['e_frac'] for _, a, b in pairs])[0]
    fmode = {f: Counter(p['zone'] for p in pl).most_common(1)[0][0] for f, pl in folio_pars.items()}
    base = float(np.mean([fmode[f] == b['zone'] for f, a, b in pairs]))
    fp2 = {f: [p for p in pl if p['fi'] is not None] for f, pl in folio_pars.items()}
    fp2 = {f: pl for f, pl in fp2.items() if len(pl) >= 2}
    fme = {f: np.mean([v for p in pl for v in (p['ft']['e_frac'], p['fi']['e_frac'])]) for f, pl in fp2.items()}
    rt, ri = [], []
    for f, pl in fp2.items():
        for i in range(len(pl) - 1):
            rt.append(pl[i]['ft']['e_frac'] - fme[f])
            ri.append(pl[i + 1]['fi']['e_frac'] - fme[f])
    rres = spearmanr(rt, ri)[0]
    s512 = json.loads(P512_JSON.read_text())
    d512 = json.loads(P512D_JSON.read_text())
    res['reproduce_c1400'] = {
        'n_pairs': len(pairs), 'registered_n_pairs': s512['metadata']['n_pairs'],
        'e_rho': float(rho), 'registered_e_rho': s512['T5_thermal_continuity']['correlations']['e_frac']['rho'],
        'folio_mode_baseline': base, 'registered_baseline': s512['T1_kernel_prediction']['folio_mode_baseline'],
        'resid_e_rho': float(rres), 'registered_resid_e_rho': d512['T2_folio_controlled']['residualized_e']['rho'],
        'disamb_folios': len(fp2), 'registered_disamb_folios': d512['metadata']['n_folios']}
    log('C1400 reproduction:', res['reproduce_c1400'])

    # corrected construction: structure, zones and their stability (order-free)
    res['corrected'] = {}
    for arm in ARMS:
        D = Data(new, Parser(arm))
        st = D.structure()
        aris = []
        for rs in range(10):
            zl = zones(D.X23, k_fixed=K_PRIMARY, random_state=rs)[0]
            aris.append(adjusted_rand_score(D.ZONE, zl))
        st['k4_ari_across_seeds'] = {'mean': float(np.mean(aris)), 'min': float(np.min(aris))}
        res['corrected'][arm] = st
        log(arm, json.dumps(jd(st), indent=1))
    res['seconds'] = time.time() - t0
    dump('check808.json', res)


# ------------------------------------------------------------------------------------------------ plants and power
def zsim(D, cols):
    def z(M):
        sd = M.std(0)
        sd[sd == 0] = 1.0
        return (M - M.mean(0)) / sd
    S = z(D.TERM[:, cols]) @ z(D.INIT[:, cols]).T / len(cols)
    mask = (D.FOLIO[:, None] == D.FOLIO[None, :]) & ~np.eye(D.P, dtype=bool)
    return S / S[mask].std()


def plant_route(D, rng, sim, beta):
    """One surrogate order. The folio's first paragraph stays; every other slot is filled, in position order, from
    the original occupants of its own class (early / late), so the order stays within the EXCH-S orbit. A slot
    adjacent to the previous one (same block) takes candidate c with probability proportional to
    exp(beta * sim[previous, c]); other slots take one uniformly."""
    occ = D.slot_par.copy()
    for ids in D.folio_ids:
        rem = {c: [int(D.slot_par[s]) for s in ids if D.slot_cls[s] == c] for c in (1, 2)}
        prev_s, prev_o = None, None
        for s in ids:
            c = D.slot_cls[s]
            if c == 0:
                cur = int(D.slot_par[s])
            else:
                cand = rem[c]
                adj = (prev_s is not None and D.slot_pos[s] - D.slot_pos[prev_s] == 1
                       and D.slot_place[s] == D.slot_place[prev_s])
                if adj and beta != 0.0 and len(cand) > 1:
                    w = beta * sim[prev_o, cand]
                    w = np.exp(w - w.max())
                    j = int(rng.choice(len(cand), p=w / w.sum()))
                else:
                    j = int(rng.integers(len(cand)))
                cur = cand.pop(j)
            occ[s] = cur
            prev_s, prev_o = s, cur
    return occ


def plant_trend(D, rng, sigma):
    """One surrogate order with a position trend and no routing: the folio's first paragraph stays; the others are
    placed in descending order of (standardised whole-paragraph qo share + sigma * noise). C2112: qo share falls with
    paragraph position."""
    occ = D.slot_par.copy()
    for ids in D.folio_ids:
        free = ids[D.slot_cls[ids] != 0]
        if len(free) < 2:
            continue
        members = D.slot_par[free]
        score = D.QO_Z[members] + sigma * rng.standard_normal(len(members))
        occ[free] = members[np.argsort(-score)]
    return occ


def mde80(rows, side):
    """Smallest |mean effect| at which the interpolated power reaches POWER_MIN, on one side; None if never."""
    pts = sorted(((r['mean_effect'], r['power']) for r in rows if (r['beta'] > 0 if side > 0 else r['beta'] < 0)
                  or r['beta'] == 0), key=lambda x: abs(x[0]))
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        if y1 >= POWER_MIN > y0:
            w = (POWER_MIN - y0) / (y1 - y0)
            return float(abs(x0) + w * (abs(x1) - abs(x0)))
        if y0 >= POWER_MIN:
            return float(abs(x0))
    return None


def references(D, rng):
    """Order-free reference effects: half the same-paragraph excess. Uses each paragraph's own two windows and null
    means only (no adjacency statistic)."""
    TR, IR, _, Xd, pinv = D.residualize(D.slot_par)
    own = spearman_rows(TR[None], IR[None])[0]
    pairs = D.pairs[1]
    nullF = fl_null(D, D.slot_par, TR, IR, Xd, pinv, pairs, rng, R_REF, 'EXCH-S')
    nullS = chunked(lambda o: hits(D, o, pairs), lambda n: D.perms(D.slot_par, rng, n, 'EXCH-S'), R_REF)
    mF = nullF.mean(0)
    self_rate = float(np.mean(D.ZHAT == D.ZONE))
    return {'own_window_rho_mean': float(own.mean()), 'own_window_rho_kernel': float(own[K_IDX].mean()),
            'exchf_null_mean': float(mF.mean()), 'exchf_null_mean_kernel': float(mF[K_IDX].mean()),
            'zhat_self_rate': self_rate, 'exchs_null_hit_share': float(nullS.mean() / len(pairs)),
            'P1': REF_FRACTION * float(own.mean() - mF.mean()),
            'P3': REF_FRACTION * float(own[K_IDX].mean() - mF[K_IDX].mean()),
            'P2': REF_FRACTION * float(self_rate - nullS.mean() / len(pairs))}


def power():
    t0 = time.time()
    new = build_new(b_tokens(False))
    res = {'provenance': provenance(),
           'settings': {'R_cal': R_CAL, 'draws': CAL_DRAWS, 'betas': BETAS, 'trend_sigmas': TREND_SIGMAS,
                        'trend_draws': TREND_DRAWS, 'alpha_state': ALPHA_STATE, 'alpha_clause': ALPHA_CLAUSE,
                        'ref_fraction': REF_FRACTION, 'trend_max': TREND_MAX, 'power_min': POWER_MIN}}
    for i, arm in enumerate(ARMS):
        log('arm', arm)
        D = Data(new, Parser(arm))
        rng = np.random.default_rng(SEED + 1000 + i)
        refs = references(D, rng)
        log('  references', refs)
        sims = {'P1': zsim(D, list(range(len(F17)))), 'P3': zsim(D, K_IDX),
                'P2': (D.ZHAT[:, None] == D.ZONE[None, :]).astype(float)}
        curves = {}
        for t in PRIMARIES:
            rows = []
            for beta in BETAS:
                ps = {u: [] for u in PRIMARIES}
                eff = []
                for _ in range(CAL_DRAWS):
                    ev = evaluate(D, plant_route(D, rng, sims[t], beta), rng, R_CAL)
                    for u in PRIMARIES:
                        ps[u].append(ev[u]['p'])
                    eff.append(ev[t]['excess'])
                eff = np.array(eff)
                rows.append({'beta': beta, 'mean_effect': float(eff.mean()), 'sd_effect': float(eff.std()),
                             'power': float(np.mean(np.array(ps[t]) < ALPHA_STATE)),
                             'rejection_all': {u: float(np.mean(np.array(ps[u]) < ALPHA_STATE)) for u in PRIMARIES}})
                log(f'   {t} plant beta {beta:+.2f}: effect {eff.mean():+.4f} power {rows[-1]["power"]:.3f} '
                    f'(all {rows[-1]["rejection_all"]})')
            curves[t] = rows
            res.setdefault(arm, {})['curves'] = curves
            dump('power808_partial.json', res)
        trend = {}
        for sigma in TREND_SIGMAS:
            rej = {u: [] for u in ('P0',) + PRIMARIES}
            for _ in range(TREND_DRAWS):
                ev = evaluate(D, plant_trend(D, rng, sigma), rng, R_CAL, want=('P0',) + PRIMARIES)
                for u in rej:
                    rej[u].append(ev[u]['p'] < (ALPHA_CLAUSE if u == 'P0' else ALPHA_STATE))
            trend[sigma] = {u: float(np.mean(v)) for u, v in rej.items()}
            log(f'   trend sigma {sigma}: rejection {trend[sigma]}')
        mde = {t: {'positive': mde80(curves[t], +1), 'negative': mde80(curves[t], -1)} for t in PRIMARIES}
        powered = {t: (mde[t]['positive'] is not None and mde[t]['positive'] <= refs[t]
                       and mde[t]['negative'] is not None and mde[t]['negative'] <= refs[t]) for t in PRIMARIES}
        trend_max = {t: max(trend[s][t] for s in TREND_SIGMAS) for t in PRIMARIES}
        size = {t: [r for r in curves[t] if r['beta'] == 0.0][0]['power'] for t in PRIMARIES}
        certified = {t: trend_max[t] <= TREND_MAX and size[t] <= TREND_MAX for t in PRIMARIES}
        res[arm] = {'structure': D.structure(), 'references': refs, 'curves': curves, 'trend': trend,
                    'mde80': mde, 'powered': powered, 'trend_max': trend_max, 'size': size, 'certified': certified}
        log(f'  MDE80 {mde}\n  powered {powered}\n  trend max {trend_max}\n  certified {certified}')
        dump('power808_partial.json', res)
    res['seconds'] = time.time() - t0
    dump('power808.json', res)


# ------------------------------------------------------------------------------------------------ locked analysis
def analyze(D, occ_row, rng, R, R_desc, seed_rng, r_seed=R_SEED):
    """Everything the locked run reports for one arm, on the order occ_row (the identity for the locked run)."""
    out = {'structure': D.structure()}
    ev = evaluate(D, occ_row, rng, R, want=('P0',) + PRIMARIES, rev=True)
    out['coefs'] = {k: {NUISANCE[j]: {F17[i]: float(v[j, i]) for i in range(len(F17))} for j in range(len(NUISANCE))}
                    for k, v in ev['coefs'].items()}
    for t in ('P0',) + PRIMARIES:
        out[t] = ev[t]
    out['S1'] = ev['S1']
    log('  P0', {k: v for k, v in ev['P0'].items()})
    for t in PRIMARIES:
        log(f'  {t}', {k: v for k, v in ev[t].items() if k != 'per_feature'})
    log('  S1', ev['S1'])
    # seed band
    for t in ('P0',) + PRIMARIES:
        a = ALPHA_CLAUSE if t == 'P0' else ALPHA_STATE
        out[t]['seed_band'] = abs(out[t]['p'] - a) <= SEED_BAND
        if out[t]['seed_band']:
            ev2 = evaluate(D, occ_row, seed_rng, r_seed, want=(t,))
            out[t]['p_R100k'] = ev2[t]['p']
            out[t]['seed_uncertain'] = abs(ev2[t]['p'] - a) <= SEED_BAND_FINAL
            log(f'  {t} in the seed band: p at R=100k {ev2[t]["p"]}')
    out['p_final'] = {t: out[t].get('p_R100k', out[t]['p']) for t in ('P0',) + PRIMARIES}

    # S3 descriptives
    obs = occ_row[None, :]
    S3 = {}

    def gen(mode):
        return lambda n: D.perms(occ_row, rng, n, mode)
    lags = {}
    for L in (1, 2, 3):
        pl = D.pairs[L]
        if len(pl) < 10:
            lags[L] = {'pairs': int(len(pl)), 'skipped': True}
            continue
        r = rho_pairs(D.TERM, D.INIT, obs, pl)[0]
        nl = chunked(lambda o: rho_pairs(D.TERM, D.INIT, o, pl), gen('EXCH'), R_desc)
        lags[L] = {'pairs': int(len(pl)), 'T_raw': float(r.mean()), 'T_null_mean': float(nl.mean(1).mean()),
                   'T_p': p_two(nl.mean(1), float(r.mean())), 'e_rho': float(r[E_IDX]),
                   'e_null_mean': float(nl[:, E_IDX].mean()), 'e_p': p_two(nl[:, E_IDX], float(r[E_IDX]))}
    S3['lags_raw_EXCH'] = lags
    p1 = D.pairs[1]
    re_obs = float(rho_pairs(D.ER_T, D.ER_I, obs, p1)[0, 0])
    nre = chunked(lambda o: rho_pairs(D.ER_T, D.ER_I, o, p1)[:, 0], gen('EXCH'), R_desc)
    S3['folio_residualised_e'] = {'rho': re_obs, 'null_mean': float(nre.mean()), 'p': p_two(nre, re_obs)}
    ag = float((D.ZONE[obs[:, p1[:, 0]]] == D.ZONE[obs[:, p1[:, 1]]]).sum())
    nag = chunked(lambda o: (D.ZONE[o[:, p1[:, 0]]] == D.ZONE[o[:, p1[:, 1]]]).sum(1).astype(float),
                  gen('EXCH-S'), R_desc)
    S3['zone_agreement_EXCH_S'] = {'agree': ag, 'null_mean': float(nag.mean()), 'p': p_two(nag, ag)}
    c2 = float(chi2_rows(D.TAIL[obs[:, p1[:, 0]]], D.ZONE[obs[:, p1[:, 1]]], 3, K_PRIMARY)[0])
    nc2 = chunked(lambda o: chi2_rows(D.TAIL[o[:, p1[:, 0]]], D.ZONE[o[:, p1[:, 1]]], 3, K_PRIMARY),
                  gen('EXCH-S'), R_desc)
    S3['tail_chi2_EXCH_S'] = {'chi2': c2, 'null_mean': float(nc2.mean()), 'p_upper': p_upper(nc2, c2)}
    hk = {}
    for k in K_ZONES:
        if k == K_PRIMARY:
            continue
        h = float(hits(D, obs, p1, k)[0])
        nk = chunked(lambda o: hits(D, o, p1, k), gen('EXCH-S'), R_desc)
        hk[k] = {'hits': h, 'null_mean': float(nk.mean()), 'excess_share': (h - float(nk.mean())) / len(p1),
                 'p': p_two(nk, h)}
    S3['P2_other_k_EXCH_S'] = hk
    # method cross-check: all three primaries under EXCH-F (first paragraph fixed, classes not kept)
    TR, IR, _, Xd, pinv = D.residualize(occ_row)
    r = rho_pairs(TR, IR, obs, p1)[0]
    nF1 = fl_null(D, occ_row, TR, IR, Xd, pinv, p1, rng, R_desc, 'EXCH-F')
    h = float(hits(D, obs, p1)[0])
    nF = chunked(lambda o: hits(D, o, p1), gen('EXCH-F'), R_desc)
    S3['cross_method_EXCH_F'] = {'P1': summ(r.mean(), nF1.mean(1)), 'P3': summ(r[K_IDX].mean(),
                                                                              nF1[:, K_IDX].mean(1)),
                                 'P2': summ(h, nF, n=len(p1))}
    # two-paragraph folios removed
    keep = np.array([len(D.folio_ids[D.slot_folio[a]]) != 2 for a, b in p1])
    ev3 = evaluate(D, occ_row, rng, R_desc, pairs=p1[keep])
    S3['without_two_paragraph_folios'] = {t: ev3[t] for t in PRIMARIES}
    S3['without_two_paragraph_folios']['n_pairs'] = int(keep.sum())
    for t in PRIMARIES:
        S3['without_two_paragraph_folios'][t].pop('per_feature', None)
    # leave-one-out folio mode against the terminal-state zone
    lh = ln = 0
    for a, b in p1:
        pa, pb = occ_row[a], occ_row[b]
        others = [int(D.ZONE[occ_row[s]]) for s in D.folio_ids[D.slot_folio[b]] if s != b]
        if not others:
            continue
        cnt = Counter(others)
        top = max(cnt.values())
        lh += int(min(z for z, c in cnt.items() if c == top) == D.ZONE[pb])
        ln += 1
    S3['loo_folio_mode_accuracy'] = lh / ln if ln else None
    S3['zhat_hit_rate'] = float(hits(D, obs, p1)[0] / len(p1))
    # S4: matched separation inside long paragraphs (two-line windows one line apart) against the boundary
    g = [r_['gap'] for r_ in D.rec if r_['gap'] is not None]
    if len(g) >= 10:
        A = np.array([x[0] for x in g], float)[None]
        B = np.array([x[1] for x in g], float)[None]
        w = spearman_rows(A, B)[0]
        S3['S4_matched_separation'] = {'paragraphs': len(g), 'within_rho_mean': float(w.mean()),
                                       'within_rho_kernel': float(w[K_IDX].mean()),
                                       'across_boundary_raw_T': out['P0']['obs']}
    out['S3'] = S3
    log('  S3', json.dumps(jd(S3)))
    return out


def label_primary(t, r, s1, cert, powered, p):
    if r.get('seed_uncertain'):
        return 'SEED-UNCERTAIN'
    if p < ALPHA_STATE:
        pos = r['excess'] > 0
        if t == 'P2':
            sign = 'NEXT ZONE PREDICTED' if pos else 'NEXT ZONE ANTI-PREDICTED'
        else:
            sign = 'CONTINUITY' if pos else 'ALTERNATION'
        pd = s1['p_upper'] if pos else s1['p_lower']
        dirn = ('FORWARD > CROSSED' if pos else 'FORWARD < CROSSED') if pd < ALPHA_CLAUSE \
            else 'FORWARD NOT DIFFERENT FROM CROSSED'
        if not cert:
            return f'{sign}; NOT SHOWN BEYOND POSITION (adjustment not certified; {dirn})'
        return f'{sign} BEYOND POSITION AND WINDOW SIZE ({dirn})'
    return 'NOT DETECTED' if powered else 'UNRESOLVED (below power)'


def verdict(r, pw):
    """The reading rule (PRE_REGISTRATION.md section 8)."""
    lab = {}
    lab['shared_environment_clause'] = ('NOT EXCHANGEABLE' if r['p_final']['P0'] < ALPHA_CLAUSE
                                        else 'EXCHANGEABILITY NOT REJECTED')
    sig = []
    for t in PRIMARIES:
        lab[t] = label_primary(t, r[t], r['S1'][t], pw['certified'][t], pw['powered'][t], r['p_final'][t])
        if 'BEYOND POSITION AND WINDOW SIZE' in lab[t]:
            sig.append(t)
    if sig:
        overall = 'CONTRADICTED'
    elif all(lab[t] == 'NOT DETECTED' for t in PRIMARIES):
        overall = 'UPHELD (BOUNDED)'
    else:
        overall = 'UNRESOLVED'
    lab['state_clause'] = overall
    fr = r['S3']['folio_residualised_e']
    lab['alternation_minus_0161'] = ('WITHIN ITS NULL' if fr['p'] >= ALPHA_CLAUSE
                                     else f"OUTSIDE ITS NULL ({fr['rho']:+.3f} vs {fr['null_mean']:+.3f})")
    lab['C1400'] = overall
    lab['bounds_MDE80'] = pw['mde80']
    return lab


def locked():
    t0 = time.time()
    pw = json.loads((OUT / 'power808.json').read_text())
    me = sha(Path(__file__))
    assert pw['provenance']['state808'] == me, 'power808.json was made by a different state808.py'
    new = build_new(b_tokens(False))
    res = {'provenance': provenance(), 'power_file_sha': sha(OUT / 'power808.json')}
    for i, arm in enumerate(ARMS):
        log('arm', arm)
        D = Data(new, Parser(arm))
        r = analyze(D, D.slot_par, np.random.default_rng(SEED + i), R_LOCK, R_DESC,
                    np.random.default_rng(SEED + 50 + i))
        r['verdict'] = verdict(r, pw[arm])
        res[arm] = r
        log('  verdict', r['verdict'])
        dump('locked808.json', res)       # interim
    reg, cur = res['registered']['verdict'], res['current']['verdict']
    keys = ('C1400', 'P1', 'P2', 'P3', 'shared_environment_clause')
    res['decision'] = {'decides': 'registered', **{k: reg[k] for k in keys},
                       'parser_dependent': any(reg[k] != cur[k] for k in keys)}
    res['seconds'] = time.time() - t0
    log('DECISION', res['decision'])
    dump('locked808.json', res)


def dry():
    """The locked analysis on one EXCH-F surrogate order per arm (small R). The manuscript's order is not used."""
    t0 = time.time()
    new = build_new(b_tokens(False))
    res = {'note': 'DRY RUN on a surrogate (EXCH-F) order; not a result', 'provenance': provenance()}
    dummy = {'certified': {t: True for t in PRIMARIES}, 'powered': {t: False for t in PRIMARIES},
             'mde80': None}
    for i, arm in enumerate(ARMS):
        D = Data(new, Parser(arm))
        occ = D.perms(D.slot_par, np.random.default_rng(99 + i), 1, 'EXCH-F')[0]
        r = analyze(D, occ, np.random.default_rng(SEED + 100 + i), 500, 200, np.random.default_rng(7), r_seed=1000)
        r['verdict'] = verdict(r, dummy)
        res[arm] = r
    res['seconds'] = time.time() - t0
    dump('dry808.json', res)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--check', action='store_true')
    g.add_argument('--dry', action='store_true')
    g.add_argument('--power', action='store_true')
    g.add_argument('--locked', action='store_true')
    a = ap.parse_args()
    idle()
    if a.check:
        check()
    elif a.dry:
        dry()
    elif a.power:
        power()
    else:
        locked()
