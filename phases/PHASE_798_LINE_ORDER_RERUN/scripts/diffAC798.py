# -*- coding: utf-8 -*-
"""PHASE_798: compare arms A and C (string change, order unchanged). Every JSON leaf and every stdout line (timing
lines excluded by the pre-registered regex) is compared. Differing fields are NOT EVALUABLE in arm B."""
import json
import re
from pathlib import Path

PH = Path(__file__).resolve().parents[1]
RUNS = PH / 'results' / 'runs'
TIMING = re.compile(r'(seconds|elapsed|built in|\d+\.\d+s\b)', re.I)


def leaves(x, path=''):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f'{path}/{k}')
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f'{path}[{i}]')
    else:
        yield path, x


def main():
    log = json.load(open(RUNS / 'run798_log.json'))
    out = []
    for e in log:
        d = RUNS / f"{Path(e['script']).stem}__{e['commit']}"
        arms = {a['arm']: a for a in e['arms']}
        rec = {'rows': e['rows'], 'script': e['script'], 'commit': e['commit'], 'json_files': [],
               'stdout_lines_A': 0, 'stdout_diff_lines': [], 'json_diff_leaves': []}
        # stdout
        sa = [l for l in (d / 'armA_stdout.txt').read_text(encoding='utf-8', errors='replace').split('\n')
              if not TIMING.search(l)]
        sc = [l for l in (d / 'armC_stdout.txt').read_text(encoding='utf-8', errors='replace').split('\n')
              if not TIMING.search(l)]
        rec['stdout_lines_A'] = len(sa)
        if len(sa) != len(sc):
            rec['stdout_diff_lines'].append({'note': f'line count A {len(sa)} vs C {len(sc)}'})
        for i, (x, y) in enumerate(zip(sa, sc)):
            if x != y:
                rec['stdout_diff_lines'].append({'i': i, 'A': x[:200], 'C': y[:200]})
        # json outputs
        for rel in arms['A'].get('outputs', []):
            if not rel.endswith('.json'):
                continue
            pa, pc = d / 'armA' / rel, d / 'armC' / rel
            rec['json_files'].append(rel)
            if not pc.exists():
                rec['json_diff_leaves'].append({'file': rel, 'note': 'missing in C'})
                continue
            try:
                ja, jc = json.load(open(pa, encoding='utf-8')), json.load(open(pc, encoding='utf-8'))
            except Exception as ex:
                rec['json_diff_leaves'].append({'file': rel, 'note': f'unreadable: {ex}'})
                continue
            la, lc = dict(leaves(ja)), dict(leaves(jc))
            for k in sorted(set(la) | set(lc)):
                if la.get(k, '<absent>') != lc.get(k, '<absent>'):
                    rec['json_diff_leaves'].append({'file': rel, 'leaf': k, 'A': str(la.get(k, '<absent>'))[:120],
                                                    'C': str(lc.get(k, '<absent>'))[:120]})
        out.append(rec)
        print(e['rows'], Path(e['script']).name, '| json files', len(rec['json_files']), '| json diffs',
              len(rec['json_diff_leaves']), '| stdout lines', rec['stdout_lines_A'], '| stdout diffs',
              len(rec['stdout_diff_lines']), flush=True)
    (PH / 'results' / 'armC_diff798.json').write_text(json.dumps(out, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
