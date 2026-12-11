#!/usr/bin/env python3
"""Lean-expert design audit, PHASE_813: generator-side checks on a few members (seeds 1-8, outside the run's range).
No member G2/ASYM/G2L2 statistic is computed (keeps the pilot where the pre-registration left it).

usage: python lean813_generator_checks.py WORK_DIR
  WORK_DIR  scratch folder for the audit Java sources (written from lean813_java_src.py: an audit copy of
            SkeletonDriver that records where each line's first word came from), classes and outputs; nothing is
            written under external/ or the phase except the log
Then: python lean813_glyph_diversity.py WORK_DIR (appends to the same log).

E  the audit driver reproduces SkeletonDriver's output exactly (same seeds) -> its records describe the real members
F  realised source of interior line starts per ensemble: A aligned source, F forced suggestion (driver count > 100),
   I page chooser; chooser calls per line start; share of aligned starts whose first glyph unit equals the line
   above's (these fall on the diagonal, which N holds fixed)
G  unreadable interior starts per member (B has 2)
H  the hybrid sampler on these members, N and N_B4, 500 draws: paragraphs that need the exact count, their size,
   distinct glyphs, DP states, time
Output: results/audit/lean813_generator_checks_log.txt
"""
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_k, '1')
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lsq813 as T  # noqa: E402
import exact813 as X  # noqa: E402

S, Q = T.S, T.Q
OUT = HERE.parents[1] / 'results' / 'audit' / 'lean813_generator_checks_log.txt'
SEEDS = list(range(1, 9))
ENS = ('ts_page', 'ts_align25', 'ts_align50', 'ts_align100')


def log(msg, fh):
    print(msg, flush=True)
    fh.write(msg + '\n')
    fh.flush()


def compile_all(audit_dir, work):
    cls = work / 'classes'
    cls.mkdir(parents=True, exist_ok=True)
    srcs = [str(p) for p in T.java_sources()] + [str(p) for p in sorted(Path(audit_dir).rglob('*.java'))]
    lst = work / 'sources.txt'
    lst.write_text('\n'.join(srcs) + '\n', encoding='utf-8')
    r = subprocess.run([str(T.JDK_BIN / 'javac'), '-nowarn', '-encoding', 'UTF-8', '-d', str(cls), f'@{lst}'],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return cls


def run_java(cls, main, name, sk, work, tag):
    chooser, p = T.SPEC[name]
    rd = work / f'run_{name}_{tag}'
    rd.mkdir(parents=True, exist_ok=True)
    (rd / 'conf.properties').write_text(T.conf_text(chooser), encoding='utf-8')
    (rd / 'layout.txt').write_text('\n'.join(T.layout_rows(sk)) + '\n', encoding='utf-8')
    (rd / 'seeds.txt').write_text('\n'.join(map(str, SEEDS)) + '\n', encoding='utf-8')
    out = rd / 'out.jsonl'
    r = subprocess.run([str(T.JDK_BIN / 'java'), '-Xmx1g', '-cp', str(cls), main, 'layout.txt', str(out), str(p),
                        'seeds.txt'], cwd=rd, capture_output=True, text=True, creationflags=0x00000040)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    return [json.loads(x) for x in open(out, encoding='utf-8') if x.strip()]


def interior_flags(sk, merged):
    """True for skeleton lines that are interior lines (lines 4..n-1) of a kept paragraph (lsq812.paragraphs rule)."""
    flags = np.zeros(len(sk['lines']), dtype=bool)
    starts = [i for i in range(len(sk['lines']))
              if i == 0 or sk['par_initial'][i] or sk['folio'][i] != sk['folio'][i - 1]]
    starts.append(len(sk['lines']))
    for a, b in zip(starts[:-1], starts[1:]):
        if any(merged[a:b]):
            continue
        n = b - a
        if n - 1 >= 3 and (n - 1) - 3 >= 3:
            flags[a + 3:b - 1] = True
    return flags


def first_unit(w):
    u = S.L6.eva_units(w) if w else []
    return u[0] if u and u[0] != '@' else None


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    work = Path(sys.argv[1])
    work.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(HERE))
    import lean813_java_src
    audit_dir = lean813_java_src.write(work / 'java')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fh = open(OUT, 'w', encoding='utf-8')
    t0 = time.time()
    sk = S.skeleton()
    merged = S.merged_flags(sk)
    inter = interior_flags(sk, merged)
    cls = compile_all(audit_dir, work)
    log(f'interior lines by the paragraph rule: {int(inter.sum())} (B: 82 interiors)', fh)
    for name in ENS:
        real = run_java(cls, 'de.voynich.text.SkeletonDriver', name, sk, work, 'phase')
        aud = run_java(cls, 'de.voynich.text.LeanAuditDriver', name, sk, work, 'audit')
        same = sum(a.get('lines') == b.get('lines') for a, b in zip(real, aud))
        errs = sum('error' in a for a in real)
        log(f'== {name}: audit driver output equals SkeletonDriver output for {same} of {len(real)} seeds; '
            f'generator errors {errs}', fh)
        cat_all, cat_int, diag, aligned, calls_int, unread = Counter(), Counter(), 0, 0, [], []
        hy = []
        for a in aud:
            if 'error' in a:
                continue
            cats, calls, lines = a['cat'], a['calls'], a['lines']
            for i, c in enumerate(cats):
                if sk['par_initial'][i] or i == 0 or sk['folio'][i] != sk['folio'][i - 1]:
                    continue
                cat_all[c] += 1
                if inter[i]:
                    cat_int[c] += 1
                    calls_int.append(calls[i])
                    if c == 'A':
                        aligned += 1
                        ga, gb = first_unit(lines[i - 1][0]), first_unit(lines[i][0])
                        diag += (ga is not None and ga == gb)
            paras = S.paragraphs(sk, T.place_member(sk, lines, name), merged)
            d, _, _ = S.build(paras)
            unread.append(int(sum(int(np.sum(s < 0)) for s in d['seqs'])))
            rng = np.random.default_rng([91303, a['seed']])
            for size, tag in ((Q.BLOCK, 'N'), (Q.BLOCK_ROBUST, 'N_B4')):
                for s in d['seqs']:
                    t1 = time.time()
                    idx = X._rejection(s, 500, rng, size, X.REJECT_BUDGET)
                    if idx is None:
                        P = X.ParagraphSampler(s, size)
                        P.index_draws(500, rng)
                        hy.append((tag, a['seed'], len(s), len(set(int(x) for x in s if x >= 0)), Q.same_adj(s),
                                   len(P.memo), time.time() - t1))
        tot = sum(cat_int.values())
        log(f'   interior line starts: {tot}; source A {cat_int["A"] / tot:.3f}, F {cat_int["F"] / tot:.3f}, '
            f'I {cat_int["I"] / tot:.3f}; all non-paragraph-initial starts {dict(cat_all)}', fh)
        log(f'   chooser calls per interior line start: median {np.median(calls_int):.0f}, mean {np.mean(calls_int):.2f},'
            f' share > 1 call {np.mean(np.array(calls_int) > 1):.3f}, share > 100 calls {np.mean(np.array(calls_int) > 100):.3f}', fh)
        if aligned:
            log(f'   aligned interior starts whose first glyph unit equals the line above\'s: {diag} of {aligned} '
                f'({diag / aligned:.3f})', fh)
        log(f'   unreadable interior starts per member: {sorted(Counter(unread).items())}', fh)
        for tag in ('N', 'N_B4'):
            h = [x for x in hy if x[0] == tag]
            if h:
                w = max(h, key=lambda x: x[6])
                log(f'   {tag}: exact-count paragraphs {len(h)} over {len(SEEDS)} members; worst: seed {w[1]}, {w[2]} lines,'
                    f' {w[3]} glyphs, same-start pairs {w[4]}, DP states {w[5]}, {w[6]:.1f} s; DP states max '
                    f'{max(x[5] for x in h)}; total exact time {sum(x[6] for x in h):.1f} s', fh)
            else:
                log(f'   {tag}: no paragraph needed the exact count', fh)
    log(f'runtime {time.time() - t0:.0f} s', fh)
    fh.close()


if __name__ == '__main__':
    main()
