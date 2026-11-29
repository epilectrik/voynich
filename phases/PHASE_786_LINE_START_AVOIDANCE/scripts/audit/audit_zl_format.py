#!/usr/bin/env python3
"""Lean-expert audit: ZL locus FORMAT only. Lists P-type loci whose mark is '=' (same physical row as the previous
locus), the previous locus type, and paragraphs that mix P locus types. No start-glyph statistic is computed."""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ls786 as L  # noqa: E402

meta, prev, page = {}, None, None
same_row = Counter()
examples = []
types_by_page = {}
for n, line in enumerate(open(L.ZL, encoding='utf-8'), 1):
    m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
    if m:
        page = m.group(1)
        lg = re.search(r'\$L=(\w)', m.group(2))
        meta[page] = lg.group(1) if lg else '?'
        prev = None
        continue
    m = re.match(r'<(f\w+)\.(\d+),([@+=*~&])(\w+)>\s+(.*)', line)
    if not m:
        continue
    pg, num, mark, typ, raw = m.groups()
    if typ.startswith('P'):
        types_by_page.setdefault(pg, Counter())[typ] += 1
        if mark == '=' and prev is not None and prev[1].startswith('P'):
            same_row[(meta.get(pg), prev[1], typ)] += 1
            if len(examples) < 12:
                examples.append((n, pg, num, prev[1], typ, raw[:60]))
    prev = (mark, typ)

print('P loci on the same row as a previous P locus (lang, prev type, type): count')
for k, v in same_row.most_common():
    print('  ', k, v)
for e in examples:
    print('  ex', e)
mixed = {pg: c for pg, c in types_by_page.items() if len(c) > 1}
print('pages with more than one P locus type:', len(mixed))
for pg, c in list(mixed.items())[:25]:
    print('  ', pg, meta.get(pg), dict(c))

# paragraphs as load_zl builds them: how many lines per paragraph come from more than one locus type?
paras = L.load_zl()
print('load_zl paragraphs', len(paras), Counter(p.get('lang') for p in paras))
lens = Counter(len(p['lines']) - 1 for p in paras if p.get('lang') in 'AB')
print('kept lines per paragraph (after dropping first), A+B:', sorted(lens.items()))
print('paragraphs with >=3 kept lines:', sum(v for k, v in lens.items() if k >= 3))
