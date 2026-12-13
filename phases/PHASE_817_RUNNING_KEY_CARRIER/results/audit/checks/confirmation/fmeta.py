# Metadata-only check of the F-track path in run817.f_skeleton: counts of rows, lines, paragraph marks,
# uncertain words. No token identities are compared, no pair, gap or periodicity statistic is computed.
import csv, sys, psutil
from collections import Counter, defaultdict
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
path = sys.argv[1]
lang = defaultdict(Counter); lines = defaultdict(set); par = defaultdict(set); unc = Counter(); empty = Counter()
with open(path, encoding='utf-8') as f:
    for row in csv.DictReader(f, delimiter='\t'):
        tr = row.get('transcriber', '').strip().strip('"')
        if tr not in ('H', 'F'):
            continue
        lang[tr][row.get('language', '').strip()] += 1
        if row.get('language', '').strip() != 'B' or not row.get('placement', '').strip().startswith('P'):
            continue
        w = row.get('word', '').strip()
        if not w:
            empty[tr] += 1; continue
        k = (row['folio'].strip(), row['placement'].strip(), row['line_number'].strip())
        lines[tr].add(k)
        if row.get('par_initial', '').strip() == '1':
            par[tr].add(k)
        if '*' in w:
            unc[tr] += 1
for tr in ('H', 'F'):
    print(tr, 'language counts', dict(lang[tr]), '| B P-text lines', len(lines[tr]), '| lines with par_initial', len(par[tr]),
          '| uncertain words', unc[tr], '| empty', empty[tr], '| folios', len({k[0] for k in lines[tr]}))
print('F lines not in H', len(lines['F'] - lines['H']), 'H lines not in F', len(lines['H'] - lines['F']))
print('F par lines not in H par', len(par['F'] - par['H']), 'H par not in F par', len(par['H'] - par['F']))
print('H par lines present among F lines', len(par['H'] & lines['F']), 'of', len(par['H']))
