# -*- coding: utf-8 -*-
"""PHASE_806 descriptive (post hoc, not in the reading rule): which one-unit edits make Currier B's same-page
look-alike pairs, front and back? For each pair (page-private type w, neighbour v) the edit signature is
  SUB a>b  (unit of w -> unit of v) or INS x / DEL x (v has / lacks unit x relative to w), with its FRONT/BACK class.
same  = number of pairs with v on w's page
exp   = sum over pairs of (other pages holding v) / (pages - 1): the count expected if v were on w's page at its
        other-page rate. ratio = same / exp.
Output: results/log_desc806.txt, results/desc806.json
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
RES = HERE.parents[1] / 'results'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))
import pos806 as P  # noqa: E402


def signature(w, v):
    if len(w) == len(v):
        k = next(i for i in range(len(w)) if w[i] != v[i])
        return f"SUB {w[k]}>{v[k]}"
    if len(v) > len(w):
        k = next((i for i in range(len(w)) if w[i] != v[i]), len(w))
        return f"INS {v[k]}"
    k = next((i for i in range(len(v)) if w[i] != v[i]), len(v))
    return f"DEL {w[k]}"


def main():
    spec = importlib.util.spec_from_file_location('p806d_f7', ROOT / 'phases' / 'PHASE_801_HEAD_ECHO' / 'scripts' /
                                                  'f7_generators.py')
    f7 = importlib.util.module_from_spec(spec)
    sys.modules['p806d_f7'] = f7
    spec.loader.exec_module(f7)
    sk = f7.load_harness().load_skeleton()
    pages = f7.by_folio(sk['B'], sk['folio'])
    la = P.LookAlikes(pages, P.glyph_units)
    full = (1 << la.P) - 1
    agg = {c: defaultdict(lambda: [0, 0.0]) for c in ('FRONT', 'BACK')}
    for i, lst in la.nbrs.items():
        m = la.mask[i]
        if m & (m - 1):
            continue
        p = m.bit_length() - 1
        for j, b in lst:
            for c in ('FRONT', 'BACK'):
                if b & P.BITS[c]:
                    sig = signature(la.utup[i], la.utup[j])
                    mj = la.mask[j]
                    agg[c][sig][0] += (mj >> p) & 1
                    agg[c][sig][1] += bin(mj & full & ~m).count('1') / (la.P - 1)
    out, log = {}, []
    for c in ('FRONT', 'BACK'):
        tot_s = sum(v[0] for v in agg[c].values())
        tot_e = sum(v[1] for v in agg[c].values())
        log.append(f"{c}: same-page pairs {tot_s}, expected {tot_e:.1f}, ratio {tot_s / tot_e:.2f}")
        rows = sorted(agg[c].items(), key=lambda kv: -kv[1][0])[:15]
        for sig, (s, e) in rows:
            log.append(f"  {sig:14s} same {s:4d}  exp {e:6.1f}  ratio {s / e if e else float('nan'):5.2f}  "
                       f"share of same {s / tot_s:.3f}  excess {s - e:6.1f}")
        out[c] = {sig: v for sig, v in agg[c].items()}
    print('\n'.join(log))
    (RES / 'log_desc806.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    (RES / 'desc806.json').write_text(json.dumps(out), encoding='utf-8')


if __name__ == '__main__':
    main()
