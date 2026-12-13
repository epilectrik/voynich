"""ReM TEI: for texts whose primary lineation is the edition, check whether the secondary (manuscript) line breaks
coincide with the primary ones (verse written one verse per line) or not (verse written run-on).
Usage: python -I rem_tei_lineation.py ReM-v2.1_tei.zip out.tsv
"""
import sys, re, zipfile, csv
z = zipfile.ZipFile(sys.argv[1])
rows = []
for n in sorted(x for x in z.namelist() if x.endswith('.xml')):
    t = z.read(n).decode('utf-8')
    head, _, body = t.partition('<text>')
    prim = re.search(r'Primary line breaks: ([^<]*)<', head)
    sec = re.search(r'Secondary line breaks: ([^<]*)<', head)
    genre = re.search(r'<classCode scheme="#genres">([^<]*)<', head)
    title = re.search(r'<title>([^<]*)</title>', head)
    # sequence of break events: consecutive lb tags without intervening <w> count as coinciding
    events = re.findall(r'<lb [^>]*ed="(\d)"[^>]*/>|(<w[ >])', body)
    n1 = n2 = both = 0
    i = 0
    while i < len(events):
        ed, w = events[i]
        if w:
            i += 1; continue
        group = set()
        while i < len(events) and not events[i][1]:
            group.add(events[i][0]); i += 1
        if '1' in group: n1 += 1
        if '2' in group: n2 += 1
        if '1' in group and '2' in group: both += 1
    ntok = len(re.findall(r'<w[ >]', body))
    rows.append({'file': n.split('/')[-1], 'title': title.group(1) if title else '', 'genre': genre.group(1) if genre else '',
                 'primary': prim.group(1) if prim else '', 'secondary': sec.group(1) if sec else '', 'w': ntok,
                 'lb_ed1': n1, 'lb_ed2': n2, 'coincide': both,
                 'share_ed2_on_ed1': round(both / n2, 3) if n2 else ''})
with open(sys.argv[2], 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, list(rows[0].keys()), delimiter='\t'); w.writeheader(); w.writerows(rows)
print(len(rows))
