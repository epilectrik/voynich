# -*- coding: utf-8 -*-
"""PHASE_809 pre-lock step (lean-expert audit v1, Q3 / required edit 6): Currier B's page-level glyph-register
strength, per block and per feature.

This is a composition measure (how strongly B's pages differ in glyph-feature shares: Pearson chi2/df of the page x
level token table), not a sharing, co-occurrence or association statistic. It is computed once, with committed code,
before any calibration run, and fixes the strength up to which register generators enter the size set.
Features: the register model's partitions (LEAN + EXPANDED_EXTRA) and the declared out-of-model list (core809b
OOM_BIGRAMS, OOM_TRIGRAMS, MIDDLE length).
Blocks: B-2 and S-3 (primary), H-2 (reported).
Output: results/prelock/b_register_profile.json, b_register_profile_log.txt (tokens); with --type,
b_register_profile_type.* (each distinct type counted once per page; added after the token run, before any
calibration, because within-page repetition inflates the token measure)
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
OUT = HERE.parents[1] / 'results' / 'prelock'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))


def main():
    import gen809 as G
    import core809b as W
    OUT.mkdir(parents=True, exist_ok=True)
    sk = G.skeleton()
    pages = G.pages_of(sk['B'], sk['folios'], sk['order'])
    want = [('B', '2'), ('S', '3'), ('H', '2')]
    blocks = [sk['blocks'][sk['block_keys'].index(k)] for k in want]
    fk = W.FormKeys()
    unit = 'type' if '--type' in sys.argv else 'token'
    prof = W.register_profile(pages, blocks, fk, unit=unit)
    tag = 'b_register_profile' + ('_type' if unit == 'type' else '')
    lib = ROOT / 'scripts' / 'voynich.py'
    commit = subprocess.run(['git', 'log', '-1', '--format=%H', '--', 'scripts/voynich.py'], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    out = {'blocks': ['-'.join(k) for k in want], 'profile': {'-'.join(k): prof[i] for i, k in enumerate(want)},
           'library_commit': commit, 'library_sha256': hashlib.sha256(lib.read_bytes()).hexdigest(),
           'pages': {'-'.join(k): len(b) for k, b in zip(want, blocks)}, 'unit': unit}
    (OUT / f'{tag}.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    lines = [f"library {commit} sha256 {out['library_sha256'][:16]}"]
    feats = sorted(prof[0])
    lines.append('feature'.ljust(18) + ''.join(f"{'-'.join(k):>9s}" for k in want))
    for f in feats:
        lines.append(f.ljust(18) + ''.join(f"{prof[i].get(f, float('nan')):9.2f}" for i in range(len(want))))
    (OUT / f'{tag}_log.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
