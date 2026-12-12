#!/usr/bin/env python3
"""PHASE_813 lean-expert results check (after the locked run, before the write-up).

Re-derives every stored decision of the locked run from results/run813.json (B's reference) and
results/run813_members.json (member statistics), with its own implementation of the locked rule (PRE_REGISTRATION
sections 5.2, 5.3, 7; PHASE_812's label rule as written there). It does NOT import lsq812 or lsq813 and runs neither
the generator nor the null sampler.

Parts
  A  labels: p2, outside (p2 <= 0.01), 5-95% band, FK/R15 scale check, excess guard (either coding), skip rule and
     the +-1e9 skip bound, side; qualifiers (outside flags) and tail placements; profile P1/P3 and P2
  B  section 7 per-pair rule (E1), counts_as_tail, the stored implication block
  C  per-member arithmetic: per-pair excess = excess / off-diagonal FK pairs; offdiag = pairs - same_start
  D  independent recount from the generated member files (observed side only, no null): placed-line hash, interior
     start sequences, pairs, same-start pairs, off-diagonal pairs, off-diagonal FK pairs (own top-10 coding),
     SAME_RATIO (exact expectation), unreadable starts, realised sources (A/I/F, calls, A keeping the first glyph);
     the same for Currier B from the skeleton. Uses the project skeleton (ctl786 -> grille778) and the canonical
     Transcript for merged lines; the glyph-unit regex is re-typed here.
  E  provenance: git HEAD, tags, checksums (run vs committed file at the tag vs working tree), commit contents,
     generated-file and member hashes, attempt 1 against attempt 2
  F  descriptives for the report: off-diagonal pair medians and r = median / 448, dose series, cells at B's top six
     cells, margins at the bar, B's 5,000-draw record as an alternative reference (descriptive only)

Writes results/audit/lean813_results_check_log.txt. Run at Idle priority.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

PHD = Path(__file__).resolve().parents[2]
PH = PHD.parent
ROOT = PH.parent
RES = PHD / 'results'
LOG = RES / 'audit' / 'lean813_results_check_log.txt'
ENS = ('ts_page', 'ts_position', 'ts_align25', 'ts_align50', 'ts_align100')
ALPHA = 0.01
MAXSKIP = 0.05
QUALS = {'confinement': ('X_S_W2_FK', 'X_W2_S_FK', 'X_L_S_FK', 'X_ROW_S_FK'), 'lag 2': ('G2L2_FK',),
         'N_B4': ('G2_B4', 'ASYM_B4'), 'interior ends': ('ASYM_TRIM_FK',)}
PER_PAIR = ('G2_FK', 'ASYM_FK')
UNIT = re.compile(r'c[tkpf]h|ch|sh|@|.')          # PHASE_786 glyph units, re-typed

_out = []


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    _out.append(s)


def flush():
    LOG.write_text('\n'.join(_out) + '\n', encoding='utf-8')


# ------------------------------------------------------------------ placement (own implementation)
def quantile(x, q):
    """Linear interpolation between order statistics (the definition PHASE_812 uses for its band)."""
    x = np.sort(x)
    h = (len(x) - 1) * q
    lo = int(math.floor(h))
    hi = min(lo + 1, len(x) - 1)
    return float(x[lo] + (h - lo) * (x[hi] - x[lo]))


def place(b, vals):
    v = np.asarray([float(x) for x in vals], dtype=float)
    nonfin = int(np.sum(~np.isfinite(v)))
    v = v[np.isfinite(v)]
    R = len(v)
    if R == 0:
        return {'R': 0, 'nonfinite': nonfin}
    hi, lo = int(np.sum(v >= b)), int(np.sum(v <= b))
    p2 = min(1.0, 2.0 * (min(hi, lo) + 1) / (R + 1))
    q05, q50, q95 = quantile(v, 0.05), quantile(v, 0.5), quantile(v, 0.95)
    return {'R': R, 'B': float(b), 'ge': hi, 'le': lo, 'p2': p2, 'outside': p2 <= ALPHA,
            'side': 'B above' if hi < lo else 'B below' if lo < hi else 'centre',
            'in_band': q05 <= b <= q95, 'q05': q05, 'med': q50, 'q95': q95, 'min': float(v.min()),
            'max': float(v.max()), 'nonfinite': nonfin}


def core(pg, pa):
    ps = (pg, pa)
    if any(p['R'] == 0 for p in ps):
        return ('UNRESOLVED', 'no members')
    out = [p for p in ps if p['outside']]
    if out:
        sides = {p['side'] for p in out}
        return ('NOT REPRODUCED', 'B above' if sides == {'B above'} else 'overshoot' if sides == {'B below'} else 'mixed')
    if all(p['in_band'] for p in ps):
        return ('REPRODUCED', '')
    hi = any(p['B'] > p['q95'] for p in ps)
    lo = any(p['B'] < p['q05'] for p in ps)
    return ('TAIL', 'B high' if hi and not lo else 'B low' if lo and not hi else 'mixed')


def status(p):
    if not p or not p.get('R'):
        return 'no members'
    if p['outside']:
        return f'outside, {p["side"]}'
    if p['in_band']:
        return 'in band'
    return 'tail, B high' if p['B'] > p['q95'] else 'tail, B low'


def fmt(p):
    return (f'B {p["B"]:+.3f} | med {p["med"]:+.3f} [q05 {p["q05"]:+.3f}, q95 {p["q95"]:+.3f}] range '
            f'[{p["min"]:+.3f}, {p["max"]:+.3f}] | n>=B {p["ge"]}, n<=B {p["le"]}, p2 {p["p2"]:.5f} -> {status(p)}')


# ------------------------------------------------------------------ part A + B
def label_ensemble(bref, rows, n_total):
    ok = [r for r in rows if r.get('status') == 'ok' and r.get('z')]
    nonfin = sum(1 for r in ok if not (np.isfinite(r['z'].get('G2_FK', np.nan)) and np.isfinite(r['z'].get('ASYM_FK', np.nan))))
    n_bad = (n_total - len(ok)) + nonfin
    stats = [k for k in bref if isinstance(bref[k], dict) and 'z' in bref[k]]
    pl = {k: place(bref[k]['z'], [r['z'].get(k, np.nan) for r in ok]) for k in stats}
    fk = core(pl['G2_FK'], pl['ASYM_FK'])
    r15 = core(pl['G2_R15'], pl['ASYM_R15'])
    final, why, notes, guard = fk[0], fk[1], [], {}
    if n_bad > MAXSKIP * n_total:
        final, why = 'UNRESOLVED', f'{n_bad} bad'
    else:
        if n_bad:
            for fill in (1e9, -1e9):
                g = place(bref['G2_FK']['z'], [r['z']['G2_FK'] for r in ok] + [fill] * n_bad)
                a = place(bref['ASYM_FK']['z'], [r['z']['ASYM_FK'] for r in ok] + [fill] * n_bad)
                if core(g, a)[0] != fk[0]:
                    final, why = 'UNRESOLVED', 'skip bound'
        if final != 'UNRESOLVED' and r15[0] != fk[0]:
            final, why = 'TAIL', 'scale-dependent'
            notes.append('scale check fired')
        if final == 'NOT REPRODUCED' and fk[1] == 'B above':
            outs = [k for k in ('G2', 'ASYM') if pl[f'{k}_FK']['outside']]
            fired = []
            for c in ('FK', 'R15'):
                ex = {}
                for k in outs:
                    mem = [r for r in ok if np.isfinite(r['z'].get(f'{k}_FK', np.nan))]
                    ex[k] = place(bref[f'{k}_{c}']['excess'], [r['z'][f'{k}_{c}_EX'] for r in mem])
                guard[c] = {k: ex[k] for k in outs}
                if all(ex[k]['in_band'] for k in outs):
                    fired.append(c)
            if fired:
                final, why = 'TAIL', 'scale-dependent (excess)'
                notes.append(f'excess guard fired {fired}')
    quals = {q: [k for k in ks if k in pl and pl[k]['outside']] for q, ks in QUALS.items()}
    return {'label': final, 'direction': why, 'FK': fk, 'R15': r15, 'notes': notes, 'n_bad': n_bad, 'pl': pl,
            'quals': quals, 'guard': guard, 'ok': ok}


def per_pair_rule(lab, pp):
    st = {k: status(pp[k]) for k in PER_PAIR}
    if lab['label'] == 'UNRESOLVED':
        return {'separated': False, 'counts_as_tail': False, 'separated_stats': [], 'status': st}
    if not (lab['label'] == 'NOT REPRODUCED' and lab['direction'] == 'B above'):
        return {'separated': False, 'counts_as_tail': True, 'separated_stats': [], 'status': st}
    sep = [k for k in PER_PAIR if lab['pl'][k]['outside'] and lab['pl'][k]['side'] == 'B above'
           and st[k] == 'outside, B above']
    below = [k for k in PER_PAIR if st[k] == 'outside, B below']
    s = bool(sep) and not below
    return {'separated': s, 'counts_as_tail': not s, 'separated_stats': sep if s else [], 'status': st}


def q2_reading(prof, same):
    cat = {}
    for k, p in prof.items():
        cat[k] = 'differs (' + p['side'] + ')' if p['outside'] else 'not distinguished' if p['in_band'] else 'in the tail'
    p2 = 'differs (' + same['side'] + ')' if same['outside'] else 'not distinguished' if same['in_band'] else 'in the tail'
    return cat, p2


# ------------------------------------------------------------------ part D helpers (observed side, own code)
def units(w):
    return UNIT.findall(w)


def first_unit(w):
    if not w:
        return None
    u = units(w)
    return None if (not u or u[0] == '@') else u[0]


def load_skeleton():
    sys.path.insert(0, str(PH / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'))
    import ctl786
    sk = ctl786.skeleton()
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts.voynich import Transcript
    m = defaultdict(set)
    for t in Transcript().currier_b(exclude_uncertain=False):
        if t.placement and t.placement.startswith('P') and t.word.strip():
            m[(t.folio, t.line)].add(t.line_key)
    merged = [len(m[k]) > 1 for k in sk['keys']]
    return sk, merged


def para_groups(sk, merged):
    """Skeleton index lists of the kept paragraphs (start at par_initial or a new folio; drop any with a merged line)."""
    out, cur, bad, prev = [], [], False, None
    for i, f in enumerate(sk['folio']):
        if i == 0 or sk['par_initial'][i] or f != prev:
            if cur and not bad:
                out.append(cur)
            cur, bad = [], False
        cur.append(i)
        bad = bad or bool(merged[i])
        prev = f
    if cur and not bad:
        out.append(cur)
    return out


def observed(sk, groups, placed):
    """placed: lines aligned with the skeleton (None at blockers). -> observed-side counts, as section 5.1/5.4 define."""
    body_starts, interiors = [], []
    for g in groups:
        ls = []
        for i in g:
            ws = ['' if w is None else w for w in placed[i]]
            if sk['lines'][i] and sk['lines'][i][0] is None and ws:
                ws[0] = ''
            ls.append(ws)
        if len(ls) - 1 < 3:
            continue
        body = [first_unit(ws[0]) if ws else None for ws in ls[1:]]
        body_starts.append(body)
        if len(body) - 3 >= 3:
            interiors.append(body[2:-1])
    code = {}
    for s in body_starts:                       # code order: first appearance over body starts (tie-break order)
        for x in s:
            if x is not None:
                code.setdefault(x, len(code))
    cnt = defaultdict(int)
    for s in interiors:
        for x in s:
            if x is not None:
                cnt[x] += 1
    order = sorted(cnt, key=lambda g: (-cnt[g], code[g]))
    keep = order[:10]
    tie = len(order) > 10 and cnt[order[9]] == cnt[order[10]]
    pairs = same = fk_eq = o_tot = 0
    e_tot = 0.0
    unread = 0
    for s in interiors:
        unread += sum(1 for x in s if x is None)
        c = defaultdict(int)
        for x in s:
            if x is not None:
                c[x] += 1
        e_tot += sum(v * (v - 1) for v in c.values()) / len(s) if len(s) > 1 else 0.0
        for a, b in zip(s[:-1], s[1:]):
            if a is None or b is None:
                continue
            pairs += 1
            if a == b:
                same += 1
                o_tot += 1
            ca = a if a in keep else 'OTHER'
            cb = b if b in keep else 'OTHER'
            if ca == cb:
                fk_eq += 1
    return {'interiors': len(interiors), 'lines': sum(len(s) for s in interiors), 'pairs': pairs,
            'same_start': same, 'offdiag_pairs': pairs - same, 'offdiag_pairs_FK': pairs - fk_eq,
            'SAME_RATIO': o_tot / e_tot if e_tot > 0 else float('nan'), 'unreadable_starts': unread,
            'labels_FK': keep + ['OTHER'], 'tie_at_10': tie}


def interior_idx(groups):
    out = []
    for g in groups:
        if len(g) >= 7:
            out.extend(g[3:-1])
    return out


def shares(sk, gen, nonini, inter):
    src, calls, lines = gen['src'], gen['calls'], gen['lines']
    first = [units(ws[0])[0] if ws and ws[0] else None for ws in lines]   # as section 5.4 defines it ('@' kept)
    def tally(idx):
        n = defaultdict(int)
        sa = nc = 0
        for i in idx:
            n[src[i]] += 1
            nc += calls[i]
            if src[i] == 'A' and first[i] is not None and first[i] == first[i - 1]:
                sa += 1
        t = max(len(idx), 1)
        return {'A': n['A'] / t, 'I': n['I'] / t, 'F': n['F'] / t, 'calls_mean': nc / t,
                'A_keeps_first_glyph': sa / n['A'] if n['A'] else float('nan'), 'lines': len(idx)}
    out = tally(nonini)
    out['interior'] = tally(inter)
    return out


def place_lines(sk, gen_lines):
    out = []
    for ws, gl in zip(sk['lines'], gen_lines):
        assert len(gl) == sum(1 for w in ws if w is not None)
        it = iter(gl)
        out.append([None if w is None else next(it) for w in ws])
    return out


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h.update(chunk)
    return h.hexdigest()


def close(a, b, tol=1e-9):
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(a)), abs(float(b)))


# ------------------------------------------------------------------ main
def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    run = json.loads((RES / 'run813.json').read_text(encoding='utf-8'))
    rows = json.loads((RES / 'run813_members.json').read_text(encoding='utf-8'))
    bref = run['B']['placement_reference_nnull']
    brec = run['B']['record_nref']
    log('PHASE_813 lean-expert results check (own rule implementation; no lsq812/lsq813 import; no generator, no sampler)')
    log(f'R {run["R"]}, nnull {run["nnull"]}, nref {run["nref"]}, smoke {run["smoke"]}; member rows {len(rows)}')
    log(f'B reference (500 draws): G2_FK z {bref["G2_FK"]["z"]:+.4f}, ASYM_FK z {bref["ASYM_FK"]["z"]:+.4f}, '
        f'G2L2_FK z {bref["G2L2_FK"]["z"]:+.4f}, X_ROW_S_FK z {bref["X_ROW_S_FK"]["z"]:+.4f}, '
        f'SAME_RATIO {bref["meta"]["SAME_RATIO"]:.4f}; offdiag FK {bref["meta"]["offdiag_pairs_FK"]}; per pair G2 '
        f'{bref["G2_FK"]["excess_per_pair"]:.5f}, ASYM {bref["ASYM_FK"]["excess_per_pair"]:.5f}')
    log(f'B record (5,000 draws): G2_FK z {brec["G2_FK"]["z"]:+.4f}, ASYM_FK z {brec["ASYM_FK"]["z"]:+.4f}; per pair '
        f'G2 {brec["G2_FK"]["excess_per_pair"]:.5f}, ASYM {brec["ASYM_FK"]["excess_per_pair"]:.5f}')
    chk = bref['G2_FK']['excess'] / bref['meta']['offdiag_pairs_FK']
    log(f'B per-pair arithmetic: G2 excess {bref["G2_FK"]["excess"]:.4f} / {bref["meta"]["offdiag_pairs_FK"]} = {chk:.6f} '
        f'(stored {bref["G2_FK"]["excess_per_pair"]:.6f}); pairs {bref["meta"]["pairs"]} - same {bref["meta"]["same_start"]}'
        f' = {bref["meta"]["pairs"] - bref["meta"]["same_start"]} (offdiag {bref["meta"]["offdiag_pairs"]}, FK '
        f'{bref["meta"]["offdiag_pairs_FK"]})')

    mine = {}
    agree_all = True
    for e, name in enumerate(ENS):
        er = [r for r in rows if r['e'] == e and r['rep'] == 0]
        st = defaultdict(int)
        for r in er:
            st[r['status'].split(':')[0]] += 1
        ms = sorted(r['m'] for r in er)
        lab = label_ensemble(bref, er, run['R'])
        ok = lab['ok']
        pp = {k: place(bref[k]['excess_per_pair'], [r['per_pair'][k] for r in ok]) for k in PER_PAIR}
        ppr = per_pair_rule(lab, pp)
        prof = {k: lab['pl'][k] for k in ('G2L2_FK', 'X_ROW_S_FK')}
        same = place(bref['meta']['SAME_RATIO'], [r['meta']['SAME_RATIO'] for r in ok])
        q2, p2r = q2_reading(prof, same)
        mine[name] = {'lab': lab, 'pp': pp, 'ppr': ppr, 'same': same, 'prof': prof}
        S = run['ensembles'][name]
        log('')
        log(f'== {name}: rows {len(er)}, m {ms[0]}..{ms[-1]} unique {len(set(ms))}; status {dict(st)}; bad {lab["n_bad"]}')
        for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15'):
            log(f'   z {k:<9s} {fmt(lab["pl"][k])}')
        log(f'   label FK {lab["FK"]}, R15 {lab["R15"]}; final {lab["label"]} {lab["direction"]}; notes {lab["notes"]}')
        for c, g in lab['guard'].items():
            for k, p in g.items():
                log(f'   excess guard {c} {k}: {fmt(p)}')
        same_label = (lab['label'] == S['label'] and lab['direction'] == S['direction'] and list(lab['FK']) == S['FK']
                      and list(lab['R15']) == S['R15'] and lab['n_bad'] == S['n_bad'])
        log(f'   stored label {S["label"]} {S["direction"]} (FK {S["FK"]}, R15 {S["R15"]}, n_bad {S["n_bad"]}): '
            f'{"AGREE" if same_label else "DISAGREE"}')
        # stored placements of every statistic
        diffs = []
        for k, p in lab['pl'].items():
            sp = S['placement'].get(k)
            if not sp:
                diffs.append(f'{k} missing')
                continue
            if not (p['ge'] == sp['n_ge_B'] and p['le'] == sp['n_le_B'] and close(p['p2'], sp['p_two_sided'])
                    and p['outside'] == sp['outside'] and p['in_band'] == sp['in_band'] and p['side'] == sp['side']
                    and close(p['q05'], sp['q05']) and close(p['q95'], sp['q95'])):
                diffs.append(k)
        log(f'   placements of {len(lab["pl"])} statistics vs stored: {"all identical" if not diffs else "DIFFER " + str(diffs)}')
        sq = {q: [x.split(' (')[0] for x in v] for q, v in S['qualifiers'].items()}
        log(f'   qualifiers (outside flags) {lab["quals"]}; stored {sq}: {"AGREE" if sq == lab["quals"] else "DISAGREE"}; '
            f'read {lab["label"] in ("REPRODUCED", "TAIL") or ppr["counts_as_tail"]} (stored qualifiers_read '
            f'{S["qualifiers_read"]})')
        tails = {k: status(lab['pl'][k]) for ks in QUALS.values() for k in ks if status(lab['pl'][k]) not in
                 ('in band',) and not lab['pl'][k]['outside']}
        log(f'   qualifier statistics in the tail (not flags): {tails}')
        for k in PER_PAIR:
            sp = S['per_pair'][k]
            agree = (pp[k]['ge'] == sp['n_ge_B'] and pp[k]['le'] == sp['n_le_B'] and close(pp[k]['p2'], sp['p_two_sided'])
                     and pp[k]['outside'] == sp['outside'] and pp[k]['in_band'] == sp['in_band'])
            log(f'   per pair {k}: {fmt(pp[k])}; stored {"AGREE" if agree else "DISAGREE"}')
        sr = S['per_pair_reading']
        agree = (ppr['separated'] == sr['separated'] and ppr['counts_as_tail'] == sr['counts_as_tail']
                 and ppr['separated_stats'] == sr['separated_stats'] and ppr['status'] == sr['status'])
        log(f'   section 7 rule: separated {ppr["separated"]} on {ppr["separated_stats"]}; counts_as_tail '
            f'{ppr["counts_as_tail"]}; status {ppr["status"]}; stored {"AGREE" if agree else "DISAGREE"}')
        log(f'   P1 G2L2_FK {fmt(prof["G2L2_FK"])}')
        log(f'   P3 X_ROW_S_FK {fmt(prof["X_ROW_S_FK"])}')
        log(f'   P2 SAME_RATIO {fmt(same)}')
        sps = S['SAME_RATIO']
        agree_p = (same['ge'] == sps['n_ge_B'] and same['le'] == sps['n_le_B'] and same['outside'] == sps['outside'])
        for k in ('G2L2_FK', 'X_ROW_S_FK'):
            agree_p &= (prof[k]['ge'] == S['profile'][k]['n_ge_B'] and prof[k]['in_band'] == S['profile'][k]['in_band'])
        log(f'   Q2 categories: P1 {q2["G2L2_FK"]}, P3 {q2["X_ROW_S_FK"]}, P2 {p2r}; profile placements stored '
            f'{"AGREE" if agree_p else "DISAGREE"}')
        agree_all &= same_label and not diffs and sq == lab['quals'] and agree and agree_p
        # part C: per-member arithmetic
        bad_pp = bad_off = bad_ex = 0
        neq = 0
        for r in ok:
            m = r['meta']
            for k in PER_PAIR:
                if not close(r['per_pair'][k], r['excess'][k] / max(m['offdiag_pairs_FK'], 1), 1e-12):
                    bad_pp += 1
                if not close(r['excess'][k], r['z'][f'{k}_EX'], 1e-12):
                    bad_ex += 1
            if m['offdiag_pairs'] != m['pairs'] - m['same_start'] or m['offdiag_pairs_FK'] > m['offdiag_pairs']:
                bad_off += 1
            neq += m['offdiag_pairs_FK'] != m['offdiag_pairs']
        off = np.array([r['meta']['offdiag_pairs_FK'] for r in ok])
        log(f'   per-member arithmetic: per pair = excess/offdiag_FK mismatches {bad_pp}; excess vs _EX mismatches '
            f'{bad_ex}; offdiag identity failures {bad_off}; members with offdiag_FK < offdiag (OTHER->OTHER pairs) {neq}')
        log(f'   off-diagonal FK pairs: median {np.median(off):.1f}, q05 {quantile(off, .05):.1f}, q95 '
            f'{quantile(off, .95):.1f}, range [{off.min()}, {off.max()}]; r = median/448 = {np.median(off) / 448:.3f}')
    log('')
    # implication (section 7)
    trig = [n for n in ENS if mine[n]['ppr']['counts_as_tail']]
    unres = [n for n in ENS if mine[n]['lab']['label'] == 'UNRESOLVED']
    allsep = all(mine[n]['ppr']['separated'] for n in ENS) and not unres
    common = sorted(set.intersection(*[set(mine[n]['ppr']['separated_stats']) for n in ENS])) if allsep else []
    imp = {'fires': bool(trig), 'ensembles_counting_as_tail': trig, 'unresolved': unres,
           'all_b_above_sentence_allowed': allsep, 'per_pair_clause_statistics': common}
    log(f'IMPLICATION (own): {imp}')
    log(f'IMPLICATION stored: {run["implication"]}: {"AGREE" if imp == run["implication"] else "DISAGREE"}')
    agree_all &= imp == run['implication']
    log(f'ALL STORED DECISIONS REPRODUCED: {agree_all}')
    flush()

    # ------------------------------------------------------------ part F: descriptives
    log('')
    log('DESCRIPTIVES (not decision-bearing)')
    lbl = bref['cells']['labels']
    bcell = np.array(bref['cells']['obs']) - np.array(bref['cells']['null_mean'])
    top = sorted(((bcell[i, j], i, j) for i in range(len(lbl)) for j in range(len(lbl)) if i != j), reverse=True)[:6]
    log('B top six off-diagonal cells: ' + '; '.join(f'{lbl[i]}->{lbl[j]} {v:+.2f}' for v, i, j in top))
    for n in ENS:
        ok = mine[n]['lab']['ok']
        cm = np.mean([r['cell_excess'] for r in ok], axis=0)
        mt = sorted(((cm[i, j], i, j) for i in range(len(lbl)) for j in range(len(lbl)) if i != j), reverse=True)[:6]
        at_b = '; '.join(f'{lbl[i]}->{lbl[j]} {cm[i, j]:+.2f}' for _, i, j in top)
        log(f'  {n}: members at B\'s top six: {at_b} | members\' top six: '
            + '; '.join(f'{lbl[i]}->{lbl[j]} {v:+.2f}' for v, i, j in mt))
        # correlation of mean cell excess with B over off-diagonal cells (descriptive)
        mask = ~np.eye(len(lbl), dtype=bool)
        rr = np.corrcoef(cm[mask], bcell[mask])[0, 1]
        # per-member correlation with B
        pm = [np.corrcoef(np.array(r['cell_excess'])[mask], bcell[mask])[0, 1] for r in ok]
        log(f'     off-diagonal cell correlation with B: ensemble mean table r {rr:+.3f}; member tables median r '
            f'{np.nanmedian(pm):+.3f} [q05 {np.nanquantile(pm, .05):+.3f}, q95 {np.nanquantile(pm, .95):+.3f}]')
    log('Dose series (members\' medians; per pair = FK excess / off-diagonal FK pairs):')
    for n in ENS:
        ok = mine[n]['lab']['ok']
        f = lambda key: float(np.median([r['z'][key] for r in ok]))  # noqa: E731
        sh = run['ensembles'][n]['source_shares']['interior']
        log(f'  {n}: A(int) {sh["A"]:.3f}, F(int) {sh["F"]:.5f}; G2 {f("G2_FK"):+.2f}, ASYM {f("ASYM_FK"):+.2f}, G2L2 '
            f'{f("G2L2_FK"):+.2f}, X_ROW_S {f("X_ROW_S_FK"):+.2f}, SAME_RATIO '
            f'{np.median([r["meta"]["SAME_RATIO"] for r in ok]):.3f}, per pair G2 '
            f'{np.median([r["per_pair"]["G2_FK"] for r in ok]):.4f}, ASYM {np.median([r["per_pair"]["ASYM_FK"] for r in ok]):.4f}; '
            f'share G2>0 {np.mean([r["z"]["G2_FK"] > 0 for r in ok]):.3f}; G2L2 share >= B '
            f'{np.mean([r["z"]["G2L2_FK"] >= bref["G2L2_FK"]["z"] for r in ok]):.3f}')
    log('Margins at the bar (members at or beyond B; outside needs <= 4 of 1,000):')
    for n in ENS:
        lab, pp = mine[n]['lab'], mine[n]['pp']
        items = [f'z {k} {lab["pl"][k]["ge"] if lab["pl"][k]["side"] == "B above" else lab["pl"][k]["le"]}'
                 for k in ('G2_FK', 'ASYM_FK')]
        items += [f'pp {k} {pp[k]["ge"] if pp[k]["side"] == "B above" else pp[k]["le"]}' for k in PER_PAIR]
        log(f'  {n}: ' + ', '.join(items))
    log('Alternative B reference: the 5,000-draw record (descriptive only; the rule uses the 500-draw reference):')
    for n in ENS:
        ok = mine[n]['lab']['ok']
        zs = {k: place(brec[k]['z'], [r['z'][k] for r in ok]) for k in ('G2_FK', 'ASYM_FK')}
        pps = {k: place(brec[k]['excess_per_pair'], [r['per_pair'][k] for r in ok]) for k in PER_PAIR}
        log(f'  {n}: z G2 {status(zs["G2_FK"])} ({zs["G2_FK"]["ge"]} >= B), ASYM {status(zs["ASYM_FK"])} '
            f'({zs["ASYM_FK"]["ge"]} >= B); per pair G2 {status(pps["G2_FK"])} ({pps["G2_FK"]["ge"]} >= B), ASYM '
            f'{status(pps["ASYM_FK"])} ({pps["ASYM_FK"]["ge"]} >= B)')
    flush()

    # ------------------------------------------------------------ part E: provenance
    log('')
    log('PROVENANCE')
    pv = run['provenance']
    log(f'run git_head {pv["git_head"]}; lock_tag {pv["lock_tag_name"]} = {pv["lock_tag"]}; '
        f'rev-parse phase813-lock2 = {git("rev-parse", "phase813-lock2^{commit}")}; phase813-lock = '
        f'{git("rev-parse", "phase813-lock^{commit}")}; HEAD now {git("rev-parse", "HEAD")}')
    log(f'commits between lock2 and the run HEAD: {git("log", "--oneline", pv["lock_tag"] + ".." + pv["git_head"])}')
    log(f'files changed lock2..run HEAD: {git("diff", "--name-only", pv["lock_tag"], pv["git_head"]).split()}')
    log(f'files changed run HEAD..HEAD: {git("diff", "--name-only", pv["git_head"], "HEAD").split()}')
    log(f'changed_since_lock_checksums: {pv["changed_since_lock_checksums"]}; allow_unlocked {pv["allow_unlocked"]!r}; '
        f'timm commit {pv["timm_selfcitation_commit"]}')
    at_tag = json.loads(git('show', 'phase813-lock2:phases/PHASE_813_ALIGNED_COPY_LINE_STARTS/results/input_checksums813.json'))
    at_lock1 = json.loads(git('show', 'phase813-lock:phases/PHASE_813_ALIGNED_COPY_LINE_STARTS/results/input_checksums813.json'))
    wt = json.loads((RES / 'input_checksums813.json').read_text(encoding='utf-8'))
    log(f'input checksums: run {len(pv["checksums"])} files; equal to the file at phase813-lock2: '
        f'{pv["checksums"] == at_tag}; equal to the working-tree file: {pv["checksums"] == wt}; lock -> lock2 '
        f'differences: {sorted(k for k in set(at_tag) | set(at_lock1) if at_tag.get(k) != at_lock1.get(k))}')
    now = {}
    for k in pv['checksums']:
        p = ROOT / k
        now[k] = sha_file(p) if p.exists() else None
    diff = sorted(k for k in now if now[k] != pv['checksums'][k])
    log(f'input files re-hashed now: {len(now)}; different from the run: {diff}')
    flush()

    # ------------------------------------------------------------ part D: independent recount from generated members
    log('')
    log('INDEPENDENT OBSERVED-SIDE RECOUNT')
    gen_ok = {}
    for n in ENS:
        p = ROOT / run['generated'][n]['file']
        h = sha_file(p) if p.exists() else None
        gen_ok[n] = h == run['generated'][n]['sha256']
        log(f'  {n}: generated file sha256 {"matches the run" if gen_ok[n] else "DIFFERENT or missing"} ({str(h)[:12]})')
    sk, merged = load_skeleton()
    groups = para_groups(sk, merged)
    rows_layout, pages, prev = [], {}, None
    for i, (ws, f, pi_) in enumerate(zip(sk['lines'], sk['folio'], sk['par_initial'])):
        pi = 1 if (i == 0 or pi_ or f != prev) else 0
        rows_layout.append(f'{pages.setdefault(f, len(pages))} {pi} {sum(1 for w in ws if w is not None)}')
        prev = f
    lay = hashlib.sha256(('\n'.join(rows_layout) + '\n').encode('utf-8')).hexdigest()
    blob = json.dumps({'lines': sk['lines'], 'folio': list(map(str, sk['folio'])),
                       'par_initial': [bool(x) for x in sk['par_initial']],
                       'keys': [list(map(str, k)) for k in sk['keys']]})
    skh = hashlib.sha256(blob.encode('utf-8')).hexdigest()
    log(f'  skeleton sha256 {"matches" if skh == run["skeleton_sha256"] else "DIFFERS"}; layout sha256 '
        f'{"matches" if lay == run["layout_sha256"] else "DIFFERS"}; lines {len(sk["lines"])}; kept paragraphs '
        f'{len(groups)}; merged lines {sum(merged)}')
    ob = observed(sk, groups, sk['lines'])
    bm = bref['meta']
    log(f'  B observed (own): {ob}')
    log(f'  B stored: interiors {bm["interiors"]}, lines {bm["lines"]}, pairs {bm["pairs"]}, same {bm["same_start"]}, '
        f'offdiag {bm["offdiag_pairs"]}, offdiag_FK {bm["offdiag_pairs_FK"]}, SAME_RATIO {bm["SAME_RATIO"]:.6f}, '
        f'unreadable {bm["unreadable_starts"]}, labels {bm["labels_FK"]}')
    nonini = [i for i, r in enumerate(rows_layout) if r.split()[1] == '0']
    inter = interior_idx(groups)
    log(f'  interior lines {len(inter)}; non-initial lines {len(nonini)}')
    keys = ('interiors', 'lines', 'pairs', 'same_start', 'offdiag_pairs', 'offdiag_pairs_FK', 'unreadable_starts')
    byk = {(r['e'], r['m']): r for r in rows if r['rep'] == 0}
    for e, n in enumerate(ENS):
        if not gen_ok[n]:
            log(f'  {n}: skipped (generated file does not match the run)')
            continue
        mism = defaultdict(int)
        ties = 0
        rawsha = []
        A_int = []
        with open(ROOT / run['generated'][n]['file'], 'rb') as fh:
            for m, raw in enumerate(fh):
                if not raw.strip():
                    continue
                rawsha.append(hashlib.sha256(raw.rstrip(b'\r\n')).hexdigest())
                g = json.loads(raw.decode('utf-8'))
                r = byk[(e, m)]
                assert g['seed'] == r['seed']
                placed = place_lines(sk, g['lines'])
                if hashlib.sha256(json.dumps(placed).encode('utf-8')).hexdigest()[:16] != r['hash']:
                    mism['lines_hash'] += 1
                o = observed(sk, groups, placed)
                ties += o['tie_at_10']
                for k in keys:
                    if o[k] != r['meta'][k]:
                        mism[k] += 1
                if not close(o['SAME_RATIO'], r['meta']['SAME_RATIO'], 1e-9):
                    mism['SAME_RATIO'] += 1
                if o['labels_FK'] != r['labels_FK']:
                    mism['labels_FK'] += 1
                s = shares(sk, g, nonini, inter)
                A_int.append(s['interior']['A'])
                for pop, ss, rs in (('all', s, r['shares']), ('interior', s['interior'], r['shares']['interior'])):
                    for k in ('A', 'I', 'F', 'calls_mean', 'A_keeps_first_glyph', 'lines'):
                        if not close(ss[k], rs[k], 1e-12):
                            mism[f'shares_{pop}_{k}'] += 1
                del g, placed
        log(f'  {n}: {len(rawsha)} members; member sha256 list matches run: {rawsha == run["generated"][n]["member_sha256"]}; '
            f'mismatches {dict(mism) if mism else "none"}; FK ties at rank 10: {ties}; mean interior A {np.mean(A_int):.4f} '
            f'(stored {run["ensembles"][n]["source_shares"]["interior"]["A"]:.4f})')
        flush()

    # ------------------------------------------------------------ attempt 1 vs attempt 2
    log('')
    log('ATTEMPT 1 vs ATTEMPT 2')
    a1 = json.loads((RES / 'audit' / 'attempt1' / 'run813_attempt1.json').read_text(encoding='utf-8'))
    r1 = json.loads((RES / 'audit' / 'attempt1' / 'run813_attempt1_members.json').read_text(encoding='utf-8'))
    log(f'attempt 1 provenance: git_head {a1["provenance"]["git_head"]}, lock_tag {a1["provenance"]["lock_tag"]}, '
        f'changed {a1["provenance"]["changed_since_lock_checksums"]}')
    for n in ENS:
        log(f'  {n}: generated sha256 attempt 1 == attempt 2: {a1["generated"][n]["sha256"] == run["generated"][n]["sha256"]}; '
            f'errors {a1["generated"][n].get("errors")}')
    log(f'  skeleton/layout hashes equal: {a1["skeleton_sha256"] == run["skeleton_sha256"]}, '
        f'{a1["layout_sha256"] == run["layout_sha256"]}')

    def strip(x):
        if isinstance(x, dict):
            return {k: strip(v) for k, v in x.items() if k not in ('pid', 'sec', 'exact_sec')}
        if isinstance(x, list):
            return [strip(v) for v in x]
        return x
    bsame = all(json.dumps(strip(a1['B'][k]), sort_keys=True) == json.dumps(strip(run['B'][k]), sort_keys=True)
                for k in a1['B'])
    log(f'  B blocks written by attempt 1 {sorted(a1["B"])}: identical (timing removed) {bsame}')
    idx2 = {(r['e'], r['m'], r['rep']): r for r in rows}
    same = sum(json.dumps(strip(r), sort_keys=True) == json.dumps(strip(idx2[(r['e'], r['m'], r['rep'])]), sort_keys=True)
               for r in r1 if (r['e'], r['m'], r['rep']) in idx2)
    ms = sorted(r['m'] for r in r1)
    log(f'  attempt-1 rows {len(r1)}; ensembles {sorted({r["e"] for r in r1})}; status {sorted({r["status"] for r in r1})}; '
        f'm {ms[0]}..{ms[-1]} ({len(set(ms))} unique); identical to attempt 2 (timing removed): {same}')
    flush()


if __name__ == '__main__':
    main()
