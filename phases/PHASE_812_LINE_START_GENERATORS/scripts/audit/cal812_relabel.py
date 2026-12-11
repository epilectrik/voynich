"""Re-label cal812's stored members with the fixed lsq812.ensemble_label (skip bound with finite fills; the excess
guard is inactive because cal members carry no excess). Uses only cal812_members.json and B's reference."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq812 as S
import cal812 as C
rows = json.load(open(S.HERE.parent / 'results' / 'cal812_members.json', encoding='utf-8'))
sk = S.skeleton(); pB = S.paragraphs(sk, sk['lines'], S.merged_flags(sk))
bref = S.measure(pB, np.random.default_rng([812, 99, 0]), 500)
for i, n in enumerate(C.PLANTS):
    mine = [r for r in rows if r['i'] == i]
    L = S.ensemble_label(bref, [r.get('z') for r in mine], C.R)
    print(f'{n:<9s} {L["label"]} {L["direction"]} (n_bad {L["n_bad"]})')
