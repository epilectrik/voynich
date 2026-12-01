#!/usr/bin/env python3
"""PHASE_794 library. How do Currier A and Currier B differ, and do the differences follow the language/scribe or
the subject of the page?

Pages carry three labels in the ZL transcription: language ($L), illustration type ($I: H herbal, P pharmaceutical,
B bathing figures, S stars text) and hand ($H, Davis's scribes). Groups are page sets defined by those labels;
contrasts between groups hold one or two of the three fixed. Statistics are computed on samples of W words drawn by
pages WITHOUT replacement; the count-sensitive ones on each sample's first HEAD words.

Nothing here reads the manuscript at import.
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'))
import ls786 as L6  # noqa: E402

NPERM = 20          # within-sample permutations for the order statistics' expected values
SHARE = 0.2939      # frequent-word share (A's 30 most frequent interior words, PHASE_792/793)
HEAD = 750          # TOP20, HF, HL and REP use each sample's first HEAD words


# ------------------------------------------------------------------ data
def load_pages():
    """-> {page: {'L','I','H','lines': [list of words], 'cut': [bool]}} for paragraph text (P lines), ZL, uncertain
    spaces merged, text before the line's first drawing break (cut = the line was cut there); lines with an
    unreadable word ('@') dropped."""
    meta, pages = {}, {}
    for line in open(L6.ZL, encoding='utf-8'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if m:
            meta[m.group(1)] = dict(re.findall(r'\$(\w)=(\S+)', m.group(2)))
            continue
        m = re.match(r'<(f\w+)\.(\d+),([@+=*])(\w+)>\s+(.*)', line)
        if not m:
            continue
        pg, _, _, typ, raw = m.groups()
        if not typ.startswith('P'):
            continue
        i = raw.find('<->')
        cut = i >= 0
        if cut:
            raw = raw[:i]
        t = L6._clean(raw).replace(',', '')
        words = [w for w in re.split(r'[.,]', t) if w]
        if not words or any('@' in w for w in words):
            continue
        g = meta.get(pg, {})
        d = pages.setdefault(pg, {'L': g.get('L', '?'), 'I': g.get('I', '?'), 'H': g.get('H', '?'),
                                  'lines': [], 'cut': []})
        d['lines'].append(words)
        d['cut'].append(cut)
    return pages


GROUPS = {   # name: (language, illustration types, hands)
    'A_all': ('A', None, None),
    'B_all': ('B', None, None),
    'A_H1': ('A', {'H'}, {'1'}),        # herbal A
    'A_P1': ('A', {'P'}, {'1'}),        # pharmaceutical A
    'A_S3': ('A', {'S'}, {'3'}),        # hand 3 writing A (f58r, f58v)
    'B_H': ('B', {'H'}, {'2', '3', '5'}),  # herbal B, all hands
    'B_H2': ('B', {'H'}, {'2'}),
    'B_H3': ('B', {'H'}, {'3'}),
    'B_H5': ('B', {'H'}, {'5'}),
    'B_B2': ('B', {'B'}, {'2'}),        # bathing figures
    'B_S3': ('B', {'S'}, {'3'}),        # stars text
}

CONTRASTS = {  # name: (group 1, group 2, what changes, role, W rule)
    'all': ('A_all', 'B_all', 'everything (existence and sign of the A-B difference)', 'reference', 'half'),
    'all_HH': ('A_all', 'B_all', "everything, at HH's W (size reference for HH)", 'reference', 'HH'),
    'all_s': ('A_all', 'B_all', "everything, at s1/s2's W (size reference for s1, s2)", 'reference', 's1'),
    'HH': ('A_H1', 'B_H', 'language + scribe (subject fixed: herbal)', 'language', 'half'),
    's1': ('A_H1', 'A_P1', 'subject (hand 1, language A)', 'subject', 'half'),
    's2': ('B_H2', 'B_B2', 'subject (hand 2, language B)', 'subject', 'half'),
    's3': ('B_H3', 'B_S3', 'subject (hand 3, language B; herbal side 433 words)', 'descriptive', 'half'),
    'h3': ('B_H2', 'B_H3', 'scribe (herbal B; hand-3 side 433 words)', 'descriptive', 'half'),
    'h5': ('B_H2', 'B_H5', 'scribe (herbal B; hand-5 side 370 words)', 'descriptive', 'half'),
    'L3': ('A_S3', 'B_S3', 'language (hand 3, stars-type text; A side 592 words)', 'descriptive', 'half'),
}


def group_pages(pages, name):
    lang, ills, hands = GROUPS[name]
    return [p for p, d in pages.items() if d['L'] == lang and (ills is None or d['I'] in ills)
            and (hands is None or d['H'] in hands) and d['lines']]


def n_words(pages, plist):
    return sum(len(l) for p in plist for l in pages[p]['lines'])


# ------------------------------------------------------------------ sampling
def subsample(pages, plist, W, rng):
    """Pages in random order WITHOUT replacement; their lines appended while the total stays within W words (a line
    that would exceed W ends the sample; no line is cut). -> (lines, cut flags)."""
    out, cuts, n = [], [], 0
    for i in rng.permutation(len(plist)):
        d = pages[plist[i]]
        for l, c in zip(d['lines'], d['cut']):
            if n + len(l) > W:
                return out, cuts
            out.append(l)
            cuts.append(c)
            n += len(l)
    return out, cuts


def head(lines, cuts, m=HEAD):
    """The first m words of a sample (the last line cut at m; a cut line is flagged)."""
    out, oc, n = [], [], 0
    for l, c in zip(lines, cuts):
        take = l[:m - n]
        if not take:
            break
        out.append(take)
        oc.append(c or len(take) < len(l))
        n += len(take)
    return out, oc


# ------------------------------------------------------------------ statistics
def entropy(c):
    p = np.asarray(list(c.values()), float)
    p = p / p.sum()
    return float(-(p * np.log2(p)).sum())


def mi_xy(x, y, nx, ny):
    J = np.bincount(x * ny + y, minlength=nx * ny).reshape(nx, ny).astype(float)
    n = J.sum()
    if n == 0:
        return 0.0
    P = J / n
    E = P.sum(1, keepdims=True) @ P.sum(0, keepdims=True)
    m = P > 0
    return float((P[m] * np.log2(P[m] / E[m])).sum())


def js_counts(a, b, K):
    """Jensen-Shannon divergence (bits) between two integer samples over K categories."""
    p = np.bincount(a, minlength=K).astype(float)
    q = np.bincount(b, minlength=K).astype(float)
    p, q = p / p.sum(), q / q.sum()
    m = (p + q) / 2

    def kl(x, y):
        z = x > 0
        return float((x[z] * np.log2(x[z] / y[z])).sum())
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


class Enc:
    """Integer encoding of a sample: per word its id, first unit and last unit; per line its word index range."""

    def __init__(self, lines, cuts):
        self.lines, self.cuts = lines, np.array(cuts, bool)
        self.vocab, self.uidx = {}, {}
        wid, f, la, starts = [], [], [], []
        for l in lines:
            starts.append(len(wid))
            for w in l:
                us = L6.eva_units(w)
                wid.append(self.vocab.setdefault(w, len(self.vocab)))
                f.append(self.uidx.setdefault(us[0], len(self.uidx)))
                la.append(self.uidx.setdefault(us[-1], len(self.uidx)))
        self.wid, self.f, self.la = np.array(wid, int), np.array(f, int), np.array(la, int)
        self.starts = np.array(starts + [len(wid)])
        self.K = len(self.uidx)
        self.lens = np.diff(self.starts)


def _perm_within(enc, rng, lo_off=0, hi_off=0):
    """Index array with each line's words (from position lo_off to len-hi_off) permuted within the line."""
    idx = np.arange(len(enc.wid))
    for s, e in zip(enc.starts[:-1], enc.starts[1:]):
        a, b = s + lo_off, e - hi_off
        if b - a > 1:
            idx[a:b] = idx[a:b][rng.permutation(b - a)]
    return idx


def junction_stats(enc, rng, nperm=NPERM, min_len=4):
    """J: excess MI (last unit of word i, first unit of word i+1) over adjacent interior pairs (lines of min_len or
    more words; first and last word excluded), against the interior permuted within its line. JT2: the same over
    pairs in which neither word is among the sample's frequent words (cut at SHARE of the interior words), at equal
    pair counts (observed and every draw subsampled to 0.9 x the smallest count)."""
    L, R, inter = [], [], np.zeros(len(enc.wid), bool)
    for s, e in zip(enc.starts[:-1], enc.starts[1:]):
        if e - s >= min_len:
            L.extend(range(s + 1, e - 2))
            R.extend(range(s + 2, e - 1))
            inter[s + 1:e - 1] = True
    L, R = np.array(L, int), np.array(R, int)
    if len(L) < 50:
        return np.nan, np.nan
    cnt = Counter(enc.wid[inter].tolist())
    tot, acc, top = sum(cnt.values()), 0, []
    for w, c in cnt.most_common():
        if acc / tot >= SHARE - 1e-12:
            break
        top.append(w)
        acc += c
    topm = np.zeros(len(enc.vocab), bool)
    topm[top] = True
    K = enc.K

    def pairs(idx):
        a, b = idx[L], idx[R]
        x = enc.la[a] * K + enc.f[b]
        return x, x[~topm[enc.wid[a]] & ~topm[enc.wid[b]]]

    def mi(x):
        return mi_xy(x // K, x % K, K, K)
    xo, ko = pairs(np.arange(len(enc.wid)))
    draws = [pairs(_perm_within_band(enc, rng, min_len)) for _ in range(nperm)]
    J = mi(xo) - np.mean([mi(x) for x, _ in draws])
    ns = int(0.9 * min([len(ko)] + [len(k) for _, k in draws]))
    if ns < 30:
        return float(J), np.nan
    obs = np.mean([mi(rng.choice(ko, ns, replace=False)) for _ in range(5)])
    null = np.mean([mi(rng.choice(k, ns, replace=False)) for _, k in draws])
    return float(J), float(obs - null)


def _perm_within_band(enc, rng, min_len):
    """Interior (first and last word fixed) permuted within each line of min_len or more words."""
    idx = np.arange(len(enc.wid))
    for s, e in zip(enc.starts[:-1], enc.starts[1:]):
        if e - s >= min_len:
            a, b = s + 1, e - 1
            idx[a:b] = idx[a:b][rng.permutation(b - a)]
    return idx


def edge_stats(enc, rng, nperm=NPERM):
    """START: Jensen-Shannon divergence between the first units of line-first words and of an equal number of other
    words (drawn at random), minus its mean under within-line permutation (same drawing). END: the same for last
    units of line-last words, over lines not cut at a drawing break or at the sample's end. Equal counts make both
    independent of the share of line-first (line-last) words, i.e. of line length. Lines of 2 or more words."""
    K = enc.K
    out = []
    for which in ('first', 'last'):
        pos, other = [], []
        for li, (s, e) in enumerate(zip(enc.starts[:-1], enc.starts[1:])):
            if e - s < 2 or (which == 'last' and enc.cuts[li]):
                continue
            edge = s if which == 'first' else e - 1
            pos.append(edge)
            other.extend(i for i in range(s, e) if i != edge)
        pos, other = np.array(pos, int), np.array(other, int)
        if len(pos) < 20 or len(other) < len(pos):
            out.append(np.nan)
            continue
        units = enc.f if which == 'first' else enc.la

        def st(idx):
            o = rng.choice(other, len(pos), replace=False)
            return js_counts(units[idx[pos]], units[idx[o]], K)
        obs = np.mean([st(np.arange(len(enc.wid))) for _ in range(5)])
        null = np.mean([st(_perm_within(enc, rng)) for _ in range(nperm)])
        out.append(float(obs - null))
    return out[0], out[1]


def repetition(lines):
    """log (O + 0.5) / (E + 0.5): adjacent identical words within lines; E under random order within the line."""
    O = E = 0.0
    for l in lines:
        if len(l) < 2:
            continue
        O += sum(a == b for a, b in zip(l, l[1:]))
        c = np.array(list(Counter(l).values()), float)
        E += float((c * (c - 1)).sum()) / len(l)
    return float(np.log((O + 0.5) / (E + 0.5)))


STATS = ('WLEN', 'TOP20', 'HF', 'HL', 'J', 'JT2', 'START', 'END', 'REP', 'LLEN', 'J6')
CLASSIFIED = ('WLEN', 'TOP20', 'HF', 'HL', 'J', 'JT2', 'START', 'END', 'REP')   # LLEN, J6: descriptive
HEAD_STATS = ('TOP20', 'HF', 'HL', 'REP')     # computed on the first HEAD words
FAMILIES = {'word length': ('WLEN',), 'formulaicity': ('TOP20',), 'first unit': ('HF', 'START'),
            'last unit': ('HL', 'END'), 'junction': ('J', 'JT2'), 'repetition': ('REP',)}


def stats(lines, cuts, rng):
    enc = Enc(lines, cuts)
    hl, hc = head(lines, cuts)
    hw = [w for l in hl for w in l]
    hu = [L6.eva_units(w) for w in hw]
    J, JT2 = junction_stats(enc, rng)
    J6, _ = junction_stats(enc, rng, min_len=6)
    S, E = edge_stats(enc, rng)
    return {'WLEN': float(np.mean([len(L6.eva_units(w)) for l in lines for w in l])),
            'TOP20': sum(c for _, c in Counter(hw).most_common(20)) / len(hw),
            'HF': entropy(Counter(u[0] for u in hu)), 'HL': entropy(Counter(u[-1] for u in hu)),
            'J': J, 'JT2': JT2, 'START': S, 'END': E, 'REP': repetition(hl),
            'LLEN': float(np.mean([len(l) for l in lines])), 'J6': J6}


# ------------------------------------------------------------------ contrast-level descriptives (whole groups)
def js(c1, c2):
    keys = sorted(set(c1) | set(c2))
    p = np.array([c1.get(k, 0) for k in keys], float)
    q = np.array([c2.get(k, 0) for k in keys], float)
    p, q = p / p.sum(), q / q.sum()
    m = (p + q) / 2

    def kl(a, b):
        z = a > 0
        return float((a[z] * np.log2(a[z] / b[z])).sum())
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def edge_counts(lines, which):
    return Counter(L6.eva_units(w)[0 if which == 'first' else -1] for l in lines for w in l)


def overlap(lines1, lines2):
    """Share of group-2 word tokens whose type occurs in group 1."""
    v1 = {w for l in lines1 for w in l}
    w2 = [w for l in lines2 for w in l]
    return sum(w in v1 for w in w2) / len(w2)
