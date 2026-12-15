"""PHASE_823 generators (PRE_REGISTRATION v0.1, section 3.4): size controls G-EDGE (PHASE_757), G-EDGE2 (new),
PHASE_779 R2aL / R2L (power), and PHASE_778 grille members (the d5 PUBLISHED variants for the P6 family pilot; the two
survivors only at the run). Every member is returned as a raw dict (lines of str/None, page, ltype) for g823.

No statistic of section 4 is computed here. Importing this module reads no corpus; `init_*` functions do.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
P757 = ROOT / 'phases/PHASE_757_NAIBBE_RIVAL_PANEL/scripts'
P778 = ROOT / 'phases/PHASE_778_GRILLE_RIVAL_PANEL'
P779 = ROOT / 'phases/PHASE_779_MINIMAL_DEVICE'
for p in (ROOT, P757, P778 / 'scripts', P779 / 'scripts'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

_S = {}


def _imp(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def g823():
    return _imp('g823', HERE / 'g823.py')


# ================================================================================================ G-EDGE2
class GEdge2:
    """t+1 drawn from real tokens given (last glyph unit of t, first glyph unit of t, zone); back-off to (last unit,
    zone), then zone. Line-initial tokens kept from B (as G-EDGE). Blockers stay."""

    def __init__(self, lines, units):
        self.u = units
        self.p3, self.p2, self.p1 = defaultdict(list), defaultdict(list), defaultdict(list)
        for ln in lines:
            n = len(ln)
            for p in range(1, n):
                w = ln[p]
                if w is None:
                    continue
                z = 2 if p == n - 1 else 1
                self.p1[z].append(w)
                prev = ln[p - 1]
                if prev is not None:
                    up = units(prev)
                    self.p2[(up[-1], z)].append(w)
                    self.p3[(up[-1], up[0], z)].append(w)

    def generate(self, lines, rng):
        out = []
        for ln in lines:
            n = len(ln)
            new = [ln[0]]
            for p in range(1, n):
                if ln[p] is None:
                    new.append(None)
                    continue
                z = 2 if p == n - 1 else 1
                prev = new[p - 1]
                src = None
                if prev is not None:
                    up = self.u(prev)
                    src = self.p3.get((up[-1], up[0], z)) or self.p2.get((up[-1], z))
                if not src:
                    src = self.p1[z]
                new.append(src[rng.integers(len(src))])
            out.append(new)
        return out


# ================================================================================================ controls
def init_controls():
    G = g823()
    H757 = _imp('naibbe_harness', P757 / 'naibbe_harness.py')
    raw = G.b_primary_raw()
    _S['primary'] = raw
    _S['gedge'] = H757.GEdge(raw['lines'])
    _S['gedge2'] = GEdge2(raw['lines'], G.units_glyph)


def init_device():
    M = _imp('mind779', P779 / 'scripts/mind779.py')
    sk = M.skeleton()
    gs = _imp('grille778', P778 / 'scripts/grille778.py').skeleton()
    assert sk['lines'] == gs['lines'] and sk['folio'] == gs['folio'], 'PHASE_779 skeleton differs from the Q1 skeleton'
    f = P779 / 'results/fidelity779.json'
    kappa = json.load(open(f, encoding='utf-8'))['kappa_selected'] if f.exists() else 2.0
    _S['M'], _S['dsk'] = M, sk
    _S['T'] = M.spec_tables(sk, kappa=kappa, kz=M.KZ)
    _S['kappa'] = kappa


def control_member(kind, seed):
    """kind in G-EDGE, G-EDGE2 (primary skeleton), R2aL, R2L (PHASE_779 skeleton, Metropolis, 10 sweeps)."""
    rng = np.random.default_rng(seed)
    if kind in ('G-EDGE', 'G-EDGE2'):
        raw = _S['primary']
        gen = _S['gedge'] if kind == 'G-EDGE' else _S['gedge2']
        return {'lines': gen.generate(raw['lines'], rng), 'page': raw['page'], 'ltype': raw['ltype']}
    M, sk, T = _S['M'], _S['dsk'], _S['T']
    rung = {'R2aL': 'R2a', 'R2L': 'R2'}[kind]
    lines = M.generate_mh(sk, T, rung, 'L', False, False, None, 0.0, rng, None, sweeps=10, init='seq')
    return {'lines': lines, 'page': sk['folio'], 'ltype': sk['par_initial']}


# ================================================================================================ grille
def init_grille():
    X = _imp('grille778', P778 / 'scripts/grille778.py')
    F = _imp('fit778', P778 / 'scripts/fit778.py')
    fit = json.load(open(P778 / 'results/fit778.json', encoding='utf-8'))
    vs = []
    for fam in F.families():
        g = F.group_name(fam)
        for noise in ('V0', 'V1'):
            vs.append({'name': f'{F.family_name(fam)}/{noise}', 'family': fam, 'tier': fam['tier'],
                       'cfg': fit['groups'][g]['best']['cfg'], 'noise': noise, 'group': g})
    sk = X.skeleton()
    _S.update({'X': X, 'gsk': sk, 'variants': vs,
               'inv': {p: X.inventory(sk, p) for p in F.PARSERS}, 'noise': X.H757.noise_model()})


def grille_member(vi, m, offset, with_stats=False):
    """PHASE_778 member: identical seed, configuration and noise to run778.member. with_stats: also D2-D6 (the
    regeneration check), computed after generation from the same rng exactly as run778 does."""
    X, sk, v = _S['X'], _S['gsk'], _S['variants'][vi]
    cfg = v['cfg']
    rng = np.random.default_rng(778_000_000 + 10_000 * vi + m + offset)
    fam = {k: v['family'][k] for k in ('order', 'd', 'pos', 'repeat', 'redraw')}
    lines, info = X.generate(sk, _S['inv'][cfg['parser']], {**fam, **cfg}, rng)
    if v['noise'] == 'V1':
        lines = X.H757.apply_noise(lines, _S['noise'], rng)
    out = {'lines': lines, 'page': sk['folio'], 'ltype': sk['par_initial']}
    if with_stats:
        st = X.S.all_stats(lines, sk['folio'], rng)
        out['D'] = [st[d] for d in ('D2', 'D3', 'D4', 'D5', 'D6')]
    return out


def b_q1_raw():
    """B on the PHASE_778 skeleton (for Q1 like-for-like)."""
    X = _imp('grille778', P778 / 'scripts/grille778.py')
    sk = X.skeleton()
    return {'lines': sk['lines'], 'page': sk['folio'], 'ltype': sk['par_initial']}
