# -*- coding: utf-8 -*-
"""PHASE_807 post hoc (not in the reading rule; written after the locked run).

The locked nulls move single lines. If te/pch/tch/lch or RARE tokens cluster by paragraph, one rich early paragraph
can look like an early concentration under a line-level null. Here the null instead permutes whole paragraphs inside
each folio. Each paragraph keeps its lines in order, and every line takes its new folio position li / (n - 1).
- P-ALL: all lines.
- P-BODY: body lines only. Paragraph first lines move with their paragraphs but are left out of the statistic.
Also: per-MIDDLE mean folio position of prep tokens in body lines, under both nulls (descriptive).
Outputs: results/post807.json, results/log_post807.txt.
"""
import os
for _v in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import sys, json, time
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hdr807 as H  # noqa: E402

R = 10000
SEED = 8071


def para_index(a):
    """Paragraph id (global), offset inside the paragraph, folio line counts and folio line offsets."""
    fid, hdr = a['fid'], a['hdr']
    N = len(fid)
    nf = int(fid.max()) + 1
    n_f = np.bincount(fid, minlength=nf)
    line_off = np.concatenate([[0], np.cumsum(n_f)[:-1]])
    assert np.all(np.diff(fid) >= 0)
    assert np.all(hdr[line_off]), 'every folio opens with a paragraph first line'
    pid = np.cumsum(hdr) - 1
    starts = np.flatnonzero(hdr)
    plen = np.diff(np.concatenate([starts, [N]]))
    pf = fid[starts]
    offset = np.arange(N) - starts[pid]
    return pid, offset, plen, pf, n_f, line_off


def positions(order_key, pid, offset, plen, pf, n_f, line_off, fid):
    order = np.lexsort((order_key, pf))           # paragraphs grouped by folio, in a new order inside each folio
    lens = plen[order]
    cum = np.cumsum(lens) - lens
    new_start = np.empty_like(cum)
    new_start[order] = cum - line_off[pf[order]]
    li = new_start[pid] + offset
    n = n_f[fid]
    return li / (n - 1), np.minimum((5 * li) // n, 4)


def main():
    t0 = time.time()
    H.idle()
    out, log = {'R': R, 'seed': SEED, 'arms': {}}, []
    for ai, arm in enumerate(H.ARMS):
        a = H.arrays(H.load(arm))
        pid, offset, plen, pf, n_f, line_off = para_index(a)
        fid = a['fid']
        P = len(plen)
        # identity order reproduces the real positions
        pos0, q0 = positions(np.arange(P, dtype=float), pid, offset, plen, pf, n_f, line_off, fid)
        assert np.allclose(pos0, a['pos']) and np.array_equal(q0, a['q'])
        rng = np.random.default_rng([SEED, ai])
        res = {}
        mids = H.PREP_MIDS
        for tag, m in (('P-ALL', np.ones(len(fid), bool)), ('P-BODY', ~a['hdr'])):
            obs, _ = H.stat_vec(a['pos'][m], a['q'][m], a['rare'][m], a['nmid'][m], a['pm'][m], a['pp'][m])
            obs_mid = {k: H.stat_vec(a['pos'][m], a['q'][m], a['rare'][m], a['nmid'][m], a[k][m], a['pp'][m])[0]
                       ['prep_mid'] for k in mids}
            nd = np.empty((R, len(H.STATS)))
            ndm = np.empty((R, len(mids)))
            for r in range(R):
                pos, q = positions(rng.random(P), pid, offset, plen, pf, n_f, line_off, fid)
                s, _ = H.stat_vec(pos[m], q[m], a['rare'][m], a['nmid'][m], a['pm'][m], a['pp'][m])
                nd[r] = [s[k] for k in H.STATS]
                w = pos[m]
                for j, k in enumerate(mids):
                    c = a[k][m]
                    ndm[r, j] = float((c * w).sum() / c.sum()) if c.sum() else 0.5
            rows = {}
            for j, st in enumerate(H.STATS):
                p = H.p_emp(obs[st], nd[:, j], H.SIDE[st])
                rows[st] = {'observed': obs[st], 'null_mean': float(nd[:, j].mean()),
                            'early': float(nd[:, j].mean() - obs[st]), 'p': p, 'label': H.label(p),
                            'mde80': H.mde80(nd[:, j], H.SIDE[st])}
            for j, k in enumerate(mids):
                p = H.p_emp(obs_mid[k], ndm[:, j], 'lower')
                rows['mid_' + k] = {'n': int(a[k][m].sum()), 'observed': obs_mid[k],
                                    'null_mean': float(ndm[:, j].mean()), 'early': float(ndm[:, j].mean() - obs_mid[k]),
                                    'p_lower': p}
            res[tag] = rows
            line = f"{arm} {tag} (paragraph-order null): " + ' | '.join(
                f"{st} {rows[st]['observed']:+.4f} (null {rows[st]['null_mean']:+.4f}, early {rows[st]['early']:+.4f}, "
                f"p {rows[st]['p']:.4f} {rows[st]['label']}, mde80 {rows[st]['mde80']:.4f})" for st in H.STATS) + \
                ' || by MIDDLE: ' + ', '.join(
                f"{k} n {rows['mid_' + k]['n']} obs {rows['mid_' + k]['observed']:.3f} null "
                f"{rows['mid_' + k]['null_mean']:.3f} p {rows['mid_' + k]['p_lower']:.4f}" for k in mids)
            log.append(line)
            print(line, flush=True)
        out['arms'][arm] = res
        out['arms'][arm]['n_paragraphs'] = int(P)
        H.write('post807.json', out)
    out['runtime_s'] = round(time.time() - t0, 1)
    log.append(f"runtime {out['runtime_s']}s")
    H.write('post807.json', out)
    (H.RES / 'log_post807.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
