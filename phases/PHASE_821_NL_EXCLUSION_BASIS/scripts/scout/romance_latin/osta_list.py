"""List OSTA (HSMS) transcriptions of manuscripts dated 1300-1500 with file sizes.

Usage: python -I osta_list.py <codices.tsv> <obras.tsv> <tree.json>
Scouting only (PHASE_821). Computes no statistic; file sizes come from the GitHub tree listing.
"""
import csv
import json
import re
import sys
from collections import defaultdict


def year(s):
    m = re.search(r'(1[0-9]{3})', s or '')
    return int(m.group(1)) if m else None


def main(cod_p, obr_p, tree_p):
    cod = {}
    with open(cod_p, encoding='utf-8') as fh:
        for r in csv.DictReader(fh, delimiter='\t'):
            cod[r['HSMS_ID']] = r
    abbr = defaultdict(list)
    with open(obr_p, encoding='utf-8') as fh:
        rd = csv.DictReader(fh, delimiter='\t')
        cols = rd.fieldnames
        for r in rd:
            abbr[r['Abreviatura']].append(r)
    sizes = {}
    for t in json.load(open(tree_p, encoding='utf-8'))['tree']:
        m = re.match(r'transcriptions/TEXT\.(.+)\.txt$', t['path'])
        if m:
            sizes[m.group(1)] = t.get('size', 0)
    print('obras columns:', cols)
    rows = []
    for ab, size in sizes.items():
        works = abbr.get(ab, [])
        hid = works[0]['HSMS_ID'] if works else None
        c = cod.get(hid, {})
        y0, y1 = year(c.get('SPDT_inicio')), year(c.get('SPDT_fin'))
        rows.append((y0 or 0, y1 or 0, ab, size, c.get('formato'), c.get('Biblioteca'), c.get('Signatura'),
                     len(works), '; '.join(w['Título'][:40] for w in works[:3]),
                     works[0].get('tipo_textual', works[0].get('Tipo_textual', '')) if works else ''))
    rows.sort()
    for r in rows:
        if r[4] == 'manuscrito' and r[0] and 1300 <= r[0] <= 1500:
            print(f'{r[0]}-{r[1]} | {r[2]} | {r[3]//1024} KB | {r[5]} {r[6]} | works={r[7]} | {r[8]} | {r[9]}')
    print('total files', len(rows), 'manuscrito 1300-1500:',
          sum(1 for r in rows if r[4] == 'manuscrito' and r[0] and 1300 <= r[0] <= 1500))


if __name__ == '__main__':
    main(*sys.argv[1:4])
