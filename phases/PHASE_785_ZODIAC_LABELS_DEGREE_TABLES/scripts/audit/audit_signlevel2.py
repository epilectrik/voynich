"""Audit (addendum to audit_signlevel.py): physical-sheet affinities, noise-free, raw vs block-centred. No labels.
Writes audit_signlevel2.txt beside this file."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit_signlevel as A  # noqa: E402  (re-runs its cases on import; output file rewritten identically)

z = A.z
cases = {
    'cross_f72_sheet_all_pairs': A.cross(lambda a, b: {a, b} <= {'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra'}),
    'cross_back_to_back_r1v3_r2v2_r3v1': A.cross(lambda a, b: {a, b} in ({'Taurus', 'Leo'}, {'Gemini', 'Virgo'},
                                                                         {'Cancer', 'Libra'})),
    'cross_same_side_of_sheet': A.cross(lambda a, b: {a, b} <= {'Taurus', 'Gemini', 'Cancer'} or
                                        {a, b} <= {'Leo', 'Virgo', 'Libra'} or {a, b} <= {'Pisces', 'Aries'} or
                                        {a, b} <= {'Scorpio', 'Sagittarius'}),
    'cross_Gemini_Virgo_only': A.cross(lambda a, b: {a, b} == {'Gemini', 'Virgo'}),
    'cross_Aries_Scorpio_only': A.cross(lambda a, b: {a, b} == {'Aries', 'Scorpio'}),
}
rng = np.random.default_rng(78514)
lines = []
for name, S in cases.items():
    for lab, M in (('raw', S), ('block-centred', A.centre(S))):
        B, tot = A.des.blocks(M), A.des.totals(M)
        r = z.omnibus(A.des, B, tot, rng, 5000)
        lines.append(f'{name:40s} {lab:13s} omnibus p {r["p_omnibus"]:.4f}  tests ' +
                     ' '.join(f'{t["p"]:.4f}' for t in r['tests']))
        print(lines[-1], flush=True)
(HERE / 'audit_signlevel2.txt').write_text('\n'.join(lines) + '\n')
