"""Print header and the first N layout lines (diplomatic forms) of one CorA-XML text, for layout classification.
Usage: python -I show_lines_coraxml.py archive member_suffix [start] [n]
"""
import sys, zipfile, tarfile
import xml.etree.ElementTree as ET

def read(path, suffix):
    if path.endswith('.zip'):
        z = zipfile.ZipFile(path)
        n = [x for x in z.namelist() if x.endswith(suffix)][0]
        return z.read(n)
    with tarfile.open(path, 'r:*') as t:
        for m in t:
            if m.name.endswith(suffix):
                return t.extractfile(m).read()

path, suffix = sys.argv[1], sys.argv[2]
start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
num = int(sys.argv[4]) if len(sys.argv) > 4 else 25
root = ET.fromstring(read(path, suffix))
h = root.find('header')
print((h.text or '')[:1500] if h is not None and (h.text or '').strip() else ET.tostring(h, encoding='unicode')[:1500])
order, utf = [], {}
for tok in root.iter('token'):
    for d in (tok.findall('tok_dipl') or tok.findall('dipl')):
        order.append(d.get('id')); utf[d.get('id')] = d.get('utf') or ''
idx = {d: i for i, d in enumerate(order)}
lines = root.find('layoutinfo').findall('line')
for ln in lines[start:start + num]:
    a, _, b = (ln.get('range') or '').partition('..')
    b = b or a
    print(ln.get('name'), '|', ' '.join(utf[order[i]] for i in range(idx[a], idx[b] + 1)))
