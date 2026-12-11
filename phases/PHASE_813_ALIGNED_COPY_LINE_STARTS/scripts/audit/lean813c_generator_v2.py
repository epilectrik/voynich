#!/usr/bin/env python3
"""Lean-expert confirmation pass, PHASE_813: generator-side checks of the v2 driver on seeds 1-8 (outside the run's
range). Composition only: no G2, ASYM, G2L2, X_* or SAME_RATIO is computed on any member, and no null is drawn.

usage: python lean813c_generator_v2.py WORK_DIR
  WORK_DIR  scratch folder (classes, run folders); nothing is written under external/ or the phase except the log

K1  one-offer invariant, read from the driver's own records ("src", "calls"):
      every A line took exactly 1 chooser call; no paragraph-initial line is A;
      at p 1.00 every line that is not paragraph-initial is A (1 call) or I/F with >= 2 calls (the first call was the
      aligned offer and it was rejected)
K2  per-seed reset: seed 5 run alone in a fresh JVM equals seed 5 run after seeds 1-4 in one JVM
K3  realised sources and the share of A starts that keep the first glyph unit above, on interior lines (lines the
    statistics see) and on all lines that are not paragraph-initial (the population of source_shares / section 2)
K4  readable adjacent interior pairs, off-diagonal pairs (raw glyphs) and off-diagonal pairs in each member's own FK
    coding (composition; the counts G2_FK / ASYM_FK are divided by)
Output: results/audit/lean813c_generator_v2_log.txt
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
sys.path.insert(0, str(HERE))
import lsq813 as T  # noqa: E402
from lean813_generator_checks import interior_flags, first_unit  # noqa: E402

S, Q = T.S, T.Q
OUT = HERE.parents[1] / 'results' / 'audit' / 'lean813c_generator_v2_log.txt'
SEEDS = list(range(1, 9))
ENS = ('ts_page', 'ts_align25', 'ts_align50', 'ts_align100')


def log(msg, fh):
    print(msg, flush=True)
    fh.write(msg + '\n')
    fh.flush()


def compile_v2(work):
    cls = work / 'classes'
    cls.mkdir(parents=True, exist_ok=True)
    lst = work / 'sources.txt'
    lst.write_text('\n'.join(str(p) for p in T.java_sources()) + '\n', encoding='utf-8')
    r = subprocess.run([str(T.JDK_BIN / 'javac'), '-nowarn', '-encoding', 'UTF-8', '-d', str(cls), f'@{lst}'],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return cls


def run_java(cls, name, sk, work, seeds, tag):
    chooser, p = T.SPEC[name]
    rd = work / f'run_{name}_{tag}'
    rd.mkdir(parents=True, exist_ok=True)
    (rd / 'conf.properties').write_text(T.conf_text(chooser), encoding='utf-8')
    (rd / 'layout.txt').write_text('\n'.join(T.layout_rows(sk)) + '\n', encoding='utf-8')
    (rd / 'seeds.txt').write_text('\n'.join(map(str, seeds)) + '\n', encoding='utf-8')
    out = rd / 'out.jsonl'
    r = subprocess.run([str(T.JDK_BIN / 'java'), '-Xmx1g', '-cp', str(cls), 'de.voynich.text.SkeletonDriver',
                        'layout.txt', str(out), str(p), 'seeds.txt'], cwd=rd, capture_output=True, text=True,
                       creationflags=0x00000040)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    return [json.loads(x) for x in open(out, encoding='utf-8') if x.strip()]


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    work = Path(sys.argv[1])
    work.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fh = open(OUT, 'w', encoding='utf-8')
    t0 = time.time()
    sk = S.skeleton()
    merged = S.merged_flags(sk)
    inter = interior_flags(sk, merged)
    rows = T.layout_rows(sk)
    pi = np.array([r.split()[1] == '1' for r in rows])
    cls = compile_v2(work)
    pB = S.paragraphs(sk, sk['lines'], merged)
    dB, _, _ = S.build(pB)
    TB = Q.tables([s[None, :] for s in dB['seqs']], S.recode(dB))[0]
    log(f'B: readable interior pairs {int(TB.sum())}, off-diagonal FK {int(TB.sum() - np.trace(TB))}, '
        f'interior lines {int(inter.sum())}, non-paragraph-initial lines {int((~pi).sum())}', fh)
    for name in ENS:
        p = T.SPEC[name][1]
        gen = run_java(cls, name, sk, work, SEEDS, 'all')
        errs = sum('error' in g for g in gen)
        viol = Counter()
        cnt_all, cnt_int = Counter(), Counter()
        keep_all, keep_int, offd, offfk, pairs = [0, 0], [0, 0], [], [], []
        for g in gen:
            if 'error' in g:
                continue
            src, calls, lines = g['src'], g['calls'], g['lines']
            assert len(src) == len(lines) == len(calls) == len(sk['lines'])
            for i, c in enumerate(src):
                if c not in 'AIF':
                    viol['bad source char'] += 1
                if pi[i]:
                    if c == 'A':
                        viol['A on a paragraph-initial line'] += 1
                    continue
                if c == 'A' and calls[i] != 1:
                    viol['A with more than 1 call'] += 1
                if p == 100 and c != 'A' and calls[i] < 2:
                    viol['p 1.00: non-A line with 1 call'] += 1
                ga, gb = first_unit(lines[i - 1][0]), first_unit(lines[i][0])
                cnt_all[c] += 1
                if c == 'A':
                    keep_all[0] += (ga is not None and ga == gb)
                    keep_all[1] += 1
                if inter[i]:
                    cnt_int[c] += 1
                    if c == 'A':
                        keep_int[0] += (ga is not None and ga == gb)
                        keep_int[1] += 1
            paras = S.paragraphs(sk, T.place_member(sk, lines, name), merged)
            d, _, _ = S.build(paras)
            seqs = d['seqs']
            T0 = Q.tables([s[None, :] for s in seqs], S.recode(d))[0]
            same = int(sum(Q.same_adj(s) for s in seqs))
            pr = int(T0.sum())
            pairs.append(pr)
            offd.append(pr - same)
            offfk.append(int(T0.sum() - np.trace(T0)))
        ta, ti = sum(cnt_all.values()), sum(cnt_int.values())
        log(f'== {name} (p {p / 100:.2f}): generator errors {errs}; one-offer violations {dict(viol) or "none"}', fh)
        log(f'   all non-paragraph-initial lines: A {cnt_all["A"] / ta:.3f}, I {cnt_all["I"] / ta:.3f}, '
            f'F {cnt_all["F"] / ta:.4f}; A keeping the first glyph above {keep_all[0]} of {keep_all[1]} '
            f'({keep_all[0] / keep_all[1] if keep_all[1] else float("nan"):.3f})', fh)
        log(f'   interior lines only:          A {cnt_int["A"] / ti:.3f}, I {cnt_int["I"] / ti:.3f}, '
            f'F {cnt_int["F"] / ti:.4f}; A keeping the first glyph above {keep_int[0]} of {keep_int[1]} '
            f'({keep_int[0] / keep_int[1] if keep_int[1] else float("nan"):.3f})', fh)
        log(f'   readable interior pairs {sorted(pairs)}; off-diagonal (raw) {sorted(offd)}; off-diagonal FK '
            f'{sorted(offfk)} (B {int(TB.sum() - np.trace(TB))})', fh)
        if name == 'ts_align100':
            alone = run_java(cls, name, sk, work, [5], 'alone')
            same5 = alone[0].get('lines') == gen[4].get('lines') and alone[0].get('src') == gen[4].get('src')
            log(f'   K2 per-seed reset: seed 5 alone in a fresh JVM equals seed 5 after seeds 1-4: {same5}', fh)
    log(f'runtime {time.time() - t0:.0f} s', fh)
    fh.close()


if __name__ == '__main__':
    main()
