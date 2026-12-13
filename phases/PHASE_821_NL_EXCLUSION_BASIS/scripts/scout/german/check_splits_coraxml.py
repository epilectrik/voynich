"""Check that CorA-XML multi-dipl tokens coincide with layout line boundaries (scouting check).
Usage: python -I check_splits_coraxml.py corpus.zip member_suffix [member_suffix ...]
"""
import sys, re, zipfile, collections
import xml.etree.ElementTree as ET

def expand_range(rng, order):
    a, _, b = rng.partition('..')
    b = b or a
    return order[a], order[b]

def main(zpath, members):
    z = zipfile.ZipFile(zpath)
    allnames = z.namelist()
    for suf in members:
        name = [n for n in allnames if n.endswith(suf)][0]
        root = ET.fromstring(z.read(name))
        dipl_ids = []
        tok_of = {}
        trans = {}
        for tok in root.iter('token'):
            for d in tok.findall('tok_dipl'):
                dipl_ids.append(d.get('id')); tok_of[d.get('id')] = tok.get('id')
            trans[tok.get('id')] = tok.get('trans')
        order = {d: i for i, d in enumerate(dipl_ids)}
        line_of = {}
        lines = root.find('layoutinfo').findall('line')
        for li, ln in enumerate(lines):
            a, b = expand_range(ln.get('range'), order)
            for i in range(a, b + 1):
                line_of[dipl_ids[i]] = li
        multi = collections.Counter()
        examples = collections.defaultdict(list)
        for tok in root.iter('token'):
            ds = [d.get('id') for d in tok.findall('tok_dipl')]
            if len(ds) < 2: continue
            ls = [line_of.get(d) for d in ds]
            cross = 'unassigned' if None in ls else (len(set(ls)) > 1)
            tr = tok.get('trans') or ''
            mark = '(=)' if '(=)' in tr else ('=' if '=' in tr else ('-' if '-' in tr else 'none'))
            key = ((cross if cross == 'unassigned' else ('cross' if cross else 'same')), mark)
            multi[key] += 1
            if len(examples[key]) < 4: examples[key].append(tr)
        unassigned = sum(1 for d in dipl_ids if d not in line_of)
        print('==', name, 'dipl', len(dipl_ids), 'lines', len(lines), 'unassigned dipl', unassigned)
        un = [i for i, d in enumerate(dipl_ids) if d not in line_of]
        if un:
            runs = []; start = un[0]; prev = un[0]
            for i in un[1:]:
                if i != prev + 1: runs.append((start, prev)); start = i
                prev = i
            runs.append((start, prev))
            print('   unassigned runs:', len(runs), 'first:', [(a, b, trans[tok_of[dipl_ids[a]]]) for a, b in runs[:5]])
        for k, v in sorted(multi.items()): print('  ', k, v, examples[k])

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
