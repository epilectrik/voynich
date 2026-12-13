"""Audit check (word counts per line only): how often do transcribers disagree on the number of words in a Currier B
P-text line? A proxy for running-count noise (gen817's eps). No token identity is used."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import psutil

psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
ROOT = Path(r'C:\git\epilectrik\voynich')
sys.path.insert(0, str(ROOT))
from scripts.voynich import Transcript  # noqa: E402

cnt = defaultdict(Counter)   # transcriber -> (folio, line, placement) -> word count
for t in Transcript().currier_b(h_only=False, exclude_uncertain=False):
    if not (t.placement and t.placement.startswith('P')):
        continue
    if not t.word.strip():
        continue
    cnt[t.transcriber][(t.folio, t.line, t.placement)] += 1
H = cnt['H']
print('transcribers with B P-text lines:', {k: len(v) for k, v in cnt.items()})
for tr, d in sorted(cnt.items(), key=lambda x: -len(x[1])):
    if tr == 'H':
        continue
    common = [k for k in d if k in H]
    if len(common) < 200:
        continue
    diff = [d[k] - H[k] for k in common]
    nz = sum(x != 0 for x in diff)
    absd = Counter(min(abs(x), 3) for x in diff)
    print(f'{tr}: lines in common {len(common)}; word count differs from H on {nz / len(common):.3f} of lines; '
          f'|diff| 0/1/2/3+ {[absd[i] for i in range(4)]}; mean diff {sum(diff) / len(diff):+.3f}')
