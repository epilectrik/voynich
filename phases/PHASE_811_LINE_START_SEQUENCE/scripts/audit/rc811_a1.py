# Post hoc audit checks (lean-expert results check), PHASE_811. Descriptive only.
import sys, json, math
from collections import Counter
import numpy as np
sys.path.insert(0, r'C:/git/epilectrik/voynich/phases/PHASE_811_LINE_START_SEQUENCE/scripts')
import lsq811 as Q
L6 = Q.L6

def build(paras, lang):
    d = Q.interior_corpus(paras, lang)
    ps = [p for p in paras if p['lang'] == lang and len(p['lines']) - 1 >= 3]
    lines, meta = [], []
    for p in ps:
        body = p['lines'][1:]
        if len(body) - 3 < 3:
            continue
        lines.append(body[2:-1]); meta.append((p.get('page'), p.get('sect'), p.get('hand')))
    assert [len(x) for x in lines] == [len(s) for s in d['seqs']]
    # check starts
    for s, ls in zip(d['seqs'], lines):
        for c, ws in zip(s, ls):
            u = L6.eva_units(ws[0]) if ws and ws[0] else []
            g = u[0] if u and u[0] != '@' else None
            assert (c < 0 and g is None) or (c >= 0 and d['names'][c] == g), (c, g)
    return d, lines, meta

if __name__ == '__main__':
    paras = L6.load_zl()
    d, lines, meta = build(paras, 'B')
    print('interiors', len(lines), 'lines', sum(map(len, lines)))
    print('sections', Counter(m[1] for m in meta), 'hands', Counter(m[2] for m in meta))
    print('pages by section', {s: len({m[0] for m in meta if m[1]==s}) for s in set(m[1] for m in meta)})
