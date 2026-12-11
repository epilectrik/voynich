"""Design-audit check on Currier B only: the skeleton's paragraph rule (par_initial or new folio) against load_h's
(also par_final and placement changes). Counts glued boundaries and compares B's interiors and statistics."""
import sys
import csv
import numpy as np
from collections import defaultdict
sys.path.insert(0, r'C:/git/epilectrik/voynich/phases/PHASE_812_LINE_START_GENERATORS/scripts')
import lsq812 as S
Q = S.Q
L6 = S.L6

rows = defaultdict(list)
order = []
with open(L6.HFILE, encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r['transcriber'] != 'H' or not r['placement'].startswith('P') or r['language'] != 'B':
            continue
        key = (r['folio'], r['placement'], r['line_number'])
        if key not in rows:
            order.append(key)
        rows[key].append(r)
glued_final = glued_place = 0
last = None
for key in order:
    rs = rows[key]
    pi = rs[0]['par_initial'].strip() == '1'
    if last is not None and key[0] == last[0] and not pi:
        if rows[last][-1]['par_final'].strip() == '1':
            glued_final += 1
        if key[1] != last[1]:
            glued_place += 1
    last = key
print('lines after a par_final line, same folio, not par_initial:', glued_final)
print('placement changes within a folio, not par_initial:', glued_place)

sk = S.skeleton()
merged = S.merged_flags(sk)
pB = S.paragraphs(sk, sk['lines'], merged)
dB = Q.interior_corpus(pB, 'B')
print('skeleton rule: paragraphs', len(pB), 'interiors', len(dB['seqs']), 'interior lines', sum(len(s) for s in dB['seqs']))
ph = [p for p in L6.load_h() if p['lang'] == 'B']
dH = Q.interior_corpus(ph, 'B')
print('load_h rule:   paragraphs', len(ph), 'interiors', len(dH['seqs']), 'interior lines', sum(len(s) for s in dH['seqs']))
for tag, p, d in (('skeleton', pB, dB), ('load_h', ph, dH)):
    r = S.measure(p, np.random.default_rng([812, 99, 0]), 500)
    print(f"{tag}: G2 z {r['G2']['z']:+.2f}, ASYM z {r['ASYM']['z']:+.2f}, pairs {r['meta']['pairs']}, K {r['meta']['K']}")
# unreadable B starts: blockers or '@'?
n_none = n_at = 0
for p in pB:
    for ws in p['lines']:
        if ws and ws[0] == '':
            n_none += 1
        elif ws and ws[0] and L6.eva_units(ws[0])[:1] == ['@']:
            n_at += 1
print('B lines with blanked first word', n_none, "first unit '@'", n_at)
# interior lines whose skeleton line is a par_initial-false continuation after a par_final line
