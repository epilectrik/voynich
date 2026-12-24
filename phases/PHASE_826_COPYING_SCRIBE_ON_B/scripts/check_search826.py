"""PHASE_826: q1_826.search equals his EvolutionarySearch.run (herbal A, his own loss, 3 generations of 32 sets x 2 texts),
and a search stopped after a checkpoint ends at the same place. usage: PYTHONHASHSEED=0 python check_search826.py"""
import hashlib
import json
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import markelov_fast as mf  # noqa: E402
import q1_826 as q  # noqa: E402
import stage0_826 as s0  # noqa: E402

if __name__ == '__main__':
    s0.idle()
    S, fit = q.S, s0.fit_module()
    H = q.h.g.herbal_material()
    ex = S.Transcription.words_of(H['exemplar'])
    target, err = S.Metrics.jackknife(H['train'], random.Random(S.STATISTICS_SEED))
    scale = {k: max(err[k], 0.03 * abs(target[k]), 0.01) for k in target}
    stab = S.Metrics.calculate_spreads_between_bifolia(H['train'])
    rg, df = q.ranges_default(fit, 8)
    E = fit.EvolutionarySearch
    E.RUNS_PER_CANDIDATE, E.WORKERS = 2, 2
    his, his_loss = E.run(dict(layout=H['train'], exemplar=ex, edit=None, target=target, scale=scale, stability=stab,
                               ranges=rg, default=df), 'his', 11, 3)
    F = mf.Fast(S, ex, H['train'])
    fn = lambda p, sd: F.loss(p, sd, target, scale, stab)  # noqa: E731
    mine, losses, _ = q.search(fn, rg, df, 11, 3, runs=2)
    with tempfile.TemporaryDirectory() as d:
        c = Path(d) / 'c.json'

        class Stop(Exception):
            pass
        n = [0]

        def broken(p, sd):
            n[0] += 1
            if n[0] > 2 * q.POP + 5:
                raise Stop
            return fn(p, sd)
        try:
            q.search(broken, rg, df, 11, 3, runs=2, ckpt=c, meta=1)
        except Stop:
            pass
        again = q.search(fn, rg, df, 11, 3, runs=2, ckpt=c, meta=1)
    out = dict(survivors_equal=mine == his, loss_his=his_loss, loss_mine=losses[0],
               resumed_equal=again[0] == mine and again[1] == losses)
    out['sha256'] = {f: hashlib.sha256((Path(__file__).resolve().parent / f).read_bytes()).hexdigest()
                     for f in ('markelov_fast.py', 'q1_826.py')}
    out['pass'] = out['survivors_equal'] and out['resumed_equal'] and abs(his_loss - losses[0]) < 1e-9 * his_loss
    print(json.dumps(out))
    (q.h.PH / 'results' / 'check_search826.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
