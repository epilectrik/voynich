"""Audit (addendum to audit_centring.py): stronger sign-level affinity. Same-ruler signs share a palette of 6 forms
used w.p. 0.8 with 0.5 edits; else pool. Raw vs block-centred omnibus on the same labels. Synthetic only.
Writes audit_centring_strong.txt beside this file."""
import sys
import time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit_centring as A  # noqa: E402
z = A.z


def work(job):
    chunk, n = job
    rng = np.random.default_rng([78516, chunk])
    G, des = A._G, A._G['design']
    out = []
    for _ in range(n):
        slots, pool, names = G['slots'], G['pool'], G['name_pool']
        use = [i for i, s in enumerate(slots) if s['readable']]
        forms = {i: pool[rng.integers(len(pool))] for i in use}
        pal = {r: [names[k] for k in rng.choice(len(names), 6, replace=False)] for r in set(A.RULER.values())}
        for i in use:
            if rng.random() < 0.8:
                forms[i] = z.d783.edits(pal[A.RULER[slots[i]['sign']]][rng.integers(6)], rng, 0.5)
        S = z.similarity([forms[i] for i in des.use])
        res = []
        for M in (S, A.centre(des, S)):
            r = z.omnibus(des, des.blocks(M), des.totals(M), rng, 2000)
            res.append((r['p_omnibus'], [t['p'] for t in r['tests']]))
        out.append(res)
    return out


if __name__ == '__main__':
    t0 = time.time()
    acc = []
    with Pool(8, initializer=A._init) as pool:
        for out in pool.imap_unordered(work, [(c, 10) for c in range(16)]):
            acc += out
    lines = [f'strong same-ruler affinity, n {len(acc)}, nperm 2000']
    for v, lab in ((0, 'raw'), (1, 'block-centred')):
        P = np.array([r[v][0] for r in acc]); T = np.array([r[v][1] for r in acc])
        lines.append(f'{lab:13s} omnibus p<0.01 {np.mean(P < 0.01):.3f}  p<0.05 {np.mean(P < 0.05):.3f}  mean p {P.mean():.3f}'
                     f'  | per-test p<0.01 ' + ' '.join(f'{x:.2f}' for x in (T < 0.01).mean(0)))
    lines.append(f'[{time.time() - t0:.0f}s]')
    (HERE / 'audit_centring_strong.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))
