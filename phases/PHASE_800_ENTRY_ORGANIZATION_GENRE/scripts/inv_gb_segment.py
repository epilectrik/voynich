"""PHASE_800 inventory: split a G&B zip text at a separator/heading regex (multiline) and report entry sizes.

Usage: python -I inv_gb_segment.py NAME_SUBSTRING REGEX [--start CHARPOS] [--end CHARPOS] [--show N]
A match of REGEX (re.M) starts a new entry. Reports entries, tokens, median, quartiles, sample openings,
and the number of blank-line blocks per entry (sub-entry proxy).
"""
import argparse
import re
import statistics
import zipfile

ZIP = 'external/gaskell-bowern/data/meaningful.zip'
W = re.compile(r"[^\W\d_]+", re.UNICODE)

ap = argparse.ArgumentParser()
ap.add_argument('name')
ap.add_argument('regex')
ap.add_argument('--start', type=int, default=0)
ap.add_argument('--end', type=int, default=None)
ap.add_argument('--show', type=int, default=4)
ap.add_argument('--keep-sep', action='store_true', help='count the separator match text inside the entry')
a = ap.parse_args()

z = zipfile.ZipFile(ZIP)
names = [n for n in z.namelist() if a.name.lower() in n.lower()]
assert len(names) == 1, names
t = z.read(names[0]).decode('utf-8').replace('\r\n', '\n')
t = t[a.start:a.end]
rx = re.compile(a.regex, re.M)
ms = list(rx.finditer(t))
pre = len(W.findall(t[:ms[0].start()])) if ms else len(W.findall(t))
ents = []
for i, m in enumerate(ms):
    s = m.start() if a.keep_sep else m.end()
    e = ms[i + 1].start() if i + 1 < len(ms) else len(t)
    body = t[s:e]
    ents.append((m.group(0).strip()[:80], body))
sizes = [len(W.findall(b)) for _, b in ents]
subs = [len([x for x in re.split(r"\n\s*\n", b) if W.findall(x)]) for _, b in ents]
print(f"== {names[0]}: entries={len(ents)} tokens_in_entries={sum(sizes)} tokens_before_first={pre}")
if sizes:
    print('median', statistics.median(sizes), 'quartiles', statistics.quantiles(sizes, n=4) if len(sizes) > 3 else None,
          'min/max', min(sizes), max(sizes))
    print('blank-line blocks per entry: median', statistics.median(subs), 'share>=2', round(sum(1 for x in subs if x >= 2) / len(subs), 3))
    idx = sorted(set([0, 1, len(ents) // 2, len(ents) - 1]))[: max(a.show, 1)]
    for i in idx:
        print(f"[{i}] {sizes[i]} tok | HEAD {ents[i][0]!r} | {' '.join(ents[i][1].split())[:200]}")
