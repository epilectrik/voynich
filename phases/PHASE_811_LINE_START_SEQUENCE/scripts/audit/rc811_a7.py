# Post hoc audit check: overlap of the PHASE_786 lines-2..n pair set with PHASE_811's interior pairs (ZL B).
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))  # was the session scratchpad (gone)
from rc811_a1 import L6
paras = L6.load_zl()
B = [p for p in paras if p['lang'] == 'B']
ss = L6.start_seqs(B)
n = sum(sum(1 for a, b in zip(s[:-1], s[1:]) if a and b) for s in ss)
print('PHASE_786-style lines 2..n readable adjacent pairs, ZL B:', n, '; PHASE_811 interior pairs: 564; share', round(564 / n, 2))
