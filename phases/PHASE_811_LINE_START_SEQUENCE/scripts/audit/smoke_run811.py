#!/usr/bin/env python3
"""Smoke test of run811.py's code path on NULL-RESAMPLED data (real order destroyed), small NNULL, output to a
scratch directory. Computes no statistic of the real line order."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq811 as Q  # noqa: E402
import run811 as R  # noqa: E402
_orig = Q.interior_corpus
_rng = np.random.default_rng(99)


def fake(paras, lang):
    """Starts AND first-word tails reordered by one draw of N (the first version of this harness reordered the
    starts only, so its ALIKE counts were real-order tail statistics; see PRE_REGISTRATION section 2)."""
    d = _orig(paras, lang)
    idx = [i[0] for i in Q.null_index(d['seqs'], 1, _rng)]
    d['seqs'] = [s[i] for s, i in zip(d['seqs'], idx)]
    d['tails'] = [t[i] for t, i in zip(d['tails'], idx)]
    d['tails_qo'] = [t[i] for t, i in zip(d['tails_qo'], idx)]
    return d


Q.interior_corpus = fake
R.NNULL, R.NDESC = 200, 100
R.OUT = Path(sys.argv[1])
R.ALLOW_UNLOCKED = True
R.main()
