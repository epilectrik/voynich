"""Audit-only confound checks for PHASE_783 on synthetic / non-tested data. Uses only the item word COUNTS of the
real sets (copied from cal783_smoke.json). No tested label is loaded or compared."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_783_DIAGRAM_SET_ALIGNMENT\scripts')
sys.path.insert(0, r'C:\git\epilectrik\voynich')
import dia783 as d

SM = json.load(open(r'C:\git\epilectrik\voynich\phases\PHASE_783_DIAGRAM_SET_ALIGNMENT\results\cal783_smoke.json'))
SIZES = SM['sizes']
R = J = int(os.environ.get('RJ', '2000'))
rng = np.random.default_rng(int(os.environ.get('SEED', '99')))
pool = d.zodiac_pool()
name_pool = sorted({w for w in pool if len(d.units(w)) >= 4})
common3 = [w for w, _ in sorted(((w, pool.count(w)) for w in set(pool) if len(d.units(d.n1(w))) >= 3),
                                key=lambda x: -x[1])[:10]]

# --- B text for the drift null (consecutive words, one folio window per set)
from scripts.voynich import Transcript
btoks = [(t.folio, t.word) for t in Transcript().currier_b() if t.word and '*' not in t.word]
by_folio = {}
for f, w in btoks:
    by_folio.setdefault(f, []).append(w)
folios = [f for f, ws in by_folio.items() if len(ws) >= 120]

ORIG_SCORE = d.word_score
ORIG_MATRIX = d.score_matrix


def score_no_short(u, v):
    s = ORIG_SCORE(u, v)
    return 0.0 if s == 0.25 else s


def score_matrix_unique(X, Y, norm=d.n1):
    """Forms occurring in more than one item of their own set are dropped (joined forms kept if unique)."""
    def forms(S):
        fs = [d.item_forms(it, norm) for it in S]
        cnt = {}
        for f in fs:
            for u in set(f):
                cnt[u] = cnt.get(u, 0) + 1
        return [[u for u in f if cnt[u] == 1] for f in fs]
    fx, fy = forms(X), forms(Y)
    S = np.zeros((len(X), len(Y)))
    for i, a in enumerate(fx):
        for j, b in enumerate(fy):
            if a and b:
                S[i, j] = max(d.word_score(u, v) for u in a for v in b)
    return S


def drift_sets(fam):
    sizes = SIZES[fam]
    fs = rng.choice(folios, len(sizes), replace=False)
    out = {}
    for (n, sz), f in zip(sizes.items(), fs):
        ws = by_folio[f]
        need = sum(sz)
        if need > len(ws):
            st = 0
        else:
            st = int(rng.integers(0, len(ws) - need + 1))
        seq = (ws * 3)[st:st + need]
        items, k = [], 0
        for c in sz:
            items.append(seq[k:k + c]); k += c
        out[n] = items
    return out


def periodic_sets(fam, n_sets=2):
    sets = d.simulate(SIZES[fam], pool, name_pool, rng, 'null')
    K = len(next(iter(sets.values())))
    per = 3 if K == 12 else 2
    w = common3[int(rng.integers(len(common3)))]
    for n in list(rng.choice(list(sets), n_sets, replace=False)):
        r = int(rng.integers(per))
        for p in range(r, K, per):
            it = sets[n][p]
            it[int(rng.integers(len(it)))] = w
    return sets


def start_sets(fam):
    sets = d.simulate(SIZES[fam], pool, name_pool, rng, 'null')
    w = name_pool[int(rng.integers(len(name_pool)))]
    for n in sets:
        it = sets[n][0]
        it[int(rng.integers(len(it)))] = w
    return sets


def run(label, fam, maker, n, variant='base', detail=False):
    d.word_score = score_no_short if variant in ('noshort', 'unique_noshort') else ORIG_SCORE
    d.score_matrix = score_matrix_unique if variant in ('unique', 'unique_noshort') else ORIG_MATRIX
    shared = 0; fam05 = 0; fam01 = 0; pair_p = []
    for _ in range(n):
        sets = maker()
        r = d.family_test(sets, rng, R=R, J=J, want_detail=detail)
        v, _ = d.verdict({fam: r})
        shared += v == 'SHARED ORDERED SET'
        fam05 += min(r['minP'], r['Fisher']) < 0.05
        fam01 += min(r['minP'], r['Fisher']) < 0.01
        if detail:
            pair_p.extend(p['p_T'] for p in r['pairs'])
    msg = f'{label:42s} {variant:15s} n={n} SHARED={shared/n:.3f} famP<.05={fam05/n:.3f} famP<.01={fam01/n:.3f}'
    if detail:
        pp = np.array(pair_p)
        msg += f' pairP<.05={np.mean(pp < .05):.3f} pairP<.01={np.mean(pp < .01):.3f}'
    print(msg, flush=True)


if __name__ == '__main__':
    t0 = time.time()
    which = sys.argv[1:]
    for fam in ('K12', 'K8'):
        if 'null' in which:
            run(f'{fam} null iid (real size order)', fam, lambda: d.simulate(SIZES[fam], pool, name_pool, rng, 'null'), 300, detail=True)
        if 'drift' in which:
            run(f'{fam} drift null (B text windows)', fam, lambda: drift_sets(fam), 200, detail=True)
            run(f'{fam} drift null (B text windows)', fam, lambda: drift_sets(fam), 200, 'unique', detail=True)
        if 'periodic' in which:
            run(f'{fam} periodic common word, 2 sets', fam, lambda: periodic_sets(fam, 2), 60)
            run(f'{fam} periodic common word, 2 sets', fam, lambda: periodic_sets(fam, 2), 60, 'unique')
            run(f'{fam} periodic common word, 1 set', fam, lambda: periodic_sets(fam, 1), 60)
        if 'start' in which:
            run(f'{fam} start word in every set', fam, lambda: start_sets(fam), 60)
        if 'power' in which:
            for model, phi, lam in (('pair', 0.67, 1.0), ('all', 0.5, 1.0)):
                for var in ('base', 'noshort', 'unique', 'unique_noshort'):
                    run(f'{fam} {model} phi{phi} lam{lam}', fam,
                        lambda: d.simulate(SIZES[fam], pool, name_pool, rng, model, phi, lam), 60, var)
        print(f'[{time.time()-t0:.0f}s]', flush=True)
