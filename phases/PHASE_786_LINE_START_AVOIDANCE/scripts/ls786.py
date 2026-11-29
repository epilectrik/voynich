#!/usr/bin/env python3
"""PHASE_786 core: do consecutive lines of a paragraph avoid beginning with the same glyph?

A corpus is a list of paragraphs; a paragraph is a dict with 'lines' (a list of lines, each a list of words) and
optional 'page', 'lang', 'sect', 'hand'. Nothing here is run at import.
"""
from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
ZL = ROOT / 'data' / 'transcriptions' / 'reference' / 'ZL_official.txt'
HFILE = ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt'
UNIT = re.compile(r'c[tkpf]h|ch|sh|@|.')
MAXLAG = 6


# ---------------------------------------------------------------- loading
def eva_units(w):
    return UNIT.findall(w)


def char_units(w):
    return list(w)


def _clean(t):
    t = re.sub(r'<![^>]*>', '', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)      # alternative readings: the first
    t = re.sub(r'@\d+;', '@', t)                        # rare glyph codes: one unit
    t = re.sub(r'\{[^}]*\}', '@', t)                    # ligature groups: one unit
    t = t.replace('<->', '.').replace('<%>', '').replace('<$>', '')
    t = re.sub(r'<[^>]*>', '', t)
    return t.replace("'", '').replace('?', '@').strip()


def load_zl():
    """ZL paragraph text (locus types P*). A paragraph starts at '@' or '<%>' and ends at '<$>'."""
    paras, meta, cur = [], {}, None
    for line in open(ZL, encoding='utf-8'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if m:
            g = lambda k: (re.search(r'\$%s=(\w)' % k, m.group(2)) or [None, '?'])[1]
            meta[m.group(1)] = {'lang': g('L'), 'sect': g('I'), 'hand': g('H')}
            cur = None
            continue
        m = re.match(r'<(f\w+)\.(\d+),([@+=*])(\w+)>\s+(.*)', line)
        if not m:
            continue
        pg, _, mark, typ, raw = m.groups()
        if not typ.startswith('P'):
            continue
        words = [w for w in re.split(r'[.,]', _clean(raw)) if w]
        if not words:
            continue
        if mark == '@' or cur is None or '<%>' in raw:
            cur = dict(meta.get(pg, {}), page=pg, lines=[])
            paras.append(cur)
        cur['lines'].append(words)
        if '<$>' in raw:
            cur = None
    return paras


def load_h():
    """H track, P placements; uncertain ('*') and empty words are kept as '' (no label, never a body word); a
    paragraph starts where par_initial is 1."""
    rows = defaultdict(list)
    order = []
    with open(HFILE, encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['transcriber'] != 'H' or not r['placement'].startswith('P'):
                continue
            key = (r['folio'], r['placement'], r['line_number'])
            if key not in rows:
                order.append(key)
            rows[key].append(r)
    paras, cur, last = [], None, None
    for key in order:
        rs = rows[key]
        words = [r['word'].strip() if (r['word'].strip() and '*' not in r['word']) else '' for r in rs]
        new = rs[0]['par_initial'].strip() == '1' or last is None or key[:2] != last[:2]
        last = key
        if not any(words):
            continue
        if new or cur is None:
            cur = {'page': key[0], 'lang': rs[0]['language'], 'sect': rs[0]['section'], 'hand': rs[0]['hand'], 'lines': []}
            paras.append(cur)
        cur['lines'].append(words)
        if rs[-1]['par_final'].strip() == '1':
            cur = None
    return paras


# ---------------------------------------------------------------- sequences
def start_seqs(paras, units=eva_units, pos=0, upos=0, drop_first=True, minlen=3):
    """One sequence per paragraph: unit `upos` of word `pos` of each line (pos -1 = last word; upos -1 = last unit).
    The paragraph's first line is dropped by default. Lines without that word or unit give None."""
    out = []
    for p in paras:
        s = []
        for ws in p['lines'][1 if drop_first else 0:]:
            try:
                x = units(ws[pos])[upos]
                s.append(None if x == '@' else x)
            except IndexError:
                s.append(None)
        if len(s) >= minlen:
            out.append(s)
    return out


def encode(seqs):
    """Sequences of hashable labels -> int arrays (None -> its own negative code per position, never equal)."""
    idx = {}
    enc = []
    for s in seqs:
        a = np.empty(len(s), dtype=np.int64)
        for i, x in enumerate(s):
            a[i] = -1 if x is None else idx.setdefault(x, len(idx))
        enc.append(a)
    return enc, {v: k for k, v in idx.items()}


def same_count(enc, lag):
    return int(sum(np.sum((s[lag:] == s[:-lag]) & (s[lag:] >= 0)) for s in enc if len(s) > lag))


def n_pairs(enc, lag):
    return int(sum(max(len(s) - lag, 0) for s in enc))


def shuffle_test(seqs, rng, lag=1, nperm=5000):
    """Same-label pairs at `lag`, against shuffles of line order inside each paragraph."""
    enc, _ = encode(seqs)
    obs = same_count(enc, lag)
    null = np.empty(nperm)
    for k in range(nperm):
        null[k] = same_count([rng.permutation(s) for s in enc], lag)
    mu, sd = null.mean(), null.std()
    return {'pairs': n_pairs(enc, lag), 'obs': obs, 'null_mean': float(mu), 'null_sd': float(sd),
            'ratio': float(obs / mu) if mu else float('nan'), 'z': float((obs - mu) / sd) if sd else float('nan'),
            'p_low': float((np.sum(null <= obs) + 1) / (nperm + 1)), 'p_high': float((np.sum(null >= obs) + 1) / (nperm + 1)),
            'null_q025': float(np.quantile(null, 0.025) / mu) if mu else float('nan'),
            'null_q975': float(np.quantile(null, 0.975) / mu) if mu else float('nan')}


def per_label(seqs, rng, nperm=1000, top=10):
    enc, names = encode(seqs)
    tot = Counter(int(x) for s in enc for x in s if x >= 0)
    obs = Counter(int(s[i]) for s in enc for i in range(len(s) - 1) if s[i] >= 0 and s[i] == s[i + 1])
    null = Counter()
    for _ in range(nperm):
        for s in enc:
            t = rng.permutation(s)
            for x in t[1:][(t[1:] == t[:-1]) & (t[1:] >= 0)]:
                null[int(x)] += 1
    return [{'label': names[g], 'starts': n, 'obs': obs[g], 'expected': null[g] / nperm,
             'ratio': (obs[g] / (null[g] / nperm)) if null[g] else float('nan')} for g, n in tot.most_common(top)]


def transition_table(seqs, rng, labels, nperm=1000):
    """Observed / expected adjacent pairs (line above -> line below) for the given labels."""
    enc, names = encode(seqs)
    code = {v: k for k, v in names.items()}
    ids = [code[l] for l in labels if l in code]
    K = max(names) + 1

    def mat(ss):
        M = np.zeros((K, K))
        for s in ss:
            ok = (s[1:] >= 0) & (s[:-1] >= 0)
            np.add.at(M, (s[:-1][ok], s[1:][ok]), 1)
        return M
    O = mat(enc)
    E = np.zeros((K, K))
    for _ in range(nperm):
        E += mat([rng.permutation(s) for s in enc])
    E /= nperm
    return {'labels': [names[i] for i in ids], 'obs': O[np.ix_(ids, ids)].tolist(), 'exp': E[np.ix_(ids, ids)].tolist()}


# ---------------------------------------------------------------- D2: is one line back enough?
def doublet_shuffle(s, rng):
    """A uniformly random sequence with the same first element and the same adjacent-pair counts as s
    (Altschul & Erickson 1985: random last-exit arborescence, then random order of the other exits)."""
    n = len(s)
    if n < 4:
        return s.copy()
    last = s[-1]
    out_edges = defaultdict(list)
    for a, b in zip(s[:-1], s[1:]):
        out_edges[int(a)].append(int(b))
    verts = [v for v in out_edges if v != last]
    while True:
        final = {v: out_edges[v][rng.integers(len(out_edges[v]))] for v in verts}
        ok = True
        for v in verts:                                  # every vertex must reach `last` along final edges
            seen, x = set(), v
            while x != last:
                if x in seen or x not in final:
                    ok = False
                    break
                seen.add(x)
                x = final[x]
            if not ok:
                break
        if ok:
            break
    lists = {}
    for v, outs in out_edges.items():
        outs = list(outs)
        if v in final:
            outs.remove(final[v])
            rng.shuffle(outs)
            outs.append(final[v])
        else:
            rng.shuffle(outs)
        lists[v] = outs
    ptr = Counter()
    seq = [int(s[0])]
    for _ in range(n - 1):
        v = seq[-1]
        seq.append(lists[v][ptr[v]])
        ptr[v] += 1
    return np.array(seq, dtype=np.int64)


def first_order_test(seqs, rng, nsim=2000, lags=(2, 3)):
    """Same-label counts at lags 2 and 3 against sequences that keep every paragraph's start and adjacent pairs.
    None is treated as a label of its own here, so that the adjacent-pair counts are kept exactly."""
    idx = {}
    enc = [np.array([idx.setdefault(x, len(idx)) for x in s], dtype=np.int64) for s in seqs]
    none = idx.get(None, -99)

    def cnt(ss, lag):
        return int(sum(np.sum((s[lag:] == s[:-lag]) & (s[lag:] != none)) for s in ss if len(s) > lag))
    obs = {lag: cnt(enc, lag) for lag in lags}
    sims = {lag: np.empty(nsim) for lag in lags}
    for k in range(nsim):
        sh = [doublet_shuffle(s, rng) for s in enc]
        for lag in lags:
            sims[lag][k] = cnt(sh, lag)
    res = {}
    zmax_sim = np.zeros(nsim)
    zmax_obs = 0.0
    for lag in lags:
        mu, sd = sims[lag].mean(), sims[lag].std()
        z = (obs[lag] - mu) / sd if sd else 0.0
        res[f'lag{lag}'] = {'obs': obs[lag], 'sim_mean': float(mu), 'sim_sd': float(sd), 'z': float(z),
                            'ratio': float(obs[lag] / mu) if mu else float('nan')}
        if sd:
            zmax_sim = np.maximum(zmax_sim, np.abs((sims[lag] - mu) / sd))
        zmax_obs = max(zmax_obs, abs(z))
    res['p_two_sided'] = float((np.sum(zmax_sim >= zmax_obs) + 1) / (nsim + 1))
    return res


# ---------------------------------------------------------------- D1: does the rest of the line know its start?
MIN_BODY, MIN_TYPE, MIN_CLASS = 3, 5, 20


def d1_rows(paras, units=eva_units):
    """Interior lines only (not the paragraph's first or last line). Body = words 3 .. n-1 (the second word is tied
    to the first by known within-line rules; the last word is a line-end form). A line has a label if its first word
    has a first unit other than '@' and its body has at least MIN_BODY words. Returns (paragraph index, line index,
    label or None, body words) for every interior line."""
    rows = []
    for k, p in enumerate(paras):
        for i, ws in enumerate(p['lines'][1:-1]):
            u0 = units(ws[0]) if ws and ws[0] else []
            body = [w for w in ws[2:-1] if w]
            lab = u0[0] if (u0 and u0[0] != '@' and len(body) >= MIN_BODY) else None
            rows.append((k, i, lab, body))
    return rows


def d1_data(rows, units=eva_units):
    """Labelled lines of paragraphs with at least two of them; two feature sets (unit pairs inside words with start
    and end marks; word types seen MIN_TYPE times or more), each line vector scaled to length 1 and then centred on
    its paragraph's mean."""
    cnt = {}
    for k, _, lab, _ in rows:
        if lab is not None:
            cnt[k] = cnt.get(k, 0) + 1
    use = [r for r in rows if r[2] is not None and cnt[r[0]] >= 2]
    para = np.array([r[0] for r in use])
    wc = {}
    for r in use:
        for w in r[3]:
            wc[w] = wc.get(w, 0) + 1
    widx = {w: j for j, w in enumerate(sorted(w for w, c in wc.items() if c >= MIN_TYPE))}
    uidx = {}
    VU_rows = []
    VW = np.zeros((len(use), max(len(widx), 1)))
    for n, r in enumerate(use):
        c = {}
        for w in r[3]:
            u = ['^'] + units(w) + ['$']
            for x, y in zip(u[:-1], u[1:]):
                j = uidx.setdefault((x, y), len(uidx))
                c[j] = c.get(j, 0) + 1
            if w in widx:
                VW[n, widx[w]] += 1
        VU_rows.append(c)
    VU = np.zeros((len(use), max(len(uidx), 1)))
    for n, c in enumerate(VU_rows):
        for j, v in c.items():
            VU[n, j] = v
    out = {'para': para, 'labels': [r[2] for r in use], 'key': [(r[0], r[1]) for r in use]}
    for name, V in (('U', VU), ('W', VW)):
        nrm = np.linalg.norm(V, axis=1)
        nrm[nrm == 0] = 1
        V = V / nrm[:, None]
        for k in np.unique(para):
            m = para == k
            V[m] -= V[m].mean(0)
        out[name] = V
    return out


def d1_test(data, rng, nperm=2000, labels=None):
    """For each feature set, S = sum over start classes of (similarity summed over pairs of same-class lines in
    DIFFERENT paragraphs) / class size. Classes with fewer than MIN_CLASS lines are left out of S. Null: labels
    permuted among the labelled lines of each paragraph. Omnibus = the larger of the two standardised S, ranked in
    the same permutations (one-sided)."""
    labels = data['labels'] if labels is None else labels
    para = data['para']
    n = len(para)
    names = sorted(set(labels))
    code = {g: i for i, g in enumerate(names)}
    lab = np.array([code[g] for g in labels])
    size = np.bincount(lab, minlength=len(names)).astype(float)
    ok = size >= MIN_CLASS
    K = len(names)
    # pairs of lines of the same paragraph (i <= j) for the within-paragraph part
    pi, pj = [], []
    start = 0
    for k in np.unique(para):
        m = int(np.sum(para == k))
        a, b = np.triu_indices(m)
        pi.append(a + start)
        pj.append(b + start)
        start += m
    pi, pj = np.concatenate(pi), np.concatenate(pj)
    assert np.all(np.diff(para) >= 0)
    gram = {f: np.einsum('ij,ij->i', data[f][pi], data[f][pj]) * np.where(pi == pj, 1.0, 2.0) for f in ('U', 'W')}

    def stat(l):
        Y = np.zeros((n, K))
        Y[np.arange(n), l] = 1.0
        same = l[pi] == l[pj]
        out = []
        for f in ('U', 'W'):
            M = Y.T @ data[f]
            tot = np.einsum('ij,ij->i', M, M)
            within = np.bincount(l[pi][same], weights=gram[f][same], minlength=K)
            out.append(float(np.sum((tot - within)[ok] / size[ok])))
        return out
    obs = np.array(stat(lab))
    null = np.array([stat(lab[np.lexsort((rng.random(n), para))]) for _ in range(nperm)])
    mu, sd = null.mean(0), null.std(0)
    sd[sd == 0] = 1
    z = (obs - mu) / sd
    zn = (null - mu) / sd
    return {'z_unit_pairs': float(z[0]), 'z_word_types': float(z[1]), 'z_omnibus': float(z.max()),
            'p': float((np.sum(zn.max(1) >= z.max()) + 1) / (nperm + 1)), 'lines': int(n),
            'paragraphs': int(len(np.unique(para))), 'classes': [names[i] for i in range(K) if ok[i]]}


def d1(paras, rng, nperm=2000, units=eva_units):
    return d1_test(d1_data(d1_rows(paras, units), units), rng, nperm)


# ---------------------------------------------------------------- D3: the line-end route
def line_end_route(paras, units=eva_units):
    """Does the last glyph of the line above account for the deficit? For each adjacent pair (line a above line b,
    first line of the paragraph dropped, both starts labelled): the chance that b starts like a, (i) from the overall
    distribution of starts and (ii) from the distribution of starts after a line that ends in a's last unit. Both are
    estimated leaving the pair's own paragraph out."""
    pairs = []
    for k, p in enumerate(paras):
        ls = p['lines'][1:]
        for a, b in zip(ls[:-1], ls[1:]):
            try:
                sa, sb = units(a[0])[0], units(b[0])[0]
                e = units(a[-1])[-1]
            except IndexError:
                continue
            if '@' in (sa, sb, e):
                continue
            pairs.append((k, sa, sb, e, a[0] == b[0]))
    N = Counter()
    C = defaultdict(Counter)
    Np = defaultdict(Counter)
    Cp = defaultdict(lambda: defaultdict(Counter))
    for k, sa, sb, e, _ in pairs:
        N[sb] += 1
        C[e][sb] += 1
        Np[k][sb] += 1
        Cp[k][e][sb] += 1
    tot = sum(N.values())
    obs = e_marg = e_cond = 0.0
    same_word = 0
    for k, sa, sb, e, sw in pairs:
        obs += sa == sb
        same_word += sw
        own = sum(Np[k].values())
        e_marg += (N[sa] - Np[k][sa]) / (tot - own) if tot > own else 0.0
        den = sum(C[e].values()) - sum(Cp[k][e].values())
        e_cond += (C[e][sa] - Cp[k][e][sa]) / den if den > 0 else (N[sa] - Np[k][sa]) / (tot - own)
    share = (e_marg - e_cond) / (e_marg - obs) if e_marg != obs else float('nan')
    return {'pairs': len(pairs), 'obs': obs, 'expected_overall': e_marg, 'expected_given_line_end': e_cond,
            'deficit': e_marg - obs, 'share_of_deficit': share, 'same_first_word': same_word}


# ---------------------------------------------------------------- helpers for calibration and controls
def transition_matrix(seqs):
    enc, names = encode([[x for x in s if x is not None] for s in seqs])
    K = len(names)
    T = np.ones((K, K)) * 1e-9
    for s in enc:
        np.add.at(T, (s[:-1], s[1:]), 1)
    return T / T.sum(1, keepdims=True), names


def simulate_chain(T, names, lengths, starts, rng):
    code = {v: k for k, v in names.items()}
    K = len(names)
    out = []
    for n, s0 in zip(lengths, starts):
        x = code.get(s0, rng.integers(K))
        s = [x]
        for _ in range(n - 1):
            x = rng.choice(K, p=T[x])
            s.append(x)
        out.append([names[i] for i in s])
    return out


def reblock(lines, lengths, rng):
    """Cut a list of lines into consecutive paragraphs with lengths drawn from `lengths` (for texts without marks)."""
    out, i = [], 0
    while i < len(lines):
        n = int(rng.choice(lengths))
        if len(lines[i:i + n]) >= 4:
            out.append({'lines': lines[i:i + n]})
        i += n
    return out
