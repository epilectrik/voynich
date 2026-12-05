# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: pseudo-Lull, 'Practica de furnis' = Testamentum novissimum, liber secundus (de
practica), Basel 1600 (TREATISE, family pseudo_lull, entry = chapter).

The logic lives in build_pseudo_lull_testamentum.py (one source file, three works); this wrapper runs it for this
work only.  Run: python -I build_pseudo_lull_practica_de_furnis.py [--debug]
Output: external/phase800_corpora/_clean/pseudo_lull_practica_de_furnis.json
"""
import os
import runpy
import sys

sys.argv = [sys.argv[0], '--work', 'furnis'] + [a for a in sys.argv[1:] if a == '--debug']
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_pseudo_lull_testamentum.py'),
               run_name='__main__')
