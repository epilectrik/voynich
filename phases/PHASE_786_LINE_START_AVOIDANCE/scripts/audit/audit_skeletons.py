#!/usr/bin/env python3
"""Lean-expert audit: do the PHASE_779 and PHASE_778 skeletons have the same lines in the same order (format only)?"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ctl786 as C
C._add(C.PH / 'PHASE_779_MINIMAL_DEVICE' / 'scripts')
import mind779 as M
a = C.skeleton(); b = M.skeleton()
print('grille778 skeleton keys', sorted(a)[:12])
print('mind779 skeleton keys', sorted(b)[:12] if isinstance(b, dict) else type(b))
la = [len(x) for x in a['lines']]
lb = [len(x) for x in b['lines']] if isinstance(b, dict) and 'lines' in b else None
print('lines', len(la), None if lb is None else len(lb))
if lb is not None:
    n = min(len(la), len(lb))
    print('same per-line length in order:', la[:n] == lb[:n], ' mismatching lines:', sum(x != y for x, y in zip(la, lb)))
    if 'folio' in b:
        print('same folio order:', a['folio'][:n] == list(b['folio'])[:n])
