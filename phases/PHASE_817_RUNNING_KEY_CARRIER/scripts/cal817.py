#!/usr/bin/env python3
"""PHASE_817 calibration (controls only; Currier B is never scored). Roles: design and cert (disjoint plaintext ranges,
fresh seeds). Statistic and null: rk817 (arms UP, UF). Controls: gen817 (running-key carriers, the lag copier, Timm's
own generator) and PHASE_816's NEG / CROSS generators.

Expected outcomes (written before the first design run; v2 after the lean-expert design audit D1-D17):
  POS  class / random letter carriers: PRESENT on UP for paragraph restarts with P in 5-40 (weaker at P 5 and 40, where
       pairs are few or the neighbour contrast is shared); on UF for page / global restarts, P up to 120; UF weaker than
       UP for paragraph restarts (cross-paragraph pairs are noise). table carriers: stronger (h 1, 8), weaker at h 32.
       lambda: power falls about as lambda^2 (detected at 0.4-0.5, missed near 0.2); boundary noise eta 0.04 (about the
       H-F disagreement) weakens strongly; eps 0.2-0.3 mostly missed. Page / global restarts at P <= 40 are detected on UP
       too (within-paragraph gaps do not depend on the restart). balanced: not detected.
       No-message keys (iid letters, lag copier at k 24, constant-length records at k 12): PRESENT (a running-count
       dependence without a message).
  CROSS place-keyed carriers, K1 / K2 ciphers, codebook, Naibbe, PHASE_815's cipher: not PRESENT.
  NEG  habit chains, M1, Timm port, position chains, registers, MIN-D and its plants, shuffled cipher, KIL scrambles,
       texts, Timm's own generator, the length chain and the paragraph register by length (design audit D7): not PRESENT;
       p roughly uniform (slightly hot, rk817 code checks).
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
STRATA_FILE = OUT / 'size817.json'            # S0 / strata choice (size817.py), read by every run
BLIKE = 10                                     # draws per B-like NEG family in each role (design audit D4)
L_DESIGN = [('NT_la', 150_000), ('LAT_mesue', 200_000), ('ITA_dante', 21_610), ('LAT_sismel', 65_000)]
L_CERT = [('NT_la', 160_000), ('LAT_mesue', 230_000), ('LAT_rupescissa', 25_000), ('LAT_sismel', 75_000),
          ('NT_de', 0), ('NT_en', 0), ('TUR_nt', 0), ('NT_es', 0), ('NT_it', 0)]
W_CROSS = {'design': [('NT_la', 0), ('LAT_mesue', 0)], 'cert': [('NT_la', 2), ('LAT_mesue', 2)]}
P_UP = {'design': (5, 8, 12, 24, 40), 'cert': (6, 10, 16, 24, 32)}
P_UF = {'design': (24, 60, 96), 'cert': (48, 80, 120)}
P_CONF = {'design': 12, 'cert': 16}            # page / global restarts at a P inside UP's range (restart x arm, D7 f)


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
        kw.setdefault('eta', 0.0)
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
        for rs in ('folio', 'global'):
            add(kind='POS', unit='rk', pt=pt, seg=off, P=P_CONF[role], restart=rs)
        add(kind='POS', unit='rk', pt=pt, seg=off, P=24, balance='balanced')
        for eps in (0.02, 0.05, 0.1, 0.2, 0.3):
            add(kind='POS', unit='rk', pt=pt, seg=off, P=24, eps=eps)
        for P, rs in ((24, 'paragraph'), (80, 'folio')):
            for eta in (0.01, 0.02, 0.04):
                add(kind='POS', unit='rk', pt=pt, seg=off, P=P, restart=rs, eta=eta)
            for lam in (0.2, 0.3, 0.4, 0.5):
                for eta in (0.0, 0.02, 0.04):
                    add(kind='POS', unit='rk', pt=pt, seg=off, P=P, restart=rs, lam=lam, eta=eta)
    for h in (1, 8, 32):
        for P in (12, 24):
            add(kind='POS', unit='rk', pt=Lt[1][0], seg=Lt[1][1], P=P, form='table', h=h)
    add(kind='POS', unit='rk', pt=Lt[0][0], seg=Lt[0][1], P=60, form='table', h=8, restart='folio')
    # POS without a message (expected PRESENT)
    for j in range(2):
        add(kind='POSNM', unit='rk_iid', pt=Lt[j][0], seg=Lt[j][1], P=24)
        add(kind='POSNM', unit='lagcopy', pt=None, seg=j, P=24)
        add(kind='POSNM', unit='record', pt=None, seg=j, P=12)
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
            for j in range(BLIKE if (key, order) == ('KBL', 2) else 2):
                add(kind='NEG', unit=f'poschain{order}', key=key, pt=None, seg=j)
        for j in range(BLIKE if key == 'KBL' else 2):
            add(kind='NEG', unit='register', key=key, pt=None, seg=j)
    for var in ('R2L', 'R2L+H', 'R2Lmemo', 'R2Lw'):
        for j in range(BLIKE if var == 'R2L' else 2):
            add(kind='NEG', unit='mind', key=var, pt=None, seg=j)
    for fam in ('lenchain', 'parreglen'):
        for j in range(BLIKE):
            add(kind='NEG', unit=fam, pt=None, seg=j)
    for plant, lams in (('P7', (0.15, 0.5)), ('P11', (0.2, 0.5)), ('P1', (2.0, 4.0)), ('P2', (70.0, 20.0)),
                        ('P10', (0.35, 0.5))):
        for lam in lams:
            for j in range(2):
                add(kind='NEG', unit='mind', key='R2L', pt=None, seg=j, plant=plant, mlam=lam)
    for fit in ('A/P-REC', 'A/P-NH'):
        for j in range(2):
            add(kind='NEG', unit='cipher815_shuffled', pt=fit, seg=j)
    for level in ('section_type', 'folio', 'folio_len'):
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
                               h=sp['h'], lam=sp['lam'], eps=sp['eps'], eta=sp['eta'])
    elif u == 'lagcopy':
        lines = GE.lag_copier(sk, seed, k=sp['P'], rho=0.1)
    elif u == 'record':
        lines = GE.record_posnm(sk, seed, k=sp['P'])
    elif u == 'lenchain':
        lines = GE.length_chain(sk, seed)
    elif u == 'parreglen':
        lines = GE.par_register_len(sk, seed)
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
        lines, info['movable'] = GE.scramble817(sk, seed, sp['key'])
    elif u == 'timm813':
        lines, groups, info['member_seed'] = GE.timm813(sp['pt'], sp['seg'])
    else:
        gens = {'habit3': G.HR.habit3_lines, 'habit3b': G.HR2.habit3b_lines, 'habit2': G.HR.habit2_lines,
                'habit': G.HR.habit_lines}
        lines = G.section_fitted(gens[u[:-4]], sk, seed) if u.endswith('_sec') else gens[u](sk, seed)
    assert lines != sk['lines'], 'refusing to score B'
    return lines, groups, info


def spec_name(sp):
    return '|'.join(str(sp.get(k)) for k in ('kind', 'unit', 'pt', 'seg', 'P', 'form', 'balance', 'restart', 'h',
                                             'lam', 'eps', 'eta', 'key', 'plant', 'mlam'))


def run_one(sp):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[v] = '1'
    import rk817 as RK
    t0 = time.time()
    try:
        strata = json.loads(STRATA_FILE.read_text(encoding='utf-8'))['strata']
        lines, groups, info = make_lines(sp)
        res = RK.score(RK.build(lines, groups), R=R_ROLE[sp['role']], seed=sp['seed'] + 5, strata=strata)
        info['types'] = len({w for ln in lines for w in ln if w is not None})
        status = 'ok'
    except Exception as ex:                                       # noqa: BLE001
        res, info, status = None, {}, f'error: {ex!r}'
    name = spec_name(sp)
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
    sz = json.loads(STRATA_FILE.read_text(encoding='utf-8'))
    if not sz.get('strata'):
        raise SystemExit('S0 chose no strata (size817.json): the design stops for a redesign')
    if role == 'cert':
        assert (OUT / 'design817_tables.json').exists(), 'certification follows the design role and its tables'
    OUT.mkdir(parents=True, exist_ok=True)
    final, part = OUT / f'cal817_{role}.json', OUT / f'cal817_{role}.partial.json'
    if final.exists():
        raise SystemExit(f'{final.name} exists: the {role} role is complete (move it aside to rerun)')
    import hashlib
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    t0 = time.time()
    S = specs(role)
    names = [spec_name(sp) for sp in S]
    assert len(set(names)) == len(S), 'two controls share a name'
    ranges = assert_disjoint()
    import gen816  # noqa: F401  (so provenance covers the generator modules)
    import gen817  # noqa: F401
    import rk817  # noqa: F401
    prov = provenance()
    guard = {'sha256': prov['sha256'], 'strata': sz['strata'], 'tau_T': sz['tau_T'], 'R': R_ROLE[role],
             'specs_sha256': hashlib.sha256(json.dumps(S, sort_keys=True).encode()).hexdigest()}
    rows, note = {}, None
    if part.exists():
        pj = json.loads(part.read_text(encoding='utf-8'))
        if pj.get('guard') == guard:
            rows = {k: v for k, v in pj['rows'].items() if k in set(names) and v.get('status') == 'ok'}
            note = f'resumed: {len(rows)} of {len(S)} controls carried from {part.name} (identical guard)'
        else:
            note = f'{part.name} has another guard (inputs, strata, R or specs changed): starting afresh'
    resumed = bool(rows)
    fh = open(OUT / f'cal817_{role}_log.txt', 'a' if resumed else 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()

    def atomic(path, obj, **kw):
        tmp = path.with_name(path.name + '.tmp')
        tmp.write_text(json.dumps(obj, default=float, **kw), encoding='utf-8')
        os.replace(tmp, path)
    pv = OUT / f'cal817_{role}_provenance.json'
    pj = json.loads(pv.read_text(encoding='utf-8')) if resumed and pv.exists() else {}
    pj.update({'provenance': prov, 'ranges': ranges, 'guard': guard})
    pj.setdefault('starts', []).append({'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'carried': len(rows)})
    atomic(pv, pj, indent=1)
    if note:
        log(note)
    log(f'{role}: {len(S)} runs, R {R_ROLE[role]}, strata {sz["strata"]}, tau_T {sz["tau_T"]}; HEAD '
        f'{prov["git_head"]}; dirty inputs {prov["dirty_inputs"]}')
    todo = [sp for sp, nm in zip(S, names) if nm not in rows]
    with mp.Pool(WORKERS, maxtasksperchild=10) as pool:
        for name, r in pool.imap_unordered(run_one, todo):
            if r['status'] != 'ok':
                log(f'{name}: {r["status"]}')
                raise SystemExit('a control failed: fatal (PHASE_816 audit rule)')
            rows[name] = r
            log(f'{name}: ' + '; '.join(f'{a} T {v["T"]:+.2f} p {v["p"]:.4f} P^ {v["P_hat"]} o/e {v["oe_at_P_hat"]:.2f} '
                                        f'pairs {v["pairs"]}' for a, v in r['res'].items())
                + f' | types {r["types"]} | {r["runtime_s"]:.0f} s')
            atomic(part, {'guard': guard, 'rows': rows})
    assert set(rows) == set(names), 'controls missing at the end of the run'
    log(f'runtime {time.time() - t0:.0f} s (this start); errors {sum(r["status"] != "ok" for r in rows.values())}')
    atomic(final, rows, indent=1)
    part.unlink()


if __name__ == '__main__':
    main()
