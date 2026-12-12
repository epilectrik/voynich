#!/usr/bin/env python3
"""PHASE_815 lean audit: table-level check (no model output). For every option of every chunk, does the published
decryptor return the chunk as its first parse, as one of its parses, or not at all? Writes
results/audit/lean815_anyparse_log.txt."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import lsq815 as L  # noqa: E402

cip = L.Cipher()
d, maps = L.load_decrypter()
first = anyp = none = 0
wt_first = wt_any = wt_tot = 0.0
ex = []
for ch, opts in list(cip.uni.items()) + list(cip.bi.items()):
    s = sum(opts.values())
    for w, q in opts.items():
        r = d.decrypt_naibbe_token(w, *maps, basic=True)
        parses = r[1:-1].split('|') if r.startswith('(') else [r]
        parses = [p.replace('*', '').replace(' ', '').replace('[?]', '') for p in parses]
        wt_tot += q / s
        if parses[0] == ch:
            first += 1
            wt_first += q / s
        if ch in parses:
            anyp += 1
            wt_any += q / s
        else:
            none += 1
            if len(ex) < 8:
                ex.append((ch, w, r))
n = first + (anyp - first) + none
out = (f'options {sum(len(o) for o in list(cip.uni.values()) + list(cip.bi.values()))}: first parse = chunk {first}; '
       f'chunk among parses {anyp}; chunk in no parse {none}; examples of the last {ex}\n'
       f'card-weighted share per chunk (mean over chunks): first parse {wt_first / (len(cip.uni) + len(cip.bi)):.4f}, '
       f'any parse {wt_any / (len(cip.uni) + len(cip.bi)):.4f}\n')
print(out)
(HERE.parents[1] / 'results' / 'audit' / 'lean815_anyparse_log.txt').write_text(out, encoding='utf-8')
