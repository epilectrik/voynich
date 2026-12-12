#!/usr/bin/env python3
"""PHASE_815 structural tests (no held-out statistic is computed on any model output).

T1  every option of every chunk decodes to that chunk with the published decryptor (share reported; the published
    tables have 105 bigram strings with two parses, so a few options are ambiguous)
T2  no null decodes to any letter
T3  with no steering (lambda 0, nu 0) the encoder's use of each option matches the card weights (chi-square check on
    one member's bigram first-table use is replaced by a direct check: chosen-option frequencies vs base weights)
T4  the slots' zones and adjacency equal PHASE_757's panel Corpus (zone, segment) on B
T5  encode keeps every blocker in place and fills every certain slot
T6  the convention ratio matrices are finite and positive; an unseen unit has ratio 1
Writes results/audit/test815_log.txt.
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lsq815 as L  # noqa: E402

OUT = HERE.parents[1] / 'results' / 'audit' / 'test815_log.txt'


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    log = []

    def p(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.append(s)
    cip = L.Cipher()
    d, maps = L.load_decrypter()

    def dec(tok):
        r = d.decrypt_naibbe_token(tok, *maps, basic=True)
        if r.startswith('('):
            r = r[1:-1].split('|')[0]
        return r.replace('*', '').replace(' ', '').replace('[?]', '')
    # T1
    n = ok = 0
    bad = []
    for ch, opts in list(cip.uni.items()) + list(cip.bi.items()):
        for w in opts:
            n += 1
            if dec(w) == ch:
                ok += 1
            elif len(bad) < 5:
                bad.append((ch, w, dec(w)))
    p(f'T1 options decoding to their chunk: {ok} of {n} ({ok / n:.4f}); examples of the rest: {bad}')
    # T2
    nd = [w for w in cip.null_set if dec(w)]
    p(f'T2 nulls that decode to letters: {len(nd)} of {len(cip.null_set)} {nd[:5]}')
    # T3
    sk = L.S.skeleton()
    sl = L.slots(sk)
    conv = L.Conventions(L.b_tables(sk))
    enc = L.Encoder(cip, conv, (0.0, 0.0, 0.0), 0.0)
    rng = np.random.default_rng([815, 950])
    counts = Counter()
    for _ in range(20000):
        w, _ = enc.choose('e', sl[1], None, None, rng)
        counts[w] += 1
    base = cip.uni['e']
    dev = max(abs(counts[w] / 20000 - base[w] / sum(base.values())) for w in base)
    p(f'T3 unsteered unigram "e": max |frequency - card weight| over its options = {dev:.4f} (20,000 draws)')
    # T4
    C = L.PS.Corpus(sk['lines'], sk['folio'])
    zones = np.array([s[2] for s in sl])
    adj = np.array([s[3] for s in sl])
    ok4 = bool(np.all(zones == C.zone)) and bool(np.all(adj[1:] == C.adj))
    p(f'T4 slot zones and adjacency equal the panel Corpus: {ok4}')
    # T5
    pt = L.H.plaintext('P-REC', cip.m)[0]
    lines, chunks, kind, under = L.encode(L.Encoder(cip, conv, (1.0, 1.0, 1.0, 2.0), 0.1, 'TOP3'), sk, sl, pt,
                                          np.random.default_rng(3), sr=0.03)
    ok5 = all((a is None) == (b is None) for x, y in zip(sk['lines'], lines) for a, b in zip(x, y)) and \
        all(len(x) == len(y) for x, y in zip(sk['lines'], lines))
    p(f'T5 blockers kept and every certain slot filled: {ok5}; nulls written {kind.count("N")}, joined slots '
      f'{kind.count("CC")} of {len(kind)}')
    # T7 null sets by the fixed rule; T8 any-parse recovery with nulls and space removal
    ns = cip.null_sets
    ok7 = len(ns['ALL']) == 66 and list(ns['TOP1']) == ['ch'] and sorted(ns['TOP3']) == ['ch', 'cph', 'cth']
    p(f'T7 null sets: ALL {len(ns["ALL"])}, TOP3 {sorted(ns["TOP3"])}, TOP1 {list(ns["TOP1"])}: {ok7}')
    ra = L.recovery_any((d, maps), under, chunks)
    ok8 = ra >= 0.999
    p(f'T8 any-parse recovery with three nulls at 0.10 and 3% space removal: {ra:.5f} ({ok8})')
    # T6
    ok6 = all(np.all(np.isfinite(M)) and np.all(M > 0) for M in (conv.J, conv.Zf, conv.Zl, conv.Ls)) and \
        conv.J[0, 0] == 1 and conv.Ls[0, 0] == 1
    p(f'T6 ratio matrices finite and positive, unseen units ratio 1: {ok6}')
    p('ALL PASS' if (ok / n > 0.98 and not nd and dev < 0.01 and ok4 and ok5 and ok6 and ok7 and ok8) else 'CHECK')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
