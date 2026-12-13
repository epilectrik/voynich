"""Audit check 2 (positions only): residual serial structure of line lengths inside paragraphs, against a
within-paragraph x class permutation; and the own-length / intervening-length correlation the IL null breaks."""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth_null as SN  # noqa: E402

PG, PAR, CLS, L = SN.PG, SN.PAR, SN.CLS, SN.LL
n = len(L)
rs = np.random.default_rng(5)
st = defaultdict(list)
for i in range(n):
    st[(PAR[i], CLS[i])].append(i)
stp = defaultdict(list)
for i in range(n):
    stp[(PG[i], CLS[i])].append(i)


def perm(strata):
    Lp = L.copy()
    for v in strata.values():
        if len(v) > 1:
            Lp[v] = L[np.array(v)[rs.permutation(len(v))]]
    return Lp


def eq_rate(LL):
    return np.mean([LL[i] == LL[i + 1] for i in range(n - 1) if PAR[i] == PAR[i + 1] and CLS[i] == 2 and CLS[i + 1] == 2])


def own_int_corr(LL):
    """corr(L_a, L_{a+1}) over triples a, a+1, a+2 in one paragraph (own line a fixed at L, intervening from LL)."""
    x, y = [], []
    for a in range(n - 2):
        if PAR[a] == PAR[a + 2]:
            x.append(L[a]); y.append(LL[a + 1])
    return np.corrcoef(x, y)[0, 1], len(x)


obs_eq = eq_rate(L)
print('I-I consecutive equal length: obs %.4f' % obs_eq)
for name, S in (('page x class', stp), ('paragraph x class', st)):
    e = [eq_rate(perm(S)) for _ in range(300)]
    c = [own_int_corr(perm(S))[0] for _ in range(300)]
    print(f'  null {name}: equal {np.mean(e):.4f} sd {np.std(e):.4f}; corr(own L_a, intervening L_a+1) null mean '
          f'{np.mean(c):+.3f} sd {np.std(c):.3f}')
r, k = own_int_corr(L)
print('corr(own L_a, intervening L_a+1), observed %+.3f (n %d)' % (r, k))
# movability under paragraph x class: share of UP-relevant intervening lines (interior) in strata of size >= 2
I = [i for i in range(n) if CLS[i] == 2]
mov = np.mean([len(st[(PAR[i], CLS[i])]) >= 2 for i in I])
print('interior lines in paragraph x I strata of size >= 2: %.3f' % mov)
