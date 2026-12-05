# -*- coding: utf-8 -*-
"""PHASE_802 B4: the measurable human-track (HT/UN) row families, on Currier B and on the same rarity cut in other
texts. Reading rule: PLAN.md (written before this script's Voynich values were computed).

HT in B: P-text tokens whose word is not among the 480 grammar types (the class map; = outside the manuscript's 480
most frequent words, A0). In a control text: tokens outside the text's top-K types, K the smallest number whose
coverage reaches 1 - h, h = B's HT token share (the rarest h of tokens). Empty strings (continued words in line
controls) take no part; a line-final word is dropped when the next line starts with a continued word.

Statistics
  S1  first-line enrichment (C747, C840, C844, C851): HT share on the first line of a block / HT share on its other
      lines (blocks with >= 2 lines). B: folio blocks and paragraph blocks. Line controls: Aberdeen Bestiary pages,
      Brunschwig 1500 paragraphs, Gaskell-Bowern gibberish blocks. p: first line replaced by a random line of the same
      block (2,000 draws).
  S1e opening-window enrichment: HT share in the first 10 tokens of a block / in the rest (blocks >= 20 tokens).
      B folios and paragraphs; PHASE_800 works (entries).
  S2  line-edge enrichment (C803): on lines that are not block-first and have >= 3 words, HT share of the first word
      and of the last word / HT share of the other words.
  S3  HT adjacency (C453): share of within-line (within-entry) adjacent pairs that are HT-HT, / mean under a within-
      line shuffle (200 shuffles).
  S4  length (C170, C610, C612, C618): mean length of HT tokens / of the other tokens; B in EVA glyph units, controls
      in letters.
  S5  hapax share of HT types; share of HT types found in one block only (C566, C870).
  S6  density dispersion across blocks (C746): sum((x - n p)^2 / (n p (1 - p))) / (m - 1) over blocks with n >= 50.
  --- added after the rigor review (post hoc; same reading rule; descriptive) ---
  S7  adjacent-block sharing (C453, which is adjacent FOLIOS sharing HT types, not token adjacency): mean Jaccard of
      the HT type sets of consecutive blocks / mean over block pairs >= 2 apart; the same for all types (C361/C424
      analogue). Blocks in manuscript order (B folios by folio number, r before v).
  S5L first-line rare types (C870): share of HT types occurring on block-first lines that occur once in the text.
  B own cut: S1, S2, S4 also with B's own rarest-h cut (the controls' rule) instead of the class map.
  Line controls: line-final pieces of hyphenated words are blanked in every statistic (was S2 only).
Output: results/b4_ht_rows.json, results/log_b4_ht_rows.txt
"""
import json
import random
import re
import sys
from collections import Counter

import numpy as np

from common802 import ROOT, RES, idle, line_key, real_works, sample_entries

GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')


def folio_key(f):
    m = re.match(r'f(\d+)([rv])(\d*)', f)
    return (int(m.group(1)), m.group(2), int(m.group(3) or 0)) if m else (10 ** 6, f, 0)


def s7(blocks_tokens, isht):
    hs = [{w for w in b if w and isht(w)} for b in blocks_tokens]
    al = [{w for w in b if w} for b in blocks_tokens]

    def ratio(sets):
        jac = lambda a, b: len(a & b) / len(a | b) if (a | b) else 0.0
        adj = [jac(sets[i], sets[i + 1]) for i in range(len(sets) - 1)]
        non = [jac(sets[i], sets[j]) for i in range(len(sets)) for j in range(i + 2, len(sets))]
        return float(np.mean(adj) / np.mean(non)) if np.mean(non) > 0 else float('nan')
    return {'ht_ratio': ratio(hs), 'all_ratio': ratio(al), 'n_blocks': len(blocks_tokens)}


def s5l(blocks, isht, all_tokens):
    c = Counter(w for w in all_tokens if w)
    first = set()
    for lines in blocks:
        ls = [[w for w in l if w] for l in lines]
        ls = [l for l in ls if l]
        if ls:
            first.update(w for w in ls[0] if isht(w))
    return {'hapax_share': sum(c[w] == 1 for w in first) / len(first), 'n_types': len(first)}


def voynich_b_blocks():
    """Currier B P text: {folio: [(is_par_first_line, [words])]} in numeric line order."""
    from scripts.voynich import Transcript
    by = {}
    for i, t in enumerate(Transcript().all()):
        if not t.placement.startswith('P') or not t.word or '*' in t.word or t.language != 'B':
            continue
        by.setdefault(t.folio, {}).setdefault(t.line, []).append((i, t.word, t.par_initial))
    out = {}
    for f, lines in by.items():
        rows = []
        for l in sorted(lines, key=line_key):
            ws = sorted(lines[l])
            rows.append((any(p for _, _, p in ws), [w for _, w, _ in ws]))
        out[f] = rows
    return out


def rare_cut(tokens, h):
    c = Counter(t for t in tokens if t)
    n = sum(c.values())
    acc, top = 0, set()
    for w, v in c.most_common():
        if acc >= (1 - h) * n:
            break
        top.add(w)
        acc += v
    return lambda w: bool(w) and w not in top


def clean_edges(lines):
    """Drop a line-final word when the next line starts with a continued word ('')."""
    out = [list(l) for l in lines]
    for i in range(len(out) - 1):
        if out[i + 1] and out[i + 1][0] == '' and out[i]:
            out[i][-1] = ''
    return out


def s1(blocks, isht, rng, ndraw=2000):
    first, rest, reps = [0, 0], [0, 0], []
    usable = []
    for lines in blocks:
        ls = [[w for w in l if w] for l in lines]
        ls = [l for l in ls if l]
        if len(ls) < 2:
            continue
        usable.append(ls)
        first[0] += sum(map(isht, ls[0]))
        first[1] += len(ls[0])
        for l in ls[1:]:
            rest[0] += sum(map(isht, l))
            rest[1] += len(l)
    obs = (first[0] / first[1]) / (rest[0] / rest[1])
    null = []
    for _ in range(ndraw):
        f, r = [0, 0], [0, 0]
        for ls in usable:
            j = rng.randrange(len(ls))
            for k, l in enumerate(ls):
                tgt = f if k == j else r
                tgt[0] += sum(map(isht, l))
                tgt[1] += len(l)
        null.append((f[0] / f[1]) / (r[0] / r[1]))
    return {'ratio': obs, 'n_blocks': len(usable), 'null_mean': float(np.mean(null)),
            'p_upper': (1 + sum(x >= obs for x in null)) / (ndraw + 1)}


def s1e(blocks_tokens, isht, W=10):
    a, b = [0, 0], [0, 0]
    for toks in blocks_tokens:
        toks = [w for w in toks if w]
        if len(toks) < 2 * W:
            continue
        a[0] += sum(map(isht, toks[:W]))
        a[1] += W
        b[0] += sum(map(isht, toks[W:]))
        b[1] += len(toks) - W
    return {'ratio': (a[0] / a[1]) / (b[0] / b[1]) if a[1] and b[0] else float('nan'), 'n_tokens_head': a[1]}


def s2(blocks, isht):
    f, l, m = [0, 0], [0, 0], [0, 0]
    for lines in blocks:
        for k, ln in enumerate(clean_edges(lines)):
            if k == 0 or len(ln) < 3:
                continue
            if ln[0]:
                f[0] += isht(ln[0])
                f[1] += 1
            if ln[-1]:
                l[0] += isht(ln[-1])
                l[1] += 1
            for w in ln[1:-1]:
                if w:
                    m[0] += isht(w)
                    m[1] += 1
    mid = m[0] / m[1]
    return {'first_ratio': (f[0] / f[1]) / mid, 'last_ratio': (l[0] / l[1]) / mid, 'mid_share': mid,
            'n_lines': f[1]}


def s3(units, isht, rng, R=200):
    def rate(us):
        both = tot = 0
        for u in us:
            for a, b in zip(u, u[1:]):
                tot += 1
                both += isht(a) and isht(b)
        return both / tot
    us = [[w for w in u if w] for u in units]
    us = [u for u in us if len(u) >= 2]
    obs = rate(us)
    null = np.mean([rate([rng.sample(u, len(u)) for u in us]) for _ in range(R)])
    return {'oe': obs / null}


def s4(tokens, isht, unit_len):
    h = [unit_len(w) for w in tokens if w and isht(w)]
    g = [unit_len(w) for w in tokens if w and not isht(w)]
    return {'ratio': float(np.mean(h) / np.mean(g)), 'ht_mean': float(np.mean(h)), 'other_mean': float(np.mean(g))}


def s5(blocks_tokens, isht):
    c = Counter(w for b in blocks_tokens for w in b if w and isht(w))
    nb = Counter()
    for b in blocks_tokens:
        nb.update({w for w in b if w and isht(w)})
    return {'hapax_share_types': sum(v == 1 for v in c.values()) / len(c),
            'one_block_share_types': sum(v == 1 for v in nb.values()) / len(nb), 'n_types': len(c)}


def s6(blocks_tokens, isht, nmin=50):
    xs = [(sum(map(isht, [w for w in b if w])), len([w for w in b if w])) for b in blocks_tokens]
    xs = [(x, n) for x, n in xs if n >= nmin]
    p = sum(x for x, _ in xs) / sum(n for _, n in xs)
    chi = sum((x - n * p) ** 2 / (n * p * (1 - p)) for x, n in xs)
    return {'dispersion': chi / (len(xs) - 1), 'n_blocks': len(xs)}


def line_controls():
    sys.path.insert(0, str(ROOT / 'phases' / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'))
    import ctl786
    out = {}
    for name, fn, unit in (('Aberdeen Bestiary (pages)', ctl786.aberdeen, 'page'),
                           ('Brunschwig 1500 (paragraphs)', ctl786.brunschwig1500, 'para'),
                           ('Gaskell-Bowern gibberish (blocks)', ctl786.gibberish, 'block')):
        paras, _ = fn()
        out[name] = [clean_edges(p['lines']) for p in paras]
    return out


def main():
    idle()
    rng = random.Random(802)
    res, log = {}, []
    ctm = json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' / 'class_token_map.json',
                         encoding='utf-8'))['token_to_class']
    vb = voynich_b_blocks()
    btoks = [w for f in vb for _, ln in vb[f] for w in ln]

    def isht_b(w):
        return w not in ctm
    h = sum(map(isht_b, btoks)) / len(btoks)
    log.append(f"Currier B P text: {len(btoks)} tokens, HT share h = {h:.4f}")
    fol_blocks = [[ln for _, ln in vb[f]] for f in sorted(vb, key=folio_key)]
    par_blocks = []
    for f in sorted(vb, key=folio_key):
        cur = None
        for pf, ln in vb[f]:
            if pf or cur is None:
                cur = []
                par_blocks.append(cur)
            cur.append(ln)
    gl = lambda w: len(GL.findall(w))
    B = {}
    B['S1_folio'] = s1(fol_blocks, isht_b, rng)
    B['S1_par'] = s1(par_blocks, isht_b, rng)
    B['S1e_folio'] = s1e([[w for l in b for w in l] for b in fol_blocks], isht_b)
    B['S1e_par'] = s1e([[w for l in b for w in l] for b in par_blocks], isht_b)
    B['S2'] = s2(par_blocks, isht_b)
    B['S3'] = s3([l for b in fol_blocks for l in b], isht_b, rng)
    B['S4'] = s4(btoks, isht_b, gl)
    B['S5_folio'] = s5([[w for l in b for w in l] for b in fol_blocks], isht_b)
    B['S6_folio'] = s6([[w for l in b for w in l] for b in fol_blocks], isht_b)
    B['S7_folio'] = s7([[w for l in b for w in l] for b in fol_blocks], isht_b)
    B['S5L_folio'] = s5l(fol_blocks, isht_b, btoks)
    own = rare_cut(btoks, h)
    B['own_cut_agreement'] = sum(own(w) == isht_b(w) for w in btoks) / len(btoks)
    B['S1_folio_own'] = s1(fol_blocks, own, rng)
    B['S1_par_own'] = s1(par_blocks, own, rng)
    B['S2_own'] = s2(par_blocks, own)
    B['S4_own'] = s4(btoks, own, gl)
    B['S4_own_letters'] = s4(btoks, own, len)
    B['S4_letters'] = s4(btoks, isht_b, len)
    res['B'] = B
    lc = {}
    for name, blocks in line_controls().items():
        toks = [w for b in blocks for l in b for w in l if w]
        isht = rare_cut(toks, h)
        r = {'n_tokens': len(toks), 'S1': s1(blocks, isht, rng), 'S2': s2(blocks, isht),
             'S3': s3([l for b in blocks for l in b], isht, rng), 'S4': s4(toks, isht, len),
             'S5': s5([[w for l in b for w in l] for b in blocks], isht),
             'S6': s6([[w for l in b for w in l] for b in blocks], isht),
             'S1e': s1e([[w for l in b for w in l] for b in blocks], isht),
             'S7': s7([[w for l in b for w in l] for b in blocks], isht), 'S5L': s5l(blocks, isht, toks)}
        lc[name] = r
    res['line_controls'] = lc
    ec = {}
    for w in real_works():
        s = sample_entries(w['entries'], len(btoks))
        if s is None:
            continue
        toks = [t for e in s for t in e]
        isht = rare_cut(toks, h)
        ec[w['work_id']] = {'genre': w['genre'], 'S1e': s1e(s, isht), 'S3': s3(s, isht, rng), 'S4': s4(toks, isht, len),
                            'S5': s5(s, isht), 'S6': s6(s, isht), 'S7': s7(s, isht)}
    res['entry_controls'] = ec

    def rng_of(vals):
        v = np.array([x for x in vals if x == x])
        return f"[{v.min():.2f}, {np.median(v):.2f}, {v.max():.2f}]" if len(v) else 'n/a'
    L = lc.values()
    E = ec.values()
    log.append(f"S1 first line: B folio {B['S1_folio']['ratio']:.2f} (p {B['S1_folio']['p_upper']:.4f}), "
               f"B paragraph {B['S1_par']['ratio']:.2f} (p {B['S1_par']['p_upper']:.4f}); line controls "
               + '; '.join(f"{k} {v['S1']['ratio']:.2f} (p {v['S1']['p_upper']:.4f})" for k, v in lc.items()))
    log.append(f"S1e opening 10 tokens: B folio {B['S1e_folio']['ratio']:.2f}, B paragraph {B['S1e_par']['ratio']:.2f};"
               f" line controls {rng_of(v['S1e']['ratio'] for v in L)}; entry controls [min, median, max] "
               f"{rng_of(v['S1e']['ratio'] for v in E)}")
    log.append(f"S2 line edges (body lines): B first {B['S2']['first_ratio']:.2f} last {B['S2']['last_ratio']:.2f}; "
               + '; '.join(f"{k} first {v['S2']['first_ratio']:.2f} last {v['S2']['last_ratio']:.2f}"
                           for k, v in lc.items()))
    log.append(f"S3 HT-HT adjacency O/E: B {B['S3']['oe']:.2f}; line controls {rng_of(v['S3']['oe'] for v in L)}; "
               f"entry controls {rng_of(v['S3']['oe'] for v in E)}")
    log.append(f"S4 length ratio HT/other: B {B['S4']['ratio']:.3f} (letters {B['S4_letters']['ratio']:.3f}; own cut "
               f"{B['S4_own']['ratio']:.3f}, letters {B['S4_own_letters']['ratio']:.3f}); line controls "
               + '; '.join(f"{k} {v['S4']['ratio']:.3f}" for k, v in lc.items())
               + f"; entry controls {rng_of(v['S4']['ratio'] for v in E)}")
    log.append(f"S5 hapax share of HT types: B {B['S5_folio']['hapax_share_types']:.3f}; line controls "
               f"{rng_of(v['S5']['hapax_share_types'] for v in L)}; entry controls "
               f"{rng_of(v['S5']['hapax_share_types'] for v in E)}. One-block share: B {B['S5_folio']['one_block_share_types']:.3f};"
               f" line controls {rng_of(v['S5']['one_block_share_types'] for v in L)}; entry controls "
               f"{rng_of(v['S5']['one_block_share_types'] for v in E)}")
    log.append(f"S6 density dispersion: B folios {B['S6_folio']['dispersion']:.2f} ({B['S6_folio']['n_blocks']} blocks); "
               f"line controls {rng_of(v['S6']['dispersion'] for v in L)}; entry controls "
               f"{rng_of(v['S6']['dispersion'] for v in E)}")
    log.append(f"S7 adjacent-block type sharing, adjacent/non-adjacent Jaccard: B HT {B['S7_folio']['ht_ratio']:.2f}, "
               f"all {B['S7_folio']['all_ratio']:.2f}; line controls HT "
               + '; '.join(f"{k} {v['S7']['ht_ratio']:.2f} (all {v['S7']['all_ratio']:.2f})" for k, v in lc.items())
               + f"; entry controls HT {rng_of(v['S7']['ht_ratio'] for v in E)}, all {rng_of(v['S7']['all_ratio'] for v in E)}")
    log.append(f"S5L hapax share of first-line HT types: B {B['S5L_folio']['hapax_share']:.3f} "
               f"({B['S5L_folio']['n_types']} types); line controls "
               + '; '.join(f"{k} {v['S5L']['hapax_share']:.3f}" for k, v in lc.items()))
    log.append(f"B own cut (agreement with class-map cut {B['own_cut_agreement']:.3f}): S1 folio "
               f"{B['S1_folio_own']['ratio']:.2f}, paragraph {B['S1_par_own']['ratio']:.2f}; S2 first "
               f"{B['S2_own']['first_ratio']:.2f} last {B['S2_own']['last_ratio']:.2f}")
    log.append('line controls: ' + '; '.join(f"{k}: n {v['n_tokens']}" for k, v in lc.items()))
    print('\n'.join(log))
    (RES / 'b4_ht_rows.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')
    (RES / 'log_b4_ht_rows.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
