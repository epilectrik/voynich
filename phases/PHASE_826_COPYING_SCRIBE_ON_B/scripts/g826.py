"""PHASE_826 library (PRE_REGISTRATION v0.2, sections 4-6, 8): arm material, the scribe with arm constants, the Q2
statistics, the page-stock device and the parameter sets. Nothing here runs at import; callers decide what is measured.

- PHASE_825's g825.py (his parser and module, unit mapping, masked pair tables, PHASE_823's R engine) is imported read-only.
- ArmScribe carries the arm's constants as instance data. No class attribute of his module is patched, so worker processes
  cannot fall back to herbal A's constants; every task still returns the constants it used.
- index_stock, pick, front_edit and the device rule are copied from PHASE_825's pilot825.py.
"""
from __future__ import annotations

import importlib.util
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
P825 = ROOT / 'phases' / 'PHASE_825_COPYING_SCRIBE_ROUTING'


def _imp(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


g = _imp('g825', P825 / 'scripts' / 'g825.py')
G, S = g.G, g.S
FAST = _imp('fast826', HERE / 'fast826.py')      # equals g823.stats_block to rounding (check_fast826.py)
LS = _imp('ls786', ROOT / 'phases' / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts' / 'ls786.py')

ARMS = {'S': ('B', '3', 'S'), 'Bio': ('B', '2', 'B')}
HERBAL_CONST = {'ls_weights': [107, 85, 37, 26], 'p_share': 0.83, 'maxlen': 8}
EXEMPLAR_WORDS = 361
STOCK_WORDS = 450
Q_NEAR = 0.0069
MIN_PAIRS = 1000
MAX_NEAR = 0.15                          # R_nr is not scored above this near-copy share (section 6)
STATS = ('R', 'R_nr', 'R_x30', 'R_xv')


# ================================================================================================ material
def _select(parsed, arm):
    """His select_bifolia, keeping the separator kinds of every line."""
    L, H, I = ARMS[arm]
    bfs = {}
    for ln in parsed:
        v = ln['variables']
        if (v.get('L'), v.get('H'), v.get('I')) != (L, H, I) or 'Q' not in v or 'B' not in v:
            continue
        flags = [k == frozenset({'.'}) for k in ln['kinds'][1:]]
        bfs.setdefault((v['Q'], v['B']), {}).setdefault(ln['page'], []).append((ln['paragraph_start'], ln['words'], flags))
    return [dict(key=k, pages=[dict(name=n, lines=ls) for n, ls in pg.items()]) for k, pg in sorted(bfs.items())]


def constants(bifolia):
    """The three re-derived constants (section 4), from the fitting half without the exemplar lines."""
    nonpar, par, lengths = Counter(), Counter(), []
    for bf in bifolia:
        for pg in bf['pages']:
            for ps, ws in pg['lines']:
                (par if ps else nonpar)[ws[0][0]] += 1
                lengths += [len(w) for w in ws]
    lengths.sort()
    pf = par['p'] + par['f']
    return {'ls_weights': [nonpar[x] for x in ('y', 'd', 's', 't')], 'p_share': par['p'] / pf if pf else 0.83,
            'maxlen': lengths[int(0.999 * len(lengths)) - 1]}


def arm_material(arm):
    """fit (exemplar lines removed), test, both, exemplar words, certain-space mask, constants, cut-paragraph line count."""
    parsed = g.parse_with_boundaries(S.Transcription.load(S.TRANSCRIPTION))
    bfs = _select(parsed, arm)
    his = S.Transcription.select_bifolia(S.Transcription.format(S.Transcription.load(S.TRANSCRIPTION)), *ARMS[arm])
    assert [(b['key'], [p['name'] for p in b['pages']]) for b in bfs] == \
           [(b['key'], [p['name'] for p in b['pages']]) for b in his]
    assert S.Transcription.words_of(his) == [w for b in bfs for p in b['pages'] for _, ws, _ in p['lines'] for w in ws]
    ex, rest, n = [], [], 0
    for pg in bfs[0]['pages']:
        keep = []
        for ln in pg['lines']:
            if n < EXEMPLAR_WORDS:
                ex += ln[1]
                n += len(ln[1])
            else:
                keep.append(ln)
        if keep:
            rest.append(dict(name=pg['name'], lines=keep))
    first = [ps for pg in rest[:1] for ps, _, _ in pg['lines']]
    cut = next((i for i, ps in enumerate(first) if ps), len(first))   # rest of the cut paragraph, for line starts only
    fit3 = [dict(key=bfs[0]['key'], pages=rest)] + bfs[2::2]
    test3 = bfs[1::2]
    strip = lambda bb: [dict(key=b['key'], pages=[dict(name=p['name'], lines=[(ps, ws) for ps, ws, _ in p['lines']])  # noqa: E731
                                                  for p in b['pages']]) for b in bb]
    mask = lambda bb: np.asarray([f for b in bb for p in b['pages'] for _, _, fl in p['lines'] for f in fl], bool)  # noqa: E731
    fit, test = strip(fit3), strip(test3)
    return dict(arm=arm, exemplar=ex, fit=fit, test=test, both=fit + test, mask=mask(fit3 + test3), const=constants(fit),
                cut_lines=cut, parsed=parsed)


def herbal_constants_check():
    """The counting rules reproduce his published herbal A constants."""
    M = g.herbal_material()
    c = constants(M['train'])
    assert c['ls_weights'] == HERBAL_CONST['ls_weights'] and c['maxlen'] == 8 and round(c['p_share'], 2) == 0.83, c
    return c


# ================================================================================================ the scribe
class ArmScribe(S.Scribe):
    """His scribe; only the line-start weights and the p share come from `const`. Same random-number order as his."""

    def __init__(self, exemplar, params, rng, const):
        super().__init__(exemplar, params, rng)
        self.const = const

    def decorate_line(self, line, paragraph_start):
        shown = list(line)
        if paragraph_start and self.rng.random() < self.params["p_par"]:
            mark = "p" if self.rng.random() < self.const['p_share'] else "f"
            first = shown[0]
            shown[0] = (mark,) + (first[1:] if first[0] in S.GALLOWS and len(first) > 1 else first)
        elif self.rng.random() < self.params["p_first"]:
            shown[0] = (self.rng.choices(S.Scribe.LINE_START_GLYPHS, self.const['ls_weights'])[0],) + shown[0]
        if len(shown) > 1 and len(shown[-1]) > 1 and self.rng.random() < self.params["p_last"]:
            shown[-1] = shown[-1][:-1] + ("m",)
        return shown


def write_text(M, params, seed_fit, seed_test):
    p = dict(params, minlen=1, maxlen=M['const']['maxlen'])
    fit = ArmScribe(M['exemplar'], p, random.Random(seed_fit), M['const']).write(M['fit'])
    test = ArmScribe(M['exemplar'], p, random.Random(seed_test), M['const']).write(M['test'])
    return fit, test


def published(name='ZL3b-n'):
    return S.Scribe.load_params(g.EXT / 'data' / f'{name}.params.json')


def parameter_sets(fit_module):
    """The 200 envelope sets (section 6)."""
    ranges = dict(fit_module.Parameters.RANGES)
    ranges.update(fit_module.Parameters.HAND_RANGES)
    base = published()
    assert len(ranges) == 17 and set(ranges) <= set(base)
    rng = random.Random(826)
    out = [dict(base)]
    for _ in range(99):
        out.append(dict(base, **{k: rng.uniform(*ranges[k]) for k in ranges}))
    for _ in range(100):
        out.append(dict(base, **{k: float(ranges[k][int(rng.random() < 0.5)]) for k in ranges}))
    return out


# ================================================================================================ Q2 statistics
def near_flags(text):
    out = []
    for _, _, _, ws in g.layout_lines(text):
        out.extend(a == b or S.Metrics.near(a, b) for a, b in zip(ws, ws[1:]))
    return np.asarray(out, dtype=bool)


def _one(T, K, seed, xv):
    """One stats block, or 'not scored' (section 6, degenerate texts)."""
    n = int(T['n'])
    if n < MIN_PAIRS or len(np.unique(T['L2'])) < 2 or len(np.unique(T['F1n'])) < 2:
        return {'scored': False, 'n': n}
    b = FAST.stats(G, T, K, seed, xv)
    r = {'scored': True, 'n': n, 'v': b['R'], 'p': b['p'], 'singleton_share': b['singleton_share']}
    if xv:
        r['xv'] = {'scored': bool(np.isfinite(b['Rxv'])), 'n': n, 'v': b['Rxv'], 'p': b['Rxv_p']}
    return r


def measure_table(T, nr, K, seed):
    """R and R_xv (one block), R_nr (if nr flags are given), R_x30."""
    a = _one(T, K, seed + [1], True)
    r = {'R_xv': a.pop('xv', {'scored': False, 'n': a['n']}), 'R': a}
    if nr is not None:
        r['R_nr'] = _one(G.take(T, np.nonzero(~nr)[0]), K, seed + [2], False)
    r['R_x30'] = _one(G.take(T, np.nonzero(G.x30_mask(T))[0]), K, seed + [3], False)
    return r


def measure_text(M, text, K, seed):
    assert g.same_layout(text, M['both'])
    T = g.table(text, M['mask'], 'page')
    nr = near_flags(text)[np.nonzero(M['mask'])[0]]
    r = measure_table(T, nr, K, seed)
    r['near_share'] = float(nr.mean())
    if nr.mean() > MAX_NEAR:
        r['R_nr'] = {'scored': False, 'n': r['R_nr']['n']}
    r['types'] = len({w for _, _, _, ws in g.layout_lines(text) for w in ws})
    r['sha256'] = g.text_sha(text)
    r['const'] = M['const']
    return r


def line_starts(M, text, seed, nperm=1000):
    """PHASE_786's test on arm text (sections 6-7): first line of each paragraph dropped, at least 3 remaining lines. A
    page side starts a new paragraph; the rest of the paragraph cut by the exemplar is left out."""
    paras, cur, prev, i = [], None, None, 0
    for _, page, ps, ws in g.layout_lines(text):
        i += 1
        if i <= M['cut_lines']:
            continue
        if ps or page != prev or cur is None:
            cur = {'lines': []}
            paras.append(cur)
        cur['lines'].append([g.word_str(w) for w in ws])
        prev = page
    r = LS.shuffle_test(LS.start_seqs(paras), np.random.default_rng(seed), nperm=nperm)
    return {k: r[k] for k in ('pairs', 'obs', 'null_mean', 'null_sd', 'ratio', 'z', 'p_low')}


# ================================================================================================ gate device
def zone(j, n):
    return 0 if j == 0 else (2 if j + 1 == n - 1 else 1)


def gu(w):
    return G.units_glyph(g.word_str(w))


def pick(lst, rng):
    return lst[int(rng.integers(len(lst)))]


def front_edit(w, rng):
    if len(w) > 1 and w[0] in g.FRONT:
        return w[1:]
    return (g.FRONT[int(rng.integers(len(g.FRONT)))],) + tuple(w)


def index_stock(lines):
    starts, toks = [], []
    k3, k2, k1 = defaultdict(list), defaultdict(list), defaultdict(list)
    for ln in lines:
        starts.append(ln[0])
        for j in range(len(ln) - 1):
            a, b = ln[j], ln[j + 1]
            ua, z = gu(a), zone(j, len(ln))
            k3[(ua[-1], ua[0], z)].append(b)
            k2[(ua[-1], z)].append(b)
            k1[ua[-1]].append(b)
            toks.append(b)
    return dict(starts=starts, toks=toks or starts, k3=k3, k2=k2, k1=k1)


def stocks(parsed):
    """Chunks of >= 450 words of consecutive lines: all Currier A pages, all B pages outside both arms."""
    out = {'A': [], 'B': []}
    for lang in out:
        cur, n = [], 0
        for ln in parsed:
            v = ln['variables']
            if v.get('L') != lang or (v.get('L'), v.get('H'), v.get('I')) in ARMS.values():
                continue
            cur.append(ln['words'])
            n += len(ln['words'])
            if n >= STOCK_WORDS:
                out[lang].append(index_stock(cur))
                cur, n = [], 0
    return out['A'] + out['B'], {k: len(v) for k, v in out.items()}


def device_text(layout, stock, rng, q=Q_NEAR):
    """Routing-free page-stock text: each side has its own chunk; next word given last unit, first unit and zone."""
    order = rng.choice(len(stock), sum(len(b['pages']) for b in layout), replace=False)
    out, pi = [], 0
    for bf in layout:
        pages = []
        for pg in bf['pages']:
            st = stock[int(order[pi])]
            pi += 1
            lines = []
            for ps, ws in pg['lines']:
                n = len(ws)
                line = [pick(st['starts'], rng)]
                for j in range(n - 1):
                    a = line[-1]
                    if q > 0 and rng.random() < q:
                        line.append(front_edit(a, rng))
                        continue
                    ua, z = gu(a), zone(j, n)
                    for key, d in (((ua[-1], ua[0], z), st['k3']), ((ua[-1], z), st['k2']), (ua[-1], st['k1'])):
                        if key in d:
                            line.append(pick(d[key], rng))
                            break
                    else:
                        line.append(pick(st['toks'], rng))
                lines.append((ps, line))
            pages.append(dict(name=pg['name'], lines=lines))
        out.append(dict(key=bf['key'], pages=pages))
    return out


# ================================================================================================ labels
def label825(v, p, ens, z_bar=3.09):
    """PHASE_825's rule (run825.label)."""
    e = np.asarray(ens, float)
    m, sd = float(e.mean()), float(e.std(ddof=1))
    z = (v - m) / sd
    ge, le = (1 + (e >= v).sum()) / (1 + len(e)), (1 + (e <= v).sum()) / (1 + len(e))
    pmc = float(min(1.0, 2 * min(ge, le)))
    lab = ('NOT REPRODUCED' if p < 0.01 and v > e.max() and z >= z_bar else
           'OVERSHOOT' if v < e.min() and z <= -z_bar else
           'REPRODUCED' if p < 0.01 and pmc >= 0.05 else
           'QUESTIONABLE' if p < 0.01 else 'UNRESOLVED')
    return {'label': lab, 'value': float(v), 'p': float(p), 'mean': m, 'sd': sd, 'max': float(e.max()), 'z': float(z),
            'p_MC': pmc, 'n': len(e)}


def label_stage0(v, p, ref, env, cand, not_judged=()):
    """Section 6, stage 0. ref: values of the reference ensemble; env: scored envelope values; cand: {set: scored values};
    not_judged: this statistic's own top-five sets with too few scored texts (they block NOT REPRODUCED)."""
    r = label825(v, p, ref)
    env = np.asarray(env, float)
    cs, reached = {}, []
    for k, vals in cand.items():
        e = np.asarray(vals, float)
        z = float((v - e.mean()) / e.std(ddof=1))
        cs[k] = {'n': len(e), 'mean': float(e.mean()), 'sd': float(e.std(ddof=1)), 'max': float(e.max()), 'z': z,
                 'holds': bool(v > e.max() and z >= 3.09)}
        if v <= np.quantile(e, 0.975):
            reached.append(k)
    parts = {'reference': r['label'] == 'NOT REPRODUCED', 'envelope': bool(v > env.max()),
             'candidates': bool(cs) and not not_judged and all(c['holds'] for c in cs.values())}
    lab = ('UNRESOLVED' if not p < 0.01 else 'REACHED' if reached else
           'NOT REPRODUCED OVER HIS RANGES' if all(parts.values()) else 'QUESTIONABLE')
    return {'label': lab, 'parts': parts, 'reached_sets': reached, 'not_judged_top5': list(not_judged), 'reference': r,
            'envelope': {'n': len(env), 'max': float(env.max()), 'n_at_or_above': int((env >= v).sum())}, 'candidates': cs}


def wilson(k, n, zc=1.96):
    ph, d = k / n, 1 + zc ** 2 / n
    c, h = (ph + zc ** 2 / (2 * n)) / d, zc * math.sqrt(ph * (1 - ph) / n + zc ** 2 / (4 * n * n)) / d
    return [c - h, c + h]
