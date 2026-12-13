import sys
from pathlib import Path
ROOT = Path(r'C:/git/epilectrik/voynich')
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'phases' / 'PHASE_809_DISTANT_ASSOCIATION' / 'scripts'))
import gen809 as G
w = G.load_works()
n = 21610
rows = sorted(((v['genre'], k, v['language'], len(v['tokens'])) for k, v in w.items()))
for g, k, lang, L in rows:
    print(f'{g:10s} {k:40s} {lang:8s} {L:8d}  x{L / n:5.2f}  {"<1 stretch (wraps)" if L < n else ("overlap at 3" if L < 3 * n else "")}')
print(len(rows), 'works')
