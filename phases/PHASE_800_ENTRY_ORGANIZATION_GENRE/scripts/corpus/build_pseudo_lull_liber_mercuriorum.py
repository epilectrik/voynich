# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: pseudo-Lull, Liber Mercuriorum (TREATISE, family pseudo_lull, entry = chapter).

The logic lives in build_pseudo_lull_testamentum.py (one source file, three works); this wrapper runs it for this
work only.  Run: python -I build_pseudo_lull_liber_mercuriorum.py [--debug]
Output: external/phase800_corpora/_clean/pseudo_lull_liber_mercuriorum.json
"""
import os
import runpy
import sys

sys.argv = [sys.argv[0], '--work', 'mercuriorum'] + [a for a in sys.argv[1:] if a == '--debug']
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_pseudo_lull_testamentum.py'),
               run_name='__main__')
