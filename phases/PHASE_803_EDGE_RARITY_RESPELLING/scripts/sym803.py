# -*- coding: utf-8 -*-
"""PHASE_803 symmetric check (PLAN.md, 'Symmetric check after the rigor review'; written before its values).

(1) Edge-feature removal, one rule for every text. Each text's features are selected from its own tokens (all tokens)
    in S1's and S2's populations; units = B glyph units / control letters:
      INITIAL    units most enriched as first unit at line-first vs line-middle (>= 20 line-first tokens)
      FINAL      units most enriched as last unit at line-last vs line-middle (>= 20 line-last tokens)
      FIRST_LINE units most enriched anywhere in the token on block-first lines vs other lines (>= 20 first-line tokens)
    Enrichment = share at the position / share at the reference, the reference count +0.5 (guards a zero reference;
    technical, not in PLAN.md). k = 2 primary, k = 1, 3 reported; k = 2 also by kind alone.
    A rare token with a selected feature counts as not rare in every position; S1 (B paragraph blocks / control
    blocks) and S2 first/last recomputed. B: paragraph bootstrap (2,000). Reading: WITHIN / ABOVE ALL / ABOVE, NOT
    SEPARATED against the three controls after the same rule.
(2) Variant-share null for the share of rare tokens one edit from a common type: the rare tokens' units pooled and
    shuffled across tokens (lengths kept), share of shuffled strings at distance exactly 1 from a common type among
    strings that are not common types; 20 shuffles, up to 5,000 tokens evaluated per shuffle. B also in EVA letters.
Output: results/sym803.json, results/log_sym803.txt
"""
import json
import random
from collections import Counter

import numpy as np

import edge803 as E
from edge803 import B4, ROOT, RES, idle

KS = (1, 2, 3)
MINC = 20


def s2_positions(blocks):
    for lines in blocks:
        for k, ln in enumerate(B4.clean_edges(lines)):
            if k == 0 or len(ln) < 3:
                continue
            if ln[0]:
                yield 'first', ln[0]
            if ln[-1]:
                yield 'last', ln[-1]
            for w in ln[1:-1]:
                if w:
                    yield 'mid', w


def s1_positions(blocks):
    for lines in blocks:
        ls = [[w for w in l if w] for l in lines]
        ls = [l for l in ls if l]
        if len(ls) < 2:
            continue
        for k, l in enumerate(ls):
            for w in l:
                yield ('fl' if k == 0 else 'ol'), w


def rank(num, nnum, den, nden):
    out = []
    for u, x in num.items():
        if x < MINC:
            continue
        out.append(((x / nnum) / ((den.get(u, 0) + 0.5) / nden), u, x, den.get(u, 0)))
    return sorted(out, reverse=True)


def select(s2b, s1b, uo):
    c = {k: Counter() for k in ('first', 'last', 'mid_first', 'mid_last')}
    n = Counter()
    for pos, w in s2_positions(s2b):
        u = uo(w)
        n[pos] += 1
        if pos == 'first':
            c['first'][u[0]] += 1
        elif pos == 'last':
            c['last'][u[-1]] += 1
        else:
            c['mid_first'][u[0]] += 1
            c['mid_last'][u[-1]] += 1
    fl, ol, n1 = Counter(), Counter(), Counter()
    for pos, w in s1_positions(s1b):
        n1[pos] += 1
        (fl if pos == 'fl' else ol).update(set(uo(w)))
    return {'INITIAL': rank(c['first'], n['first'], c['mid_first'], n['mid'])[:max(KS)],
            'FINAL': rank(c['last'], n['last'], c['mid_last'], n['mid'])[:max(KS)],
            'FIRST_LINE': rank(fl, n1['fl'], ol, n1['ol'])[:max(KS)]}


def marker(sel, uo, k, kinds=('INITIAL', 'FINAL', 'FIRST_LINE')):
    I = {x[1] for x in sel['INITIAL'][:k]} if 'INITIAL' in kinds else set()
    F = {x[1] for x in sel['FINAL'][:k]} if 'FINAL' in kinds else set()
    L = {x[1] for x in sel['FIRST_LINE'][:k]} if 'FIRST_LINE' in kinds else set()
    cache = {}

    def m(w):
        if w not in cache:
            u = uo(w)
            cache[w] = bool(u) and (u[0] in I or u[-1] in F or bool(set(u) & L))
        return cache[w]
    return m


def ratios(s1b, s2b, isr, rng=None):
    r1 = E.s1_rows(s1b, isr)
    r2 = E.s2_rows(s2b, isr)
    out = {'S1': float(E.s1_ratio(r1)), 'S2_first': float(E.s2_ratio(r2, 'first')),
           'S2_last': float(E.s2_ratio(r2, 'last'))}
    if rng is not None:
        ci = {}
        idx = rng.integers(0, len(r1), (E.NBOOT, len(r1)))
        v = E.s1_ratio(r1[idx])
        ci['S1'] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        idx = rng.integers(0, len(r2), (E.NBOOT, len(r2)))
        for wh in ('first', 'last'):
            v = E.s2_ratio(r2[idx], wh)
            ci['S2_' + wh] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        out['boot95'] = ci
    return out


def variant_null(tokens, common, uo, rng, R=20, cap=5000):
    rare_toks = [w for w in tokens if w and w not in common]
    alpha = {x for w in set(tokens) for x in uo(w)}
    nb = E.Neighbours(common, uo, alpha)
    obs = float(np.mean([nb.has(w, 'ANY1') for w in rare_toks]))
    seqs = [uo(w) for w in rare_toks]
    pool = [x for s in seqs for x in s]
    lens = [len(s) for s in seqs]
    shares = []
    for _ in range(R):
        rng.shuffle(pool)
        strs, i = [], 0
        for L in lens:
            strs.append(''.join(pool[i:i + L]))
            i += L
        if len(strs) > cap:
            strs = rng.sample(strs, cap)
        strs = [s for s in strs if s not in common]
        nb.cache.clear()
        shares.append(float(np.mean([nb.has(s, 'ANY1') for s in strs])))
    return {'observed': obs, 'null_mean': float(np.mean(shares)), 'null_sd': float(np.std(shares)),
            'ratio': obs / float(np.mean(shares)), 'n_rare_tokens': len(rare_toks)}


def main():
    idle()
    rng = np.random.default_rng(8032)
    prng = random.Random(8032)
    ctm = set(json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' / 'class_token_map.json',
                             encoding='utf-8'))['token_to_class'])
    vb = B4.voynich_b_blocks()
    btoks = [w for f in vb for _, ln in vb[f] for w in ln]
    h = sum(w not in ctm for w in btoks) / len(btoks)
    par = []
    for f in sorted(vb, key=B4.folio_key):
        cur = None
        for pf, ln in vb[f]:
            if pf or cur is None:
                cur = []
                par.append(cur)
            cur.append(ln)
    gl = lambda w: B4.GL.findall(w)
    texts = {'B': (par, par, btoks, ctm, gl)}
    for name, blocks in B4.line_controls().items():
        toks = [w for b in blocks for l in b for w in l if w]
        texts[name] = (blocks, blocks, toks, E.top_set(toks, h), list)
    res, log = {'texts': {}}, []
    for name, (s1b, s2b, toks, common, uo) in texts.items():
        rare = lambda w, common=common: bool(w) and w not in common
        sel = select(s2b, s1b, uo)
        r = {'selected': {k: [(u, round(e, 2), x, d) for e, u, x, d in v] for k, v in sel.items()},
             'none': ratios(s1b, s2b, rare, rng if name == 'B' else None), 'k': {}, 'k2_by_kind': {}}
        for k in KS:
            m = marker(sel, uo, k)
            r['k'][k] = ratios(s1b, s2b, lambda w, m=m: rare(w) and not m(w), rng if name == 'B' else None)
            r['k'][k]['rare_tokens_marked_share'] = sum(rare(w) and m(w) for w in toks) / sum(map(rare, toks))
        for kind in ('INITIAL', 'FINAL', 'FIRST_LINE'):
            m = marker(sel, uo, 2, (kind,))
            r['k2_by_kind'][kind] = ratios(s1b, s2b, lambda w, m=m: rare(w) and not m(w))
        r['variant_null'] = variant_null(toks, common, uo, prng)
        if name == 'B':
            r['variant_null_eva_letters'] = variant_null(toks, common, list, prng)
        res['texts'][name] = r
    ctl = list(E.CONTROLS)
    reading = {}
    for k in KS:
        reading[k] = {}
        for st in ('S1', 'S2_first', 'S2_last'):
            bv = res['texts']['B']['k'][k][st]
            lo = res['texts']['B']['k'][k]['boot95'][st][0]
            cv = {c: res['texts'][c]['k'][k][st] for c in ctl}
            cmax = max(cv.values())
            excess = {}
            for t in ['B'] + ctl:
                r0 = res['texts'][t]['none'][st]
                excess[t] = (r0 - res['texts'][t]['k'][k][st]) / (r0 - 1) if r0 > 1.05 else None
            reading[k][st] = {'B': bv, 'B_lo': lo, 'controls': cv, 'excess_removed': excess,
                              'call': 'WITHIN' if bv <= cmax else ('ABOVE ALL' if lo > cmax else
                                                                   'ABOVE, NOT SEPARATED')}
    res['reading'] = reading
    (RES / 'sym803.json').write_text(json.dumps(res, indent=1, default=str), encoding='utf-8')
    short = lambda c: c.split(' (')[0]
    for name, r in res['texts'].items():
        log.append(f"== {name}")
        for kind, v in r['selected'].items():
            log.append(f"  selected {kind}: " + ', '.join(f"{u} x{e} ({x} vs ref {d})" for u, e, x, d in v))
        n0 = r['none']
        log.append(f"  no removal: S1 {n0['S1']:.3f}, S2 first {n0['S2_first']:.3f}, last {n0['S2_last']:.3f}")
        for k in KS:
            v = r['k'][k]
            line = (f"  k={k}: marked share of rare tokens {v['rare_tokens_marked_share']:.3f}; S1 {v['S1']:.3f}, "
                    f"S2 first {v['S2_first']:.3f}, last {v['S2_last']:.3f}")
            if 'boot95' in v:
                line += '; boot95 ' + ', '.join(f"{a} [{b[0]:.2f}, {b[1]:.2f}]" for a, b in v['boot95'].items())
            log.append(line)
        for kind, v in r['k2_by_kind'].items():
            log.append(f"  k=2 {kind} only: S1 {v['S1']:.3f}, S2 first {v['S2_first']:.3f}, last {v['S2_last']:.3f}")
        vn = r['variant_null']
        log.append(f"  variant share: observed {vn['observed']:.3f}, unit-shuffle null {vn['null_mean']:.3f} "
                   f"(sd {vn['null_sd']:.3f}), ratio {vn['ratio']:.2f} ({vn['n_rare_tokens']} rare tokens)")
        if 'variant_null_eva_letters' in r:
            vn = r['variant_null_eva_letters']
            log.append(f"  variant share in EVA letters: observed {vn['observed']:.3f}, null {vn['null_mean']:.3f}, "
                       f"ratio {vn['ratio']:.2f}")
    log.append('\nREADING (PLAN.md symmetric check; k = 2 primary)')
    for k in KS:
        for st, v in reading[k].items():
            ex = ', '.join(f"{short(t)} {x:.2f}" if x is not None else f"{short(t)} n/a"
                           for t, x in v['excess_removed'].items())
            log.append(f"  k={k}{'*' if k == 2 else ' '} {st}: B {v['B']:.3f} (lo {v['B_lo']:.2f}); controls "
                       + ', '.join(f"{short(c)} {x:.3f}" for c, x in v['controls'].items())
                       + f" -> {v['call']}; excess removed: {ex}")
    print('\n'.join(log))
    (RES / 'log_sym803.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
