#!/usr/bin/env python3
"""Audit 8: how many kept paragraph lines contain a drawing break <-> (which load_zl turns into an ordinary word
space, so offsets after it are wrong for arm V)? Order-free count."""
import re
import sys
from pathlib import Path

import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ls789 as L  # noqa: E402

L6 = L.L6
orig = L6._clean
flag = {}


def mark(t):
    out = orig(t)
    flag[out] = flag.get(out, False) or ('<->' in t)
    return out


L6._clean = mark
paras = L6.load_zl()
L6._clean = orig
for lang in 'AB':
    kept = [p for p in paras if p['lang'] == lang and len(p['lines']) - 1 >= 3]
    n = tot = mid_after = mid_all = 0
    for p in kept:
        for ws in p['lines'][1:]:
            s = '.'.join(ws)
            tot += 1
            mid_all += max(len(ws) - 2, 0)
    # recount with raw text: re-read the file for P loci of kept pages
    print(lang, 'kept lines', tot, 'middle words', mid_all)
raw = open(L6.ZL, encoding='utf-8').read().splitlines()
lang_of = {}
for line in raw:
    m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
    if m:
        g = re.search(r'\$L=(\w)', m.group(2))
        lang_of[m.group(1)] = g.group(1) if g else '?'
cnt = {'A': [0, 0], 'B': [0, 0]}
for line in raw:
    m = re.match(r'<(f\w+)\.(\d+),([@+=*])(\w+)>\s+(.*)', line)
    if not m or not m.group(4).startswith('P'):
        continue
    lg = lang_of.get(m.group(1), '?')
    if lg in cnt:
        cnt[lg][0] += 1
        cnt[lg][1] += '<->' in m.group(5)
print('all P lines with <->:', cnt)
