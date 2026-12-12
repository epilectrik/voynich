#!/usr/bin/env python3
"""PHASE_815 lean-expert design audit checks (pre-lock). Blind-safe: on model output only the built-in statistics are
computed (D2, D6, lsq815.g2_only; D3 only at nu > 0), plus letter recovery (not a held-out statistic). Everything else
is on Currier B, on B's convention tables, on the cipher's option tables, or on the published encryptor.

A1 plaintext length against the letters a run needs (does the stream cycle?)
A2 convention tables: support of the rows the cipher's options can reach; largest and smallest ratios (raised to the
   fitted strengths) on the options' units
A3 the null set: count, concentration
A4 the published encryptor's homophone use per chunk against lsq815's option weights (deck vs independent draws)
B1 B's built-in targets under the run's instrument (lsq813.measure, 500 draws) against the fit's (g2_only, 200 draws)
B2 built-in statistics at the fitted settings on fresh members (seeds [815, 7700, variant, member], disjoint from the
   fit's [815, 900/901, ...] and the run's [815, 0..10, ...]): median, SD, range, B's rank; letter recovery on 5
   members; share of chosen chunk tokens that are two-parse strings
C  provenance: phase modules and data files loaded after run815.input_files() is computed
Writes results/audit/lean815_checks_log.txt and lean815_checks.json.
"""
import io
import json
import multiprocessing as mp
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lsq815 as L  # noqa: E402

OUT = HERE.parents[1] / 'results' / 'audit'
PTS = ('P-REC', 'P-PHA', 'P-ITA', 'P-NH')
VARS = {'BASE/P-REC': ('P-REC', (0.0, 0.0, 0.0), 0.0),
        'A/P-REC': ('P-REC', (1.5, 2.0, 1.5), 0.0),
        'A/P-ITA': ('P-ITA', (1.5, 2.0, 2.0), 0.0),
        'B/P-REC': ('P-REC', (1.0, 1.5, 1.5), 0.30)}
NM = 20
_G = {}


def idle():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)


def init():
    idle()
    cip = L.Cipher()
    sk = L.S.skeleton()
    dec = L.load_decrypter()
    d, maps = dec

    def letters(tok):
        r = d.decrypt_naibbe_token(tok, *maps, basic=True)
        if r.startswith('('):
            r = r[1:-1].split('|')[0]
        return r.replace('*', '').replace(' ', '').replace('[?]', '')
    amb = {ch: {w for w in opts if letters(w) != ch} for ch, opts in list(cip.uni.items()) + list(cip.bi.items())}
    _G.update(cip=cip, sk=sk, merged=L.S.merged_flags(sk), sl=L.slots(sk), conv=L.Conventions(L.b_tables(sk)),
              pt={p: L.H.plaintext(p, cip.m)[0] for p in PTS}, dec=dec, amb=amb)


def member(task):
    name, m = task
    pt, lam, nu = VARS[name]
    vi = list(VARS).index(name)
    enc = L.Encoder(_G['cip'], _G['conv'], lam, nu)
    lines, chunks, kind = L.encode(enc, _G['sk'], _G['sl'], _G['pt'][pt], np.random.default_rng([815, 7700, vi, m]))
    sk = _G['sk']
    C = L.PS.Corpus(lines, sk['folio'])
    out = {'D2': float(L.PS.d2(C, np.random.default_rng(1))), 'D6': float(L.PS.d6(C, np.random.default_rng(1)))}
    if nu > 0:                                   # built in for family B only
        out['D3'] = float(L.PS.d3(C)[0])
    g = L.g2_only(L.S.paragraphs(sk, lines, _G['merged']))
    out.update(g)
    flat = [w for ws in lines for w in ws if w is not None]
    ctoks = [w for w, k in zip(flat, kind) if k == 'C']
    out['amb_share'] = float(np.mean([w in _G['amb'][ch] for w, ch in zip(ctoks, chunks)]))
    out['null_share'] = kind.count('N') / len(kind)
    if m < 5:
        n = sum(1 for k in kind[:4000] if k == 'C')
        out['recovery'] = L.recovery(_G['dec'], _G['cip'], [flat[:4000]], chunks[:n])
    return name, m, out


def main():
    idle()
    OUT.mkdir(parents=True, exist_ok=True)
    log_lines = []
    res = {}

    def log(s=''):
        print(s, flush=True)
        log_lines.append(s)
        (OUT / 'lean815_checks_log.txt').write_text('\n'.join(log_lines) + '\n', encoding='utf-8')
    t0 = time.time()

    # C (first part): what run815 would checksum, computed before anything else is loaded
    import run815 as R
    files0 = R.input_files()
    rel_ok = True
    try:
        [str(p.relative_to(R.ROOT)) for p in files0]
    except ValueError as e:
        rel_ok = f'relative_to fails: {e}'
    mods0 = {k for k, m in sys.modules.items() if getattr(m, '__file__', None)}
    log(f'C0 run815.input_files(): {len(files0)} files; relative_to(ROOT) ok: {rel_ok}')

    init()
    cip, sk, sl, conv = _G['cip'], _G['sk'], _G['sl'], _G['conv']
    n_slots = len(sl)

    # A1
    exp_letters = 17 / 36 * 1 + 19 / 36 * 2
    log('A1 plaintext letters (cleaned) vs letters needed per member (stream, expected '
        f'{exp_letters:.3f} letters per chunk; {n_slots} certain slots)')
    res['A1'] = {}
    for p in PTS:
        lines = _G['pt'][p]
        n = sum(len(x) for x in lines)
        bad = sorted({c for x in lines for c in x} - set(cip.letters))
        need0, need30 = n_slots * exp_letters, n_slots * 0.7 * exp_letters
        res['A1'][p] = {'letters': n, 'lines': len(lines), 'need_nu0': need0, 'need_nu030': need30,
                        'letters_outside_cipher': bad}
        log(f'   {p}: {n} letters in {len(lines)} lines; needed ~{need0:.0f} (nu 0), ~{need30:.0f} (nu 0.30); '
            f'cycles: {"YES" if n < need0 else "no"}; letters without table entries: {bad}')

    # A2
    bt = L.b_tables(sk)
    opts = [w for ch in list(cip.uni) + list(cip.bi) for w in cip.options(ch)] + list(cip.nulls)
    ids = np.array([conv.ids(w) for w in opts])
    fu_o, lu_o, eu_o = sorted(set(ids[:, 0])), sorted(set(ids[:, 1])), sorted(set(ids[:, 2]))
    inv_f = {i: u for u, i in conv.fu.items()}
    inv_l = {i: u for u, i in conv.lu.items()}
    inv_e = {i: u for u, i in conv.eu.items()}
    log(f'A2 option units: first {[inv_f.get(i, "OTHER") for i in fu_o]}')
    log(f'   last {[inv_l.get(i, "OTHER") for i in lu_o]}; line-start (786 units) {[inv_e.get(i, "OTHER") for i in eu_o]}')
    rowtot_J = Counter()
    for (a, b), c in bt['J'].items():
        rowtot_J[a] += c
    rowtot_L = Counter()
    for (a, b), c in bt['Ls'].items():
        rowtot_L[a] += c
    sub = conv.J[np.ix_(lu_o, fu_o)]
    log(f'   J on option units: ratio range [{sub.min():.3f}, {sub.max():.3f}]; ^1.5 [{sub.min() ** 1.5:.3f}, '
        f'{sub.max() ** 1.5:.2f}]')
    thin = [(inv_l.get(i, 'OTHER'), rowtot_J[inv_l.get(i)]) for i in lu_o if rowtot_J[inv_l.get(i)] < 50]
    log(f'   J rows (last unit of the previous token) reachable by options with < 50 B pairs: {thin}')
    for i in lu_o:
        u = inv_l.get(i, 'OTHER')
        r = conv.J[i, fu_o]
        log(f'     J row {u!r:6} (B pairs {rowtot_J[u]:5d}): max {r.max():6.2f} -> {inv_f.get(fu_o[int(r.argmax())], "OTHER")!r}, '
            f'min {r.min():.3f}')
    subL = conv.Ls[np.ix_([0] + list(conv.eu.values()), eu_o)]
    log(f'   L on option start units: ratio range [{subL.min():.3f}, {subL.max():.3f}]; ^2 [{subL.min() ** 2:.3f}, '
        f'{subL.max() ** 2:.2f}]')
    for u, i in sorted(conv.eu.items(), key=lambda x: -rowtot_L[x[0]]):
        r = conv.Ls[i, eu_o]
        log(f'     L row {u!r:6} (B pairs {rowtot_L[u]:5d}): max {r.max():6.2f} -> {inv_e.get(eu_o[int(r.argmax())], "OTHER")!r}, '
            f'diag {conv.Ls[i, i] if i in eu_o else float("nan"):.3f}, min {r.min():.3f}')
    zf, zl = conv.Zf[:, fu_o], conv.Zl[:, lu_o]
    log(f'   Zf on option units: [{zf.min():.3f}, {zf.max():.2f}] (^2 max {zf.max() ** 2:.1f}); Zl: [{zl.min():.3f}, '
        f'{zl.max():.2f}] (^2 max {zl.max() ** 2:.1f})')
    # how many distinct first units / start units does a chunk offer?
    nf = [len({conv.ids(w)[0] for w in cip.options(ch)}) for ch in list(cip.uni) + list(cip.bi)]
    ne = [len({conv.ids(w)[2] for w in cip.options(ch)}) for ch in list(cip.uni) + list(cip.bi)]
    log(f'   distinct first units per chunk: unigrams {[len({conv.ids(w)[0] for w in cip.uni[c]}) for c in cip.uni]}; '
        f'bigrams median {int(np.median(nf[len(cip.uni):]))}; line-start units per chunk (786 units): unigram median '
        f'{int(np.median(ne[:len(cip.uni)]))}, bigram median {int(np.median(ne[len(cip.uni):]))}')

    # A3
    q = np.array(list(cip.nulls.values()))
    q = q / q.sum()
    top = sorted(cip.nulls.items(), key=lambda x: -x[1])[:6]
    log(f'A3 nulls: {len(cip.nulls)} strings (dropped {cip.null_dropped}); sum q^2 = {float((q ** 2).sum()):.4f} '
        f'(effective number {1 / float((q ** 2).sum()):.1f}); top {[(w, round(v / sum(cip.nulls.values()), 3)) for w, v in top]}')
    nl = Counter(L.pu(w)[-1] for w in cip.nulls)
    nf_ = Counter(L.pu(w)[0] for w in cip.nulls)
    log(f'   null first units {dict(nf_)}; last units {dict(nl)}')

    # A4: published encryptor (deck draws) vs lsq815 option weights
    m = cip.m
    random.seed(8157)
    pairs = Counter()
    per = Counter()
    lines = _G['pt']['P-REC']
    for rep in range(3):
        for ln in lines:
            ct, ch = L.H.encrypt_line(m, ln)
            assert len(ct) == len(ch)
            for w, c in zip(ct, ch):
                pairs[(c, w)] += 1
                per[c] += 1
    def opt_of(c):
        return (cip.uni if len(c) == 1 else cip.bi).get(c, {})
    notin = sum(v for (c, w), v in pairs.items() if w not in opt_of(c))
    rng = np.random.default_rng(8157)
    rows = []
    for c, n in per.most_common(40):
        opt = opt_of(c)
        if not opt:
            continue
        ws = list(opt)
        p = np.array([opt[w] for w in ws])
        p = p / p.sum()
        e = np.array([pairs[(c, w)] for w in ws]) / n
        tv = 0.5 * np.abs(e - p).sum()
        sim = [0.5 * np.abs(rng.multinomial(n, p) / n - p).sum() for _ in range(200)]
        rows.append((c, n, tv, float(np.quantile(sim, 0.99))))
    over = [r for r in rows if r[2] > r[3]]
    log(f'A4 published encryptor (P-REC x3, deck draws): {sum(per.values())} chunks; tokens outside lsq815 options: {notin}; '
        f'TV(published, lsq815 weights) above the multinomial 99% band in {len(over)} of {len(rows)} frequent chunks: '
        f'{[(c, n, round(t, 3), round(b, 3)) for c, n, t, b in over]}')
    log(f'   median TV {np.median([r[2] for r in rows]):.4f} vs median 99% band {np.median([r[3] for r in rows]):.4f}')
    # consecutive identical table choice, deck vs independent (unigram weights 20/8/8/8/4/4)
    w = np.array([20, 8, 8, 8, 4, 4], float)
    ind, deck = float(((w / 52) ** 2).sum()), float((w * (w - 1)).sum() / (52 * 51))
    log(f'   P(two consecutive cards give the same table): independent {ind:.4f}, deck {deck:.4f} (ratio {ind / deck:.3f})')
    res['A4'] = {'not_in_options': notin, 'over_band': over, 'same_table_ind': ind, 'same_table_deck': deck}

    # B1: B's built-in targets, fit instrument vs run instrument
    para_b = L.S.paragraphs(sk, sk['lines'], _G['merged'])
    g_fit = L.g2_only(para_b)
    tb = L.T.measure(para_b, np.random.default_rng([815, 99]), 500, b4=False)
    Cb = L.PS.Corpus(sk['lines'], sk['folio'])
    d2s = [float(L.PS.d2(Cb, np.random.default_rng(s))) for s in range(5)]
    d6s = [float(L.PS.d6(Cb, np.random.default_rng(s))) for s in range(5)]
    res['B1'] = {'g2_only': g_fit, 'run_G2_FK_z': tb['G2_FK']['z'], 'run_ASYM_FK_z': tb['ASYM_FK']['z'],
                 'run_SAME_RATIO': tb['meta']['SAME_RATIO'], 'D2_by_rng': d2s, 'D6_by_rng': d6s}
    log(f'B1 B, fit instrument (g2_only, 200 draws, seed 0): {g_fit}')
    log(f'   B, run instrument (lsq813.measure, 500 draws, rng [815, 99]): G2_FK z {tb["G2_FK"]["z"]:.3f}, ASYM_FK z '
        f'{tb["ASYM_FK"]["z"]:.3f}, SAME_RATIO {tb["meta"]["SAME_RATIO"]:.3f}')
    log(f'   B D2 over 5 shuffle seeds {[round(x, 4) for x in d2s]}; D6 {[round(x, 4) for x in d6s]}')

    # C (second part): after the B measurement (lsq813, lsq814) and init, which phase modules were added?
    K = L.K
    K.measure(para_b, np.random.default_rng([815, 99]), 50)
    L.H.noise_model()
    mods1 = {k for k, mm in sys.modules.items() if getattr(mm, '__file__', None)}
    ph = str(L.PH.resolve())
    new = sorted(str(Path(sys.modules[k].__file__).resolve()) for k in mods1 - mods0
                 if str(Path(sys.modules[k].__file__).resolve()).startswith(ph))
    log(f'C1 phase modules loaded after input_files() was computed: {new}')
    fs = {str(p) for p in files0}
    data = [L.H.ROOT / 'phases/PHASE_757_NAIBBE_RIVAL_PANEL/results/noise_model.json',
            L.H.ROOT / 'sources/codicillus/codicillus_complete_latin.txt',
            L.H.ROOT / 'sources/antidotarium_nicolai/antidotarium_nicolai_latin_plain.txt',
            L.H.ROOT / 'sources/italian_german/dante_inferno.txt',
            L.H.NAIBBE_DIR / 'input/examples/nathist_book16.txt']
    log(f'   data files read by the run but not checksummed: '
        f'{[str(p.relative_to(L.H.ROOT)) for p in data if str(p.resolve()) not in fs]}')

    # B2: built-in statistics at fitted settings
    log(f'B2 built-in statistics at fitted settings, {NM} fresh members each (seeds [815, 7700, v, m])')
    tasks = [(n, mm) for n in VARS for mm in range(NM)]
    with mp.Pool(4, initializer=init) as pool:
        rows = pool.map(member, tasks, chunksize=1)
    tgt = {'D2': float(np.median(d2s)), 'D6': float(np.median(d6s)), 'G2_FK_z': tb['G2_FK']['z'],
           'ASYM_FK_z': tb['ASYM_FK']['z'], 'SAME_RATIO': tb['meta']['SAME_RATIO'], 'D3': 0.014799703937250535}
    res['B2'] = {}
    for n in VARS:
        mine = [o for (nn, _, o) in rows if nn == n]
        res['B2'][n] = mine
        log(f'  {n} lam {VARS[n][1]} nu {VARS[n][2]}:')
        for s in ('D2', 'D6', 'G2_FK_z', 'ASYM_FK_z', 'SAME_RATIO', 'D3'):
            v = np.array([o[s] for o in mine if s in o])
            if not len(v):
                continue
            b = tgt[s]
            zb = (b - v.mean()) / v.std(ddof=1) if v.std(ddof=1) > 0 else float('nan')
            log(f'     {s:10s} median {np.median(v):+.4f} sd {v.std(ddof=1):.4f} [{v.min():+.4f}, {v.max():+.4f}] | '
                f'B {b:+.4f}: z_B {zb:+.2f}, members >= B {int((v >= b).sum())}/{len(v)}')
        rec = [o['recovery'] for o in mine if 'recovery' in o]
        log(f'     recovery (first 4,000 slots, 5 members) {[round(x, 4) for x in rec]}; two-parse share of chunk tokens '
            f'median {np.median([o["amb_share"] for o in mine]):.4f}; null share {np.median([o["null_share"] for o in mine]):.3f}')
    log(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'lean815_checks.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')


if __name__ == '__main__':
    main()
