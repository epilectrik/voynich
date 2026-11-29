#!/usr/bin/env python3
"""Inventory of the controls: sizes only. No start statistic is computed here."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ctl786 as C  # noqa: E402
import ls786 as L  # noqa: E402


def size(name, paras, units):
    seqs = L.start_seqs(paras, units)
    n = sum(len(s) for s in seqs)
    none = sum(x is None for s in seqs for x in s)
    print(f'{name:28s} paragraphs {len(paras):5d}  usable {len(seqs):5d}  lines {n:6d}  adjacent pairs {n - len(seqs):6d}  no label {none}', flush=True)


for name, fn in (('aberdeen', C.aberdeen), ('brunschwig1500', C.brunschwig1500), ('gibberish', C.gibberish),
                 ('seraphinianus', C.seraphinianus)):
    try:
        size(name, *fn())
    except Exception as e:  # noqa: BLE001
        print(name, 'FAILED', repr(e)[:300], flush=True)
sk = C.skeleton()
size('B (H skeleton)', C.b_real(sk), L.eva_units)
size('B shifted 1', C.shifted(sk, 1), L.eva_units)
for name, fn in (('timm', lambda: C.timm(sk, 1)), ('naibbe', lambda: C.naibbe(sk, 1)),
                 ('minimal device', lambda: C.minimal_device(sk, 1))):
    t = time.time()
    try:
        size(name, fn(), L.eva_units)
        print(f'   {time.time() - t:.1f} s', flush=True)
    except Exception as e:  # noqa: BLE001
        print(name, 'FAILED', repr(e)[:400], flush=True)
try:
    vs = C.grille_variants()
    for v in vs:
        t = time.time()
        size('grille ' + v['name'], C.grille(sk, v, 1), L.eva_units)
        print(f'   tier {v["tier"]}  {time.time() - t:.1f} s', flush=True)
except Exception as e:  # noqa: BLE001
    print('grille FAILED', repr(e)[:400], flush=True)
