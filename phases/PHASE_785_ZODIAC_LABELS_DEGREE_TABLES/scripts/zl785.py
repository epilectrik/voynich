#!/usr/bin/env python3
"""PHASE_785 library: zodiac figure labels against medieval per-degree tables.

Question: read one label per degree, are labels of degrees in the same table category more alike than labels of
degrees in different categories? Null: the table rows are exchanged between signs (labels and positions fixed).

Nothing happens on import (no label is loaded, no table is read).
"""
from __future__ import annotations

import itertools
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
ZL = ROOT / 'data/transcriptions/reference/ZL_official.txt'
TABLES = ROOT / 'phases/PHASE_773_ZODIAC_DEGREE_TABLES/data/degree_tables.json'
sys.path.insert(0, str(ROOT / 'phases/PHASE_783_DIAGRAM_SET_ALIGNMENT/scripts'))
import dia783 as d783  # noqa: E402  (units, n1, edits, zodiac_pool; nothing runs on import)

PAGES = {'Pisces': ['f70v2'], 'Aries': ['f70v1', 'f71r'], 'Taurus': ['f71v', 'f72r1'], 'Gemini': ['f72r2'],
         'Cancer': ['f72r3'], 'Leo': ['f72v3'], 'Virgo': ['f72v2'], 'Libra': ['f72v1'], 'Scorpio': ['f73r'],
         'Sagittarius': ['f73v']}
SIGNS = list(PAGES)
NS = len(SIGNS)
PAGE_SIGN = {p: s for s, ps in PAGES.items() for p in ps}

# primary source per table (fixed before the tables were opened; SOURCES.md names Alcabitius 1485 as the baseline)
ALC = 'Alcabitius_Venice_1485_Ratdolt_Saxonia'
PRIMARY = {'masc_fem': ('masculine_feminine', ALC), 'light_dark': ('light_dark_smoky_void', ALC),
           'terms': ('terms_egyptian', ALC), 'faces': ('faces_decans', ALC),
           'monomoiria': ('monomoiria', 'Paulus_Alexandrinus_Wittenberg_1586_rule_in_text')}
# the eight confirmatory tests: (table, pair type). faces and monomoiria have no within-sign test (their partition
# of the 30 degrees is the same in every sign, so exchanging rows cannot change it).
TESTS = [(t, k) for t in PRIMARY for k in ('within', 'cross') if not (t in ('faces', 'monomoiria') and k == 'within')]
CONVENTIONS = list(itertools.product(('out', 'in'), ('cw', 'ccw'), ('written', 'noon'), ('ms', 'swap')))
ALPHA = 0.01           # the one omnibus test
ALPHA_GUARD = 0.05     # each leave-one-sign-out omnibus
NPERM = 5000           # calibration and run use the same value


# ------------------------------------------------------------------------------------------------------- labels
def clean(text):
    text = re.sub(r'<![^>]*>', '', text)
    text = text.replace('<%>', '').replace('<$>', '').replace('<->', '')
    text = re.sub(r'\[([^\]:]*)(:[^\]]*)?\]', r'\1', text)
    text = text.replace('{', '').replace('}', '')
    text = re.sub(r'@\d+;', '?', text)
    return re.sub(r'<[^>]*>', '', text)


def load_slots(with_forms=True):
    """One dict per zodiac figure label in ZL order: page, sign, ring (0 = top-row arc), clock, readable, form.
    Unreadable labels keep their slot. with_forms=False blanks the forms (the calibration reads positions only)."""
    out, cur, ring = [], None, 0
    for raw in open(ZL, encoding='utf-8', errors='replace'):
        m = re.match(r'^<(f\w+)>', raw)
        if m and not re.match(r'^<f\w+\.', raw):
            cur, ring = (m.group(1) if m.group(1) in PAGE_SIGN else None), 0
            continue
        if cur is None:
            continue
        m = re.match(r'^<(f\w+)\.(\w+),([@+=*&~])(\w+)>\s+(.*)$', raw.rstrip('\n'))
        if not m or m.group(1) != cur:
            continue
        kind, body = m.group(4), m.group(5)
        clock = re.match(r'<!(\d\d):(\d\d)>', body)
        if kind[0] in 'CR':
            ring += 1
            continue
        if not kind.startswith('L') or clock is None:
            continue
        form = ''.join(clean(body).replace(',', '').split('.'))
        readable = bool(form) and re.fullmatch(r'[a-z]+', form) is not None
        out.append({'page': cur, 'sign': PAGE_SIGN[cur], 'ring': ring,
                    'clock': int(clock.group(1)) % 12 + int(clock.group(2)) / 60.0,
                    'readable': readable, 'form': form if (with_forms and readable) else ''})
    return out


def positions(slots):
    """pos[g, i] = 0-based degree index of slot i under convention g (band order, direction, ring start, page
    order of the two-page signs)."""
    pos = np.zeros((len(CONVENTIONS), len(slots)), dtype=int)
    for gi, (band, direc, start, pages) in enumerate(CONVENTIONS):
        for sign, pgs in PAGES.items():
            seq = []
            for pg in (pgs if pages == 'ms' else pgs[::-1]):
                rings = sorted({s['ring'] for s in slots if s['page'] == pg}, reverse=(band == 'in'))
                for r in rings:
                    ring = [i for i, s in enumerate(slots) if s['page'] == pg and s['ring'] == r]
                    if start == 'noon' and r > 0:
                        back = [j for j in range(1, len(ring))
                                if slots[ring[j]]['clock'] < slots[ring[j - 1]]['clock']]
                        k = back[0] if back else 0       # first label after the clock wraps past 12:00
                        ring = ring[k:] + ring[:k]
                    if direc == 'ccw':
                        ring = ring[:1] + ring[:0:-1] if r > 0 else ring[::-1]
                    seq += ring
            assert len(seq) <= 30, (sign, len(seq))
            pos[gi, seq] = np.arange(len(seq))
    return pos


# ------------------------------------------------------------------------------------------------------- tables
def load_tables(spec=PRIMARY):
    """{name: int array (10 signs x 30 degrees)} for the ten signs present, categories coded 0..K-1."""
    raw = json.loads(TABLES.read_text(encoding='utf-8'))
    out = {}
    for name, (tab, src) in spec.items():
        rows = [raw[tab][src][s] for s in SIGNS]
        assert all(r is not None and len(r) == 30 and all(v is not None for v in r) for r in rows), name
        cats = sorted({v for r in rows for v in r})
        out[name] = np.array([[cats.index(v) for v in r] for r in rows])
    return out


# --------------------------------------------------------------------------------------------------- similarity
def similarity(forms):
    """S[i, j] = 1 - Levenshtein / max length, on N1 glyph units of the joined label. Zero diagonal."""
    seqs = [d783.units(d783.n1(f)) for f in forms]
    alphabet = {u: k + 1 for k, u in enumerate(sorted({u for s in seqs for u in s}))}
    n, L = len(seqs), max(len(s) for s in seqs)
    code = np.zeros((n, L), dtype=np.int16)
    ln = np.array([len(s) for s in seqs])
    for i, s in enumerate(seqs):
        code[i, :len(s)] = [alphabet[u] for u in s]
    ia, ib = np.triu_indices(n, 1)
    A, B, la, lb = code[ia], code[ib], ln[ia], ln[ib]
    prev = np.tile(np.arange(L + 1), (len(ia), 1))
    dist = np.where(la == 0, lb, 0)
    rows = np.arange(len(ia))
    for i in range(1, L + 1):
        cur = np.empty_like(prev)
        cur[:, 0] = i
        ai = A[:, i - 1]
        for j in range(1, L + 1):
            cur[:, j] = np.minimum(np.minimum(prev[:, j] + 1, cur[:, j - 1] + 1), prev[:, j - 1] + (ai != B[:, j - 1]))
        hit = la == i
        dist = np.where(hit, cur[rows, lb], dist)
        prev = cur
    S = np.zeros((n, n))
    S[ia, ib] = 1.0 - dist / np.maximum(la, lb)
    return S + S.T


# ----------------------------------------------------------------------------------------------------- the test
class Design:
    """Everything that does not depend on the label forms: which slots are used, their sign, their positions, the
    one-hot category blocks and the same-category pair counts."""

    def __init__(self, slots, tables, tests=None):
        self.tests = list(TESTS if tests is None else tests)
        self.use = [i for i, s in enumerate(slots) if s['readable']]
        sg = np.array([SIGNS.index(slots[i]['sign']) for i in self.use])
        self.idx = [np.where(sg == k)[0] for k in range(NS)]
        pos = positions(slots)[:, self.use]
        self.tables = tables
        # X[name][g][s] : (table rows a, labels of s, K)
        self.X = {name: [[np.eye(T.max() + 1)[T[:, pos[g, self.idx[s]]]] for s in range(NS)]
                         for g in range(len(CONVENTIONS))] for name, T in tables.items()}
        ones = np.ones((len(self.use), len(self.use))) - np.eye(len(self.use))
        self.N = self.blocks(ones)
        self.npairs = self.totals(ones)

    def blocks(self, S):
        """B[name][g, s, t, a, b] = sum of S over label pairs (i in s, j in t) whose categories agree when s reads
        table row a and t reads row b (s <= t; the diagonal blocks count each pair twice)."""
        out = {}
        for name in self.tables:
            B = np.zeros((len(CONVENTIONS), NS, NS, NS, NS))
            for g in range(len(CONVENTIONS)):
                X = self.X[name][g]
                for s in range(NS):
                    Q = np.einsum('aik,ij->akj', X[s], S[self.idx[s]])
                    for t in range(s, NS):
                        B[g, s, t] = np.einsum('akj,bjk->ab', Q[:, :, self.idx[t]], X[t])
            out[name] = B
        return out

    def centre(self, S):
        """Every one-sign and two-sign block of S centred on its own mean (off-diagonal mean for the one-sign
        blocks; the diagonal stays 0), so neither a sign's homogeneity nor the likeness of two whole signs can
        move D."""
        S = S.copy()
        for s in range(NS):
            a = self.idx[s]
            for u in range(s, NS):
                b = self.idx[u]
                blk = S[np.ix_(a, b)]
                if s == u:
                    off = ~np.eye(len(a), dtype=bool)
                    blk = np.where(off, blk - blk[off].mean(), 0.0)
                    S[np.ix_(a, a)] = blk
                else:
                    blk = blk - blk.mean()
                    S[np.ix_(a, b)] = blk
                    S[np.ix_(b, a)] = blk.T
        return S

    def totals(self, S):
        """tot[s, t] = sum of S over the pairs of signs s <= t (each pair once)."""
        tot = np.zeros((NS, NS))
        for s in range(NS):
            for t in range(s, NS):
                v = S[np.ix_(self.idx[s], self.idx[t])].sum()
                tot[s, t] = v / 2 if s == t else v
        return tot

    def stats(self, B, tot, perms, keep):
        """D[test, g, perm] = mean similarity of same-category pairs minus mean of different-category pairs, over
        the signs in keep; perms[:, k] is the table row read by sign keep[k]."""
        out = np.zeros((len(self.tests), len(CONVENTIONS), len(perms)))
        ia, ib = np.triu_indices(len(keep), 1)
        cs, ct = keep[ia], keep[ib]
        tw, npw = tot[keep, keep].sum(), self.npairs[keep, keep].sum()
        tx, npx = tot[cs, ct].sum(), self.npairs[cs, ct].sum()
        for ti, (name, kind) in enumerate(self.tests):
            Bs, Bn = B[name], self.N[name]
            for g in range(len(CONVENTIONS)):
                if kind == 'within':
                    same = Bs[g, keep, keep, perms, perms].sum(1) / 2
                    nsame = Bn[g, keep, keep, perms, perms].sum(1) / 2
                    total, npairs = tw, npw
                else:
                    same = Bs[g, cs, ct, perms[:, ia], perms[:, ib]].sum(1)
                    nsame = Bn[g, cs, ct, perms[:, ia], perms[:, ib]].sum(1)
                    total, npairs = tx, npx
                ok = (nsame > 0) & (nsame < npairs)
                D = same / np.where(ok, nsame, 1) - (total - same) / np.where(ok, npairs - nsame, 1)
                out[ti, g] = np.where(ok, D, 0.0)
        return out


def omnibus(design, B, tot, rng, nperm=NPERM, keep=None):
    """The single omnibus p: min over the eight tests of each test's p, where a test's statistic is the largest
    standardised D over the 16 reading conventions; everything is recomputed for every exchange of table rows
    among the signs in keep (all ten by default)."""
    keep = np.arange(NS) if keep is None else np.asarray(keep)
    TESTS = design.tests
    perms = np.vstack([keep] + [rng.permutation(keep) for _ in range(nperm)])     # row 0 = the real match
    D = design.stats(B, tot, perms, keep)
    mu, sd = D.mean(2, keepdims=True), D.std(2, keepdims=True)      # over all rows, the real one included
    Z = (D - mu) / np.where(sd > 0, sd, 1.0)
    M = Z.max(1)                                              # (test, perm)
    ge = np.array([np.searchsorted(np.sort(M[t]), M[t], side='left') for t in range(len(TESTS))])
    p_all = (len(perms) - ge) / len(perms)                    # share of all rows (incl. the real one) >= this row
    minp = p_all.min(0)
    p_omni = float((minp <= minp[0]).sum() / len(perms))
    best_t = int(p_all[:, 0].argmin())
    gb = Z[:, :, 0].argmax(1)
    return {'p_omnibus': p_omni,
            'tests': [{'table': TESTS[t][0], 'type': TESTS[t][1], 'p': float(p_all[t, 0]),
                       'best_convention': list(CONVENTIONS[int(gb[t])]), 'z_best': float(M[t, 0]),
                       'D_best': float(D[t, gb[t], 0]), 'D_null_mean': float(mu[t, gb[t], 0])}
                      for t in range(len(TESTS))],
            'best_test': list(TESTS[best_t])}


CORR, NOTRES, NOTDET = 'DEGREE-TABLE CORRESPONDENCE', 'NOT RESOLVED (leave-one-sign-out)', 'NOT DETECTED (bounded)'


def full_test(design, forms, rng, nperm=NPERM, guard=True):
    """forms: {slot index: form} for the readable slots. Returns the omnibus result, the guard (each sign left out
    in turn, run only after a call) and the verdict."""
    S = design.centre(similarity([forms[i] for i in design.use]))
    B, tot = design.blocks(S), design.totals(S)
    res = omnibus(design, B, tot, rng, nperm)
    res['guard'], res['guard_best_test'] = {}, {}
    if res['p_omnibus'] < ALPHA and guard:
        for s in range(NS):
            keep = [x for x in range(NS) if x != s]
            g = omnibus(design, B, tot, rng, nperm, keep)
            res['guard'][SIGNS[s]], res['guard_best_test'][SIGNS[s]] = g['p_omnibus'], g['best_test']
    res['verdict'] = ('descriptive (no guard)' if not guard else NOTDET if res['p_omnibus'] >= ALPHA else
                      CORR if all(p < ALPHA_GUARD for p in res['guard'].values()) else NOTRES)
    return res


# -------------------------------------------------------------------------------------------------- simulation
def a_pool():
    """Readable Currier A paragraph words of 4-8 glyph units (PHASE_772's base pool), in file order."""
    t = d783._text_words(lang='A', kinds='P')
    return [w for p in t for w in t[p] if 4 <= len(d783.units(w)) <= 8]


def recurrence(slots, forms):
    """R of PHASE_772 at N1: the share of labels whose form occurs in another sign."""
    by = {}
    for i, f in forms.items():
        by.setdefault(d783.n1(f), set()).add(slots[i]['sign'])
    return sum(len(by[d783.n1(f)]) > 1 for f in forms.values()) / len(forms)


RULER = {'Aries': 0, 'Scorpio': 0, 'Taurus': 1, 'Libra': 1, 'Gemini': 2, 'Virgo': 2, 'Sagittarius': 3,
         'Pisces': 3, 'Cancer': 4, 'Leo': 5}


ENDINGS = ['y', 'l', 'r', 'm', 's', 'n', 'd']


def simulate(slots, tables, pool, name_pool, rng, model='null', table=None, phi=0.0, lam=0.0, text=None):
    """Synthetic forms for the readable slots. Only slot positions and readability come from the real pages.
    Nulls: 'null' (pool draws), 'palette' / 'page_palette' / 'ruler_palette' (8 base forms per sign, per page,
    per group of signs with the same domicile lord; noisy copies), 'position' (one base form per written
    position, shared by all signs), 'position_palette' (half position forms, half sign palette), 'drift' (per sign, consecutive words of one
    Currier B page along the written order). Plants on one table under a random reading convention:
    'name' (two names per category, zodiac-wide), 'signname' (two names per category and sign),
    'ending' (the last glyph unit set by the category)."""
    use = [i for i, s in enumerate(slots) if s['readable']]
    forms = {i: pool[rng.integers(len(pool))] for i in use}
    if model == 'null':
        return forms
    if model in ('palette', 'page_palette', 'ruler_palette'):      # 8 base forms per group, noisy copies
        key = {'palette': lambda s: s['sign'], 'page_palette': lambda s: s['page'],
               'ruler_palette': lambda s: RULER[s['sign']]}[model]
        base = {}
        for i in use:
            k = key(slots[i])
            if k not in base:
                base[k] = [name_pool[q] for q in rng.choice(len(name_pool), 8, replace=False)]
            forms[i] = d783.edits(base[k][rng.integers(8)], rng, 1.0) or forms[i]
        return forms
    if model in ('position', 'position_palette'):      # one base form per written position, shared by all signs
        pos = positions(slots)[0]
        base = [name_pool[q] for q in rng.choice(len(name_pool), 30, replace=False)]
        pal = {s: [name_pool[q] for q in rng.choice(len(name_pool), 8, replace=False)] for s in SIGNS}
        for i in use:
            w = base[pos[i]]
            if model == 'position_palette' and rng.random() < 0.5:
                w = pal[slots[i]['sign']][rng.integers(8)]
            forms[i] = d783.edits(w, rng, 1.0) or forms[i]
        return forms
    if model == 'drift':
        pages = sorted(text)
        for sign in SIGNS:                       # each sign: consecutive words from one Currier B page
            ws = text[pages[rng.integers(len(pages))]]
            ix = [i for i in use if slots[i]['sign'] == sign]
            j = rng.integers(len(ws) - len(ix))
            forms.update({i: ws[j + k] for k, i in enumerate(ix)})
        return forms
    T = tables[table]
    g = rng.integers(len(CONVENTIONS))
    pos = positions(slots)[g]
    K = T.max() + 1
    picks = rng.choice(len(name_pool), 2 * K * (NS + 1), replace=False).reshape(NS + 1, K, 2)
    for i in use:
        if rng.random() >= phi:
            continue
        s = SIGNS.index(slots[i]['sign'])
        c = T[s, pos[i]]
        if model == 'name':
            w = name_pool[picks[NS, c, rng.integers(2)]]
        elif model == 'signname':
            w = name_pool[picks[s, c, rng.integers(2)]]
        elif model == 'ending':
            u = d783.units(forms[i])
            forms[i] = ''.join(u[:-1]) + ENDINGS[c]
            continue
        else:
            raise ValueError(model)
        forms[i] = d783.edits(w, rng, lam) or w
    return forms
