#!/usr/bin/env python3
"""Smoke test of cal811.py: every cell kind with n 2, NNULL 100, output to a scratch directory."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cal811 as C  # noqa: E402
_cells = C.cells


def small():
    seen, out = set(), []
    for c in _cells():
        k = (c['lang'], c['kind'])
        if k not in seen:
            seen.add(k)
            out.append(dict(c, n=2))
    return out


if __name__ == '__main__':
    C.cells = small
    C.NNULL, C.NWORK = 100, 3
    C.OUT = Path(sys.argv[1])
    C.main()
