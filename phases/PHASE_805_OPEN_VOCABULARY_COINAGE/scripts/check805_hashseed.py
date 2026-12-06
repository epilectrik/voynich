# -*- coding: utf-8 -*-
"""PHASE_805 check: does PHASE_801's `near` statistic depend on the Python string-hash seed?

`stats` iterates over sets of glyph tuples and draws 20 random other folios per page-private type from one shared
random.Random stream, so the pairing of draws to types follows set order, which follows PYTHONHASHSEED. The other four
statistics do not depend on set order. Run this script under several PYTHONHASHSEED values; it prints B's full-corpus
statistics with the same seed (804) each time.
"""
import importlib.util
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
p = ROOT / 'phases' / 'PHASE_801_HEAD_ECHO' / 'scripts' / 'f7_generators.py'
spec = importlib.util.spec_from_file_location('p805c_f7', p)
f7 = importlib.util.module_from_spec(spec)
sys.modules['p805c_f7'] = f7
spec.loader.exec_module(f7)
sk = f7.load_harness().load_skeleton()
s = f7.stats(f7.by_folio(sk['B'], sk['folio']), random.Random(804), R=20)
print(f"PYTHONHASHSEED={os.environ.get('PYTHONHASHSEED', 'unset')}: " +
      ' '.join(f"{k} {s[k]:.4f}" for k in ('priv', 'rep', 'loc2', 'near', 'close')), flush=True)
