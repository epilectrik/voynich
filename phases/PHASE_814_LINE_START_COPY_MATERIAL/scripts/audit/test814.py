#!/usr/bin/env python3
"""PHASE_814 structural tests (no statistic of B's real order is computed here).

T1  population: the scored interior lines are lsq812.build's (same paragraphs, same lengths; B: 82 interiors, 579
    lines).
T2  exchange null: every draw is a permutation inside the glyph classes (labels per slot unchanged); row 0 is the
    identity.
T3  plants: GLYPH, COPY_L, COPY_LT keep B's glyph sequence exactly and lsq812.build's start codes (so G2/ASYM = B's).
T4  kin_stats: on random toy blocks, the vectorised statistics equal a direct loop.
T5  composition (generator side and plants only): authors' copy-kin targets; link rates; copies per plant.
Writes results/audit/test814_log.txt.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lsq814 as L  # noqa: E402

OUT = HERE.parents[1] / 'results' / 'audit' / 'test814_log.txt'


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    log = []

    def p(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.append(s)
    sk = L.S.skeleton()
    merged = L.S.merged_flags(sk)
    pB = L.S.paragraphs(sk, sk['lines'], merged)

    # T1
    d = L.S.build(pB)[0]
    sps = L.scored_paragraphs(pB)
    ok1 = [len(sp['interior']) for sp in sps] == [len(s) for s in d['seqs']]
    p('T1 population: interiors', len(sps), 'lines', sum(len(sp['interior']) for sp in sps), 'match build:', ok1)

    # T2
    rng = np.random.default_rng([814, 900])
    bl = L.blocks(pB)
    ok2 = True
    for b in bl:
        P = L.exchange_draws(len(b['words']), b['classes'], 50, rng)
        lab = np.array(b['lab'], dtype=object)
        ok2 &= bool(np.all(P[0] == np.arange(len(b['words']))))
        ok2 &= all(sorted(r) == list(range(len(b['words']))) for r in P)
        ok2 &= bool(np.all(lab[P] == lab[None, :]))
    p('T2 exchange draws keep labels and are permutations:', ok2)

    # T3
    lex = L.lexicon(pB)
    rates = L.link_rates(L.b_cells())
    targets = L.author_kin_targets(sk, merged)
    g0 = L.glyph_sequence(pB)
    seq0 = [s.tolist() for s in d['seqs']]
    ok3 = ok7 = True
    copies = {}
    count, _, _ = L.copier_copy_count(sk, merged)
    b_off = int(sum(len(b['pairs'][(1, 'off')][0]) for b in L.blocks(pB)))
    for kind in L.PLANTS:
        for m in range(5):
            pp, nc = L.make_plant(pB, L.PLANT_SPECS[kind], np.random.default_rng([814, 901, L.PLANTS.index(kind), m]),
                                  lex, rates, targets, count / b_off)
            ok3 &= L.glyph_sequence(pp) == g0
            ok3 &= [s.tolist() for s in L.S.build(pp)[0]['seqs']] == seq0
            copies.setdefault(kind, []).append(nc)
            # T7: the BPOS base keeps every word except interior first words, which are permuted within glyph among the
            # interior lines of their paragraph (checked on NOCOPY, where no copy is added)
            if kind == 'NOCOPY':
                for sp0, sp1 in zip(L.scored_paragraphs(pB), L.scored_paragraphs(pp)):
                    inter = set(sp0['interior'])
                    for i, (w0, w1) in enumerate(zip(sp0['body'], sp1['body'])):
                        ok7 &= w0[1:] == w1[1:]
                        if i not in inter or not (w0 and L.scoreable(w0[0])):
                            ok7 &= w0[:1] == w1[:1]
                    for g in {L.u1(sp0['body'][i][0]) for i in inter if sp0['body'][i] and L.scoreable(sp0['body'][i][0])}:
                        a = sorted(sp0['body'][i][0] for i in inter if sp0['body'][i] and L.scoreable(sp0['body'][i][0])
                                   and L.u1(sp0['body'][i][0]) == g)
                        b = sorted(sp1['body'][i][0] for i in inter if sp1['body'][i] and L.scoreable(sp1['body'][i][0])
                                   and L.u1(sp1['body'][i][0]) == g)
                        ok7 &= a == b
    p('T3 plants keep B glyph sequence and start codes:', ok3, '; copies per plant (5 each):', copies)
    p('T7 BPOS base: only interior first words move, within glyph, among interior lines:', ok7)

    # T4
    rng = np.random.default_rng([814, 902])
    ok4 = True
    for trial in range(20):
        n = int(rng.integers(5, 12))
        lab = list(rng.choice(list('abc'), n))
        Kt = rng.random((n, n))
        Kt = (Kt + Kt.T) / 2
        np.fill_diagonal(Kt, 0)
        inter = list(range(1, n - 1))
        pairs = {(lag, kind): ([], []) for lag in (1, 2) for kind in ('off', 'diag')}
        for i in inter:
            for lag in (1, 2):
                if i + lag in inter:
                    kind = 'diag' if lab[i] == lab[i + lag] else 'off'
                    pairs[(lag, kind)][0].append(i)
                    pairs[(lag, kind)][1].append(i + lag)
        cls = {}
        for k, g in enumerate(lab):
            cls.setdefault(g, []).append(k)
        b = {'words': [str(i) for i in range(n)], 'lab': lab, 'K': Kt,
             'classes': [np.array(v) for v in cls.values() if len(v) > 1],
             'pairs': {k: (np.array(v[0], dtype=np.int64), np.array(v[1], dtype=np.int64)) for k, v in pairs.items()}}
        st, _ = L.kin_stats([b], 30, np.random.default_rng([814, 903, trial]))
        P = L.exchange_draws(n, b['classes'], 30, np.random.default_rng([814, 903, trial]))
        for r in (0, 7, 30):
            def m(lag, kinds):
                v = [Kt[P[r, a], P[r, c]] for kd in kinds for a, c in zip(*pairs[(lag, kd)])]
                return np.mean(v) if v else np.nan
            koff = m(1, ['off']) - m(2, ['off'])
            kall = m(1, ['off', 'diag']) - m(2, ['off', 'diag'])
            for name, v in (('KOFF', koff), ('KALL', kall), ('K1OFF', m(1, ['off'])), ('K1DIAG', m(1, ['diag']))):
                a = st[name][r]
                ok4 &= (np.isnan(a) and np.isnan(v)) or abs(a - v) < 1e-12
    p('T4 vectorised statistics equal the direct loop:', ok4)

    # T6 (added after a shadowed variable in blocks() broke pos=2 on the second paragraph)
    ok6 = True
    for pos in (0, -1):
        blp = L.blocks(pB, pos=pos)
        got = {k: int(sum(len(b['pairs'][k][0]) for b in blp)) for k in ((1, 'off'), (1, 'diag'), (2, 'off'), (2, 'diag'))}
        want = {k: 0 for k in got}
        for sp in L.scored_paragraphs(pB):
            body, inter = sp['body'], set(sp['interior'])
            ok_ = {i: L.scoreable(L.word_at(ws, pos)) for i, ws in enumerate(body)}
            for i in sp['interior']:
                for lag in (1, 2):
                    j = i + lag
                    if j in inter and ok_[i] and ok_[j]:
                        kd = 'diag' if L.u1(L.word_at(body[i], pos)) == L.u1(L.word_at(body[j], pos)) else 'off'
                        want[(lag, kd)] += 1
        ok6 &= got == want
        p(f'T6 blocks(pos={pos}) pair counts equal a direct enumeration:', got == want, got)

    # T5
    p('T5 link rates: expected copies per plant (sum of positive off-diagonal FK excess):',
      round(rates['expected_copies'], 2))
    p('   FK labels', rates['labels'])
    p('   authors\' copy-kin targets (ts_align100 timing members 5000-5039): n', len(targets),
      'mean %.3f median %.3f q10 %.3f q90 %.3f' % (targets.mean(), np.median(targets), np.quantile(targets, 0.1),
                                                   np.quantile(targets, 0.9)))
    cnt = {f'{lag}_{kd}': int(sum(len(b['pairs'][(lag, kd)][0]) for b in bl)) for lag in (1, 2) for kd in ('off', 'diag')}
    p('   scored population (counts only; no statistic of the real order is computed):', 'paragraphs', len(bl),
      'scoreable lines', sum(len(b['words']) for b in bl), 'exchangeable', sum(sum(len(c) for c in b['classes'])
                                                                             for b in bl), 'pairs', cnt)
    p("ALL PASS" if (ok1 and ok2 and ok3 and ok4 and ok6 and ok7) else "FAIL")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
