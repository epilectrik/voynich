# -*- coding: utf-8 -*-
"""PHASE_809 control generators on Currier B's page skeleton.

B supplies only: the P-text skeleton (80 pages, line lengths, uncertain-token blockers), the page blocks (section,
Davis hand, quire), its global token and glyph-unit marginals, and the PHASE_804 class-Markov tables (M1). No
generator uses which words stand on which B page.

H_C (content under a code, B-like forms)
  CB-S(k)  each plaintext word type has k distinct B-like spellings (B's types by frequency rank, then new strings
           from a glyph-unit trigram model of B's type list); each occurrence takes one at random.
  CB-D(k)  word#spelling units mapped many-to-one onto B's token types so that B's token frequency profile is
           reproduced (deficit matching, as PHASE_774 gen774.deficit_map).
H_I (no message)
  G0, G1(kappa), G2(kappa), G3(lam)   PHASE_804 class Markov, per-page type / MIDDLE-family weights, local respelling
  AR-T / AR-F(kappa, rho, order)       per-type / per-family log weights drifting as AR(1) over the production order;
                                       order 'bound' = transcript order, 'quire' = pages shuffled within each quire
  REG(R, kappa)                        R recurring page registers acting on the signature features (core809)
  REGX(R, kappa)                       R recurring page registers acting on features outside the signature
  MOOD(R, kappa)                       R recurring page moods acting on MIDDLE families (steelman; topic-like)
  COIN                                 PHASE_805's closest setting (word drift kappa 1, coinage mu 0.3 from the page)
"""
import csv
import heapq
import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))
import core809 as C  # noqa: E402

GL = C.GL


def load_mod(name, rel):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------------------------------------------ skeleton
def skeleton():
    h = load_mod('p809_h757', 'phases/PHASE_757_NAIBBE_RIVAL_PANEL/scripts/naibbe_harness.py')
    h.ROOT = ROOT
    sk = h.load_skeleton()
    B, folios = sk['B'], sk['folio']
    order = []
    seen = set()
    for f in folios:
        if f not in seen:
            seen.add(f)
            order.append(f)
    meta = {}
    with open(ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt', encoding='utf-8') as fh:
        for x in csv.DictReader(fh, delimiter='\t'):
            if x['transcriber'] == 'H' and x['folio'] in seen and x['folio'] not in meta:
                meta[x['folio']] = (x['section'], x['d.hand'], x['quire'])
    blocks, keys = C.b_blocks(order, {f: meta[f][:2] for f in order})
    return {'B': B, 'folios': folios, 'order': order, 'meta': meta, 'blocks': blocks, 'block_keys': keys,
            'n': sk['n_certain']}


def pages_of(lines, folios, order):
    d = defaultdict(list)
    for ln, f in zip(lines, folios):
        d[f].extend(w for w in ln if w is not None)
    return [d[f] for f in order]


def pour(stream, B):
    it = iter(stream)
    return [[None if w is None else next(it) for w in ln] for ln in B]


# ------------------------------------------------------------------------------------------------ plaintexts
def load_works():
    s1 = load_mod('p809_s1', 'phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/stage1_800.py')
    return {w['work_id']: {'genre': w['genre'], 'language': w['language'],
                           'tokens': [t for e in w['entries'] for t in e]} for w in s1.load_works()}


def stretch(tokens, n, rng):
    start = int(rng.integers(0, max(1, len(tokens) - n)))
    seq = tokens[start:start + n]
    while len(seq) < n:
        seq = seq + tokens[:n - len(seq)]
    return seq


# ------------------------------------------------------------------------------------------------ B-like forms
def synthetic_strings(types, n_needed, exclude, seed, min_len=2, max_len=10):
    """New distinct strings from a glyph-unit trigram model over a type list (as PHASE_774 gen774)."""
    rng = np.random.default_rng(seed)
    tri = defaultdict(Counter)
    for w in types:
        g = ['^', '^'] + GL.findall(w) + ['$']
        for x, y, z in zip(g, g[1:], g[2:]):
            tri[(x, y)][z] += 1
    cum = {k: (list(v), np.cumsum(np.array(list(v.values()), dtype=float) / sum(v.values()))) for k, v in tri.items()}
    out, seen = [], set(exclude)
    while len(out) < n_needed:
        x, y, s = '^', '^', []
        while True:
            keys, cm = cum[(x, y)]
            z = keys[min(int(np.searchsorted(cm, rng.random())), len(keys) - 1)]
            if z == '$' or len(s) > 12:
                break
            s.append(z)
            x, y = y, z
        w = ''.join(s)
        if min_len <= len(s) <= max_len and w not in seen:
            seen.add(w)
            out.append(w)
    return out


class FormPool:
    def __init__(self, b_counter, seed=8090, n_synth=120000):
        self.btypes = sorted(b_counter, key=lambda x: (-b_counter[x], x))
        self.pool = self.btypes + synthetic_strings(self.btypes, n_synth, set(self.btypes), seed)

    def take(self, n):
        assert n <= len(self.pool), (n, len(self.pool))
        return self.pool[:n]


def cb_synth(stream, k, rng, fp):
    wc = Counter(stream)
    wt = sorted(wc, key=lambda w: (-wc[w], rng.random()))
    forms = fp.take(len(wt) * k)
    spell = {w: forms[i * k:(i + 1) * k] for i, w in enumerate(wt)}
    return [spell[u][int(rng.integers(k))] for u in stream]


def deficit_map(units_stream, target_counter, seed):
    """As PHASE_774 gen774.deficit_map: unit types in descending frequency, each to the target item with the largest
    remaining deficit; reproduces the target's frequency profile (many-to-one where needed)."""
    rng = np.random.default_rng(seed)
    uc = Counter(units_stream)
    n = sum(uc.values())
    tot = sum(target_counter.values())
    items = list(target_counter)
    deficit = np.array([target_counter[t] / tot * n for t in items], dtype=float)
    deficit += rng.random(len(items)) * 1e-6
    order = sorted(uc, key=lambda u: (-uc[u], rng.random()))
    mp = {}
    heap = [(-d, i) for i, d in enumerate(deficit)]
    heapq.heapify(heap)
    for u in order:
        negd, i = heapq.heappop(heap)
        mp[u] = items[i]
        heapq.heappush(heap, (negd + uc[u], i))
    return mp


def b_page_profiles(sk, smooth=0.5):
    """B's page x signature-cell composition (the table the signature null preserves), smoothed: page -> {cell: p}.
    Only cell counts per page are used, never which word stands on the page."""
    cnt = defaultdict(Counter)
    glob = Counter()
    for ln, f in zip(sk['B'], sk['folios']):
        for w in ln:
            if w is not None:
                s = C.signature(w)
                cnt[f][s] += 1
                glob[s] += 1
    G = sum(glob.values())
    prof = {}
    for f, c in cnt.items():
        n = sum(c.values())
        prof[f] = {s: (c.get(s, 0) + smooth * glob[s] / G * len(glob)) / (n + smooth * len(glob)) for s in glob}
    gp = {s: glob[s] / G for s in glob}
    return prof, gp


def cb_register(stream, k, rng, fp, slot_folios, prof, gp):
    """CB-SR(k): CB-S whose spelling choice follows B's page register: among a word's k spellings, spelling s is
    chosen on page f with probability proportional to P_B(sig(s) | f) / P_B(sig(s))."""
    wc = Counter(stream)
    wt = sorted(wc, key=lambda w: (-wc[w], rng.random()))
    forms = fp.take(len(wt) * k)
    spell = {w: forms[i * k:(i + 1) * k] for i, w in enumerate(wt)}
    floor = min(gp.values())
    out = []
    cache = {}
    for u, f in zip(stream, slot_folios):
        key = (u, f)
        if key not in cache:
            ss = spell[u]
            w = np.array([prof[f].get(C.signature(s), floor) / gp.get(C.signature(s), floor) for s in ss])
            cache[key] = (ss, np.cumsum(w / w.sum()))
        ss, cm = cache[key]
        out.append(ss[min(int(np.searchsorted(cm, rng.random())), len(ss) - 1)])
    return out


def cb_regx(stream, k, rng, fp, slot_folios_, bb, R=3, kappa=0.5):
    """CB-RX(k): CB-S whose spelling choice follows R recurring random page registers acting on the REGX features
    (features outside the signature)."""
    wc = Counter(stream)
    wt = sorted(wc, key=lambda w: (-wc[w], rng.random()))
    forms = fp.take(len(wt) * k)
    spell = {w: forms[i * k:(i + 1) * k] for i, w in enumerate(wt)}
    pages = sorted(set(slot_folios_))
    reg = {f: int(rng.integers(R)) for f in pages}
    fac = {}

    def g(key):
        if key not in fac:
            fac[key] = rng.gamma(kappa, 1.0 / kappa)
        return fac[key]
    cache, out = {}, []
    for u, f in zip(stream, slot_folios_):
        key = (u, reg[f])
        if key not in cache:
            ss = spell[u]
            w = np.array([np.prod([g((reg[f],) + ft) for ft in bb.feat_x(s)]) for s in ss])
            cache[key] = (ss, np.cumsum(w / w.sum()))
        ss, cm = cache[key]
        out.append(ss[min(int(np.searchsorted(cm, rng.random())), len(ss) - 1)])
    return out


def slot_folios(sk):
    return [f for ln, f in zip(sk['B'], sk['folios']) for w in ln if w is not None]


def cb_deficit(stream, k, rng, b_counter, seed):
    ustream = [f'{u}#{int(rng.integers(k))}' for u in stream]
    mp = deficit_map(ustream, b_counter, seed)
    return [mp[u] for u in ustream]


# ------------------------------------------------------------------------------------------------ H_I backbone
class Backbone:
    def __init__(self, sk):
        self.sk = sk
        B = sk['B']
        self.g804 = load_mod('p809_g804', 'phases/PHASE_804_PAGE_DRIFT_GENERATOR/scripts/gen804.py')
        from scripts.voynich import Morphology
        morph = Morphology()
        self.t2c = {t: int(c) for t, c in json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' /
                                                          'class_token_map.json', encoding='utf-8'))[
            'token_to_class'].items()}
        self.types = sorted({w for ln in B for w in ln if w is not None})
        self.family804 = {t: (morph.extract(t).middle or t) for t in self.types}
        self.fk = C.FormKeys()
        self.nbrs = self.g804.edit1_neighbours(self.types)
        self.gen = self.g804.Gen(B, self.t2c, self.family804, self.nbrs)
        self.fidx = {f: i for i, f in enumerate(sk['order'])}

    # per-type feature keys used by the register generators
    def feat_sig(self, t):
        s = C.signature(t)
        return [('F', s[0]), ('L', s[1]), ('E', s[2]), ('G', s[3])]

    def feat_y(self, t):
        """Features outside the extended register model: letter trigrams and the MIDDLE's length."""
        m = self.fk.family(t)
        return [('oke', 'oke' in t), ('edy', 'edy' in t), ('che', 'che' in t), ('dai', 'dai' in t),
                ('eey', 'eey' in t), ('mlen', min(len(m), 5))]

    def feat_x(self, t):
        u = GL.findall(t)
        return [('sh', 'sh' in u), ('ch', 'ch' in u), ('len', min(len(u), 6) // 2), ('a', 'a' in t), ('ol', 'ol' in t)]

    def generate(self, rng, mult=None):
        """M1 with emission weights multiplied by mult(f, types) -> array (None: plain M1)."""
        gen, B, folios = self.gen, self.sk['B'], self.sk['folios']
        cache = {}

        def emission(f, c):
            key = (f, c)
            if key not in cache:
                types = gen.etypes[c]
                w = gen.ew[c]
                if mult is not None:
                    w = w * mult(f, types)
                cache[key] = (types, np.cumsum(w / w.sum()))
            return gen._draw(cache[key], rng)
        out = []
        for ln, f in zip(B, folios):
            new, c = [], None
            for slot in ln:
                if slot is None:
                    new.append(None)
                    continue
                c = gen._draw(gen.start, rng) if c is None else gen._draw(gen.trans.get(c, gen.start), rng)
                new.append(emission(f, c))
            out.append(new)
        return out

    # ---------------------------------------------------------------- settings
    def production_index(self, order_kind, rng):
        order = self.sk['order']
        if order_kind == 'bound':
            return {f: i for i, f in enumerate(order)}
        if order_kind == 'sheet':
            # pages written on unfolded sheets: within a quire, leaves paired outer-to-inner (nested bifolia) and each
            # bifolium's pages consecutive in production (a stated assumption; missing leaves are simply absent)
            prod = []
            qpages = defaultdict(list)
            for f in order:
                qpages[self.sk['meta'][f][2]].append(f)
            seenq = []
            for f in order:
                q = self.sk['meta'][f][2]
                if q in seenq:
                    continue
                seenq.append(q)
                leaves = []
                for g in qpages[q]:
                    m = re.match(r'f(\d+)', g)
                    lf = int(m.group(1)) if m else -1
                    if lf not in leaves:
                        leaves.append(lf)
                leaves.sort()
                pairs = [(leaves[i], leaves[len(leaves) - 1 - i]) for i in range((len(leaves) + 1) // 2)]
                for a_, b_ in pairs:
                    for lf in dict.fromkeys((a_, b_)):
                        prod += [g for g in qpages[q] if re.match(r'f(\d+)', g) and int(re.match(r'f(\d+)', g).group(1)) == lf]
            return {f: i for i, f in enumerate(prod)}
        groups = defaultdict(list)
        for f in order:
            groups[self.sk['meta'][f][2]].append(f)
        prod, seenq = [], []
        for f in order:
            q = self.sk['meta'][f][2]
            if q not in seenq:
                seenq.append(q)
                prod += list(rng.permutation(groups[q]))
        return {f: i for i, f in enumerate(prod)}

    def make(self, kind, rng, **kw):
        nF = len(self.sk['order'])
        if kind == 'G0':
            return self.generate(rng)
        if kind in ('G1', 'G2'):
            kap = kw['kappa']
            key = (lambda t: t) if kind == 'G1' else (lambda t: self.fk.family(t))
            fac = {}

            def mult(f, types):
                out = np.empty(len(types))
                for i, t in enumerate(types):
                    k2 = (f, key(t))
                    if k2 not in fac:
                        fac[k2] = rng.gamma(kap, 1.0 / kap)
                    out[i] = fac[k2]
                return out
            return self.generate(rng, mult)
        if kind == 'G3':
            return self.gen.generate(self.sk['B'], self.sk['folios'], rng, lam=kw['lam'])
        if kind in ('AR-T', 'AR-F'):
            kap, rho = kw['kappa'], kw['rho']
            pidx = self.production_index(kw['order'], rng)
            sig2 = np.log1p(1.0 / kap)
            key = (lambda t: t) if kind == 'AR-T' else (lambda t: self.fk.family(t))
            paths = {}

            def path(k2):
                if k2 not in paths:
                    z = np.empty(nF)
                    z[0] = rng.normal()
                    e = rng.normal(size=nF)
                    for i in range(1, nF):
                        z[i] = rho * z[i - 1] + np.sqrt(1 - rho * rho) * e[i]
                    paths[k2] = np.exp(np.sqrt(sig2) * z - sig2 / 2)
                return paths[k2]

            def mult(f, types):
                i = pidx[f]
                return np.array([path(key(t))[i] for t in types])
            return self.generate(rng, mult)
        if kind in ('REG', 'REGX', 'REGY', 'MOOD'):
            R, kap = kw['R'], kw['kappa']
            reg = {f: int(rng.integers(R)) for f in self.sk['order']}
            fac = {}

            def g(k2):
                if k2 not in fac:
                    fac[k2] = rng.gamma(kap, 1.0 / kap)
                return fac[k2]
            if kind == 'MOOD':
                def mult(f, types):
                    r = reg[f]
                    return np.array([g((r, self.fk.family(t))) for t in types])
            else:
                feats = {'REG': self.feat_sig, 'REGX': self.feat_x, 'REGY': self.feat_y}[kind]

                def mult(f, types):
                    r = reg[f]
                    return np.array([np.prod([g((r,) + ft) for ft in feats(t)]) for t in types])
            return self.generate(rng, mult)
        if kind == 'REG-B':
            prof, gp = kw['prof'], kw['gp']
            floor = min(gp.values())

            def mult(f, types):
                return np.array([prof[f].get(C.signature(t), floor) / gp.get(C.signature(t), floor) for t in types])
            return self.generate(rng, mult)
        if kind == 'COIN':
            g805 = load_mod('p809_g805', 'phases/PHASE_805_OPEN_VOCABULARY_COINAGE/scripts/gen805.py')
            B = self.sk['B']
            ucount = Counter(u for ln in B for w in ln if w is not None and w not in self.t2c for u in GL.findall(w))
            units = sorted(ucount)
            up = np.array([ucount[u] for u in units], float)
            ucum = np.cumsum(up / up.sum())
            gen = self.g804.Gen(B, self.t2c, self.family804, {})
            lines, _ = g805.generate(gen, B, self.sk['folios'], rng, units, ucum, set(self.types),
                                     kappa=1.0, by_family=False, mu=0.3, source='page', rho=0.0)
            return lines
        raise ValueError(kind)


HI_SETTINGS = [
    ('G0', {}), ('G1', {'kappa': 0.25}), ('G1', {'kappa': 1.0}), ('G2', {'kappa': 0.25}), ('G2', {'kappa': 1.0}),
    ('G3', {'lam': 0.15}), ('COIN', {}),
    ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'bound'}), ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'quire'}),
    ('AR-F', {'kappa': 0.25, 'rho': 0.9, 'order': 'bound'}), ('AR-F', {'kappa': 0.25, 'rho': 0.9, 'order': 'quire'}),
    ('REG', {'R': 3, 'kappa': 0.5}), ('REG', {'R': 5, 'kappa': 0.25}),
    ('REGX', {'R': 3, 'kappa': 0.5}), ('REGX', {'R': 5, 'kappa': 0.25}),
    ('MOOD', {'R': 3, 'kappa': 1.0}), ('MOOD', {'R': 5, 'kappa': 0.25}),
]


def label_hi(kind, kw):
    return kind + (' ' + ' '.join(f'{k}={v}' for k, v in kw.items()) if kw else '')
