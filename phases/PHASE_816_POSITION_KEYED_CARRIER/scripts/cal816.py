#!/usr/bin/env python3
"""PHASE_816 calibration (controls only; Currier B is never scored). Roles: design (thresholds) and cert
(certification on disjoint segments with fresh seeds, after thresholds816.json is written from the design).

Arms: KZ, KB, KBL (primary; banded slots after the design-consult A1 fallback: B's exact-slot effective movability is
0.22 / 0.24 (KI / KIL), below the pre-written ~0.30 trigger; bands 0.30 / 0.31); KI, KIL descriptive. Null EF-P_K.

Expected outcomes (written before the first design run of this version):
  POS   word carriers, h = 1, aligned tables: G positive on the arm matching the true key (KB arm for KI and KB
        carriers, KBL for KIL, KZ for KZ), growing with the plaintext's order index O; low-O texts (Mesue) missed.
        h = 2, 4 weaker; random-bijection tables about as strong as aligned (decoding is table-invariant); junction-steered
        homophones like h = 2. KZ carriers weak on every arm (most tokens share the medial table).
        Letter carriers: detected at h = 1-2 at most; G at or below 0 from h = 8 up (homophones fill the top ranks).
        Line-aligned pours weaker than free pours (P(u | place) differs from P(u)). Keyed habit streams (low O): missed.
  TWIN  within-folio twins: G near 0. Within-line twins: G may be positive (line clustering), ordered index near 0.
  CROSS K1/K2-keyed ciphers, plain word codes, Naibbe, PHASE_815's cipher in real order: G near 0 or negative.
  NEG   habit chains, M1, Timm, cross-fitted position chains (orders 1, 2), line-register plants, MIN-D (+P7 / +P11
        plants), PHASE_815's cipher with shuffled letters, place scrambles, real texts and gibberish with their own line
        breaks: G at or below about +0.003 on every arm (the R = 20 smoke run put MIN-D+P7 and the shuffled PHASE_815
        cipher near +0.002 to +0.003); their maximum per arm is NEG_K.
  SIZE  B-free null draws (an EF-P_K sample of a habit3 stream) scored on arm K: p_G roughly uniform.
Writes results/cal816_<role>.json and results/cal816_<role>_log.txt. R = 500 (design) / 2000 (cert).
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
OUT = HERE.parent / 'results'
WORKERS = 4
ARMS = ('KZ', 'KB', 'KBL')
DESC_ARMS = ('KI', 'KIL')
KEYS = ('K0',) + ARMS + DESC_ARMS
TARGET = {'KZ': ('KZ',), 'KB': ('KI', 'KB'), 'KBL': ('KIL',)}      # carriers each arm is built to detect
H_WORDS = (1, 2, 4)
H_LETTERS = (1, 2, 4, 8, 16, 32, 42)          # 32 / 42: B's per-place type count / 26 letters (KI / KZ, KB medians)
R_ROLE = {'design': 500, 'cert': 2000}

# word ranges (design consult C3): word carriers take segment k = words [k n, (k + 1) n), n = 21,610 certain slots;
# letter carriers take letters from a word offset (the range used is logged). Ranges are disjoint between roles.
# Dante is design-only (its line-aligned word pour uses 4,213 of its 4,757 verses; within the design role Dante supplies
# several unit types, declared); the Codicillus recipes (LAT_rec) are certification-only.
W_DESIGN = [('NT_la', 0), ('LAT_mesue', 0), ('LAT_sismel', 0), ('ITA_dante', 0), ('LAT_rupescissa', 0)]
W_CERT = [('NT_la', 2), ('LAT_mesue', 2), ('LAT_sismel', 2), ('LAT_rec', 0), ('NT_de', 0), ('NT_en', 1),
          ('TUR_nt', 0), ('NT_es', 1), ('NT_it', 1)]
L_DESIGN = [('NT_la', 150_000), ('LAT_mesue', 200_000), ('ITA_dante', 21_610), ('LAT_sismel', 65_000)]
L_CERT = [('NT_la', 160_000), ('LAT_mesue', 230_000), ('LAT_rupescissa', 25_000), ('LAT_sismel', 70_000)]
LINE_PT = {'design': ('P-ITA', 0), 'cert': ('P-REC', 0)}     # line-aligned pours: Dante verses / recipe lines


def specs(role):
    S = []
    W, Lt = (W_DESIGN, L_DESIGN) if role == 'design' else (W_CERT, L_CERT)
    base = 816_000_000 if role == 'design' else 816_500_000

    def add(**kw):
        kw.setdefault('h', 1)
        kw.setdefault('table', 'aligned')
        kw['seed'] = base + 1000 * len(S)
        kw['role'] = role
        S.append(kw)
    # POS: word carriers
    for pt, seg in W:
        for key in ('KZ', 'KI', 'KIL', 'KB'):
            for h in (H_WORDS if role == 'design' else (1, 2)):
                add(kind='POS', unit='words', key=key, pt=pt, seg=seg, h=h)
    for pt, seg in W[:3]:
        for key in ('KI', 'KB'):
            add(kind='POS', unit='words', key=key, pt=pt, seg=seg, table='random')
            add(kind='POS', unit='words', key=key, pt=pt, seg=seg, h=2, table='junction')
    # POS: letter carriers
    for pt, off in Lt:
        for key in ('KI', 'KB'):
            for h in H_LETTERS:
                add(kind='POS', unit='letters', key=key, pt=pt, seg=off, h=h)
    for pt, off in Lt[:2]:
        for key in ('KZ', 'KIL'):
            for h in (1, 8, 32):
                add(kind='POS', unit='letters', key=key, pt=pt, seg=off, h=h)
    # POS: line-aligned pours (design: Dante, words and letters; cert: recipe lines, letters -- the recipe text is too
    # short for a line-aligned word pour) and keyed habit streams (low O; lower scope)
    lpt, lfirst = LINE_PT[role]
    for key in ('KI', 'KB', 'KIL'):
        if role == 'design':
            add(kind='POS', unit='line_words', key=key, pt=lpt, seg=lfirst)
        add(kind='POS', unit='line_letters', key=key, pt=lpt, seg=lfirst)
    add(kind='POS', unit='line_letters', key='KI', pt=lpt, seg=lfirst, h=8)
    for key in ('KI', 'KB'):
        for j in range(2):
            add(kind='POS', unit='habit3', key=key, pt=None, seg=j)
    # TWIN: within-folio and within-line twins
    for pt, seg in W[:2]:
        for key in ('KI', 'KB', 'KIL'):
            add(kind='TWIN', unit='words', key=key, pt=pt, seg=seg)
            add(kind='LTWIN', unit='words', key=key, pt=pt, seg=seg)
    for key in ('KI', 'KB'):
        add(kind='TWIN', unit='letters', key=key, pt=Lt[0][0], seg=Lt[0][1])
        add(kind='LTWIN', unit='letters', key=key, pt=Lt[0][0], seg=Lt[0][1])
    # CROSS: message present, not place-keyed (and PHASE_815's zone-steered cipher in real order)
    for pt, seg in W[:2]:
        for fam in ('K1', 'K2', 'codebook'):
            add(kind='CROSS', unit=fam, key=None, pt=pt, seg=seg)
    for pid in ('P-REC', 'P-ITA'):
        add(kind='CROSS', unit='naibbe', key=None, pt=pid, seg=None)
    for j in range(2):
        add(kind='CROSS', unit='cipher815', key=None, pt='A/P-REC', seg=j)
    # NEG: no message
    n = 1 if role == 'design' else 2
    for fam, k in (('habit3', 4), ('habit3b', 4), ('habit3_sec', 2), ('habit2', 2), ('habit', 2), ('M1', 2),
                   ('timm', 2)):
        for j in range(k * n if role == 'cert' else k):
            add(kind='NEG', unit=fam, key=None, pt=None, seg=j)
    for key in ('KI', 'KB', 'KBL'):
        for order in (1, 2):
            for j in range(2):
                add(kind='NEG', unit=f'poschain{order}', key=key, pt=None, seg=j)
        for j in range(2):
            add(kind='NEG', unit='register', key=key, pt=None, seg=j)
    for var in ('R2L', 'R2L+H', 'R2Lmemo', 'R2Lw'):
        for j in range(2):
            add(kind='NEG', unit='mind', key=var, pt=None, seg=j)
    for plant, lams in (('P7', (0.15, 0.5)), ('P11', (0.2, 0.5))):
        for lam in lams:
            for j in range(2):
                add(kind='NEG', unit='mind', key='R2L', pt=None, seg=j, plant=plant, lam=lam)
    for fit in ('A/P-REC', 'A/P-NH'):
        for j in range(2):
            add(kind='NEG', unit='cipher815_shuffled', key=None, pt=fit, seg=j)
    for level in ('section_type', 'folio'):
        for j in range(3):
            add(kind='NEG', unit='scramble', key=level, pt=None, seg=j)
    if role == 'design':
        for txt in ('aberdeen', 'brunschwig1500', 'gibberish', 'seraphinianus'):
            add(kind='NEG', unit='text', key=None, pt=txt, seg=None)
        for arm in ARMS:
            for j in range(10):
                add(kind='SIZE', unit='efp_draw', key=arm, pt=None, seg=j)
    return S


def text_corpus(name):
    """A real text or gibberish with its own line breaks: lines and EF groups (page x first line of block)."""
    import gen816 as GN
    ctl = GN.KP._imp('ctl786', 'phases/PHASE_786_LINE_START_AVOIDANCE/scripts/ctl786.py')
    paras, _ = getattr(ctl, name)()
    lines, groups = [], []
    for p in paras:
        for j, ln in enumerate(p['lines']):
            lines.append([w if w else None for w in ln])
            groups.append(f'{p["page"]}|{"H" if j == 0 else "B"}')
    return lines, groups


def hidden_stream(sp, sk):
    """The hidden unit stream of a POS / TWIN spec and the word range it used."""
    import gen816 as GN
    G = GN.G
    u, pt, seg = sp['unit'], sp['pt'], sp['seg']
    if u == 'words':
        return G.segment_stream(G.plaintext_words(pt), sk, seg), f'words seg {seg}'
    if u == 'letters':
        st, end = GN.letter_stream(G.plaintext_words(pt), sk, offset=seg, return_end=True)
        return st, f'words {seg}-{end}'
    if u in ('line_words', 'line_letters'):
        lines_txt, words, starts = G.NH.plaintext(pt, G.NH.load_version('GV1'))
        if u == 'line_words':
            st, used = GN.line_aligned_words(words, starts, sk, first=seg)
        else:
            st, used = GN.line_aligned_letters(lines_txt, sk, first=seg)
        return st, f'source lines {seg}-{seg + used}'
    if u == 'habit3':
        return GN.habit_hidden(sk, sp['seed'] + 7), 'habit3 stream'
    raise ValueError(u)


def rank_recovery(lines, groups, key, ranks):
    """Share of slots whose unit has true rank < 20 that decode to that rank under the true key (design consult G2)."""
    import key816 as KP
    C = KP.PCorpus(lines, groups, key)
    r = KP.PosDecoder(C, key).decode(C.tok)
    r = r[C.tok >= 0]
    tr = np.array(ranks)
    m = tr < 20
    return float((r[m] == tr[m] + 1).mean()) if m.any() else float('nan')


def run_one(sp):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[v] = '1'
    import gen816 as GN
    import key816 as KP
    G = GN.G
    t0 = time.time()
    sk = GN.b_skeleton()
    groups = GN.ef_groups(sk)
    info, kind, u = {}, sp['kind'], sp['unit']
    seed = sp['seed']
    try:
        if kind in ('POS', 'TWIN', 'LTWIN'):
            stream, info['range'] = hidden_stream(sp, sk)
            if kind == 'TWIN':
                stream = GN.shuffled_twin(stream, sk, seed + 1)
            elif kind == 'LTWIN':
                stream = GN.within_line_twin(stream, sk, seed + 1)
            info['O'] = float(GN.GK.plaintext_order_index(stream, sk, seed=seed + 2))
            info['units'] = len(set(stream))
            lines, ranks = GN.position_keyed(stream, sk, sp['key'], seed, homophones=sp['h'], table=sp['table'],
                                             return_ranks=True)
            if kind == 'POS' and sp['h'] == 1:
                info['rank_recovery'] = rank_recovery(lines, groups, sp['key'], ranks)
        elif kind == 'CROSS':
            if u in ('K1', 'K2', 'codebook'):
                words = G.plaintext_words(sp['pt'])
                stream = G.segment_stream(words, sk, sp['seg'])
                info['O'] = float(GN.GK.plaintext_order_index(stream, sk, seed=seed + 2))
                if u == 'codebook':
                    lines, _ = G.bform_codebook(words, sk, seed, stream)
                else:
                    lines = GN.GK.keyed_cipher(stream, sk, int(u[1]), seed)
            elif u == 'naibbe':
                lines, _ = G.naibbe(sp['pt'], sk, seed)
            elif u == 'cipher815':
                lines, groups = GN.cipher815(sp['pt'], seed, shuffled=False)
        elif kind == 'NEG':
            if u == 'text':
                lines, groups = text_corpus(sp['pt'])
            elif u in ('M1', 'timm'):
                s7, groups = GN.sk775()
                lines = G.m1_lines(s7, seed) if u == 'M1' else G.timm_unseeded(s7, seed)
            elif u == 'mind':
                lines, groups = GN.mind(sp['key'], seed, sp.get('plant'), sp.get('lam', 0.0))
            elif u == 'cipher815_shuffled':
                lines, groups = GN.cipher815(sp['pt'], seed, shuffled=True)
            elif u.startswith('poschain'):
                lines = GN.poschain(sk, seed, key=sp['key'], order=int(u[-1]))
            elif u == 'register':
                lines = GN.line_register(sk, seed, key=sp['key'])
            elif u == 'scramble':
                lines = GN.place_scramble(sk, seed, level=sp['key'])
            else:
                gens = {'habit3': G.HR.habit3_lines, 'habit3b': G.HR2.habit3b_lines, 'habit2': G.HR.habit2_lines,
                        'habit': G.HR.habit_lines}
                lines = G.section_fitted(gens[u[:-4]], sk, seed) if u.endswith('_sec') else gens[u](sk, seed)
        elif kind == 'SIZE':
            base = G.HR.habit3_lines(sk, seed)
            C = KP.PCorpus(base, groups, sp['key'])
            t = C.sample(np.random.default_rng(seed + 3))
            it = iter(int(x) for x in t[C.tok >= 0])
            lines = [[None if w is None else C.vocab[next(it)] for w in ln] for ln in base]
        else:
            raise ValueError(kind)
        assert lines != sk['lines'], 'refusing to score B'
        keys = KEYS if kind != 'SIZE' else ('K0', sp['key'])
        res = KP.run(lines, groups, keys=keys, R=R_ROLE[sp['role']], seed=seed + 5, plain=False)
        info['types'] = len({w for ln in lines for w in ln if w is not None})
        status = 'ok'
    except Exception as ex:                                       # noqa: BLE001
        res, status = None, f'error: {ex!r}'
    name = '|'.join(str(sp.get(k)) for k in ('kind', 'unit', 'key', 'pt', 'seg', 'h', 'table', 'plant', 'lam'))
    return name, {**sp, **info, 'status': status, 'res': res, 'runtime_s': time.time() - t0}


def main():
    role = sys.argv[1] if len(sys.argv) > 1 else 'design'
    assert role in ('design', 'cert')
    if role == 'cert':
        assert (OUT / 'thresholds816.json').exists(), 'certification needs the design thresholds first'
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / f'cal816_{role}_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    t0 = time.time()
    S = specs(role)
    log(f'{role}: {len(S)} runs, R {R_ROLE[role]}, arms {ARMS}, descriptive {DESC_ARMS}')
    rows = {}
    with mp.Pool(WORKERS, maxtasksperchild=10) as pool:
        for name, r in pool.imap_unordered(run_one, S):
            rows[name] = r
            if r['status'] != 'ok':
                log(f'{name}: {r["status"]}')
                continue
            e = r['res']['EFP']
            log(f'{name}: ' + '; '.join(f'{k} G {v["G"]:+.4f} (z {v["G_z"]:+.1f}, p {v["G_p"]:.3f}, ord '
                                        f'{v["ordered_index"]:+.4f}, eff {v["cells"]["frac_effective"]:.2f})'
                                        for k, v in e.items())
                + f' | O {r.get("O", float("nan")):.3f} | types {r["types"]} | {r["runtime_s"]:.0f} s')
            (OUT / f'cal816_{role}.json').write_text(json.dumps(rows, indent=1, default=float), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s; errors {sum(r["status"] != "ok" for r in rows.values())}')
    (OUT / f'cal816_{role}.json').write_text(json.dumps(rows, indent=1, default=float), encoding='utf-8')


if __name__ == '__main__':
    main()
