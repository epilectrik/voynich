#!/usr/bin/env python3
"""PHASE_785 post-lock reproduction (written after the locked run).

The locked run (run785.py) printed its verdict and descriptive rows, then crashed in the last descriptive step
(the N2 variant: n1 was replaced by n2, and n2 calls n1), before the results JSON was written. This script repeats
the locked run's steps with the same seed and the same call order, checks that the confirmatory numbers equal the
committed run log, writes the JSON, and computes the N2 variant correctly. The locked files are not changed.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run785 as r785  # noqa: E402
import zl785 as z  # noqa: E402

out = HERE.parent / 'results'
log = (out / 'run_log.txt').read_text()
rng = np.random.default_rng(r785.SEED)
slots = z.load_slots()
forms = {i: s['form'] for i, s in enumerate(slots) if s['readable']}
tables = z.load_tables()
res = z.full_test(z.Design(slots, tables), forms, rng)
assert f'OMNIBUS p {res["p_omnibus"]:.5f}   VERDICT: {res["verdict"]}' in log, 'confirmatory result differs from the log'
for t in res['tests']:
    assert f'{t["table"]:11s} {t["type"]:6s} p {t["p"]:.5f}' in log, t
result = {'confirmatory': res, 'descriptive': {}}
for name, spec in r785.DESCRIPTIVE.items():
    tab = z.load_tables({name: spec})
    tests = [(name, 'cross')] if name.startswith('faces') else [(name, 'within'), (name, 'cross')]
    r = z.full_test(z.Design(slots, tab, tests), forms, rng, guard=False)
    line = f'descriptive {name}: ' + '  '.join(f'{t["type"]} p {t["p"]:.4f} (D {t["D_best"]:+.4f})' for t in r['tests'])
    assert line in log, line
    result['descriptive'][name] = r
orig = z.d783.n1


def n2(w):
    w = orig(w).replace('sh', 'ch')
    return re.sub(r'[tpf]', 'k', re.sub(r'c[tkpf]h', 'ckh', w))


z.d783.n1 = n2
try:
    r = z.full_test(z.Design(slots, tables), forms, rng, guard=False)
finally:
    z.d783.n1 = orig
result['descriptive']['N2'] = r
line = f'descriptive N2 (post-lock script): omnibus p {r["p_omnibus"]:.5f}; ' + ' '.join(f'{t["p"]:.3f}' for t in r['tests'])
print(line)
result.update({'seed': r785.SEED, 'nperm': z.NPERM, 'reproduced_from_log': True})
(out / 'phase785_results.json').write_text(json.dumps(result, indent=1))
(out / 'post785_log.txt').write_text('confirmatory and descriptive rows reproduce run_log.txt exactly\n' + line + '\n')
print('reproduced; JSON written')
