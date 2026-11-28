"""Audit: cross-sign recurrence R (share of labels whose N1 form occurs in another sign, the PHASE_772 statistic) and
within-sign duplicate pair share, on SYNTHETIC labels of the calibration models. No real label form is loaded.
Real values for comparison are the published PHASE_772 ones (C2090: R 0.23 at N1). Writes audit_plant_recurrence.txt."""
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import zl785 as z  # noqa: E402

slots = z.load_slots(with_forms=False)
tables = z.load_tables()
pool = z.d783.zodiac_pool()
names = sorted({w for w in pool if len(z.d783.units(w)) >= 4})
text = z.d783.b_paragraph_text()
rng = np.random.default_rng(9)


def R_of(forms):
    by = defaultdict(set)
    for i, f in forms.items():
        by[z.d783.n1(f)].add(slots[i]['sign'])
    return np.mean([len(by[z.d783.n1(f)]) > 1 for f in forms.values()])


cells = [('null', None, 0, 0), ('palette', None, 0, 0), ('drift', None, 0, 0)]
for t in ('masc_fem', 'terms', 'faces'):
    for phi in (0.1, 0.25, 0.5):
        for lam in (0.0, 1.0):
            cells.append(('name', t, phi, lam))
    cells.append(('ending', t, 0.5, 0.0))
cells += [('signname', 'masc_fem', 0.5, 1.0)]
lines = ['synthetic R (N1), mean over 30 draws; real labels (C2090): 0.23']
for m, t, phi, lam in cells:
    Rs = [R_of(z.simulate(slots, tables, pool, names, rng, m, t, phi, lam, text)) for _ in range(30)]
    lines.append(f'{m:9s} {str(t):10s} phi {phi:<5} lam {lam:<4} R {np.mean(Rs):.3f}')
    print(lines[-1], flush=True)
(HERE / 'audit_plant_recurrence.txt').write_text('\n'.join(lines) + '\n')
