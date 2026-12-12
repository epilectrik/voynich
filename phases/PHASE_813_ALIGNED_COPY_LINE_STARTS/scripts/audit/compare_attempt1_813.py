"""PHASE_813 lock amendment 1 (PRE_REGISTRATION section 11): after the locked rerun, check that it reproduces what
attempt 1 wrote before it was terminated.

Checks (counts and hashes only; no statistic value is printed):
  1. skeleton and layout hashes identical;
  2. generated-file sha256 identical for every ensemble (attempt 1 recorded them before measurement);
  3. B reference block identical (timing fields excluded);
  4. the 250 ts_page member rows attempt 1 measured: identical to the rerun's rows with the same (e, m, rep),
     with timing and process fields excluded (pid, sec, meta.exact_sec).

Writes results/audit/compare_attempt1_813.txt.
"""
import json
import sys
from pathlib import Path

PHD = Path(__file__).resolve().parents[2]
RES = PHD / 'results'
A1 = RES / 'audit' / 'attempt1'
TIMING = {'pid', 'sec', 'exact_sec'}


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in TIMING}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


def main():
    out = []
    a = json.loads((A1 / 'run813_attempt1.json').read_text(encoding='utf-8'))
    b = json.loads((RES / 'run813.json').read_text(encoding='utf-8'))
    ok = True

    for k in ('skeleton_sha256', 'layout_sha256'):
        same = a[k] == b[k]
        ok &= same
        out.append(f'{k}: {"identical" if same else "DIFFERENT"}')

    for n, v in a['generated'].items():
        same = v['sha256'] == b['generated'][n]['sha256']
        ok &= same
        out.append(f'generated {n}: file sha256 {"identical" if same else "DIFFERENT"} ({v["sha256"][:12]})')

    # attempt 1 stopped before the end of the run, where B's cell_excess is added; compare the keys it wrote
    bb = {k: b['B'][k] for k in a['B'] if k in b['B']}
    same = sorted(a['B']) == sorted(bb) and json.dumps(strip(a['B']), sort_keys=True) == json.dumps(strip(bb),
                                                                                                  sort_keys=True)
    ok &= same
    out.append(f'B reference block, keys attempt 1 wrote {sorted(a["B"])} (timing excluded): '
               f'{"identical" if same else "DIFFERENT"}; keys added at the end of the run: '
               f'{sorted(set(b["B"]) - set(a["B"]))}')

    rows1 = json.loads((A1 / 'run813_attempt1_members.json').read_text(encoding='utf-8'))
    rows2 = json.loads((RES / 'run813_members.json').read_text(encoding='utf-8'))
    idx2 = {(r['e'], r['m'], r['rep']): r for r in rows2}
    n_same = n_diff = n_missing = 0
    diff_keys = []
    for r in rows1:
        k = (r['e'], r['m'], r['rep'])
        if k not in idx2:
            n_missing += 1
            continue
        if json.dumps(strip(r), sort_keys=True) == json.dumps(strip(idx2[k]), sort_keys=True):
            n_same += 1
        else:
            n_diff += 1
            diff_keys.append(k)
    ens = sorted({r['e'] for r in rows1})
    ok &= n_diff == 0 and n_missing == 0
    out.append(f'attempt-1 member rows: {len(rows1)} (ensembles {ens}); identical {n_same}, different {n_diff}, '
               f'missing from rerun {n_missing}' + (f'; first differing keys {diff_keys[:5]}' if diff_keys else ''))
    out.append('RESULT: ' + ('rerun reproduces attempt 1 exactly' if ok else 'MISMATCH, see above'))
    txt = '\n'.join(out) + '\n'
    (RES / 'audit' / 'compare_attempt1_813.txt').write_text(txt, encoding='utf-8')
    print(txt, end='')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
