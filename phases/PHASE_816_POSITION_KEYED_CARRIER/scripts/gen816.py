#!/usr/bin/env python3
"""PHASE_816 controls: position-keyed carriers written in B's forms (message present), their shuffled-plaintext twins,
and position-dependent generators with no message.

Position-keyed carrier (true key KZ, KI or KIL; key816): the hidden unit stream is written left to right into B's
certain slots; each token's table is chosen by the slot's place in the line. Table A_c maps the hidden unit of global
frequency rank j to the j-th most frequent B token at place c in B (B's per-place token lists: a position marginal,
the same class of exposure as PHASE_775's continuation lists), continuing into B's global list and then synthetic
B-like strings. With homophones = h, unit rank j owns h consecutive slots and one is drawn per occurrence.
Hidden units:
  words    the plaintext's words, one per token (a word code keyed by place);
  letters  the plaintext's letters, one per token (Trithemius's Polygraphia: each letter selects a word).
Nothing is run at import.
"""
from __future__ import annotations

import importlib.util
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parents[1]
ROOT = PH.parent
sys.path.insert(0, str(HERE))
import key816 as KP  # noqa: E402

GK = KP._imp('gen775', 'phases/PHASE_775_BOUNDARY_KEY/scripts/gen775.py')
G = GK.G                                  # gen774
_PLACE = {}


_SK = {}


def b_skeleton():
    """Currier B, H track, P placement, uncertain words as blockers, lines keyed by the transcript line (line_key, in
    transcript order), so that lines reusing a number in another block are not merged (design consult C2: the
    (folio, line) skeleton merges 11 keys holding 33 transcript lines on 2 folios). Line type 'H' if the line holds a
    paragraph-initial token, else 'B'."""
    if 'sk' in _SK:
        return _SK['sk']
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts.voynich import Transcript
    lines, fol, sec, head = {}, {}, {}, set()
    for t in Transcript().currier_b(exclude_uncertain=False):
        if not (t.placement and t.placement.startswith('P')):
            continue
        w = t.word.strip()
        if not w:
            continue
        k = t.line_key
        lines.setdefault(k, []).append(None if t.is_uncertain else w)
        fol[k], sec[k] = t.folio, t.section
        if t.par_initial:
            head.add(k)
    keys = list(lines)
    sk = {'lines': [lines[k] for k in keys], 'folios': [fol[k] for k in keys], 'sections': [sec[k] for k in keys],
          'types': ['H' if k in head else 'B' for k in keys], 'keys': keys}
    _SK['sk'] = sk
    return sk


def ef_groups(sk):
    """EF permutation groups: folio x line type (as PHASE_775)."""
    return [f'{f}|{t}' for f, t in zip(sk['folios'], sk['types'])]


def place_of(ln, p, key):
    L = len(ln)
    if key == 'KZ':
        return 0 if p == 0 else (2 if p == L - 1 else 1)
    if key == 'KI':
        return min(p, KP.IMAX)
    if key == 'KIL':
        return KP.IMAX + 1 if p == L - 1 and p > 0 else min(p, KP.IMAX)
    if key == 'KB':
        return KP.BANDS[min(p, KP.IMAX)]
    if key == 'KBL':
        return KP.NBAND if p == L - 1 and p > 0 else KP.BANDS[min(p, KP.IMAX)]
    raise ValueError(key)


def b_place_lists(sk, key):
    """B's tokens at each place, by frequency (ties alphabetical), and B's global list (cache keyed by skeleton and key;
    design consult C6)."""
    ck = (id(sk), key)
    if ck in _PLACE:
        return _PLACE[ck]
    by, glob = defaultdict(Counter), Counter()
    for ln in sk['lines']:
        for p, w in enumerate(ln):
            if w is None:
                continue
            by[place_of(ln, p, key)][w] += 1
            glob[w] += 1
    lists = {c: [t for t, _ in sorted(v.items(), key=lambda x: (-x[1], x[0]))] for c, v in by.items()}
    gl = [t for t, _ in sorted(glob.items(), key=lambda x: (-x[1], x[0]))]
    _PLACE[ck] = (lists, gl)
    return _PLACE[ck]


def norm_letters(w):
    """Lower case, accents removed, a-z only (design consult C4)."""
    import unicodedata
    w = unicodedata.normalize('NFKD', w.lower())
    return [ch for ch in w if 'a' <= ch <= 'z']


def letter_stream(words, sk, offset=0, return_end=False):
    """The plaintext's letters, one per certain slot of the skeleton, from a word offset. Refuses to wrap the
    plaintext (design consult C3). With return_end, also the word index after the last word used."""
    n = sum(1 for ln in sk['lines'] for w in ln if w is not None)
    out, i = [], offset
    while len(out) < n:
        if i >= len(words):
            raise ValueError(f'plaintext too short for {n} letters from offset {offset}')
        out.extend(norm_letters(words[i]))
        i += 1
    return (out[:n], i) if return_end else out[:n]


_JUNC = {}


def b_junction(sk):
    """B's junction ratio r(e, u) = P(first unit u | last unit e of the previous token in the line) / P(u)
    (C1212/C1563), used to steer homophone choice (design consult D1, junction-steered tables)."""
    if id(sk) in _JUNC:
        return _JUNC[id(sk)]
    pair, first = defaultdict(Counter), Counter()
    for ln in sk['lines']:
        prev = None
        for w in ln:
            if w is None:
                prev = None
                continue
            u = KP.K5.GLYPH_RE.findall(w)[0]
            first[u] += 1
            if prev is not None:
                pair[KP.K5.GLYPH_RE.findall(prev)[-1]][u] += 1
            prev = w
    n = sum(first.values())
    ratio = {}
    for e, c in pair.items():
        m = sum(c.values())
        for u, k in c.items():
            ratio[(e, u)] = (k / m) / (first[u] / n)
    _JUNC[id(sk)] = ratio
    return ratio


def position_keyed(stream, sk, key, seed, homophones=1, table='aligned', return_ranks=False):
    """Position-keyed carrier of `stream` (hidden units aligned with B's certain tokens) in B's skeleton.
    table: 'aligned' (B's per-place lists by frequency), 'random' (each place's list randomly permuted: a random
    bijection of B's per-place tokens), 'junction' (aligned lists; among a unit's homophones the one whose first glyph
    unit best follows the previous token's last unit under B's junction ratio, ties at random; needs homophones >= 2).
    With return_ranks, also returns each certain slot's true unit rank (0-based)."""
    rng = np.random.default_rng(seed)
    n_slots = sum(1 for ln in sk['lines'] for w in ln if w is not None)
    assert len(stream) == n_slots, (len(stream), n_slots)        # design consult C5
    assert table in ('aligned', 'random', 'junction')
    assert table != 'junction' or homophones >= 2
    lists, gl = b_place_lists(sk, key)
    uc = Counter(stream)
    units = sorted(uc, key=lambda u: (-uc[u], rng.random()))
    urank = {u: i for i, u in enumerate(units)}
    need = len(units) * homophones
    synth = G.synthetic_strings(gl, need, set(gl), seed + 17, 2, 10)
    jr = b_junction(sk) if table == 'junction' else None
    alpha = {}

    def table_of(c):
        if c not in alpha:
            base = list(lists.get(c, []))
            seen = set(base)
            for src in (gl, synth):
                for t in src:
                    if len(base) >= need:
                        break
                    if t not in seen:
                        base.append(t)
                        seen.add(t)
            assert len(base) >= need
            base = base[:need]
            if table == 'random':
                base = [base[i] for i in rng.permutation(len(base))]
            alpha[c] = base
        return alpha[c]
    out, ranks, it = [], [], iter(stream)
    for ln in sk['lines']:
        cur, prev = [], None
        for p, w in enumerate(ln):
            if w is None:
                cur.append(None)
                prev = None
                continue
            u = next(it)
            A = table_of(place_of(ln, p, key))
            j0 = urank[u] * homophones
            if homophones == 1:
                t = A[j0]
            elif table == 'junction' and prev is not None:
                e = KP.K5.GLYPH_RE.findall(prev)[-1]
                cand = A[j0:j0 + homophones]
                sc = np.array([jr.get((e, KP.K5.GLYPH_RE.findall(c)[0]), 0.0) for c in cand])
                best = np.flatnonzero(sc == sc.max())
                t = cand[int(best[int(rng.integers(len(best)))])]
            else:
                t = A[j0 + int(rng.integers(homophones))]
            cur.append(t)
            ranks.append(urank[u])
            prev = t
        out.append(cur)
    return (out, ranks) if return_ranks else out


def line_aligned_words(words, starts, sk, first=0):
    """A line-aligned pour (design consult D1): every B line begins at a source line start (a verse or recipe line);
    its certain slots take the next words, spilling into the following source line if needed; the next B line begins
    at the first source line not yet touched. Refuses to run out of text. Returns (stream, source lines used)."""
    out, i = [], first
    for ln in sk['lines']:
        c = sum(w is not None for w in ln)
        if c == 0:
            continue
        if i >= len(starts) or starts[i] + c > len(words):
            raise ValueError('plaintext too short for a line-aligned pour')
        s0 = starts[i]
        out.extend(words[s0:s0 + c])
        while i < len(starts) and starts[i] < s0 + c:
            i += 1
    return out, i - first


def line_aligned_letters(lines_txt, sk, first=0):
    """Letters, line-aligned: B line k takes the first letters of source line first + k (one source line per B line,
    spilling into the next only if a line is shorter than the B line). Returns (stream, source lines used)."""
    out, i = [], first
    for ln in sk['lines']:
        c = sum(w is not None for w in ln)
        if c == 0:
            continue
        buf, j = [], i
        while len(buf) < c:
            if j >= len(lines_txt):
                raise ValueError('plaintext too short for a line-aligned letter pour')
            buf.extend(norm_letters(lines_txt[j]))
            j += 1
        out.extend(buf[:c])
        i = j
    return out, i - first


def within_line_twin(stream, sk, seed):
    """The hidden units shuffled within each line (design consult B2/D1): keyed and clustered by line, no order."""
    rng = np.random.default_rng(seed)
    out, k = [], 0
    for ln in sk['lines']:
        c = sum(w is not None for w in ln)
        seg = list(stream[k:k + c])
        out.extend(seg[i] for i in rng.permutation(c))
        k += c
    assert k == len(stream)
    return out


def shuffled_twin(stream, sk, seed):
    """The same hidden units shuffled within folio (as PHASE_774/775's twins; design consult C7): the carrier's tables
    and per-folio composition with no message order."""
    rng = np.random.default_rng(seed)
    fol = [f for ln, f in zip(sk['lines'], sk['folios']) for w in ln if w is not None]
    s = list(stream)
    out = list(s)
    by = {}
    for i, f in enumerate(fol):
        by.setdefault(f, []).append(i)
    for idx in by.values():
        perm = rng.permutation(len(idx))
        for a, b in zip(idx, perm):
            out[a] = s[idx[b]]
    return out


# ------------------------------------------------------------------ no-message controls (design consult A3)
def _halves(sk):
    """Folio halves by order of first appearance: 0 (even) and 1 (odd)."""
    order = list(dict.fromkeys(sk['folios']))
    h = {f: i % 2 for i, f in enumerate(order)}
    return [h[f] for f in sk['folios']]


def _end2(w):
    g = KP.K5.GLYPH_RE.findall(w)
    return ''.join(g[-2:])


def poschain(sk, seed, key='KI', min_ctx=5, order=1):
    """A3 (b): position-aware chain at the ending level, cross-fitted: tokens of one folio half are drawn from counts
    of the other half, context (place, last two glyph units of the previous token) -- with order=2 also the last two
    units of the token before it -- backing off to the first-order context, then to place, then to the global list.
    No message; B's place-specific adjacency habits at the ending level, without replaying B's own token bigrams in
    the same folios."""
    rng = np.random.default_rng(seed)
    half = _halves(sk)
    ctx2 = [defaultdict(Counter), defaultdict(Counter)]
    ctx, plc, glob = [defaultdict(Counter), defaultdict(Counter)], [defaultdict(Counter), defaultdict(Counter)], \
        [Counter(), Counter()]
    for ln, h in zip(sk['lines'], half):
        prev = prev2 = None
        for p, w in enumerate(ln):
            if w is None:
                prev = prev2 = None
                continue
            c = place_of(ln, p, key)
            e1 = '^' if prev is None else _end2(prev)
            e2 = '^' if prev2 is None else _end2(prev2)
            ctx[h][(c, e1)][w] += 1
            ctx2[h][(c, e2, e1)][w] += 1
            plc[h][c][w] += 1
            glob[h][w] += 1
            prev2, prev = prev, w

    def draw(cnt):
        ws, n = zip(*cnt.items())
        n = np.array(n, dtype=float)
        return ws[int(np.searchsorted(np.cumsum(n), rng.random() * n.sum(), side='right'))]
    out = []
    for ln, h in zip(sk['lines'], half):
        src = 1 - h
        cur, prev, prev2 = [], None, None
        for p, w in enumerate(ln):
            if w is None:
                cur.append(None)
                prev = prev2 = None
                continue
            c = place_of(ln, p, key)
            e1 = '^' if prev is None else _end2(prev)
            e2 = '^' if prev2 is None else _end2(prev2)
            cnt = ctx2[src].get((c, e2, e1)) if order == 2 else None
            if not cnt or sum(cnt.values()) < min_ctx:
                cnt = ctx[src].get((c, e1))
            if not cnt or sum(cnt.values()) < min_ctx:
                cnt = plc[src].get(c) or glob[src]
            t = draw(cnt)
            cur.append(t)
            prev2, prev = prev, t
        out.append(cur)
    return out


def line_register(sk, seed, key='KI', bins=4, stats=None):
    """A3 (c): line-latent plant: each line carries a register (quantile bin of its share of q-initial tokens in B's
    other folio half); its tokens are drawn by place from that register's pool in the other half. Line clustering and
    place dependence, no order. An empty (register, place) pool falls back to the register's slot-1 pool, then to the
    other half's global pool (design audit S4: never B's own token); fallbacks to the global pool are counted in
    stats['fallbacks']."""
    rng = np.random.default_rng(seed)
    half = _halves(sk)
    share = []
    for ln in sk['lines']:
        ws = [w for w in ln if w]
        share.append(np.mean([w.startswith('q') for w in ws]) if ws else 0.0)
    share = np.array(share)
    reg = np.zeros(len(share), dtype=int)
    for h in (0, 1):
        idx = np.flatnonzero(np.array(half) == h)
        qs = np.quantile(share[idx], np.linspace(0, 1, bins + 1)[1:-1])
        reg[idx] = np.searchsorted(qs, share[idx], side='right')
    pools = [defaultdict(Counter), defaultdict(Counter)]
    glob = [Counter(), Counter()]
    regs = [Counter(), Counter()]
    for ln, h, r in zip(sk['lines'], half, reg):
        regs[h][r] += 1
        for p, w in enumerate(ln):
            if w is not None:
                pools[h][(r, place_of(ln, p, key))][w] += 1
                glob[h][w] += 1

    def draw(cnt):
        ws, n = zip(*cnt.items())
        n = np.array(n, dtype=float)
        return ws[int(np.searchsorted(np.cumsum(n), rng.random() * n.sum(), side='right'))]
    out = []
    nfb = 0
    for ln, h in zip(sk['lines'], half):
        src = 1 - h
        r = draw(regs[src])
        cur = []
        for p, w in enumerate(ln):
            if w is None:
                cur.append(None)
                continue
            cnt = pools[src].get((r, place_of(ln, p, key))) or pools[src].get((r, place_of(ln, min(p, 1), key)))
            if not cnt:
                cnt = glob[src]
                nfb += 1
            cur.append(draw(cnt))
        out.append(cur)
    if stats is not None:
        stats['fallbacks'] = nfb
    return out


def place_scramble(sk, seed, level='section_type', key='KI'):
    """A3 (g): B's tokens permuted among positions sharing (section x line type, place) or (folio, place), ignoring the
    glyph signature: coarser than the null cell (breaks boundary coupling); no order."""
    rng = np.random.default_rng(seed)
    groups = defaultdict(list)
    for li, ln in enumerate(sk['lines']):
        g = (sk['sections'][li], sk['types'][li]) if level == 'section_type' else sk['folios'][li]
        for p, w in enumerate(ln):
            if w is not None:
                groups[(g, place_of(ln, p, key))].append((li, p))
    out = [list(ln) for ln in sk['lines']]
    for pos in groups.values():
        toks = [sk['lines'][li][p] for li, p in pos]
        perm = rng.permutation(len(toks))
        for (li, p), j in zip(pos, perm):
            out[li][p] = toks[j]
    return out


# ------------------------------------------------------------------ controls on other phases' skeletons
def groups_of(folios, par_initial):
    return [f'{f}|{"H" if p else "B"}' for f, p in zip(folios, par_initial)]


_SK775 = {}


def sk775():
    """PHASE_768/775's skeleton (load_primary; lines keyed by (folio, line)), for the generators tied to it (M1, Timm),
    with PHASE_775's EF groups."""
    if not _SK775:
        sk = G.HR.b_skeleton()
        _SK775.update(sk=sk, groups=GK.ef_groups(sk))
    return _SK775['sk'], _SK775['groups']


_MD = {}
MIND_VARIANTS = {'R2L': ('R2', 'L', False, False, False), 'R2L+H': ('R2', 'L', False, False, True),
                 'R2Lmemo': ('R2', 'L', False, True, False), 'R2Lw': ('R2', 'L', True, False, False)}


def mind(variant, seed, plant=None, lam=0.0):
    """A3 (d, e): PHASE_779's minimal device (no message; page x line-type stock, zone tables, two-unit routing, the
    locked kappa), on its own skeleton (grille778; lines keyed by (folio, line)). Plants P7 (adjacent e-run
    persistence) and P11 (medial e-run tilt) at strength lam. Returns (lines, groups)."""
    import json
    if not _MD:
        M = KP._imp('mind779', 'phases/PHASE_779_MINIMAL_DEVICE/scripts/mind779.py')
        msk = M.skeleton()
        kappa = json.loads((ROOT / 'phases/PHASE_779_MINIMAL_DEVICE/results/fidelity779.json')
                           .read_text(encoding='utf-8'))['kappa_selected']
        _MD.update(M=M, sk=msk, T=M.spec_tables(msk, kappa=kappa, kz=M.KZ),
                   groups=groups_of(msk['folio'], msk['par_initial']))
    M, msk, T = _MD['M'], _MD['sk'], _MD['T']
    rung, stock, rep, memo, header = MIND_VARIANTS[variant]
    rng = np.random.default_rng(seed)
    if rep:
        lines = M.generate(msk, T, rung, stock, True, memo, header, plant, lam, rng, None)
    else:
        lines = M.generate_mh(msk, T, rung, stock, memo, header, plant, lam, rng, None, sweeps=10, init='seq')
    return lines, _MD['groups']


_C8 = {}
# PHASE_815's verified family-A fits (results/fit815.json; deterministic, resumed unchanged by the v2.1 refit): lambda
# (lJ, lZ, lL, lD), nu, null kind ('TOP1' as run815's family-A variants; unused at nu 0). Pinned here (design audit S5); derive816.py checks them against fit815.json.
FIT815 = {'A/P-REC': ((1.5469, 2.2344, 1.9844, 1.6562), 0.0, 'TOP1', 'P-REC'),
          'A/P-NH': ((1.6094, 2.3594, 2.1094, 1.6562), 0.0, 'TOP1', 'P-NH')}


def cipher815(fit, seed, shuffled, steer='full'):
    """A3 (f) / A4: PHASE_815's steered verbose cipher at a verified family-A fit (pinned), H-F noise as PHASE_815's
    members, on PHASE_815's skeleton (lines keyed by (folio, line)). shuffled=True: the plaintext's letters permuted
    across the whole text, line lengths kept (position-dependent vocabulary, junction and line-start steering, no
    message order); False: the real order. steer='junction' keeps only the junction strength (lZ = lL = lD = 0; design
    audit S7: a verbose message control steered by a non-place key, counted in R2). Returns (lines, groups)."""
    if not _C8:
        L = KP._imp('lsq815', 'phases/PHASE_815_POSITIONAL_CIPHER_MODEL/scripts/lsq815.py')
        cip = L.Cipher()
        sk = L.S.skeleton()
        _C8.update(L=L, cip=cip, sk=sk, sl=L.slots(sk), conv=L.Conventions(L.b_tables(sk)), noise=L.H.noise_model(),
                   groups=groups_of(sk['folio'], sk['par_initial']), pt={})
    L = _C8['L']
    lam, nu, null_kind, pid = FIT815[fit]
    if steer == 'junction':
        lam = (lam[0], 0.0, 0.0, 0.0)
    else:
        assert steer == 'full'
    if pid not in _C8['pt']:
        _C8['pt'][pid] = L.H.plaintext(pid, _C8['cip'].m)[0]
    pt = _C8['pt'][pid]
    rng = np.random.default_rng(seed)
    if shuffled:
        letters = np.array(list(''.join(pt)))
        letters = letters[rng.permutation(len(letters))]
        out, k = [], 0
        for ln in pt:
            out.append(''.join(letters[k:k + len(ln)]))
            k += len(ln)
        pt = out
    enc = L.Encoder(_C8['cip'], _C8['conv'], lam, nu, null_kind)
    lines, _, _, _ = L.encode(enc, _C8['sk'], _C8['sl'], pt, rng, sr=0.0)
    lines = L.H.apply_noise(lines, _C8['noise'], np.random.default_rng(seed + 1))
    return lines, _C8['groups']


def habit_hidden(sk, seed, gen='habit3'):
    """D1 low-O hidden stream: the certain tokens of a B-fitted habit stream (no message; PHASE_768's habit3) as the
    hidden units of a position-keyed carrier (PHASE_775's keyed habit streams, transposed)."""
    gens = {'habit3': G.HR.habit3_lines, 'habit2': G.HR.habit2_lines}
    lines = gens[gen](sk, seed)
    return [w for ln in lines for w in ln if w is not None]
