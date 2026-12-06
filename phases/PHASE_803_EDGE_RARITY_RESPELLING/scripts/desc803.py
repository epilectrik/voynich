# -*- coding: utf-8 -*-
"""PHASE_803 descriptive follow-ups (post hoc, no call). Currier B, class-map cut, as edge803.py.
(1) S1 on line-interior tokens only: first-line vs other-line rare share, every line's first and last token
    dropped, with and without the ANY1 recount; and by token position within the first line (1, 2, 3, 4-last-but-one,
    last) against the same positions on the other lines.
    Same for the three line controls.
(2) The commonest distant rare types (nearest common type >= 3 units) on block-first lines, at line ends of body
    lines, and in line middles of body lines.
(3) B: S1 on line interiors for rare / far-rare tokens with and without p or f (C1788).
(4) B: S1 (paragraph) and S2 for rare tokens without each of three registry marks (parser articulator C1417, final
    m C1427/C1435, p/f C1788), alone and together; bootstrap over paragraphs. Asymmetric: the controls keep all their
    rare tokens (the symmetric version is sym803.py).
    After the rigor review: the articulator label is 'articulator_parser' (a property of the parse, not of position);
    rows without p/f alone and without articulator+final m added; the p/f placement counts are emitted.
Output: results/desc803.json, results/log_desc803.txt
"""
import json
from collections import Counter

import numpy as np

import edge803 as E
from edge803 import B4, ROOT, RES, idle


def interior_s1(blocks, isr):
    a = [0, 0]
    b = [0, 0]
    for lines in blocks:
        ls = [[w for w in l if w] for l in lines]
        ls = [l for l in ls if l]
        if len(ls) < 2:
            continue
        for k, l in enumerate(ls):
            tgt = a if k == 0 else b
            for w in l[1:-1]:
                tgt[0] += isr(w)
                tgt[1] += 1
    return (a[0] / a[1]) / (b[0] / b[1]), a[1]


def by_slot(blocks, isr):
    """Rare share by slot (first, second, third, inner, last) on block-first lines vs other lines (lines >= 5)."""
    out = {}
    for lines in blocks:
        ls = [[w for w in l if w] for l in lines]
        ls = [l for l in ls if l]
        if len(ls) < 2:
            continue
        for k, l in enumerate(ls):
            if len(l) < 5:
                continue
            grp = 'first_line' if k == 0 else 'other_lines'
            for i, w in enumerate(l):
                slot = ('1', '2', '3')[i] if i < 3 else ('last' if i == len(l) - 1 else 'inner')
                c = out.setdefault(grp, {}).setdefault(slot, [0, 0])
                c[0] += isr(w)
                c[1] += 1
    return {g: {s: (v[0] / v[1], v[1]) for s, v in d.items()} for g, d in out.items()}


def main():
    idle()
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
    texts = {'B': (par, btoks, ctm, lambda w: B4.GL.findall(w))}
    for name, blocks in B4.line_controls().items():
        toks = [w for b in blocks for l in b for w in l if w]
        texts[name] = (blocks, toks, E.top_set(toks, h), list)
    res, log = {}, []
    for name, (blocks, toks, common, uo) in texts.items():
        alpha = {x for w in set(toks) for x in uo(w)}
        nb = E.Neighbours(common, uo, alpha)
        rare = lambda w: bool(w) and w not in common
        far = lambda w: rare(w) and not nb.has(w, 'ANY1')
        r = {'interior_S1': interior_s1(blocks, rare)[0], 'interior_S1_ANY1': interior_s1(blocks, far)[0],
             'n_first_line_interior': interior_s1(blocks, rare)[1],
             'slots_rare': by_slot(blocks, rare), 'slots_far': by_slot(blocks, far)}
        res[name] = r
        log.append(f"== {name}: S1 (paragraph/page blocks) on line-interior tokens: rare {r['interior_S1']:.3f}, "
                   f"after ANY1 recount {r['interior_S1_ANY1']:.3f} (first-line interior tokens "
                   f"{r['n_first_line_interior']})")
        for key in ('slots_rare', 'slots_far'):
            s = r[key]
            log.append(f"  {key}: " + '; '.join(
                f"{sl} {s['first_line'][sl][0]:.3f}/{s['other_lines'][sl][0]:.3f}"
                f"={s['first_line'][sl][0] / s['other_lines'][sl][0]:.2f}" for sl in ('1', '2', '3', 'inner', 'last')))
    # (3) B: does the first-line excess of non-variant rare words come from p/f gallows (C1788)?
    uo = lambda w: B4.GL.findall(w)
    nbB = E.Neighbours(ctm, uo, {x for w in set(btoks) for x in uo(w)})
    pf = lambda w: 'p' in w or 'f' in w
    farB = lambda w: bool(w) and w not in ctm and not nbB.has(w, 'ANY1')
    res['B_pf_split'] = {
        'interior_S1_far_no_pf': interior_s1(par, lambda w: farB(w) and not pf(w))[0],
        'interior_S1_far_with_pf': interior_s1(par, lambda w: farB(w) and pf(w))[0],
        'interior_S1_rare_no_pf': interior_s1(par, lambda w: bool(w) and w not in ctm and not pf(w))[0],
        'interior_S1_all_tokens_with_pf': interior_s1(par, lambda w: bool(w) and pf(w))[0]}
    log.append('B p/f split (S1 on line-interior tokens, paragraph blocks): ' + ', '.join(
        f"{k} {v:.3f}" for k, v in res['B_pf_split'].items()))
    # (4) B: do the S2 edge excesses come from the registry's edge glyphs? Line-initial articulator (Morphology,
    # C1417), word-final m (C1427/C1435), p/f (C1788). S2 ratios (body lines, as B4) for rare tokens split by the mark,
    # and the S1 paragraph ratio (whole lines) for rare tokens with none of the three marks.
    from scripts.voynich import Morphology
    morph = Morphology()
    art = {w: morph.extract(w).articulator is not None for w in set(btoks)}
    marks = {'articulator_parser': lambda w: art[w], 'final_m': lambda w: w.endswith('m'), 'p_or_f': pf}
    any_mark = lambda w: any(f(w) for f in marks.values())
    rareB = lambda w: bool(w) and w not in ctm
    sp = {}
    # p/f placement (whole lines, paragraph blocks; emitted after the review)
    n_pf = n_pf_fl = n_fl = n_all = 0
    for lines in par:
        ls = [l for l in lines if l]
        for k, l in enumerate(ls):
            for w in l:
                n_all += 1
                n_fl += k == 0
                n_pf += pf(w)
                n_pf_fl += pf(w) and k == 0
    sp['pf_placement_whole_lines'] = {'pf_tokens': n_pf, 'pf_tokens_on_par_first_lines': n_pf_fl,
                                      'share_on_first_lines': n_pf_fl / n_pf, 'first_line_token_share': n_fl / n_all,
                                      'pf_tokens_among_480': sum(pf(w) and w in ctm for w in btoks)}
    for lab, f in (('pf', pf), ('final_m', lambda w: w.endswith('m')), ('articulator_parser', lambda w: art[w])):
        n = sum(map(f, btoks))
        sp[f'share_of_{lab}_tokens_among_480'] = sum(f(w) and w in ctm for w in btoks) / n
    # line-first rare tokens whose first-found START edit deletes a leading y, s, d or t: how many are parser-articulated
    n_del = n_del_art = 0
    for pos, w in E.positions(par, par):
        if pos != 'line_first' or w in ctm:
            continue
        st = nbB(w)['START']
        if st in ('del y', 'del s', 'del d', 'del t'):
            n_del += 1
            n_del_art += art[w]
    sp['line_first_del_ysdt'] = {'tokens': n_del, 'with_parser_articulator': n_del_art}
    for label, pred in (('rare', rareB), ('rare_no_articulator_parser', lambda w: rareB(w) and not art[w]),
                        ('rare_no_final_m', lambda w: rareB(w) and not w.endswith('m')),
                        ('rare_no_pf', lambda w: rareB(w) and not pf(w)),
                        ('rare_no_articulator_no_final_m', lambda w: rareB(w) and not art[w]
                         and not w.endswith('m')),
                        ('rare_no_mark', lambda w: rareB(w) and not any_mark(w)),
                        ('far_no_mark', lambda w: farB(w) and not any_mark(w))):
        rows = E.s2_rows(par, pred)
        r1 = E.s1_rows(par, pred)
        sp[label] = {'S2_first': float(E.s2_ratio(rows, 'first')), 'S2_last': float(E.s2_ratio(rows, 'last')),
                     'S1_par': float(E.s1_ratio(r1))}
        rng = np.random.default_rng(8031)
        idx = rng.integers(0, len(rows), (E.NBOOT, len(rows)))
        ci = {}
        for wh in ('first', 'last'):
            v = E.s2_ratio(rows[idx], wh)
            ci['S2_' + wh] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        idx = rng.integers(0, len(r1), (E.NBOOT, len(r1)))
        v = E.s1_ratio(r1[idx])
        ci['S1_par'] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        t = rows.sum(0)
        t1 = r1.sum(0)
        sp[label + '_boot95'] = ci
        sp[label + '_counts'] = {'S2_first': int(t[0]), 'S2_last': int(t[2]), 'S2_mid': int(t[4]),
                                 'S1_first_line': int(t1[0]), 'S1_other_lines': int(t1[2])}
    for label, f in marks.items():
        rows = E.s2_rows(par, lambda w, f=f: bool(w) and f(w))
        sp['all_tokens_with_' + label] = {'S2_first': float(E.s2_ratio(rows, 'first')),
                                          'S2_last': float(E.s2_ratio(rows, 'last')),
                                          'S1_par': float(E.s1_ratio(E.s1_rows(par, lambda w, f=f: bool(w) and f(w)))),
                                          'share_of_rare_tokens': sum(rareB(w) and f(w) for w in btoks) /
                                          sum(map(rareB, btoks))}
    sp['share_of_rare_tokens_with_any_mark'] = sum(rareB(w) and any_mark(w) for w in btoks) / sum(map(rareB, btoks))
    res['B_edge_mark_split'] = sp
    fmt = lambda b: (f"[{b[0]:.2f}, {b[1]:.2f}]" if isinstance(b, list) else f"{b}" if isinstance(b, int)
                     else f"{b:.3f}")
    for k, v in sp.items():
        log.append(f"B edge-mark split {k}: " + (', '.join(f"{a} {fmt(b)}" for a, b in v.items())
                                                 if isinstance(v, dict) else f"{v:.3f}"))
    # (2) distant rare types in B
    rtypes = {w for w in btoks if w not in ctm}
    dmin = E.nearest_common(rtypes, ctm, uo)
    cnt = {'block_first_line': Counter(), 'line_last': Counter(), 'line_middle': Counter(), 'line_first': Counter()}
    tot = Counter()
    for pos, w in E.positions(par, par):
        if w in ctm:
            continue
        tot[pos] += 1
        if dmin[w] >= 3 and pos in cnt:
            cnt[pos][w] += 1
    res['B_distant_examples'] = {p: {'n_distant': sum(c.values()), 'n_rare': tot[p], 'types': len(c),
                                     'top': c.most_common(25)} for p, c in cnt.items()}
    for p, v in res['B_distant_examples'].items():
        log.append(f"B distant rare (d>=3) at {p}: {v['n_distant']}/{v['n_rare']} rare tokens, {v['types']} types; "
                   + ', '.join(f"{w} {c}" for w, c in v['top'][:20]))
    print('\n'.join(log))
    (RES / 'desc803.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    (RES / 'log_desc803.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
