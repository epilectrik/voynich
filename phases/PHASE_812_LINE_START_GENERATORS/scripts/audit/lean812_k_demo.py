"""Design-audit check on Currier B only (exposed data): how G2 z and ASYM z move when the SAME start sequences are
coded with a finer inventory (each glyph split into two random variants per line: more categories, no new
dependence), with 5-15% of starts replaced by random rare letters (Timm-like edge mutations), and when K is fixed at
the top-10 glyphs + OTHER. Also: scrambled members under the fixed-K coding (null scale only)."""
import sys
import numpy as np
import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
sys.path.insert(0, r'C:/git/epilectrik/voynich/phases/PHASE_812_LINE_START_GENERATORS/scripts')
import lsq812 as S
Q = S.Q

NN = 400
sk = S.skeleton()
merged = S.merged_flags(sk)
pB = S.paragraphs(sk, sk['lines'], merged)
d0 = Q.interior_corpus(pB, 'B')
seqs0, names0 = d0['seqs'], d0['names']


def ev(seqs, names, seed, topk=None):
    d = Q.finish(seqs, names)
    if topk is not None:
        lab = np.concatenate(seqs)
        cnt = np.bincount(lab[lab >= 0], minlength=len(names))
        keep = list(np.argsort(-cnt, kind='stable')[:topk])
        d['tcode'] = {int(g): i for i, g in enumerate(keep)}
        d['other'] = len(keep)
        d['K'] = len(keep) + 1
    e = Q.evaluate(seqs, d, np.random.default_rng(seed), nnull=NN)
    pairs = e['pairs']
    return d['K'], {k: (e[k]['z'], e[k]['obs'] - e[k]['null_mean'], e[k]['null_sd']) for k in ('G2', 'ASYM')}, pairs


def show(tag, K, r, pairs):
    print(f"{tag:<44s} K {K:2d} | G2 z {r['G2'][0]:+5.2f} excess {r['G2'][1]:6.1f} sd {r['G2'][2]:5.2f} | ASYM z "
          f"{r['ASYM'][0]:+5.2f} excess {r['ASYM'][1]:5.1f} sd {r['ASYM'][2]:5.2f} | pairs {pairs}", flush=True)


show('B as coded (>=15 rule)', *ev(seqs0, names0, 1))
show('B, fixed top-10 + OTHER', *ev(seqs0, names0, 1, topk=10))
rng = np.random.default_rng(5)
for rep in range(2):
    # split every glyph into two variants at random per line
    names = dict(names0)
    n0 = len(names0)
    for g in range(n0):
        names[n0 + g] = names0[g] + "'"
    seqs = [np.where((s >= 0) & (rng.random(len(s)) < 0.5), s + n0, s) for s in seqs0]
    show(f'B, every glyph split in two (rep {rep})', *ev(seqs, names, 10 + rep))
    show(f'   same, fixed top-10 + OTHER', *ev(seqs, names, 10 + rep, topk=10))
for frac in (0.05, 0.15):
    names = dict(names0)
    n0 = len(names0)
    extra = [chr(c) for c in range(ord('A'), ord('A') + 8)]
    for i, x in enumerate(extra):
        names[n0 + i] = x
    seqs = []
    for s in seqs0:
        t = s.copy()
        hit = (t >= 0) & (rng.random(len(t)) < frac)
        t[hit] = n0 + rng.integers(0, len(extra), hit.sum())
        seqs.append(t)
    show(f'B, {int(frac*100)}% starts -> 8 random letters', *ev(seqs, names, 20))
    show(f'   same, fixed top-10 + OTHER', *ev(seqs, names, 20, topk=10))

# scrambled members, fixed top-10 coding: null sd only
rng = np.random.default_rng(99)
for name in ('timm', 'grille:' + S.K.GRILLE[1]):
    for j in range(2):
        lines = S.member_lines(sk, name, 55_000 + j)
        sc = S.K.scramble(S.paragraphs(sk, lines, merged), rng)
        d = Q.interior_corpus(sc, 'B')
        for topk in (None, 10):
            dd = Q.finish(d['seqs'], d['names'])
            if topk:
                lab = np.concatenate(d['seqs'])
                cnt = np.bincount(lab[lab >= 0], minlength=len(d['names']))
                keep = list(np.argsort(-cnt, kind='stable')[:topk])
                dd['tcode'] = {int(g): i for i, g in enumerate(keep)}
                dd['other'] = len(keep)
                dd['K'] = len(keep) + 1
            e = Q.evaluate(d['seqs'], dd, rng, nnull=300)
            print(f"SCRAMBLED {name[:30]:<30s} m{j} K {dd['K']:2d}: G2 null mean {e['G2']['null_mean']:6.1f} sd "
                  f"{e['G2']['null_sd']:5.2f} | ASYM null mean {e['ASYM']['null_mean']:5.1f} sd {e['ASYM']['null_sd']:5.2f}", flush=True)
