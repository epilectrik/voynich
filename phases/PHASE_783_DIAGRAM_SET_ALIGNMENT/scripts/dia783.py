#!/usr/bin/env python3
"""PHASE_783 -- do diagrams with the same number of parts carry the same forms in the same cyclic order?

Library (v2, after the lean-expert design audit): set definitions (ZL loci), loader, word normalisation and
scoring, the dihedral alignment statistic, permutation references, family tests, verdict logic, and the plant and
structured-null models used for the calibration.

A set is an ordered cyclic list of K items; an item is the words of one locus (or one sector). Two sets of equal K
on DIFFERENT pages are compared under all 2K rotations and reflections. Nothing here reads meaning.
"""
from __future__ import annotations

import re
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
ZL = ROOT / 'data/transcriptions/reference/ZL_official.txt'
GLYPH_RE = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')

# ------------------------------------------------------------------------------------------------- set definitions
# (name, folio, first locus, last locus, mode). mode 'locus': one item per locus. mode 'sector': a new item starts
# at every @Pb locus and takes all following +Pb / +L0 loci.
SETS12 = [
    ('A1_f67r1_radii', 'f67r1', 8, 19, 'locus'),
    ('A2_f67r2_red_outer', 'f67r2', 1, 12, 'locus'),
    ('A3_f67r2_sectors', 'f67r2', 13, 51, 'sector'),
    ('A4_f67r2_face_labels', 'f67r2', 52, 63, 'locus'),
    ('A5_f67v1_outer', 'f67v1', 1, 12, 'locus'),
    ('A6_f68v2_radii', 'f68v2', 7, 18, 'locus'),
]
SETS8 = [
    ('B2_f67v2_radii', 'f67v2', 11, 18, 'locus'),
    ('B3_f68v1_radii', 'f68v1', 3, 10, 'locus'),
    ('B4_f68r3_radii', 'f68r3', 2, 9, 'locus'),
    ('B5_f68v3_spirals', 'f68v3', 6, 13, 'locus'),
]
FAMILIES = {'K12': (12, SETS12), 'K8': (8, SETS8)}
FOLIO = {s[0]: s[1] for s in SETS12 + SETS8}
ZODIAC_PAGES = ['f70v2', 'f70v1', 'f71r', 'f71v', 'f72r1', 'f72r2', 'f72r3', 'f72v3', 'f72v2', 'f72v1', 'f73r',
                'f73v']

ALPHA_TEST = 0.0025      # each of the four family tests (2 families x 2 combinations); total <= 0.01
ALPHA_GUARD = 0.01       # the guard on the leave-one-position-out statistic
R_REF = 4000             # reference permutations per pair (calibration and run use the same value)
J_REF = 4000             # joint permutations per family (calibration and run use the same value)


def _check_disjoint():
    seen = {}
    for name, folio, lo, hi, _ in SETS12 + SETS8:
        for n in range(lo, hi + 1):
            assert (folio, n) not in seen, f'locus {folio}.{n} in both {seen[(folio, n)]} and {name}'
            seen[(folio, n)] = name


_check_disjoint()


def clean(text):
    text = re.sub(r'<![^>]*>', '', text)
    text = text.replace('<%>', '').replace('<$>', '').replace('<->', '.')
    text = re.sub(r'\[([^\]:]*)(:[^\]]*)?\]', r'\1', text)
    text = text.replace('{', '').replace('}', '')
    text = re.sub(r'@\d+;', '?', text)
    return re.sub(r'<[^>]*>', '', text)


def split_words(text):
    """Words split at definite spaces; uncertain spaces (commas) joined."""
    return [''.join(p.split(',')) for p in clean(text).split('.') if p.replace(',', '')]


def _loci(folio):
    out = []
    for raw in open(ZL, encoding='utf-8', errors='replace'):
        m = re.match(r'^<(f\w+)\.(\d+),([@+=*&~])(\w+)>\s+(.*)$', raw.rstrip('\n'))
        if m and m.group(1) == folio:
            out.append((int(m.group(2)), m.group(3), m.group(4), m.group(5)))
    return out


def load_set(spec):
    name, folio, lo, hi, mode = spec
    items = []
    for num, mark, kind, body in _loci(folio):
        if not lo <= num <= hi:
            continue
        ws = split_words(body)
        if mode == 'sector':
            if mark == '@' and kind == 'Pb':
                items.append([])
            assert items, f'{name}: sector text before the first @Pb'
            items[-1].extend(ws)
        else:
            items.append(ws)
    return items


def load_family(fam):
    K, specs = FAMILIES[fam]
    sets = {}
    for spec in specs:
        items = load_set(spec)
        assert len(items) == K, f'{spec[0]}: {len(items)} items, expected {K}'
        assert all(len(it) >= 1 for it in items), f'{spec[0]}: empty item'
        sets[spec[0]] = items
    return sets


def _text_words(pages=None, lang=None, kinds='P'):
    """Readable words, in file order, per page: from the given pages, or from every page of Currier language lang;
    loci whose type starts with one of kinds."""
    out, cur, keep = {}, None, False
    for raw in open(ZL, encoding='utf-8', errors='replace'):
        m = re.match(r'^<(f\w+)>\s+<!(.*)>', raw)
        if m:
            cur = m.group(1)
            L = re.search(r'\$L=(\w)', m.group(2))
            keep = (cur in pages) if pages is not None else (L is not None and L.group(1) == lang)
            continue
        if not keep:
            continue
        m = re.match(r'^<(f\w+)\.(\w+),([@+=*&~])(\w+)>\s+(.*)$', raw.rstrip('\n'))
        if not m or m.group(4)[0] not in kinds:
            continue
        out.setdefault(cur, []).extend(w for w in split_words(m.group(5)) if re.fullmatch(r'[a-z]+', w))
    return out


def zodiac_ring_text():
    """Ring-text words (C / R loci) of the zodiac pages, per page in file order. None of the tested sets is there."""
    return _text_words(pages=set(ZODIAC_PAGES), kinds='CR')


def zodiac_pool():
    t = zodiac_ring_text()
    return [w for p in ZODIAC_PAGES for w in t.get(p, [])]


def b_paragraph_text():
    """Currier B paragraph words per page, in file order (for the drift null)."""
    return {p: ws for p, ws in _text_words(lang='B', kinds='P').items() if len(ws) >= 150}


# --------------------------------------------------------------------------------------------------- normalisation
def n0(w):
    return w


def n1(w):
    """Free-variation layer collapsed: e-runs -> e, i-runs -> i."""
    return re.sub(r'i+', 'i', re.sub(r'e+', 'e', w))


def n2(w):
    """Maximal collapse: N1 plus sh -> ch, benched gallows -> ckh, t/p/f -> k."""
    w = n1(w).replace('sh', 'ch')
    w = re.sub(r'c[tkpf]h', 'ckh', w)
    return re.sub(r'[tpf]', 'k', w)


NORMS = {'N0': n0, 'N1': n1, 'N2': n2}


def units(w):
    return GLYPH_RE.findall(w)


def _lev1(a, b):
    """True if unit sequences a and b are within Levenshtein distance 1 (and not identical)."""
    la, lb = len(a), len(b)
    if abs(la - lb) > 1 or a == b:
        return False
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def word_score(u, v):
    """u, v: tuples of glyph units of two normalised words. 1.0 identical with >= 3 units; 0.5 both >= 4 units and
    one unit apart; else 0 (identical words of fewer than 3 units score 0). A word with an unreadable glyph scores
    0."""
    if '?' in u or '?' in v or '*' in u or '*' in v:
        return 0.0
    if u == v:
        return 1.0 if len(u) >= 3 else 0.0
    if len(u) >= 4 and len(v) >= 4 and _lev1(u, v):
        return 0.5
    return 0.0


def item_forms(items, norm):
    """For each item, the unit tuples of its words plus (multi-word items) its joined form, keeping only forms that
    occur in exactly one item of this set (the repeated-form filter)."""
    raw = []
    for it in items:
        forms = {tuple(units(norm(w))) for w in it}
        if len(it) > 1:
            forms.add(tuple(units(norm(''.join(it)))))
        raw.append(forms)
    count = {}
    for forms in raw:
        for f in forms:
            count[f] = count.get(f, 0) + 1
    return [[f for f in forms if count[f] == 1] for forms in raw]


def score_matrix(X, Y, norm=n1):
    fx, fy = item_forms(X, norm), item_forms(Y, norm)
    S = np.zeros((len(X), len(Y)))
    for i, a in enumerate(fx):
        for j, b in enumerate(fy):
            S[i, j] = max((word_score(u, v) for u in a for v in b), default=0.0)
    return S


# ------------------------------------------------------------------------------------------------------ statistic
def align_index(K):
    """(2K, K) column indices: alignment a maps position i of X to column idx[a, i] of Y (K rotations, then K
    reflections)."""
    i = np.arange(K)
    rot = (i[None, :] + i[:, None]) % K
    ref = (i[:, None] - i[None, :]) % K
    return np.vstack([rot, ref])


def stats_batch(S, px, py, idx):
    """S (K,K); px, py (R,K) permutations of X and Y positions. Returns T, To (R,), and the best alignment for T.
    T = max over alignments of the summed score; To = max over alignments of (sum minus the largest single term)."""
    K = S.shape[0]
    M = S[px[:, :, None], py[:, None, :]]                       # (R,K,K)
    terms = M[:, np.arange(K)[None, :], idx]                    # (R,2K,K)
    sums = terms.sum(-1)
    T = sums.max(-1)
    To = (sums - terms.max(-1)).max(-1)
    return T, To, sums.argmax(-1)


def perms(rng, R, K):
    return np.argsort(rng.random((R, K)), axis=1)


def pvals(ref_sorted, obs):
    """Upper-tail p of obs against a sorted reference sample, with the +1 correction; ties count as 'as large'."""
    obs = np.atleast_1d(obs)
    ge = len(ref_sorted) - np.searchsorted(ref_sorted, obs - 1e-9, side='left')
    return (1.0 + ge) / (len(ref_sorted) + 1.0)


def confirmatory_pairs(names, folio=FOLIO):
    """Pairs of sets on different pages. Same-page pairs are geometrically registered and are descriptive only."""
    return [(a, b) for a, b in combinations(range(len(names)), 2) if folio[names[a]] != folio[names[b]]]


def family_test(sets, rng, R=R_REF, J=J_REF, norm=n1, want_detail=False):
    """sets: dict name -> list of K items (each a list of words). Family tests over the cross-page pairs: minP and
    Fisher on T, their guards on the leave-one-out To, and optionally per-pair detail (same-page pairs included
    there, flagged)."""
    names = list(sets)
    K = len(sets[names[0]])
    idx = align_index(K)
    ident = np.arange(K)[None, :]
    conf = confirmatory_pairs(names)
    allp = list(combinations(range(len(names)), 2)) if want_detail else conf
    joint = [perms(rng, J, K) for _ in names]                   # one permutation per set per joint draw
    obs_p, obs_po, null_p, null_po, detail = [], [], [], [], []
    for a, b in allp:
        S = score_matrix(sets[names[a]], sets[names[b]], norm)
        refT, refTo, _ = stats_batch(S, perms(rng, R, K), perms(rng, R, K), idx)      # both orders permuted
        refT.sort(); refTo.sort()
        T, To, best = stats_batch(S, ident, ident, idx)
        pT, pTo = pvals(refT, T)[0], pvals(refTo, To)[0]
        if (a, b) in conf:
            nT, nTo, _ = stats_batch(S, joint[a], joint[b], idx)
            obs_p.append(pT); obs_po.append(pTo)
            null_p.append(pvals(refT, nT)); null_po.append(pvals(refTo, nTo))
        if want_detail:
            al = int(best[0])
            sc = [float(S[i, idx[al][i]]) for i in range(K)]
            detail.append({'pair': [names[a], names[b]], 'confirmatory': (a, b) in conf, 'T': float(T[0]),
                           'To': float(To[0]), 'p_T': float(pT), 'p_To': float(pTo),
                           'null_mean_T': float(refT.mean()), 'null_q99_T': float(np.quantile(refT, 0.99)),
                           'alignment': {'kind': 'rotation' if al < K else 'reflection', 'shift': int(al % K)},
                           'aligned_scores': sc, 'n_identical': sc.count(1.0), 'n_one_off': sc.count(0.5),
                           'unordered_max_score': float(S.max(1).sum())})
    obs_p, obs_po = np.array(obs_p), np.array(obs_po)
    null_p, null_po = np.array(null_p), np.array(null_po)       # (pairs, J)
    star = int(obs_p.argmin())                                  # the pair that carries minP
    minp = (1.0 + np.sum(null_p.min(0) <= obs_p.min() + 1e-12)) / (J + 1.0)
    # guard for minP: the SAME pair's leave-one-out p, single-step adjusted over the pairs
    minp_guard = (1.0 + np.sum(null_po.min(0) <= obs_po[star] + 1e-12)) / (J + 1.0)
    fisher = (1.0 + np.sum(-np.log(null_p).sum(0) >= -np.log(obs_p).sum() - 1e-9)) / (J + 1.0)
    fisher_guard = (1.0 + np.sum(-np.log(null_po).sum(0) >= -np.log(obs_po).sum() - 1e-9)) / (J + 1.0)
    out = {'K': K, 'n_sets': len(names), 'n_pairs': len(conf), 'minP': float(minp),
           'minP_guard': float(minp_guard), 'Fisher': float(fisher), 'Fisher_guard': float(fisher_guard),
           'best_pair': [names[conf[star][0]], names[conf[star][1]]], 'best_pair_p': float(obs_p.min())}
    if want_detail:
        out['pairs'] = detail
    return out


CORR, UNRES, NOTDET = 'ORDERED CORRESPONDENCE', 'NOT RESOLVED (one position or one repeated form)', \
    'NOT DETECTED (bounded)'


def verdict(r):
    """Verdict for one family from its family_test output. Returns (verdict, firing tests that passed the guard,
    firing tests)."""
    fired = [t for t in ('minP', 'Fisher') if r[t] < ALPHA_TEST]
    guarded = [t for t in fired if r[t + '_guard'] < ALPHA_GUARD]
    return (CORR if guarded else UNRES if fired else NOTDET), guarded, fired


# ------------------------------------------------------------------------------------- plant and structured nulls
def edits(w, rng, lam):
    """Poisson(lam) attempted spelling-variant edits (some are no-ops); the PHASE_772 edit model."""
    ops = ['e', 'i', 'chsh', 'gallows', 'init', 'end']
    for _ in range(rng.poisson(lam)):
        op = ops[rng.integers(len(ops))]
        if op in ('e', 'i'):
            m = [x.start() for x in re.finditer(op + '+', w)]
            if m:
                j = m[rng.integers(len(m))]
                run = re.match(op + '+', w[j:]).group(0)
                new = op * max(1, len(run) + (1 if rng.random() < 0.5 else -1))
                w = w[:j] + new + w[j + len(run):]
        elif op == 'chsh':
            if 'ch' in w or 'sh' in w:
                w = w.replace('ch', 'sh', 1) if 'ch' in w and rng.random() < 0.5 else w.replace('sh', 'ch', 1)
        elif op == 'gallows':
            m = [x.start() for x in re.finditer(r'[ktpf]', w)]
            if m:
                j = m[rng.integers(len(m))]
                w = w[:j] + 'ktpf'[rng.integers(4)] + w[j + 1:]
        elif op == 'init':
            if w and w[0] in 'oyq':
                w = 'oyq'[rng.integers(3)] + w[1:] if rng.random() < 0.7 else w[1:]
            else:
                w = 'o' + w
        elif op == 'end':
            for a, bs in (('dy', ['y', 'ey']), ('ey', ['y', 'dy']), ('y', ['dy', 'ey']), ('l', ['r', 'm']),
                          ('r', ['l', 'm']), ('m', ['l', 'r'])):
                if w.endswith(a):
                    w = w[: -len(a)] + bs[rng.integers(2)]
                    break
    return w or 'o'


def _dihedral(rng, K):
    s, refl = int(rng.integers(K)), bool(rng.integers(2))
    i = np.arange(K)
    return (s - i) % K if refl else (i + s) % K


def _fill(sizes, pool, rng):
    return {n: [[pool[rng.integers(len(pool))] for _ in range(c)] for c in sizes[n]] for n in sizes}


def simulate(sizes, pool, name_pool, rng, model='null', phi=0.0, lam=0.0, texts=None):
    """sizes: dict set name -> list of K word counts in file order (the only thing taken from the real sets).
    Returns (sets, info). Unless stated, every item is filled with words drawn token-weighted from pool.
      'null'      nothing shared;
      'pair'      two sets on different pages name the same things at round(phi*K) positions, in a random rotation
                  or reflection; the name is one word of the item, copied with Poisson(lam) spelling edits;
      'all'       every set carries round(phi*K) names of one master list of K (chosen independently per set), each
                  with Poisson(lam) edits, in its own rotation or reflection;
      'periodic'  structured null: two cross-page sets carry one and the same word at every third (K = 12) or
                  second (K = 8) position, starting at a random offset in each;
      'start'     structured null: every set has the same word in its first item;
      'drift'     structured null: each set is consecutive running text from one page of texts (dict page -> words),
                  a different page per set, cut into items by the sizes.
    Names are drawn from name_pool (words of at least 4 glyph units), without replacement."""
    names = list(sizes)
    K = len(sizes[names[0]])
    info = {}
    if model == 'drift':
        pages = [p for p in texts if len(texts[p]) >= max(sum(s) for s in sizes.values())]
        pick = rng.choice(len(pages), len(names), replace=False)
        sets = {}
        for n, j in zip(names, pick):
            ws = texts[pages[j]]
            o = int(rng.integers(len(ws) - sum(sizes[n]) + 1))
            sets[n] = []
            for c in sizes[n]:
                sets[n].append(list(ws[o:o + c])); o += c
        return sets, info
    sets = _fill(sizes, pool, rng)
    conf = confirmatory_pairs(names)
    if model == 'null':
        return sets, info
    if model == 'start':
        w = name_pool[rng.integers(len(name_pool))]
        for n in names:
            sets[n][0][0] = w
        return sets, info
    if model == 'periodic':
        a, b = conf[rng.integers(len(conf))]
        w, step = name_pool[rng.integers(len(name_pool))], (3 if K == 12 else 2)
        for n in (names[a], names[b]):
            for i in range(int(rng.integers(step)), K, step):
                sets[n][i][rng.integers(len(sets[n][i]))] = w
        return sets, info
    m = int(round(phi * K))
    master = [name_pool[j] for j in rng.choice(len(name_pool), K, replace=False)]
    if model == 'pair':
        a, b = conf[rng.integers(len(conf))]
        chosen, info['pair'] = [names[a], names[b]], [names[a], names[b]]
        shared_pos = rng.choice(K, m, replace=False)
    else:
        chosen, shared_pos = names, None
    for n in chosen:
        place = _dihedral(rng, K)                               # thing i sits at position place[i] of this set
        things = shared_pos if model == 'pair' else rng.choice(K, m, replace=False)
        for i in things:
            item = sets[n][place[i]]
            item[rng.integers(len(item))] = edits(master[i], rng, lam)
    return sets, info
