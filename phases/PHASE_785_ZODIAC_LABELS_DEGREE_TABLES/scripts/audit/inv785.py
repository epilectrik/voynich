"""Inventory for PHASE_785 (no label form is printed): slot structure and degree-table shapes."""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
P773 = ROOT / 'phases/PHASE_773_ZODIAC_DEGREE_TABLES/data'
slots = json.loads((P773 / 'nymph_slots.json').read_text(encoding='utf-8'))
print('slots type', type(slots).__name__, 'len', len(slots))
first = slots[0] if isinstance(slots, list) else slots[next(iter(slots))]
if isinstance(first, list):
    first = first[0]
print('slot keys', list(first) if isinstance(first, dict) else first)
rows = slots if isinstance(slots, list) else [r for v in slots.values() for r in (v if isinstance(v, list) else [v])]
if isinstance(rows[0], dict):
    keys = [k for k in rows[0] if k not in ('label', 'word', 'text', 'form')]
    print('example (forms hidden)', {k: rows[0][k] for k in keys})
    for k in keys:
        vals = Counter(str(r.get(k)) for r in rows)
        if len(vals) <= 40:
            print(' ', k, dict(vals))

tabs = json.loads((P773 / 'degree_tables.json').read_text(encoding='utf-8'))
for t, srcs in tabs.items():
    print(t, list(srcs))

# ZL zodiac pages: loci per page by placement type, with clock marks only
ZL = ROOT / 'data/transcriptions/reference/ZL_official.txt'
page = None
cnt = {}
for line in ZL.read_text(encoding='utf-8', errors='replace').splitlines():
    m = re.match(r'<(f7[0-3][rv]\d?)>', line)
    if m:
        page = m.group(1)
    m = re.match(r'<(f7[0-3][rv]\d?)\.(\d+),([@+*=&]?)(\w+)>\s+(<![\d:]+>)?', line)
    if m:
        cnt.setdefault(m.group(1), []).append((int(m.group(2)), m.group(3) + m.group(4), m.group(5) or ''))
for pg, ls in cnt.items():
    print(pg, len(ls), ' '.join(f'{pl}{ck}' for _, pl, ck in ls))
