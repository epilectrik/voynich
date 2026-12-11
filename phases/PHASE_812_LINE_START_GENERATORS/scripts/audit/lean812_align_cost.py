"""Confirmation-pass check (B-derived only; no generator run): cost and failure rate of the conditioned null sampler
when a corpus has a same-start EXCESS like the one aligned copying builds by construction (TimmAligned: a line start
copies the start above with probability w_above = 0.25, unmutated 0.55 of the time, plus mutated copies that keep the
first glyph). Plant ALIGN_p: each interior line after the first takes the first word of the line above with
probability p. Reports status (ok / retried / skipped), seconds and the same-start ratio."""
import sys
import time
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, r'C:/git/epilectrik/voynich/phases/PHASE_812_LINE_START_GENERATORS/scripts')
import lsq812 as S
import cal812 as C

_G = {}


def align(paras, rng, p):
    out = []
    for q in paras:
        ls = [list(ws) for ws in q['lines']]
        sl = C.interior_slice(q)
        if sl:
            for j in range(sl[0] + 1, sl[1]):
                if ls[j] and ls[j][0] and ls[j - 1] and ls[j - 1][0] and rng.random() < p:
                    ls[j][0] = ls[j - 1][0]
        out.append(dict(q, lines=ls))
    return out


def _init(pB):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    _G['pB'] = pB


def one(task):
    p, m = task
    ps = align(_G['pB'], np.random.default_rng([7812, int(p * 100), m]), p)
    t0 = time.time()
    r, status = S.measure_retry(ps, [7813, int(p * 100), m], 500)
    sr = r['meta']['SAME_RATIO'] if r else float('nan')
    return p, status.split(':')[0], time.time() - t0, sr


if __name__ == '__main__':
    sk = S.skeleton()
    pB = S.paragraphs(sk, sk['lines'], S.merged_flags(sk))
    d = S.Q.interior_corpus(pB, 'B')
    print('longest interiors', sorted(len(s) for s in d['seqs'])[-5:], flush=True)
    tasks = [(p, m) for p in (0.15, 0.25) for m in range(18)]
    res = {}
    with Pool(6, initializer=_init, initargs=(pB,)) as pool:
        for p, st, sec, sr in pool.imap_unordered(one, tasks):
            res.setdefault(p, []).append((st, sec, sr))
    for p, v in sorted(res.items()):
        sts = {}
        for st, _, _ in v:
            sts[st] = sts.get(st, 0) + 1
        print(f'ALIGN_{p}: status {sts}; seconds median {np.median([x[1] for x in v]):.1f} max {max(x[1] for x in v):.1f}; '
              f'SAME_RATIO median {np.nanmedian([x[2] for x in v]):.2f}', flush=True)
