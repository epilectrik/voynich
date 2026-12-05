# -*- coding: utf-8 -*-
"""PHASE_800 Stage 1 (pre-registration v2): does entry organization identify genre in real books?
Comparison works only; no Voynich data is read by this script.

Usage:
  python stage1_800.py --inventory                       clean corpus files and stocking (sizes only)
  python stage1_800.py --features [--variant V]          per-work feature vectors (V: primary | nohead | withlabel |
                                                         nonum | sizeL31 | sizeL52 | sizeL83 | sizeL107)
  python stage1_800.py --admit                           label-free admission (reliability, stability, collinearity)
  python stage1_800.py --gates                           G1-G6, size correlations, sensitivities
  python stage1_800.py --selftest                        synthetic checks of the machinery
"""
import argparse
import hashlib
import json
import math
import os
import random
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
PH = Path(__file__).resolve().parents[1]
CLEAN = ROOT / 'external' / 'phase800_corpora' / '_clean'
OUT = PH / 'results' / 'stage1'
GENRES = ('HERBAL', 'RECIPE', 'ASTRO', 'REGIMEN', 'TREATISE', 'RECORDS')
FORMS = ('E0', 'E1', 'E2', 'E3', 'E4')
RANDOM_FORMS = ('E1', 'E3', 'E4')
N_SEEDS = 5
FEATS = ('F1', 'F2', 'F3', 'F4', 'F5', 'F6')          # classifier candidates
ALLCOLS = FEATS + ('F7', 'logmed', 'ttr', 'hapax', 'wlen')
WIN, STEP, W = 20, 10, 8
M_NULL = 50
MIN_ENTRIES = 20
LINE_LEN = 10
SEED = 800
N_PERM = 1000
LANG_GROUP = {'enm': 'en', 'gmh': 'de', 'fro': 'fr'}

# ================================================================================================ tokenizer
ROMAN_DOT = re.compile(r'(?<![^\s.,;:])\.\s?([ivxlcdmj]+)\s?\.(?=[\s.,;:]|$)', re.I)
ROMAN_J = re.compile(r'^[ivxlcdm]*[ivx]j$')
TOK = re.compile(r'[^\W\d_]+|\d+', re.UNICODE)
TOK_CAK = re.compile(r'[^\W_]+', re.UNICODE)       # Kaqchikel: 4 and 9 are letters; all-digit runs -> numerals


def normalize(s):
    s = unicodedata.normalize('NFKC', s)              # also long s -> s, ligatures split
    return ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')


def tokenize(text, lang, numerals='class'):
    text = normalize(text)
    text = ROMAN_DOT.sub(' 0 ', text)
    rx = TOK_CAK if lang == 'cak' else TOK
    out = []
    for m in rx.finditer(text):
        t = m.group(0).lower()
        if t.isdigit() or ROMAN_J.match(t):
            if numerals == 'class':
                out.append('<num>')
            continue
        out.append(t)
    return out


# ================================================================================================ corpus
def lang_group(l):
    return LANG_GROUP.get(l, l)


PREP_LABELS = {'von', 'vom', 'of', 'de', 'del', 'dela', 'de la', 'the'}      # D4


def apply_decisions(d):
    """DECISIONS_800.md D1-D3 (D4 in load_works, D7 via family_merges.json)."""
    ents = d['entries']
    if d['work_id'] == 'pseudo_lull_liber_mercuriorum':                          # D1
        ents = ents[:26]
    if d['work_id'] == 'theophilus_diversis_artibus':                             # D2
        cut = [i for i, e in enumerate(ents) if e.get('group') == 'Liber III'
               and e.get('heading_label', '').strip().upper() == 'CAPUT XCVI.']
        assert len(cut) == 1, 'D2 anchor not found'
        ents = ents[:cut[0]]
    if d['work_id'] == 'puff_1501':                                               # D3
        d['family_id'] = 'brunschwig_thesaurus'
    d['entries'] = ents
    return d


def family_merges():
    p = OUT / 'family_merges.json'
    if not p.exists():
        return {}
    pairs = json.load(open(p))['merges']
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            x = parent[x]
        return x
    for a, b in pairs:
        parent[find(a)] = find(b)
    return {x: find(x) for x in parent}


def load_works(heading='title', numerals='class', apply_merges=True):
    """heading: 'title' (primary: title words open the entry), 'none', 'label' (label words + title words)."""
    works = []
    for p in sorted(CLEAN.glob('*.json')):
        d = json.load(open(p, encoding='utf-8'))
        if d.get('genre') not in GENRES:
            continue
        d = apply_decisions(d)
        ents = []
        for e in d['entries']:
            toks = []
            lab = e.get('heading_label', '').strip().strip('.').lower()
            if heading == 'label' or (heading == 'title' and lab in PREP_LABELS):
                toks += tokenize(e.get('heading_label', ''), d['language'], numerals)
            if heading in ('title', 'label'):
                toks += tokenize(e.get('heading', ''), d['language'], numerals)
            for s in e['subentries']:
                toks += tokenize(s, d['language'], numerals)
            if toks:
                ents.append(toks)
        works.append({'work_id': d['work_id'], 'family': d['family_id'], 'genre': d['genre'],
                      'language': d['language'], 'lgroup': lang_group(d['language']),
                      'break_basis': d['break_basis'], 'subtype': d.get('subtype', ''), 'entries': ents})
    if apply_merges:                                                                # D7
        m = family_merges()
        if m:
            wid_fam = {w['work_id']: w['family'] for w in works}
            groups = defaultdict(set)
            for wid, root in m.items():
                groups[root].add(wid)
            for root, members in groups.items():
                fams = sorted({wid_fam[x] for x in members if x in wid_fam})
                newfam = '+'.join(fams)
                allf = set(fams)
                for w in works:
                    if w['family'] in allf:
                        w['family'] = newfam
    return works


def stocking(works):
    ok = [w for w in works if len(w['entries']) >= MIN_ENTRIES]
    fam, lang = defaultdict(set), defaultdict(set)
    famlang = defaultdict(lambda: defaultdict(Counter))
    for w in ok:
        fam[w['genre']].add(w['family'])
        famlang[w['genre']][w['family']][w['lgroup']] += len(w['entries'])
    for g, fl in famlang.items():
        for f, c in fl.items():
            lang[g].add(c.most_common(1)[0][0])      # a family counts for one language only (N12)
    stocked = [g for g in GENRES if len(fam[g]) >= 3 and len(lang[g]) >= 2]
    info = {g: {'families': sorted(fam[g]), 'languages': sorted(lang[g])} for g in GENRES}
    return stocked, ok, info


# ================================================================================================ forms
def _h(s, salt):
    return int(hashlib.blake2b(f'{salt}|{s}'.encode('utf-8'), digest_size=8).hexdigest(), 16)


def chunk_type(t):
    if t == '<num>' or len(t) < 4:
        return [t]
    out, i, k = [], 0, 0
    while i < len(t):
        n = 2 + _h(t, f'c{k}') % 3
        if len(t) - (i + n) == 1:
            n += 1
        out.append(t[i:i + n])
        i += n
        k += 1
    return out


def apply_form(entries, form, rng):
    if form == 'E0':
        return entries
    ents = entries
    if form in ('E2', 'E3', 'E4'):
        cache = {}
        ents = []
        for e in entries:
            x = []
            for t in e:
                if t not in cache:
                    cache[t] = chunk_type(t)
                x += cache[t]
            ents.append(x)
    if form == 'E4':      # each entry starts a new line; lines of LINE_LEN tokens; opening variants per type
        ents = [['O:' + t if (i < W or i % LINE_LEN == 0) else t for i, t in enumerate(e)] for e in ents]
    if form in ('E1', 'E3', 'E4'):
        k = {}
        out = []
        for e in ents:
            x = []
            for t in e:
                if t not in k:
                    k[t] = 2 + _h(t, 'k') % 3
                x.append(f'{t}#{rng.randrange(k[t])}')
            out.append(x)
        ents = out
    return ents


def base_len(t):
    t = t.split('#', 1)[0]
    return len(t[2:]) if t.startswith('O:') else len(t)


# ================================================================================================ features
def to_ids(entries):
    voc = {}
    return [np.array([voc.setdefault(t, len(voc)) for t in e], dtype=np.int64) for e in entries]


def conc(xs):
    c = np.array(list(Counter(xs).values()), float)
    p = c / c.sum()
    return 1.0 - float(-(p * np.log(p)).sum()) / math.log(len(xs))


def jac(a, b):
    sa, sb = set(a.tolist()), set(b.tolist())
    u = len(sa | sb)
    return len(sa & sb) / u if u else 0.0


def stats_break(ents, rng):
    """Raw F1..F5 for one window of entries (arrays of type ids)."""
    sets = [set(e.tolist()) for e in ents]
    cnt = Counter()
    for s_ in sets:
        cnt.update(s_)
    f1, f5, first, last, mid = [], [], [], [], []
    for e in ents:
        priv = np.fromiter((cnt[t] == 1 for t in e.tolist()), dtype=bool, count=len(e))
        f5.append(priv.mean())
        if len(e) >= 2 * W:
            f1.append(priv[:W].mean() - priv[W:].mean())
            first.append(int(e[0]))
            last.append(int(e[-1]))
            mid.append(int(e[rng.randrange(W, len(e) - W + 1)]))
    F1 = float(np.mean(f1)) if f1 else np.nan
    F5 = float(np.mean(f5))
    F2 = conc(first) - conc(mid) if len(first) >= 5 else np.nan
    F3 = conc(last) - conc(mid) if len(last) >= 5 else np.nan
    within, across = [], []
    for i in range(len(ents) - 1):
        a, b = ents[i], ents[i + 1]
        if len(a) >= 2 * W and len(b) >= 2 * W:
            m = len(a) // 2
            within.append(jac(a[m - W:m], a[m:m + W]))
            across.append(jac(a[-W:], b[:W]))
    F4 = float(np.mean(within) - np.mean(across)) if len(across) >= 3 else np.nan
    return np.array([F1, F2, F3, F4, F5])


def neighbour(ents):
    sets = [set(e.tolist()) for e in ents]
    n = len(sets)
    adj = [len(sets[i] & sets[i + 1]) / max(1, len(sets[i] | sets[i + 1])) for i in range(n - 1)]
    far = [len(sets[i] & sets[j]) / max(1, len(sets[i] | sets[j])) for i in range(n) for j in range(i + 5, n)]
    return float(np.mean(adj) - np.mean(far)) if far else np.nan


def moved(ents, rng):
    stream = np.concatenate(ents)
    stream = np.roll(stream, -rng.randrange(len(stream)))
    sizes = [len(e) for e in ents]
    rng.shuffle(sizes)
    out, i = [], 0
    for s_ in sizes:
        out.append(stream[i:i + s_])
        i += s_
    return out


def covariates(str_ents):
    toks = [t for e in str_ents for t in e]
    c = Counter(toks)
    sizes = [len(e) for e in str_ents]
    return [math.log(float(np.median(sizes))), len(c) / len(toks), sum(1 for v in c.values() if v == 1) / len(c),
            float(np.mean([base_len(t) for t in toks]))]


def window_vector(ids, strs, rng, only=None):
    obs = stats_break(ids, rng)
    nul = np.array([stats_break(moved(ids, rng), rng) for _ in range(M_NULL)])
    with np.errstate(invalid='ignore'):
        brk = obs - np.nanmean(nul, axis=0)
    nb = neighbour(ids)
    perm = []
    for _ in range(M_NULL):
        idx = list(range(len(ids)))
        rng.shuffle(idx)
        perm.append(neighbour([ids[i] for i in idx]))
    F6 = nb - float(np.nanmean(perm))
    sz = np.array([len(e) for e in ids], float)
    F7 = float(sz.std() / sz.mean())
    return np.concatenate([brk, [F6, F7], covariates(strs)])


def windows(n):
    return [(s_, s_ + WIN) for s_ in range(0, n - WIN + 1, STEP)]


def work_matrix(entries, form, seed):
    rng = random.Random(seed)
    ents = apply_form(entries, form, rng)
    ids = to_ids(ents)
    rows = [window_vector(ids[a:b], ents[a:b], rng) for a, b in windows(len(ids))]
    return np.array(rows) if rows else np.full((0, len(ALLCOLS)), np.nan)


def size_variant(entries, L, part):
    if part == 'trunc':
        return [e[:L] for e in entries]
    return [e for e in entries if len(e) <= 4 * L]


# ================================================================================================ feature runs
def _idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def _job(args):
    key, entries, form, seed = args
    return key, work_matrix(entries, form, seed)


def build_jobs(ok, variant):
    jobs = []
    for wi, w in enumerate(ok):
        if variant == 'primary':
            for fi, form in enumerate(FORMS):
                for s_ in range(N_SEEDS if form in RANDOM_FORMS else 1):
                    jobs.append(((wi, form, s_, 'all'), w['entries'], form, SEED + 10000 * wi + 100 * fi + s_))
            n = len(w['entries'])
            if n >= 2 * WIN:      # disjoint halves for split-half reliability (E0)
                h = n // 2
                jobs.append(((wi, 'E0', 0, 'half1'), w['entries'][:h], 'E0', SEED + 10000 * wi + 7))
                jobs.append(((wi, 'E0', 0, 'half2'), w['entries'][h:], 'E0', SEED + 10000 * wi + 8))
        elif variant.startswith('sizeL'):
            L = int(variant[5:])
            for part in ('trunc', 'maxlen'):
                ents = size_variant(w['entries'], L, part)
                if len(ents) >= WIN:
                    jobs.append(((wi, 'E0', 0, part), ents, 'E0', SEED + 10000 * wi + 11))
        else:
            jobs.append(((wi, 'E0', 0, 'all'), w['entries'], 'E0', SEED + 10000 * wi))
    return jobs


def run_features(variant):
    from multiprocessing import Pool
    kw = {'nohead': {'heading': 'none'}, 'withlabel': {'heading': 'label'}, 'nonum': {'numerals': 'drop'}}.get(variant, {})
    works = load_works(**kw)
    stocked, ok, info = stocking(works)
    jobs = build_jobs(ok, variant)
    print(f'{variant}: {len(ok)} works, {len(jobs)} jobs', flush=True)
    t0 = time.time()
    res = {}
    nproc = max(1, min(6, (os.cpu_count() or 2) - 2))
    with Pool(nproc, initializer=_idle) as pool:
        for k, (key, rows) in enumerate(pool.imap_unordered(_job, jobs, chunksize=1)):
            res[key] = rows
            if k % 25 == 0:
                print(f'  {k + 1}/{len(jobs)} jobs, {time.time() - t0:.0f}s', flush=True)
    out = {'variant': variant, 'cols': ALLCOLS, 'stocked': stocked, 'stocking': info, 'params':
           {'WIN': WIN, 'STEP': STEP, 'W': W, 'M_NULL': M_NULL, 'N_SEEDS': N_SEEDS, 'SEED': SEED}, 'works': []}
    for wi, w in enumerate(ok):
        rec = {k: w[k] for k in ('work_id', 'family', 'genre', 'language', 'lgroup', 'break_basis', 'subtype')}
        rec['n_entries'] = len(w['entries'])
        rec['median_entry'] = float(np.median([len(e) for e in w['entries']]))
        rec['vectors'] = {}
        for key, rows in res.items():
            if key[0] != wi:
                continue
            _, form, s_, part = key
            rec['vectors'].setdefault(part, {}).setdefault(form, []).append(
                np.nanmean(rows, axis=0).tolist() if len(rows) else [None] * len(ALLCOLS))
            rec.setdefault('n_windows', {})[f'{part}/{form}'] = len(rows)
        out['works'].append(rec)
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f'features800_{variant}.json'
    json.dump(out, open(p, 'w'), indent=1)
    print('wrote', p, f'{time.time() - t0:.0f}s', flush=True)


# ================================================================================================ units and classifier
def load_vectors(variant='primary', part='all'):
    d = json.load(open(OUT / f'features800_{variant}.json'))
    works = []
    for w in d['works']:
        if part not in w['vectors']:
            continue
        v = {f: np.nanmean(np.array(rows, float), axis=0) for f, rows in w['vectors'][part].items()}
        works.append(dict(w, vec=v))
    return d, works


def make_units(works, forms, cols, keep=lambda w: True):
    """Family-genre units: mean of the unit's work vectors. Unit language = language group of its largest work."""
    groups = defaultdict(list)
    for w in works:
        if keep(w):
            groups[(w['family'], w['genre'])].append(w)
    units = []
    ci = [ALLCOLS.index(c) for c in cols]
    for (fam, gen), ws in sorted(groups.items()):
        big = max(ws, key=lambda x: x['n_entries'])
        units.append({'family': fam, 'genre': gen, 'lgroup': big['lgroup'], 'works': [x['work_id'] for x in ws],
                      'median_entry': float(np.median([x['median_entry'] for x in ws])),
                      'attested': all(x['break_basis'] in ('author', 'printer') for x in ws),
                      'X': {f: np.nanmean([x['vec'][f][ci] for x in ws], axis=0) for f in forms}})
    return units


def lofo_predict(X, labels, families, classes, Xtest=None, resid=None):
    """Leave-one-family-out nearest centroid, diagonal Mahalanobis with pooled within-class SD over training units.
    resid: optional covariate matrix C; features are residualized on C within each fold (OLS on training units)."""
    n = len(labels)
    pred = [None] * n
    for f in sorted(set(families)):
        test = [i for i in range(n) if families[i] == f and labels[i] in classes]
        if not test:
            continue
        train = [i for i in range(n) if families[i] != f and labels[i] in classes]
        Xa = X.copy()
        Xt = (Xtest if Xtest is not None else X).copy()
        if resid is not None:
            A = np.column_stack([np.ones(len(train)), resid[train]])
            B, *_ = np.linalg.lstsq(A, X[train], rcond=None)
            Xa = X - np.column_stack([np.ones(n), resid]) @ B
            Xt = (Xtest if Xtest is not None else X) - np.column_stack([np.ones(n), resid]) @ B
        cents, res = {}, []
        for g in classes:
            idx = [i for i in train if labels[i] == g]
            if idx:
                cents[g] = Xa[idx].mean(axis=0)
                res.append(Xa[idx] - cents[g])
        R = np.vstack(res)
        sd = np.sqrt((R ** 2).sum(axis=0) / max(1, len(train) - len(cents)))
        sd[~np.isfinite(sd) | (sd == 0)] = 1.0
        for i in test:
            d = {g: float(np.sqrt((((Xt[i] - c) / sd) ** 2).sum())) for g, c in cents.items()}
            pred[i] = min(d, key=d.get)
    return pred


def bal_acc(pred, labels, classes):
    rec = {}
    for g in classes:
        idx = [i for i in range(len(labels)) if labels[i] == g and pred[i] is not None]
        if idx:
            rec[g] = (sum(pred[i] == g for i in idx), len(idx))
    ba = float(np.mean([k / n for k, n in rec.values()])) if rec else float('nan')
    return ba, rec


def perm_test(X, labels, families, classes, strata, obs, seed, n_perm=N_PERM, resid=None, Xtest=None):
    rng = np.random.default_rng(seed)
    lab = np.array(labels, dtype=object)
    by = defaultdict(list)
    for i, s_ in enumerate(strata):
        if labels[i] in classes:
            by[s_].append(i)
    hits = 0
    for _ in range(n_perm):
        g2 = lab.copy()
        for s_, idx in by.items():
            if len(idx) > 1:
                g2[idx] = rng.permutation(lab[idx])
        g2 = list(g2)
        ba, _ = bal_acc(lofo_predict(X, g2, families, classes, Xtest=Xtest, resid=resid), g2, classes)
        hits += ba >= obs - 1e-12
    return (hits + 1) / (n_perm + 1)


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(c - h, 3), round(c + h, 3)]


def spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 4:
        return float('nan')
    ra = np.argsort(np.argsort(a[m])).astype(float)
    rb = np.argsort(np.argsort(b[m])).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


# ================================================================================================ admission
def run_admit():
    d, works = load_vectors('primary', 'all')
    _, h1 = load_vectors('primary', 'half1')
    _, h2 = load_vectors('primary', 'half2')
    h2m = {w['work_id']: w for w in h2}
    out = {'features': {}}
    admitted = []
    E0 = {w['work_id']: w['vec']['E0'] for w in works}
    for f in FEATS:
        j = ALLCOLS.index(f)
        a = [w['vec']['E0'][j] for w in h1 if w['work_id'] in h2m]
        b = [h2m[w['work_id']]['vec']['E0'][j] for w in h1 if w['work_id'] in h2m]
        rel = spearman(a, b)
        stab = {k: spearman([w['vec']['E0'][j] for w in works], [w['vec'][k][j] for w in works]) for k in FORMS[1:]}
        coll = {g: float(np.corrcoef([E0[x][j] for x in E0], [E0[x][ALLCOLS.index(g)] for x in E0])[0, 1])
                for g in admitted}
        ok = rel >= 0.5 and all(v >= 0.7 for v in stab.values()) and all(abs(v) < 0.8 for v in coll.values())
        out['features'][f] = {'split_half_spearman': rel, 'n_works_split': len(a), 'stability_vs_E0': stab,
                              'r_with_admitted': coll, 'admitted': bool(ok)}
        if ok:
            admitted.append(f)
        print(f'{f}: split-half {rel:+.2f} (n {len(a)}), stability {({k: round(v, 2) for k, v in stab.items()})}, '
              f'r {({k: round(v, 2) for k, v in coll.items()})} -> {"ADMITTED" if ok else "not admitted"}')
    out['admitted'] = admitted
    json.dump(out, open(OUT / 'admission800.json', 'w'), indent=1)
    print('admitted:', admitted)


# ================================================================================================ gates
def gate_block(units, forms, classes, seed, strata_key='lgroup', resid_cols=None, n_perm=N_PERM):
    res = {}
    fams = [u['family'] for u in units]
    labs = [u['genre'] for u in units]
    strata = [u[strata_key] for u in units]
    for f in forms:
        X = np.array([u['X'][f] for u in units])
        R = None
        if resid_cols is not None:
            R = np.array([u['C'][f] for u in units])
        pred = lofo_predict(X, labs, fams, classes, resid=R)
        ba, rec = bal_acc(pred, labs, classes)
        p = perm_test(X, labs, fams, classes, strata, ba, seed, n_perm, resid=R)
        res[f] = {'balanced_acc': ba, 'perm_p': p, 'chance': 1 / len(classes),
                  'recall': {g: {'k': k, 'n': n, 'rate': k / n, 'wilson': wilson(k, n)} for g, (k, n) in rec.items()},
                  'pred': {f'{u["family"]}|{u["genre"]}': pr for u, pr in zip(units, pred)}}
    return res


def run_gates(n_perm=N_PERM):
    adm = json.load(open(OUT / 'admission800.json'))['admitted']
    if not adm:
        print('no admitted features: Stage 1 cannot run')
        return
    d, works = load_vectors('primary', 'all')
    stocked = d['stocked']
    print('stocked:', stocked, ' admitted:', adm)
    units = make_units(works, FORMS, adm)
    cov = ['logmed', 'ttr']
    cu = make_units(works, FORMS, cov)
    for u, c in zip(units, cu):
        u['C'] = c['X']
    units = [u for u in units if u['genre'] in stocked]
    out = {'stocked': stocked, 'admitted': adm, 'n_units': len(units),
           'units': [{k: u[k] for k in ('family', 'genre', 'lgroup', 'works', 'median_entry', 'attested')} for u in units]}
    # G1
    out['G1'] = gate_block(units, FORMS, stocked, SEED + 1, n_perm=n_perm)
    g1 = all(out['G1'][f]['balanced_acc'] >= 0.5 and out['G1'][f]['perm_p'] < 0.01 for f in FORMS)
    # G2 English, G2b Latin
    for key, lg, forms_ in (('G2_en', 'en', ('E0', 'E3')), ('G2b_la', 'la', ('E0', 'E3'))):
        sub = [u for u in units if u['lgroup'] == lg]
        fam_by_g = defaultdict(set)
        for u in sub:
            fam_by_g[u['genre']].add(u['family'])
        cls = [g for g in stocked if len(fam_by_g[g]) >= 2]
        sub = [u for u in sub if u['genre'] in cls]
        if len(cls) < 3:
            out[key] = {'entered_genres': cls, 'status': 'NOT RUNNABLE (fewer than 3 genres with >= 2 families)'}
        else:
            out[key] = {'entered_genres': cls, 'forms': gate_block(sub, forms_, cls, SEED + 2, n_perm=n_perm)}
    # G3 language control
    lfam = defaultdict(set)
    for u in units:
        lfam[u['lgroup']].add(u['family'])
    langs = sorted(l for l, s_ in lfam.items() if len(s_) >= 2)
    g3 = {}
    for f in ('E0', 'E3'):
        X = np.array([u['X'][f] for u in units])
        pl = lofo_predict(X, [u['lgroup'] for u in units], [u['family'] for u in units], langs)
        ba_l, _ = bal_acc(pl, [u['lgroup'] for u in units], langs)
        g3[f] = {'language_bal_acc': ba_l, 'language_chance': 1 / len(langs), 'languages': langs,
                 'language_minus_chance': ba_l - 1 / len(langs),
                 'genre_minus_chance': out['G1'][f]['balanced_acc'] - 1 / len(stocked)}
    out['G3'] = g3
    # G4 transfer: E0 centroids, held-out units in Ek
    g4 = {}
    X0 = np.array([u['X']['E0'] for u in units])
    for f in FORMS[1:]:
        Xk = np.array([u['X'][f] for u in units])
        pred = lofo_predict(X0, [u['genre'] for u in units], [u['family'] for u in units], stocked, Xtest=Xk)
        ba, _ = bal_acc(pred, [u['genre'] for u in units], stocked)
        g4[f] = ba
    out['G4'] = g4
    # G5 composition: (a) covariate classifier; (b) residualized G1
    covall = ['logmed', 'ttr', 'hapax', 'wlen']
    cu4 = {(c['family'], c['genre']): c for c in make_units(works, FORMS, covall)}
    g5a = {}
    for f in FORMS:
        X = np.array([cu4[(u['family'], u['genre'])]['X'][f] for u in units])
        pred = lofo_predict(X, [u['genre'] for u in units], [u['family'] for u in units], stocked)
        g5a[f] = bal_acc(pred, [u['genre'] for u in units], stocked)[0]
    out['G5a_covariate_only'] = g5a
    out['G5b_residualized'] = gate_block(units, FORMS, stocked, SEED + 5, resid_cols=cov, n_perm=n_perm)
    g5 = all(out['G5b_residualized'][f]['balanced_acc'] >= 0.5 and out['G5b_residualized'][f]['perm_p'] < 0.01
             for f in FORMS)
    # G6 attested breaks
    att = [u for u in units if u['attested']]
    out['G6_attested'] = gate_block(att, FORMS, stocked, SEED + 6, n_perm=n_perm)
    # size correlations
    out['size_correlation'] = {a: spearman([u['X']['E0'][i] for u in units], [math.log(u['median_entry']) for u in units])
                               for i, a in enumerate(adm)}
    g2 = out['G2_en'].get('forms') is not None and all(
        out['G2_en']['forms'][f]['perm_p'] < 0.05 for f in ('E0', 'E3'))
    g4ok = all(v >= 0.40 for v in g4.values())
    out['verdict'] = {'G1': g1, 'G2_en': g2, 'G4': g4ok, 'G5b': g5,
                      'STAGE1': 'PASS' if (g1 and g2 and g4ok and g5) else 'STOP'}
    json.dump(out, open(OUT / 'gates800.json', 'w'), indent=1, default=float)
    summarize(out)


def summarize(out):
    print('units:', out['n_units'], ' stocked:', out['stocked'], ' admitted:', out['admitted'])
    for f, r in out['G1'].items():
        print(f"G1 {f}: bal acc {r['balanced_acc']:.3f} (chance {r['chance']:.3f}) p {r['perm_p']:.4f} recall " +
              ', '.join(f"{g} {v['k']}/{v['n']}" for g, v in r['recall'].items()))
    for key in ('G2_en', 'G2b_la'):
        r = out[key]
        if 'forms' in r:
            print(key, r['entered_genres'], {f: (round(v['balanced_acc'], 3), round(v['perm_p'], 4)) for f, v in r['forms'].items()})
        else:
            print(key, r)
    print('G3', {f: (round(v['language_minus_chance'], 3), round(v['genre_minus_chance'], 3)) for f, v in out['G3'].items()})
    print('G4', {f: round(v, 3) for f, v in out['G4'].items()})
    print('G5a', {f: round(v, 3) for f, v in out['G5a_covariate_only'].items()})
    print('G5b', {f: (round(v['balanced_acc'], 3), round(v['perm_p'], 4)) for f, v in out['G5b_residualized'].items()})
    print('G6', {f: (round(v['balanced_acc'], 3), round(v['perm_p'], 4)) for f, v in out['G6_attested'].items()})
    print('size r', {k: round(v, 2) for k, v in out['size_correlation'].items()})
    print('VERDICT', out['verdict'])


# ================================================================================================ sensitivities
def _units_e0(works, adm, stocked):
    us = make_units(works, ('E0',), adm)
    return [u for u in us if u['genre'] in stocked]


def _g1_e0(units, stocked, seed, n_perm):
    X = np.array([u['X']['E0'] for u in units])
    labs = [u['genre'] for u in units]
    fams = [u['family'] for u in units]
    cls = [g for g in stocked if sum(1 for u in units if u['genre'] == g) >= 2]
    pred = lofo_predict(X, labs, fams, cls)
    ba, rec = bal_acc(pred, labs, cls)
    p = perm_test(X, labs, fams, cls, [u['lgroup'] for u in units], ba, seed, n_perm)
    return {'balanced_acc': ba, 'perm_p': p, 'classes': cls, 'n_units': len([u for u in units if u['genre'] in cls]),
            'recall': {g: f'{k}/{n}' for g, (k, n) in rec.items()}}


def run_sens(n_perm=N_PERM):
    adm = json.load(open(OUT / 'admission800.json'))['admitted']
    d0, w0 = load_vectors('primary', 'all')
    stocked = d0['stocked']
    out = {'admitted': adm}
    out['primary_E0'] = _g1_e0(_units_e0(w0, adm, stocked), stocked, SEED + 20, n_perm)
    for v in ('nohead', 'withlabel', 'nonum'):
        if (OUT / f'features800_{v}.json').exists():
            _, wv = load_vectors(v, 'all')
            out[v] = _g1_e0(_units_e0(wv, adm, stocked), stocked, SEED + 21, n_perm)
    prim = {w['work_id']: w for w in w0}
    for L in (31, 52, 83, 107):
        v = f'sizeL{L}'
        if not (OUT / f'features800_{v}.json').exists():
            continue
        _, tr = load_vectors(v, 'trunc')
        _, mx = load_vectors(v, 'maxlen')
        trm = {w['work_id']: w for w in tr}
        comp = []
        for w in mx:              # F2, F3 from entries <= 4L; F5 from the first L tokens; F6 from the primary run
            if w['work_id'] not in trm:
                continue
            vec = np.array(w['vec']['E0'], float)
            vec[ALLCOLS.index('F5')] = trm[w['work_id']]['vec']['E0'][ALLCOLS.index('F5')]
            vec[ALLCOLS.index('F6')] = prim[w['work_id']]['vec']['E0'][ALLCOLS.index('F6')]
            comp.append(dict(w, vec={'E0': vec}))
        out[v] = _g1_e0(_units_e0(comp, adm, stocked), stocked, SEED + 22, n_perm)
        out[v]['n_works'] = len(comp)
    json.dump(out, open(OUT / 'sensitivity800.json', 'w'), indent=1, default=float)
    for k, v in out.items():
        if k != 'admitted':
            print(f"{k:12s} bal acc {v['balanced_acc']:.3f} p {v['perm_p']:.4f} units {v['n_units']} classes {len(v['classes'])} recall {v['recall']}")


# ================================================================================================ selftest
def selftest():
    """Synthetic genres that differ only in organization (same vocabulary distribution): the pipeline should
    separate them; with organization removed (shuffled tokens) it should not."""
    rng = random.Random(1)
    pool = [f'w{i}' for i in range(400)]

    def make(kind, n=60):
        ents = []
        for k in range(n):
            body = [rng.choice(pool[:60]) if rng.random() < .6 else rng.choice(pool) for _ in range(rng.randint(30, 70))]
            if kind == 'A':      # private names open entries
                ents.append([f'n{k}a{rng.random():.6f}', f'n{k}b{rng.random():.6f}'] + body)
            elif kind == 'B':    # formula opening and closing
                ents.append(['take', 'of'] + body + ['and', 'amen'])
            else:                # topical: each entry draws from its own small sub-pool
                sub = rng.sample(pool, 25)
                ents.append([rng.choice(sub) for _ in range(rng.randint(30, 70))])
        return ents
    res = {}
    for kind in 'ABC':
        X = np.array([np.nanmean(work_matrix(make(kind), 'E0', s_), axis=0) for s_ in range(3)])
        res[kind] = X.mean(axis=0)
        print(kind, dict(zip(ALLCOLS, np.round(res[kind], 3))))
    sh = make('A')
    toks = [t for e in sh for t in e]
    rng.shuffle(toks)
    sizes = [len(e) for e in sh]
    out, i = [], 0
    for s_ in sizes:
        out.append(toks[i:i + s_])
        i += s_
    print('A shuffled', dict(zip(ALLCOLS, np.round(np.nanmean(work_matrix(out, 'E0', 9), axis=0), 3))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--inventory', action='store_true')
    ap.add_argument('--features', action='store_true')
    ap.add_argument('--variant', default='primary')
    ap.add_argument('--admit', action='store_true')
    ap.add_argument('--gates', action='store_true')
    ap.add_argument('--nperm', type=int, default=N_PERM)
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--sens', action='store_true')
    a = ap.parse_args()
    if a.inventory:
        works = load_works()
        stocked, ok, info = stocking(works)
        for w in works:
            print(f"{w['work_id']:30s} {w['genre']:9s} {w['family']:22s} {w['language']:4s} entries {len(w['entries']):5d} "
                  f"tokens {sum(map(len, w['entries'])):7d} median {np.median([len(e) for e in w['entries']]):6.0f}")
        print('stocking:', json.dumps(info))
        print('stocked genres:', stocked)
    if a.features:
        run_features(a.variant)
    if a.admit:
        run_admit()
    if a.gates:
        run_gates(a.nperm)
    if a.selftest:
        selftest()
    if a.sens:
        run_sens(a.nperm)


if __name__ == '__main__':
    main()
