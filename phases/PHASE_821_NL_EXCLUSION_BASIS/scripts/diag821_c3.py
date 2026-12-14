"""PHASE_821 post hoc diagnostic (after calibration; NL only; B not touched): why the C3 plant at p = 1.0 is weak on real
texts. Prints, for one text, median g, g_null and e per target and the feature count, unplanted vs fully planted.
Usage: PYTHONHASHSEED=0 python diag821_c3.py <text_id>"""
import importlib.util, json, sys
import numpy as np
spec = importlib.util.spec_from_file_location('g821', 'g821.py'); G = importlib.util.module_from_spec(spec)
sys.modules['g821'] = G; spec.loader.exec_module(G)
spec = importlib.util.spec_from_file_location('cal821', 'cal821.py'); C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
tid = sys.argv[1] if len(sys.argv) > 1 else 'cremma_lat6395_medea'
pages, _ = G.retain(json.load(open(f'../data/built/{tid}.json', encoding='utf-8')))
for p in (0.0, 1.0):
    recs = [G.replicate(pages, 1800, np.random.default_rng(np.random.SeedSequence([16, r, 999])),
                        plant=(C.make_plant(p, p) if p else None)) for r in range(20)]
    print(p, {k: round(float(np.median([r[k] for r in recs])), 4)
              for k in ('g_init', 'g0_init', 'e_init', 'g_fin', 'g0_fin', 'e_fin', 'G', 'n_features')})
