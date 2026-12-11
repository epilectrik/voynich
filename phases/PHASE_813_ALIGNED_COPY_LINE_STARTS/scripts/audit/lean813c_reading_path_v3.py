#!/usr/bin/env python3
"""Lean-expert confirmation pass, PHASE_813: B-only and B-derived checks of the run's reporting path.
No generated member is used; nothing is computed on any generated member.

usage: python lean813c_reading_path.py SCRATCH_DIR
  SCRATCH_DIR  where the exercised reading block writes its own json/log (never results/)

R1  B reference identity: lsq812.measure (PHASE_812's instrument, lsq811 rejection) and lsq813.measure (hybrid sampler
    with the adaptive budget) on Currier B with the run's seed default_rng([813, 99, 0]) and 500 draws: every z equal?
R2  the real-run reporting block of run813.main (from '# 4. labels and readings' up to the runtime line), executed
    verbatim with SMOKE False on rows made by run813.one from SCRAMBLED Currier B lines (B-derived; one() scrambles
    them in smoke mode); pass a: all rows ok; pass b: one error row in each ensemble (exercises the skip rule and the
    UNRESOLVED branch). Reports only whether the block runs to the end.
Output: results/audit/lean813c_reading_path_v3_log.txt
(v3 copy by the phase author: identical to lean813c_reading_path.py except that the exec namespace also gets
run813.share_summary, a module-level helper added after the confirmation pass.)
"""
import os
import sys
import textwrap
import time
import traceback
from pathlib import Path

os.environ.pop('PHASE813_SMOKE', None)
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_k, '1')
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run813 as RUN  # noqa: E402

T, S, Q = RUN.T, RUN.S, RUN.Q
LOG = HERE.parents[1] / 'results' / 'audit' / 'lean813c_reading_path_v3_log.txt'
NM = 8


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    scratch = Path(sys.argv[1])
    scratch.mkdir(parents=True, exist_ok=True)
    fh = open(LOG, 'w', encoding='utf-8')

    def out(msg):
        print(msg, flush=True)
        fh.write(msg + '\n')
        fh.flush()
    t0 = time.time()
    sk = S.skeleton()
    merged = S.merged_flags(sk)
    pB = S.paragraphs(sk, sk['lines'], merged)
    cells = S.recode(S.build(pB)[0])['table_labels']

    # R1
    a = S.measure(pB, np.random.default_rng([813, 99, 0]), 500)
    b = T.measure(pB, np.random.default_rng([813, 99, 0]), 500, cells=cells)
    diffs = [k for k in S.STATS if k in a and (k not in b or a[k]['z'] != b[k]['z'] or a[k]['null_sd'] != b[k]['null_sd'])]
    out(f'R1 B reference, run seed, 500 draws: {len(S.STATS) - len(diffs)} of {len(S.STATS)} statistics identical '
        f'between lsq812.measure and lsq813.measure; differing: {diffs or "none"}; exact-count paragraphs (N, N_B4) '
        f'{b["meta"]["exact_paragraphs"]}, {b["meta"]["exact_paragraphs_B4"]}; G2_FK z {b["G2_FK"]["z"]:+.2f}, '
        f'ASYM_FK z {b["ASYM_FK"]["z"]:+.2f} (B values, known)')

    # R2: rows from scrambled B (B-derived)
    RUN._init(sk, merged, cells)
    rows_pi = T.layout_rows(sk)
    src = ''.join('I' if r.split()[1] == '1' else ('A' if i % 3 == 0 else 'I') for i, r in enumerate(rows_pi))
    lines = [[w for w in ws if w is not None] for ws in sk['lines']]
    rows = []
    RUN.SMOKE = True                      # one() scrambles in smoke mode
    for e in range(len(T.ENSEMBLES)):
        for m in range(NM):
            gen = {'seed': m, 'lines': lines, 'src': src, 'calls': [1] * len(lines)}
            rows.append(RUN.one((e, m, 0, gen)))
    RUN.SMOKE = False
    out(f'R2 rows built: {len(rows)}, status {sorted({r["status"] for r in rows})}')
    src_main = Path(RUN.__file__).read_text(encoding='utf-8')
    i0 = src_main.index('    # 4. labels and readings')
    i1 = src_main.index("    log(f'runtime {time.time() - t0:.0f} s')\n    fh.close()\n\n\ndef timing_report")
    block = textwrap.dedent(src_main[i0:i1])
    code = compile(block, 'run813.main[labels and readings]', 'exec')
    for tag, rr in (('a: all rows ok', rows),
                    ('b: one error row per ensemble', rows + [{'e': e, 'm': NM, 'rep': 0, 'status': 'error: X',
                                                                'sec': 0.0} for e in range(len(T.ENSEMBLES))])):
        sfh = open(scratch / f'reading_{tag[0]}_log.txt', 'w', encoding='utf-8')

        def log(msg, _f=sfh):
            _f.write(msg + '\n')
        ns = {'rows': rr, 'bref': b, 'nm': NM + (1 if tag[0] == 'b' else 0), 'res': {'B': {}}, 'log': log,
              'OUT': scratch, 'STEM': f'reading_{tag[0]}', 'T': T, 'S': S, 'np': np, 'PROFILE': RUN.PROFILE,
              'SMOKE': False, 'json': __import__('json'), 'time': time, 't0': t0, 'fh': sfh,
              'share_summary': RUN.share_summary}   # v3 copy: run813 gained this module-level helper (E2)
        try:
            exec(code, ns)
            labs = {n: ns['res']['ensembles'][n]['label'] for n in T.ENSEMBLES}
            out(f'R2 pass {tag}: the reporting block ran to the end; labels {labs}')
        except Exception:
            out(f'R2 pass {tag}: FAILED\n' + traceback.format_exc())
        sfh.close()
    out(f'runtime {time.time() - t0:.0f} s')
    fh.close()


if __name__ == '__main__':
    main()
