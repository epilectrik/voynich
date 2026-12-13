#!/usr/bin/env python3
"""PHASE_817 calibration (controls only; Currier B is never scored). Roles: design and cert (disjoint plaintext ranges,
fresh seeds). Statistic and null: rk817 (arms UP, UF). Controls: gen817 (running-key carriers, the lag copier, Timm's
own generator) and PHASE_816's NEG / CROSS generators.

Expected outcomes (written before the first design run):
  POS  class / random letter carriers: PRESENT on UP for paragraph restarts with P in 5-40 (weaker at P 5 and 40, where
       pairs are few or the neighbour contrast is shared); on UF for page / global restarts, P up to 120; UF weaker than
       UP for paragraph restarts (cross-paragraph pairs are noise). table carriers: stronger (h 1, 8), weaker at h 32.
       lambda 0.5: weaker; eps 0.1: mostly missed (the counter is misaligned after a slip). balanced: not detected.
       No-message keys (iid letters, lag copier at k 24): PRESENT (a running-count dependence without a message).
  CROSS place-keyed carriers, K1 / K2 ciphers, codebook, Naibbe, PHASE_815's cipher: not PRESENT.
  NEG  habit chains, M1, Timm port, position chains, registers, MIN-D and its plants, shuffled cipher, scrambles,
       texts, Timm's own generator: not PRESENT; p roughly uniform (slightly hot, rk817 code checks).
Writes results/cal817_<role>.json, _log.txt and _provenance.json. R = 2000 (design) / 4000 (cert).
"""
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1] / 'PHASE_816_POSITION_KEYED_CARRIER' / 'scripts'))
OUT = HERE.parent / 'results'
WORKERS = 4
R_ROLE = {'design': 2000, 'cert': 4000}
L_DESIGN = [('NT_la', 150_000), ('LAT_mesue', 200_000), ('ITA_dante', 21_610), ('LAT_sismel', 65_000)]
L_CERT = [('NT_la', 160_000), ('LAT_mesue', 230_000), ('LAT_rupescissa', 25_000), ('LAT_sismel', 75_000),
          ('NT_de', 0), ('NT_en', 0), ('TUR_nt', 0), ('NT_es', 0), ('NT_it', 0)]
W_CROSS = {'design': [('NT_la', 0), ('LAT_mesue', 0)], 'cert': [('NT_la', 2), ('LAT_mesue', 2)]}
P_UP = {'design': (5, 8, 12, 24, 40), 'cert': (6, 10, 16, 24, 32)}
P_UF = {'design': (24, 60, 96), 'cert': (48, 80, 120)}


def specs(role):
    S = []
    Lt = L_DESIGN if role == 'design' else L_CERT
    base = 817_000_000 if role == 'design' else 817_500_000

    def add(**kw):
        kw.setdefault('form', 'class')
        kw.setdefault('balance', 'random')
        kw.setdefault('restart', 'paragraph')
        kw.setdefault('h', 1)
        kw.setdefault('lam', 1.0)
        kw.setdefault('eps', 0.0)
        kw['seed'] = base + 1000 * len(S)
        kw['role'] = role
        S.append(kw)
    # POS: running-key letter carriers
    up_pts = Lt if role == 'design' else Lt[:6]
    for pt, off in up_pts:
        for P in P_UP[role]:
            add(kind='POS', unit='rk', pt=pt, seg=off, P=P)
    for pt, off in Lt[:2] if role == 'design' else Lt[:4]:
        for P in P_UF[role]:
            add(kind='POS', unit='rk', pt=pt, seg=off, P=P, restart='folio')
    for P in ((24, 96) if role == 'design' else (48, 120)):
        add(kind='POS', unit='rk', pt=Lt[0][0], seg=Lt[0][1], P=P, restart='global')
    for pt, off in Lt[:2]:
        add(kind='POS', unit='rk', pt=pt, seg=off, P=24, balance='balanced')
        for lam in (0.5, 0.75):
            add(kind='POS', unit='rk', pt=pt, seg=off, P=24, lam=lam)
        for eps in (0.02, 0.05, 0.1):
            add(kind='POS', unit='rk', pt=pt, seg=off, P=24, eps=eps)
    for h in (1, 8, 32):
        for P in (12, 24):
            add(kind='POS', unit='rk', pt=Lt[1][0], seg=Lt[1][1], P=P, form='table', h=h)
    add(kind='POS', unit='rk', pt=Lt[0][0], seg=Lt[0][1], P=60, form='table', h=8, restart='folio')
    # POS without a message (expected PRESENT)
    for j in range(2):
        add(kind='POSNM', unit='rk_iid', pt=Lt[j][0], seg=Lt[j][1], P=24)
        add(kind='POSNM', unit='lagcopy', pt=None, seg=j, P=24)
    # CROSS: message present, no running key
    for key in ('KI', 'KB', 'KZ'):
        for h in (1, 8):
            add(kind='CROSS', unit='place_letters', pt=Lt[0][0], seg=Lt[0][1], key=key, h=h)
    for key in ('KI', 'KB'):
        add(kind='CROSS', unit='place_words', pt=W_CROSS[role][0][0], seg=W_CROSS[role][0][1], key=key)
    for pt, seg in W_CROSS[role]:
        for fam in ('K1', 'K2', 'codebook'):
            add(kind='CROSS', unit=fam, pt=pt, seg=seg)
    for pid in ('P-REC', 'P-ITA'):
        add(kind='CROSS', unit='naibbe', pt=pid, seg=None)
    for j in range(2):
        add(kind='CROSS', unit='cipher815', pt='A/P-REC', seg=j)
        add(kind='CROSS', unit='cipher815J', pt='A/P-REC', seg=j)
    # NEG: no message
    n = 1 if role == 'design' else 2
    for fam, k in (('habit3', 4), ('habit3b', 4), ('habit3_sec', 2), ('habit2', 2), ('habit', 2), ('M1', 2),
                   ('timm', 2)):
        for j in range(k * n):
            add(kind='NEG', unit=fam, pt=None, seg=j)
    for key in ('KI', 'KB', 'KBL'):
        for order in (1, 2):
            for j in range(2):
                add(kind='NEG', unit=f'poschain{order}', key=key, pt=None, seg=j)
        for j in range(2):
            add(kind='NEG', unit='register', key=key, pt=None, seg=j)
    for var in ('R2L', 'R2L+H', 'R2Lmemo', 'R2Lw'):
        for j in range(2):
            add(kind='NEG', unit='mind', key=var, pt=None, seg=j)
    for plant, lams in (('P7', (0.15, 0.5)), ('P11', (0.2, 0.5)), ('P1', (2.0, 4.0)), ('P2', (70.0, 20.0)),
                        ('P10', (0.35, 0.5))):
        for lam in lams:
            for j in range(2):
                add(kind='NEG', unit='mind', key='R2L', pt=None, seg=j, plant=plant, mlam=lam)
    for fit in ('A/P-REC', 'A/P-NH'):
        for j in range(2):
            add(kind='NEG', unit='cipher815_shuffled', pt=fit, seg=j)
    for level in ('section_type', 'folio'):
        for j in range(3):
            add(kind='NEG', unit='scramble', key=level, pt=None, seg=j)
    for txt in ('aberdeen', 'brunschwig1500', 'gibberish', 'seraphinianus'):
        add(kind='NEG', unit='text', pt=txt, seg=None)
    m0 = 0 if role == 'design' else 5
    for ens in ('ts_page', 'ts_position', 'ts_align100'):
        for j in range(5):
            add(kind='NEG', unit='timm813', pt=ens, seg=m0 + j)
    return S


def make_lines(sp):
    """(lines, groups, info) of one control. Never B's own tokens in B's order."""
    import gen816 as GN
    import gen817 as GE
    G = GN.G
    sk = GN.b_skeleton()
    groups = GN.ef_groups(sk)
    info, kind, u, seed = {}, sp['kind'], sp['unit'], sp['seed']
    if kind in ('POS', 'POSNM') and u in ('rk', 'rk_iid'):
        st, end = GE.letters_for(sp['pt'], sk, sp['seg'])
        info['range'] = f'words {sp["seg"]}-{end}'
        if u == 'rk_iid':
            st = GE.iid_letters(st, seed + 3)
        lines = GE.running_key(st, sk, sp['P'], seed, form=sp['form'], balance=sp['balance'], restart=sp['restart'],
                               h=sp['h'], lam=sp['lam'], eps=sp['eps'])
    elif u == 'lagcopy':
        lines = GE.lag_copier(sk, seed, k=sp['P'], rho=0.1)
    elif u == 'place_letters':
        st, end = GE.letters_for(sp['pt'], sk, sp['seg'])
        info['range'] = f'words {sp["seg"]}-{end}'
        lines = GN.position_keyed(st, sk, sp['key'], seed, homophones=sp['h'])
    elif u == 'place_words':
        st = G.segment_stream(G.plaintext_words(sp['pt']), sk, sp['seg'])
        lines = GN.position_keyed(st, sk, sp['key'], seed, homophones=1)
    elif u in ('K1', 'K2', 'codebook'):
        words = G.plaintext_words(sp['pt'])
        stream = G.segment_stream(words, sk, sp['seg'])
        lines = G.bform_codebook(words, sk, seed, stream)[0] if u == 'codebook' else \
            GN.GK.keyed_cipher(stream, sk, int(u[1]), seed)
    elif u == 'naibbe':
        lines, _ = G.naibbe(sp['pt'], sk, seed)
    elif u in ('cipher815', 'cipher815J', 'cipher815_shuffled'):
        lines, groups = GN.cipher815(sp['pt'], seed, shuffled=u.endswith('shuffled'),
                                     steer='junction' if u == 'cipher815J' else 'full')
    elif u == 'text':
        import cal816 as C6
        lines, groups = C6.text_corpus(sp['pt'])
    elif u in ('M1', 'timm'):
        s7, groups = GN.sk775()
        lines = G.m1_lines(s7, seed) if u == 'M1' else G.timm_unseeded(s7, seed)
    elif u == 'mind':
        lines, groups = GN.mind(sp['key'], seed, sp.get('plant'), sp.get('mlam', 0.0))
    elif u.startswith('poschain'):
        lines = GN.poschain(sk, seed, key=sp['key'], order=int(u[-1]))
    elif u == 'register':
        lines = GN.line_register(sk, seed, key=sp['key'], stats={})
    elif u == 'scramble':
        lines = GN.place_scramble(sk, seed, level=sp['key'])
    elif u == 'timm813':
        lines, groups, info['member_seed'] = GE.timm813(sp['pt'], sp['seg'])
    else:
        gens = {'habit3': G.HR.habit3_lines, 'habit3b': G.HR2.habit3b_lines, 'habit2': G.HR.habit2_lines,
                'habit': G.HR.habit_lines}
        lines = G.section_fitted(gens[u[:-4]], sk, seed) if u.endswith('_sec') else gens[u](sk, seed)
    assert lines != sk['lines'], 'refusing to score B'
    return lines, groups, info


def run_one(sp):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[v] = '1'
    import rk817 as RK
    t0 = time.time()
    try:
        lines, groups, info = make_lines(sp)
        res = RK.score(RK.build(lines, groups), R=R_ROLE[sp['role']], seed=sp['seed'] + 5)
        info['types'] = len({w for ln in lines for w in ln if w is not None})
        status = 'ok'
    except Exception as ex:                                       # noqa: BLE001
        res, info, status = None, {}, f'error: {ex!r}'
    name = '|'.join(str(sp.get(k)) for k in ('kind', 'unit', 'pt', 'seg', 'P', 'form', 'balance', 'restart', 'h',
                                            'lam', 'eps', 'key', 'plant', 'mlam'))
    return name, {**sp, **info, 'status': status, 'res': res, 'runtime_s': time.time() - t0}


def letter_ranges(role):
    import gen816 as GN
    import gen817 as GE
    sk = GN.b_skeleton()
    out = set()
    for sp in specs(role):
        if sp['unit'] in ('rk', 'rk_iid', 'place_letters'):
            out.add((sp['pt'], sp['seg'], GE.letters_for(sp['pt'], sk, sp['seg'])[1]))
        elif sp['unit'] in ('place_words', 'K1', 'K2', 'codebook'):
            out.add((sp['pt'] + ':w', sp['seg'] * 21_610, (sp['seg'] + 1) * 21_610))
    return sorted(out)


def assert_disjoint():
    d, c = letter_ranges('design'), letter_ranges('cert')
    bad = [(x, y) for x in d for y in c if x[0] == y[0] and not (x[2] <= y[1] or y[2] <= x[1])]
    assert not bad, f'design and certification plaintext ranges overlap: {bad[:5]}'
    return {'design': d, 'cert': c}


def provenance():
    import hashlib
    import subprocess
    root = HERE.parents[2]
    ph = (root / 'phases').resolve()
    fs = {Path(m.__file__).resolve() for m in list(sys.modules.values())
          if getattr(m, '__file__', None) and str(Path(m.__file__).resolve()).startswith(str(ph))}
    fs |= {(root / 'scripts' / 'voynich.py').resolve()}
    rel = {str(f.relative_to(root.resolve())).replace('\\', '/'): f for f in fs}
    st = subprocess.run(['git', 'status', '--porcelain', '--'] + sorted(rel), cwd=root, capture_output=True,
                        text=True).stdout
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=root, capture_output=True, text=True).stdout.strip()
    return {'git_head': head, 'dirty_inputs': st.split('\n') if st.strip() else [],
            'sha256': {k: hashlib.sha256(f.read_bytes()).hexdigest() for k, f in sorted(rel.items())}}


def main():
    role = sys.argv[1] if len(sys.argv) > 1 else 'design'
    assert role in ('design', 'cert')
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / f'cal817_{role}_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    t0 = time.time()
    S = specs(role)
    ranges = assert_disjoint()
    import gen816  # noqa: F401  (so provenance covers the generator modules)
    import gen817  # noqa: F401
    import rk817  # noqa: F401
    prov = provenance()
    (OUT / f'cal817_{role}_provenance.json').write_text(json.dumps({'provenance': prov, 'ranges': ranges}, indent=1),
                                                        encoding='utf-8')
    log(f'{role}: {len(S)} runs, R {R_ROLE[role]}; HEAD {prov["git_head"]}; dirty inputs {prov["dirty_inputs"]}')
    rows = {}
    with mp.Pool(WORKERS, maxtasksperchild=10) as pool:
        for name, r in pool.imap_unordered(run_one, S):
            rows[name] = r
            if r['status'] != 'ok':
                log(f'{name}: {r["status"]}')
                raise SystemExit('a control failed: fatal (PHASE_816 audit rule)')
            log(f'{name}: ' + '; '.join(f'{a} T {v["T"]:+.2f} p {v["p"]:.4f} P^ {v["P_hat"]} o/e {v["oe_at_P_hat"]:.2f} '
                                        f'pairs {v["pairs"]}' for a, v in r['res'].items())
                + f' | types {r["types"]} | {r["runtime_s"]:.0f} s')
            (OUT / f'cal817_{role}.json').write_text(json.dumps(rows, indent=1, default=float), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s; errors {sum(r["status"] != "ok" for r in rows.values())}')
    (OUT / f'cal817_{role}.json').write_text(json.dumps(rows, indent=1, default=float), encoding='utf-8')


if __name__ == '__main__':
    main()
