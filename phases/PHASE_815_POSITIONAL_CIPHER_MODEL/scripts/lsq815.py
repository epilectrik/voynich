#!/usr/bin/env python3
"""PHASE_815 library: a decipherable verbose homophonic cipher (the Naibbe cipher's published GV1 tables) whose free
choice among homophones follows scribal conventions, on Currier B's line skeleton.

The cipher (Greshko 2025; PHASE_757's verified harness): plaintext is cut into one- and two-letter chunks; a
one-letter chunk is written with one of six table entries (alpha, beta1-3, gamma1-2), a two-letter chunk with a prefix
entry and a suffix entry. Every entry of every table decodes to the same letter(s), so the choice among them is free:
the published cipher makes it with a deck of cards (weights 20/8/8/8/4/4 of 52). Here the choice is made with those
weights times convention factors, and the text stays decipherable whatever is chosen.

Conventions (each a factor on an option's weight, raised to its strength lambda; ratios from Currier B, smoothed):
  J  junction   P_B(first glyph | last glyph of the previous token in the same line segment) / P_B(first glyph)
  Z  line zone  P_B(first glyph | zone) / P_B(first glyph) x P_B(last glyph | zone) / P_B(last glyph);
                zones as PHASE_757's D6: first position of the line, last position, other
  L  line state for a line's first token: P_B(first glyph | first glyph of the line above, same paragraph) /
                P_B(first glyph of a line)
  D  avoidance  for a line's first token, an option whose first glyph repeats the first glyph of the line above is
                weighted exp(-lambda_D)
Nulls (families B1 and B3 only): at each slot, with probability nu, the encoder writes a null instead of the next chunk.
Null candidates are the published prefix entries that are never a whole token and that the decryptor parses as no
letters (66 strings), so a reader drops them; B1 uses the first by card weight, then alphabetically (TOP1, 'ch'), B3
the first three (TOP3). Their choice follows the same conventions, weighted by their tables' card weights.

Layout: stream (PHASE_757's L-STREAM): tokens are written into B's certain word slots in order; blockers stay.
Glyph units: PHASE_757's panel units (c[tkpf]h|[cs]h|i+[nrlm]|.) for J and Z (the D2/D6 units); PHASE_786's units
for L (the line-start statistics' units). Nothing is run at import.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parents[1]
ROOT = PH.parent
PHD = HERE.parent
for _p in (PH / 'PHASE_757_NAIBBE_RIVAL_PANEL' / 'scripts', PH / 'PHASE_814_LINE_START_COPY_MATERIAL' / 'scripts', HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import naibbe_harness as H  # noqa: E402
import panel_stats as PS  # noqa: E402
import lsq814 as K  # noqa: E402

T = K.T                     # lsq813
S = K.S                     # lsq812
Q = S.Q                     # lsq811
PANEL_RE = PS.GLYPH_RE
ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
KAPPA = 5.0                  # pseudo-counts added to observed and expected counts of every cell (design audit D11)
RESPACING = 17 / 36          # the published standard respacing: probability of a one-letter chunk


def pu(w):
    return PANEL_RE.findall(w)


def eva_first(w):
    return K.u1(w)           # PHASE_786 units; None for an empty or rare-glyph start


# ------------------------------------------------------------------ the cipher's options
class Cipher:
    """The published GV1 tables as option lists: for each chunk, the distinct glyph strings it may be written as and
    their card weights (summed where two tables give the same string). Bigram options exclude strings that equal a
    one-letter token (the published UNAMBIGUOUS rule, which redraws them)."""

    def __init__(self):
        m = H.load_version('GV1')
        self.m = m
        W = m.CARD_WEIGHTS[False]
        tot = float(sum(W.values()))
        g, tb = m.placeholder_to_glyph, m.naibbe_tables
        self.unigram_set = set(m.unigram_glyphs)
        self.uni, self.bi = {}, {}
        def entry(t, state, a):
            return g.get(tb[t][(state, a)])          # letters the published cleaner removes (j, k, w ...) have none
        self.letters = [a for a in ALPHABET if all(entry(t, 'unigram', a) for t in m.TABLES)]
        for a in self.letters:
            d = Counter()
            for t in m.TABLES:
                d[entry(t, 'unigram', a)] += W[t] / tot
            self.uni[a] = d
        prefixes, suffixes = Counter(), set()
        for a in self.letters:
            for t in m.TABLES:
                prefixes[entry(t, 'prefix', a)] += W[t] / tot
                suffixes.add(entry(t, 'suffix', a))
        combos = set()
        for a in self.letters:
            for b in self.letters:
                d = Counter()
                for tp in m.TABLES:
                    for ts in m.TABLES:
                        s = entry(tp, 'prefix', a) + entry(ts, 'suffix', b)
                        if s in self.unigram_set:
                            continue
                        d[s] += W[tp] * W[ts] / tot ** 2
                        combos.add(s)
                self.bi[a + b] = d
        allc = {p + s for p in prefixes for s in suffixes}
        cand = {p: w for p, w in prefixes.items() if p not in self.unigram_set and p not in allc}
        d, maps = load_decrypter()                       # drop candidates the published decryptor parses as letters

        def letters(tok):
            r = d.decrypt_naibbe_token(tok, *maps, basic=True)
            if r.startswith('('):
                r = r[1:-1].split('|')[0]
            return r.replace('*', '').replace(' ', '').replace('[?]', '')
        self.nulls = Counter({p: w for p, w in cand.items() if not letters(p)})
        self.null_dropped = sorted(set(cand) - set(self.nulls))
        self.null_set = set(self.nulls)
        rank = sorted(self.nulls, key=lambda x: (-self.nulls[x], x))
        self.null_sets = {'ALL': Counter(self.nulls), 'TOP3': Counter({x: self.nulls[x] for x in rank[:3]}),
                          'TOP1': Counter({rank[0]: self.nulls[rank[0]]})}

    def options(self, chunk):
        return self.uni[chunk] if len(chunk) == 1 else self.bi[chunk]


# ------------------------------------------------------------------ Currier B's convention tables
def slots(sk):
    """Certain word slots of the skeleton in order: (line, position, zone, adjacent to the previous slot, index of the
    slot holding the first word of the line above in the same paragraph if this slot is a line's first word)."""
    out, first_slot = [], {}
    prev_line_para = None
    for li, ws in enumerate(sk['lines']):
        n = len(ws)
        new_para = li == 0 or sk['par_initial'][li] or sk['folio'][li] != sk['folio'][li - 1]
        prev_none = True
        for p, w in enumerate(ws):
            if w is None:
                prev_none = True
                continue
            zone = 0 if p == 0 else (2 if p == n - 1 else 1)
            above = None
            if p == 0 and not new_para and (li - 1) in first_slot:
                above = first_slot[li - 1]
            if p == 0:
                first_slot[li] = len(out)
            out.append((li, p, zone, not prev_none, above))
            prev_none = False
        prev_line_para = li
    return out


def b_tables(sk):
    """Counts from Currier B's real text on the skeleton (statistics the conventions build in: D2's junction table,
    D6's zone tables, the line-start transition table)."""
    toks = [w for ws in sk['lines'] for w in ws if w is not None]
    sl = slots(sk)
    assert len(sl) == len(toks)
    J, Zf, Zl, Ls = Counter(), Counter(), Counter(), Counter()
    for k, ((li, p, zone, adj, above), w) in enumerate(zip(sl, toks)):
        u = pu(w)
        if adj:
            J[(pu(toks[k - 1])[-1], u[0])] += 1
        Zf[(zone, u[0])] += 1
        Zl[(zone, u[-1])] += 1
        if above is not None:
            a, b = eva_first(toks[above]), eva_first(w)
            if a and b:
                Ls[(a, b)] += 1
    return {'J': J, 'Zf': Zf, 'Zl': Zl, 'Ls': Ls, 'n_tokens': len(toks)}


def _ratio(table, keys_a, keys_b):
    """Observed over expected count of each cell, shrunk toward 1: (n_ab + KAPPA) / (E_ab + KAPPA), with
    E_ab = n_a P(b) the count expected if the outcome did not depend on the context. A cell needs real evidence to move
    far from 1, whether its row or its column is thin (design audit D11: add-0.5 smoothing had given ratios up to 29 on
    rows of 2-40 pairs; shrinking rows alone still gave up to 85 on columns seen 5-6 times)."""
    M = np.array([[table.get((a, b), 0) for b in keys_b] for a in keys_a], dtype=float)
    pb = M.sum(0) / max(M.sum(), 1.0)
    E = M.sum(1, keepdims=True) * pb[None, :]
    return (M + KAPPA) / (E + KAPPA)


class Conventions:
    """Ratio matrices indexed by unit ids; an unseen unit gets ratio 1 (index 0 = OTHER)."""

    def __init__(self, bt):
        fu = sorted({b for (_, b) in bt['J']} | {b for (_, b) in bt['Zf']})
        lu = sorted({a for (a, _) in bt['J']} | {b for (_, b) in bt['Zl']})
        eu = sorted({a for (a, _) in bt['Ls']} | {b for (_, b) in bt['Ls']})
        self.fu = {u: i + 1 for i, u in enumerate(fu)}
        self.lu = {u: i + 1 for i, u in enumerate(lu)}
        self.eu = {u: i + 1 for i, u in enumerate(eu)}

        def pad(R):
            out = np.ones((R.shape[0] + 1, R.shape[1] + 1))
            out[1:, 1:] = R
            return out
        self.J = pad(_ratio(bt['J'], lu, fu))                      # [last of previous, first]
        self.Zf = pad(_ratio(bt['Zf'], [0, 1, 2], fu))[1:]         # [zone, first]
        self.Zl = pad(_ratio(bt['Zl'], [0, 1, 2], lu))[1:]         # [zone, last]
        self.Ls = pad(_ratio(bt['Ls'], eu, eu))                     # [first of line above, first]

    def ids(self, w):
        u = pu(w)
        return self.fu.get(u[0], 0), self.lu.get(u[-1], 0), self.eu.get(eva_first(w), 0)


# ------------------------------------------------------------------ the encoder
class Encoder:
    """lam = (lambda_J, lambda_Z, lambda_L, lambda_D): junction, zone, line state, and line-start avoidance (an option
    whose first glyph equals the first glyph of the line above is weighted exp(-lambda_D); added after the design audit
    D3 because the line-state table alone left the same-start ratio at 0.82-0.92). nu: null rate; null_kind: 'TOP1',
    'TOP3' or 'ALL'."""

    def __init__(self, cipher, conv, lam=(1.0, 1.0, 1.0, 0.0), nu=0.0, null_kind='TOP1'):
        self.c, self.v = cipher, conv
        lam = tuple(lam) + (0.0,) * (4 - len(lam))
        self.lJ, self.lZ, self.lL, self.lD = lam
        self.nu, self.null_kind = nu, null_kind
        self.J, self.Zf, self.Zl, self.Ls = conv.J ** self.lJ, conv.Zf ** self.lZ, conv.Zl ** self.lZ, conv.Ls ** self.lL
        self.avoid = float(np.exp(-self.lD))
        self._opt = {}

    def _options(self, key):
        if key not in self._opt:
            d = self.c.null_sets[self.null_kind] if key is None else self.c.options(key)
            ws = list(d)
            ids = np.array([self.v.ids(w) for w in ws], dtype=np.int64)
            self._opt[key] = (ws, np.array([d[w] for w in ws]), ids[:, 0], ids[:, 1], ids[:, 2])
        return self._opt[key]

    def choose(self, key, slot, prev_tok_ids, above_ids, rng, use_first=True, use_last=True):
        """use_first: the factors that read the option's first glyph (J, Zf, L, D); use_last: Zl."""
        ws, base, f, l_, e = self._options(key)
        li, p, zone, adj, above = slot
        w = base.copy()
        if use_last:
            w = w * self.Zl[zone, l_]
        if use_first:
            w = w * self.Zf[zone, f]
            if adj and prev_tok_ids is not None:
                w = w * self.J[prev_tok_ids[1], f]
            if above_ids is not None:
                w = w * self.Ls[above_ids[2], e]
                if self.lD and above_ids[2]:
                    w = np.where(e == above_ids[2], w * self.avoid, w)
        cw = np.cumsum(w)
        i = int(np.searchsorted(cw, rng.random() * cw[-1], side='right'))
        i = min(i, len(ws) - 1)
        return ws[i], (f[i], l_[i], e[i])


def chunk_stream(pt_lines, rng):
    """The published respacing, line by line from a random start line, cycling: yields one- and two-letter chunks."""
    i = int(rng.integers(len(pt_lines)))
    while True:
        text = pt_lines[i % len(pt_lines)]
        j = 0
        while j < len(text):
            if j == len(text) - 1 or rng.random() < RESPACING:
                yield text[j]
                j += 1
            else:
                yield text[j:j + 2]
                j += 2
        i += 1


def encode(enc, sk, sl, pt_lines, rng, sr=0.0):
    """Writes the skeleton's certain slots in order. With probability sr a chunk slot takes two chunks written as one
    joined word (the published 3% space removal, at the slot level): the first part is steered on its first glyph, the
    second on its last (design audit D10). Returns (lines with None at blockers, chunks in order, per-slot kind
    'N' null / 'C' chunk / 'CC' joined, the underlying tokens before joining in chunk order for decipherability)."""
    stream = chunk_stream(pt_lines, rng)
    toks, ids, chunks, kind, under = [], [], [], [], []
    for k, slot in enumerate(sl):
        prev = ids[k - 1] if k > 0 else None
        above = ids[slot[4]] if slot[4] is not None else None
        if enc.nu > 0 and rng.random() < enc.nu:
            w, i3 = enc.choose(None, slot, prev, above, rng)
            kind.append('N')
        elif sr > 0 and rng.random() < sr:
            c1, c2 = next(stream), next(stream)
            w1, a = enc.choose(c1, slot, prev, above, rng, use_first=True, use_last=False)
            w2, b = enc.choose(c2, slot, None, None, rng, use_first=False, use_last=True)
            w, i3 = w1 + w2, (a[0], b[1], a[2])
            chunks += [c1, c2]
            under += [w1, w2]
            kind.append('CC')
        else:
            ch = next(stream)
            w, i3 = enc.choose(ch, slot, prev, above, rng)
            chunks.append(ch)
            under.append(w)
            kind.append('C')
        toks.append(w)
        ids.append(i3)
    it = iter(toks)
    lines = [[None if w is None else next(it) for w in ws] for ws in sk['lines']]
    return lines, chunks, kind, under


# ------------------------------------------------------------------ decipherability
def load_decrypter():
    import importlib.util
    import pandas as pd
    spec = importlib.util.spec_from_file_location('naibbe_decrypt', H.NAIBBE_DIR / 'decrypt_naibbe.py')
    d = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(d)
    maps = d.build_reverse_mappings(pd.read_csv(H.NAIBBE_DIR / 'references/naibbe_tables.csv'))
    return d, maps


def recovery_any(dec, under, chunks):
    """Decipherability gate (design audit D4): the share of written chunk tokens (before space removal and noise, nulls
    excluded) for which some parse by the published decryptor gives back the chunk. 1.0 when every option decodes."""
    d, maps = dec
    ok = 0
    for tok, ch in zip(under, chunks):
        r = d.decrypt_naibbe_token(tok, *maps, basic=True)
        alts = r[1:-1].split('|') if r.startswith('(') else [r]
        alts = [a.replace('*', '').replace(' ', '').replace('[?]', '') for a in alts]
        ok += ch in alts
    return ok / max(len(chunks), 1)


def recovery(dec, cipher, lines, chunks):
    """Letter recovery of a reader who drops the nulls and decrypts the rest with the published decryptor
    (PHASE_757's G1 measure: matched letters / plaintext letters)."""
    import difflib
    d, maps = dec
    toks = [w for ws in lines for w in ws if w is not None and w not in cipher.null_set]
    out = []
    for tok in toks:
        r = d.decrypt_naibbe_token(tok, *maps, basic=True)
        if r.startswith('('):
            r = r[1:-1].split('|')[0]
        out.append(r.replace('*', '').replace(' ', '').replace('[?]', ''))
    plain, rec = ''.join(chunks), ''.join(out)
    sm = difflib.SequenceMatcher(None, plain, rec, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / max(len(plain), 1)


# ------------------------------------------------------------------ statistics
def g2_only(paras, rng=None, nnull=500):
    """PHASE_811's G2 and ASYM z (FK coding) and SAME_RATIO only, under N (500 draws, as the run's instrument; design
    audit D16): the fit statistics of the line-state and avoidance conventions. Held-out line-start statistics are never
    computed here."""
    d = S.build(paras)[0]
    seqs = d['seqs']
    rng = np.random.default_rng(0) if rng is None else rng
    idx = T.X.null_index_hybrid(seqs, nnull, rng)
    D = [s[np.vstack([np.arange(len(s))[None, :], i])] for s, i in zip(seqs, idx)]
    dfk = S.recode(d)
    Tb = Q.tables(D, dfk)
    g, a = Q.g2_quasi(Tb, dfk['other']), Q.asym(Tb)
    o, e = S.L8.exact_parts(seqs)
    return {'G2_FK_z': Q._summ(g[0], g[1:])['z'], 'ASYM_FK_z': Q._summ(a[0], a[1:])['z'],
            'SAME_RATIO': float(o.sum() / e.sum()) if e.sum() > 0 else float('nan')}
