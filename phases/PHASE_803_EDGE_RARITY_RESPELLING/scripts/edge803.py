# -*- coding: utf-8 -*-
"""PHASE_803: is Currier B's rare vocabulary at line edges (S2, C803) and on first lines (S1, C747/C840/C844/C851) a
respelling of common words? Reading rule: PLAN.md (written before any recounted value was computed).

Populations, cuts and the S1/S2 definitions are PHASE_802 B4's (b4_ht_rows.py, imported; its main() is not run).
A rare token is an EDIT VARIANT of a common word under an edit set if one edit in the set turns it into a common type.
Units: EVA glyph units for B (B4.GL), letters for the line controls. Edits: deletion, substitution by any unit seen in
the text, insertion. START = edit at the first unit or insertion before it; END = edit at the last unit or insertion
after it; OUTER1 = START or END; ANY1 = edit distance 1 anywhere. Every recount applies to every token of every
position: a rare edit variant counts as common, nothing else changes.
Rerun after the first run (PLAN.md, correction and additions):
- the control list is explicit; the first run's reading had dropped Brunschwig 1500 (its name starts with "B");
- added, descriptive: the nearest common type's edit distance (Levenshtein over units) for every rare type, with
  the shares at 1, 2, >=3 by position class and the ANY2 recount (distance <= 2); the mean unit length of rare tokens
  by position class; the ANY1 share at the edge / first-line classes against its expectation from the reference
  class's per-length shares.
Output: results/edge803.json, results/log_edge803.txt
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve()
P802 = HERE.parents[2] / 'PHASE_802_HT_FREQUENCY_AUDIT' / 'scripts'
sys.path.insert(0, str(P802))
from common802 import ROOT, idle  # noqa: E402
import b4_ht_rows as B4  # noqa: E402

RES = HERE.parents[1] / 'results'
SETS = ('NONE', 'START', 'END', 'OUTER1', 'ANY1', 'ANY2')
PRIMARY = {'S1_folio': 'ANY1', 'S1_par': 'ANY1', 'S2_first': 'OUTER1', 'S2_last': 'OUTER1'}
NBOOT = 2000
CONTROLS = ('Aberdeen Bestiary (pages)', 'Brunschwig 1500 (paragraphs)', 'Gaskell-Bowern gibberish (blocks)')
REF = {'line_first': 'line_middle', 'line_last': 'line_middle', 'block_first_line': 'block_other_lines'}


@njit(cache=False)
def _nearest(ra, rl, ca, cl, maxlen):
    out = np.empty(ra.shape[0], np.int64)
    prev = np.empty(maxlen + 1, np.int64)
    cur = np.empty(maxlen + 1, np.int64)
    for i in range(ra.shape[0]):
        la = rl[i]
        best = 1 << 30
        for j in range(ca.shape[0]):
            lb = cl[j]
            if abs(la - lb) >= best:
                continue
            for y in range(lb + 1):
                prev[y] = y
            for x in range(1, la + 1):
                cur[0] = x
                a = ra[i, x - 1]
                for y in range(1, lb + 1):
                    c = prev[y - 1] + (0 if a == ca[j, y - 1] else 1)
                    d = prev[y] + 1
                    if d < c:
                        c = d
                    d = cur[y - 1] + 1
                    if d < c:
                        c = d
                    cur[y] = c
                for y in range(lb + 1):
                    prev[y] = cur[y]
            if prev[lb] < best:
                best = prev[lb]
        out[i] = best
    return out


def nearest_common(rare_types, common, units_of):
    """{rare type: edit distance in units to the nearest common type}."""
    rare_types = sorted(rare_types)
    seqs_r = [units_of(w) for w in rare_types]
    seqs_c = [units_of(w) for w in sorted(common)]
    ids = {}
    for s in seqs_r + seqs_c:
        for u in s:
            ids.setdefault(u, len(ids))
    maxlen = max(len(s) for s in seqs_r + seqs_c)

    def enc(seqs):
        a = np.zeros((len(seqs), maxlen), np.int64)
        for i, s in enumerate(seqs):
            a[i, :len(s)] = [ids[u] for u in s]
        return a, np.array([len(s) for s in seqs], np.int64)
    ra, rl = enc(seqs_r)
    ca, cl = enc(seqs_c)
    d = _nearest(ra, rl, ca, cl, maxlen)
    return dict(zip(rare_types, map(int, d)))


def top_set(tokens, h):
    """Common types under PHASE_802's rarest-h rule (mirrors B4.rare_cut)."""
    c = Counter(t for t in tokens if t)
    n = sum(c.values())
    acc, top = 0, set()
    for w, v in c.most_common():
        if acc >= (1 - h) * n:
            break
        top.add(w)
        acc += v
    return top


class Neighbours:
    """Edit-1 neighbours of a word among the common types, split by where the edit falls."""

    def __init__(self, common, units_of, alphabet):
        self.common, self.units_of, self.alpha, self.cache = common, units_of, sorted(alphabet), {}

    def __call__(self, w):
        if w in self.cache:
            return self.cache[w]
        u = self.units_of(w)
        L = len(u)
        hit = {'START': None, 'END': None, 'INT': None}

        def mark(where, desc):
            for k in where:
                if hit[k] is None:
                    hit[k] = desc

        def where_at(i, ins=False):
            if ins:
                return ['START'] if i == 0 else (['END'] if i == L else ['INT'])
            out = []
            if i == 0:
                out.append('START')
            if i == L - 1:
                out.append('END')
            return out or ['INT']
        C = self.common
        for i in range(L):
            c = ''.join(u[:i] + u[i + 1:])
            if c and c in C:
                mark(where_at(i), f'del {u[i]}')
        for i in range(L):
            for a in self.alpha:
                if a != u[i]:
                    c = ''.join(u[:i] + [a] + u[i + 1:])
                    if c in C:
                        mark(where_at(i), f'sub {u[i]}>{a}')
        for i in range(L + 1):
            for a in self.alpha:
                c = ''.join(u[:i] + [a] + u[i:])
                if c in C:
                    mark(where_at(i, ins=True), f'ins {a}')
        self.cache[w] = hit
        return hit

    def has(self, w, eset):
        if eset == 'NONE':
            return False
        h = self(w)
        if eset == 'START':
            return h['START'] is not None
        if eset == 'END':
            return h['END'] is not None
        if eset == 'OUTER1':
            return h['START'] is not None or h['END'] is not None
        return any(v is not None for v in h.values())


def s1_rows(blocks, isr):
    rows = []
    for lines in blocks:
        ls = [[w for w in l if w] for l in lines]
        ls = [l for l in ls if l]
        if len(ls) < 2:
            continue
        rows.append((sum(map(isr, ls[0])), len(ls[0]), sum(isr(w) for l in ls[1:] for w in l),
                     sum(len(l) for l in ls[1:])))
    return np.array(rows, float)


def s2_rows(blocks, isr):
    rows = []
    for lines in blocks:
        f, l, m = [0, 0], [0, 0], [0, 0]
        for k, ln in enumerate(B4.clean_edges(lines)):
            if k == 0 or len(ln) < 3:
                continue
            if ln[0]:
                f[0] += isr(ln[0])
                f[1] += 1
            if ln[-1]:
                l[0] += isr(ln[-1])
                l[1] += 1
            for w in ln[1:-1]:
                if w:
                    m[0] += isr(w)
                    m[1] += 1
        rows.append(f + l + m)
    return np.array(rows, float)


def s1_ratio(a):
    return (a[..., 0].sum(-1) / a[..., 1].sum(-1)) / (a[..., 2].sum(-1) / a[..., 3].sum(-1))


def s2_ratio(a, which):
    j = 0 if which == 'first' else 2
    return (a[..., j].sum(-1) / a[..., j + 1].sum(-1)) / (a[..., 4].sum(-1) / a[..., 5].sum(-1))


def positions(blocks, s1_blocks):
    """Yields (position class, word) for the directional shares: S2's body-line first/last/middle and S1's
    first-line/rest."""
    for lines in blocks:
        for k, ln in enumerate(B4.clean_edges(lines)):
            if k == 0 or len(ln) < 3:
                continue
            if ln[0]:
                yield 'line_first', ln[0]
            if ln[-1]:
                yield 'line_last', ln[-1]
            for w in ln[1:-1]:
                if w:
                    yield 'line_middle', w
    for lines in s1_blocks:
        ls = [[w for w in l if w] for l in lines]
        ls = [l for l in ls if l]
        if len(ls) < 2:
            continue
        for w in ls[0]:
            yield 'block_first_line', w
        for l in ls[1:]:
            for w in l:
                yield 'block_other_lines', w


def analyse(name, s1_sets, s2_blocks, tokens, common, units_of, rng, boot_units=None):
    """s1_sets: {'S1_folio': blocks, ...}; s2_blocks: blocks for S2. Returns the result dict."""
    alpha = {x for w in set(tokens) for x in units_of(w)}
    nb = Neighbours(common, units_of, alpha)
    rare = lambda w: bool(w) and w not in common
    out = {'n_tokens': len(tokens), 'n_common_types': len(common), 'alphabet': len(alpha),
           'rare_share': sum(map(rare, tokens)) / len(tokens), 'recount': {}}
    rtypes = {w for w in tokens if rare(w)}
    dmin = nearest_common(rtypes, common, units_of)
    agree = sum((dmin[w] == 1) == nb.has(w, 'ANY1') for w in rtypes)
    out['any1_vs_unit_levenshtein_agreement'] = {'agree': agree, 'n_rare_types': len(rtypes)}
    for es in SETS:
        if es == 'ANY2':
            isr = (lambda w: rare(w) and dmin[w] > 2)
        else:
            isr = (lambda w, es=es: rare(w) and not nb.has(w, es))
        r = {'rare_share_after': sum(map(isr, tokens)) / len(tokens)}
        rows = {k: s1_rows(b, isr) for k, b in s1_sets.items()}
        rows['S2'] = s2_rows(s2_blocks, isr)
        for k in s1_sets:
            r[k] = float(s1_ratio(rows[k]))
        r['S2_first'] = float(s2_ratio(rows['S2'], 'first'))
        r['S2_last'] = float(s2_ratio(rows['S2'], 'last'))
        tot = rows['S2'].sum(0)
        r['S2_counts'] = {'first_rare': int(tot[0]), 'first_n': int(tot[1]), 'last_rare': int(tot[2]),
                          'last_n': int(tot[3]), 'mid_rare': int(tot[4]), 'mid_n': int(tot[5])}
        if boot_units is not None:
            ci = {}
            for k in s1_sets:
                a = rows[k]
                idx = rng.integers(0, len(a), (NBOOT, len(a)))
                v = s1_ratio(a[idx])
                ci[k] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
            a = rows['S2']
            idx = rng.integers(0, len(a), (NBOOT, len(a)))
            for wh in ('first', 'last'):
                v = s2_ratio(a[idx], wh)
                ci[f'S2_{wh}'] = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
            r['boot95'] = ci
        out['recount'][es] = r
    # directional shares among originally rare tokens, by position class
    s1b = s1_sets.get('S1_par', s1_sets.get('S1'))
    dirs = {}
    edits = {'line_first': Counter(), 'line_last': Counter(), 'line_middle_start': Counter(),
             'line_middle_end': Counter()}
    bylen = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for pos, w in positions(s2_blocks, s1b):
        if not rare(w):
            continue
        h = nb(w)
        d = dirs.setdefault(pos, Counter())
        d['n'] += 1
        L = len(units_of(w))
        d['len_sum'] += L
        d['d1'] += dmin[w] == 1
        d['d2'] += dmin[w] == 2
        d['d3plus'] += dmin[w] >= 3
        a1 = any(v is not None for v in h.values())
        bylen[pos][L][0] += a1
        bylen[pos][L][1] += 1
        d['START'] += h['START'] is not None
        d['END'] += h['END'] is not None
        d['OUTER1'] += h['START'] is not None or h['END'] is not None
        d['ANY1'] += any(v is not None for v in h.values())
        d['INT_only'] += h['INT'] is not None and h['START'] is None and h['END'] is None
        if pos == 'line_first' and h['START']:
            edits['line_first'][h['START']] += 1
        if pos == 'line_last' and h['END']:
            edits['line_last'][h['END']] += 1
        if pos == 'line_middle':
            if h['START']:
                edits['line_middle_start'][h['START']] += 1
            if h['END']:
                edits['line_middle_end'][h['END']] += 1
    out['directional'] = {p: {('mean_len' if k == 'len_sum' else k): (v / d['n'] if k != 'n' else v)
                              for k, v in d.items()} for p, d in dirs.items()}
    lx = {}
    for pos, ref in REF.items():
        if pos not in bylen or ref not in bylen:
            continue
        num = den = 0.0
        cov = 0
        for L, (hit, n) in bylen[pos].items():
            rh, rn = bylen[ref].get(L, (0, 0))
            if rn >= 5:
                num += n * rh / rn
                den += n
                cov += n
        obs = sum(h for h, _ in bylen[pos].values()) / sum(n for _, n in bylen[pos].values())
        ref_obs = sum(h for h, _ in bylen[ref].values()) / sum(n for _, n in bylen[ref].values())
        lx[pos] = {'observed_any1': obs, 'expected_from_ref_by_length': num / den if den else None,
                   'ref_any1': ref_obs, 'coverage': cov / sum(n for _, n in bylen[pos].values()),
                   'by_length': {int(L): [hit, n, bylen[ref].get(L, [0, 0])[0], bylen[ref].get(L, [0, 0])[1]]
                                 for L, (hit, n) in sorted(bylen[pos].items())}}
    out['length_check'] = lx
    out['top_edits'] = {k: [(e, c, c / max(1, dirs.get(k.replace('_start', '').replace('_end', ''), {}).get('n', 1)))
                            for e, c in v.most_common(12)] for k, v in edits.items()}
    return out


def gallows_check(blocks, common):
    """B only: share of first-line (paragraph) rare tokens that become common under one p->k or f->t."""
    res = Counter()
    for lines in blocks:
        ls = [[w for w in l if w] for l in lines]
        ls = [l for l in ls if l]
        if len(ls) < 2:
            continue
        for k, l in enumerate(ls):
            pos = 'first' if k == 0 else 'rest'
            for w in l:
                if w in common:
                    continue
                res[pos + '_n'] += 1
                hit = False
                for i, ch in enumerate(w):
                    if ch in 'pf':
                        c = w[:i] + ('k' if ch == 'p' else 't') + w[i + 1:]
                        hit = hit or c in common
                res[pos + '_hit'] += hit
    return {'first_share': res['first_hit'] / res['first_n'], 'rest_share': res['rest_hit'] / res['rest_n'],
            'first_n': res['first_n'], 'rest_n': res['rest_n']}


def main():
    idle()
    RES.mkdir(exist_ok=True)
    rng = np.random.default_rng(803)
    ctm = json.load(open(ROOT / 'phases' / 'CLASS_COSURVIVAL_TEST' / 'results' / 'class_token_map.json',
                         encoding='utf-8'))['token_to_class']
    vb = B4.voynich_b_blocks()
    btoks = [w for f in vb for _, ln in vb[f] for w in ln]
    h = sum(w not in ctm for w in btoks) / len(btoks)
    fol = [[ln for _, ln in vb[f]] for f in sorted(vb, key=B4.folio_key)]
    par = []
    for f in sorted(vb, key=B4.folio_key):
        cur = None
        for pf, ln in vb[f]:
            if pf or cur is None:
                cur = []
                par.append(cur)
            cur.append(ln)
    gl = lambda w: B4.GL.findall(w)
    res = {'h': h, 'texts': {}}
    s1b = {'S1_folio': fol, 'S1_par': par}
    res['texts']['B'] = analyse('B', s1b, par, btoks, set(ctm), gl, rng, boot_units=True)
    res['texts']['B_own_cut'] = analyse('B_own', s1b, par, btoks, top_set(btoks, h), gl, rng, boot_units=True)
    res['B_gallows_pk_ft'] = gallows_check(par, set(ctm))
    for name, blocks in B4.line_controls().items():
        toks = [w for b in blocks for l in b for w in l if w]
        res['texts'][name] = analyse(name, {'S1': blocks}, blocks, toks, top_set(toks, h), list, rng)
    # check: the NONE recount reproduces PHASE_802 B4
    p802 = json.load(open(P802.parent / 'results' / 'b4_ht_rows.json', encoding='utf-8'))
    nb = res['texts']['B']['recount']['NONE']
    chk = {'S1_folio': (nb['S1_folio'], p802['B']['S1_folio']['ratio']),
           'S1_par': (nb['S1_par'], p802['B']['S1_par']['ratio']),
           'S2_first': (nb['S2_first'], p802['B']['S2']['first_ratio']),
           'S2_last': (nb['S2_last'], p802['B']['S2']['last_ratio'])}
    for k, v in p802['line_controls'].items():
        cr = res['texts'][k]['recount']['NONE']
        chk[k + ' S1'] = (cr['S1'], v['S1']['ratio'])
        chk[k + ' S2_first'] = (cr['S2_first'], v['S2']['first_ratio'])
        chk[k + ' S2_last'] = (cr['S2_last'], v['S2']['last_ratio'])
    for k, (a, b) in chk.items():
        assert abs(a - b) < 1e-9, (k, a, b)
    res['reproduces_phase802'] = True
    # reading (PLAN.md)
    ctl = list(CONTROLS)
    assert all(c in res['texts'] for c in ctl)
    calls = {}
    for stat, es in PRIMARY.items():
        out = {}
        for es2 in ('OUTER1', 'ANY1'):
            Bv = res['texts']['B']['recount'][es2]
            ck = 'S1' if stat.startswith('S1') else stat
            cv = {c: res['texts'][c]['recount'][es2][ck] for c in ctl}
            cmax = max(cv.values())
            lo = Bv['boot95'][stat][0]
            R0 = res['texts']['B']['recount']['NONE'][stat]
            call = ('REDUCES' if Bv[stat] <= cmax else 'SURVIVES' if lo > cmax else 'ABOVE, NOT SEPARATED')
            out[es2] = {'B': Bv[stat], 'B_boot95': Bv['boot95'][stat], 'controls': cv, 'control_max': cmax,
                        'B_excess_removed': (R0 - Bv[stat]) / (R0 - 1), 'call': call,
                        'controls_excess_removed': {
                            c: ((res['texts'][c]['recount']['NONE'][ck] - cv[c]) /
                                (res['texts'][c]['recount']['NONE'][ck] - 1)
                                if abs(res['texts'][c]['recount']['NONE'][ck] - 1) > 0.05 else None) for c in ctl}}
        out['primary'] = es
        out['primary_call'] = out[es]['call']
        calls[stat] = out
    res['reading'] = calls
    (RES / 'edge803.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')
    # log
    log = [f"Currier B P text {len(btoks)} tokens, h = {h:.4f}; NONE recount reproduces PHASE_802 B4 (asserted)."]
    for t, r in res['texts'].items():
        log.append(f"\n== {t}: {r['n_tokens']} tokens, {r['n_common_types']} common types, alphabet {r['alphabet']}")
        for es in SETS:
            v = r['recount'][es]
            s1k = [k for k in v if k.startswith('S1')]
            s = ', '.join(f"{k} {v[k]:.3f}" for k in s1k)
            c = v['S2_counts']
            line = (f"  {es:6s} rare share {v['rare_share_after']:.3f}; {s}; S2 first {v['S2_first']:.3f} last "
                    f"{v['S2_last']:.3f} (rare at first {c['first_rare']}/{c['first_n']}, last {c['last_rare']}/"
                    f"{c['last_n']}, middle {c['mid_rare']}/{c['mid_n']})")
            if 'boot95' in v:
                line += '; boot95 ' + ', '.join(f"{k} [{a:.2f}, {b:.2f}]" for k, (a, b) in v['boot95'].items())
            log.append(line)
        log.append('  directional (share of rare tokens with a neighbour): ' + '; '.join(
            f"{p} n={d['n']} START {d['START']:.3f} END {d['END']:.3f} INT-only {d['INT_only']:.3f} "
            f"ANY1 {d['ANY1']:.3f} | nearest common d1 {d['d1']:.3f} d2 {d['d2']:.3f} d3+ {d['d3plus']:.3f}; "
            f"mean len {d['mean_len']:.2f}" for p, d in r['directional'].items()))
        ag = r['any1_vs_unit_levenshtein_agreement']
        log.append(f"  ANY1 (string edits) vs unit Levenshtein d=1: {ag['agree']}/{ag['n_rare_types']} rare types agree")
        for p, v in r['length_check'].items():
            log.append(f"  length check {p}: ANY1 observed {v['observed_any1']:.3f}, expected from {REF[p]} by length "
                       f"{v['expected_from_ref_by_length']:.3f} (coverage {v['coverage']:.3f}); {REF[p]} "
                       f"{v['ref_any1']:.3f}")
        for k, v in r['top_edits'].items():
            log.append(f"  top edits {k}: " + ', '.join(f"{e} {c} ({s:.3f})" for e, c, s in v[:8]))
    g = res['B_gallows_pk_ft']
    log.append(f"\nB p->k / f->t: first-line rare {g['first_share']:.3f} of {g['first_n']}, other lines "
               f"{g['rest_share']:.3f} of {g['rest_n']}")
    log.append('\nREADING (PLAN.md; primary edit set marked *)')
    for stat, out in calls.items():
        for es2 in ('OUTER1', 'ANY1'):
            o = out[es2]
            log.append(f"  {stat} {es2}{'*' if es2 == out['primary'] else ' '}: B {o['B']:.3f} "
                       f"[{o['B_boot95'][0]:.2f}, {o['B_boot95'][1]:.2f}], excess removed {o['B_excess_removed']:.2f}; "
                       f"controls " + ', '.join(f"{c.split(' (')[0]} {x:.3f}" for c, x in o['controls'].items())
                       + f" -> {o['call']}")
    print('\n'.join(log))
    (RES / 'log_edge803.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
