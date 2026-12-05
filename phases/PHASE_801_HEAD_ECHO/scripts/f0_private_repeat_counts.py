import sys, importlib.util
from collections import Counter
sys.path.insert(0, r'C:\git\epilectrik\voynich')
spec = importlib.util.spec_from_file_location('p801', r'C:\git\epilectrik\voynich\phases\PHASE_801_HEAD_ECHO\scripts\probe801.py')
p = importlib.util.module_from_spec(spec); sys.modules['p801'] = p; spec.loader.exec_module(p)
folios, paras = p.voynich_units()
for key in [('A','H'),('B','H'),('B','S'),('B','B'),('A','P')]:
    ents = folios[key]
    df = Counter()
    for e in ents: df.update(set(e))
    priv = rep = 0; reps = []; ntok = sum(map(len, ents)); privtok = 0
    for e in ents:
        for k, c in Counter(e).items():
            if df[k] == 1:
                priv += 1; privtok += c
                if c >= 2: rep += 1; reps.append((k, c))
    # global (whole-manuscript H text) frequency of folio-private types
    print(key, 'folios', len(ents), 'tokens', ntok, 'private types', priv, 'repeating', rep, f'{rep/priv:.4f}',
          'private token share', f'{privtok/ntok:.3f}', reps[:12])
