#!/usr/bin/env python3
"""PHASE_793 run.

  python run793.py --dry      every reference text's words shuffled through the whole text before it is laid out,
                              and Currier A's interiors permuted: no real word order is read. -> results/dryrun/
  python run793.py --locked   the one confirmatory run. Refuses unless tag phase793-lock exists, the locked files are
                              unchanged since it, the reference corpus has its recorded SHA-256, and no final
                              results file exists. Results are written to a .partial file and renamed at the end.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent
sys.path.insert(0, str(HERE))
import ref793 as R  # noqa: E402
P, W1, L6 = R.P, R.W1, R.L6

DRY = '--dry' in sys.argv
LOCKED = '--locked' in sys.argv
if DRY == LOCKED:
    sys.exit('give exactly one of --dry, --locked')
NPERM_A = 300 if DRY else 5000      # Currier A itself
NPERM_T = 100 if DRY else 1000      # each primary reference segment
NPERM_V = 100 if DRY else 200       # descriptive texts and variants
WORKERS = 4
SEED = 7930
TAG = 'phase793-lock'
MAX_DROPPED = 0.10                  # primary set: the cleaning may drop at most this share of written characters
LENIENCY = 0.001                    # bits; PHASE_791/792 calibration, A's exact position profile (P0): mean J excess
                                    # +0.0009 (cal791), mean T2 excess +0.0004 (cal792); rounded up
FINAL = 'phase793_results.json'
LOCKED_FILES = ['scripts/ref793.py', 'scripts/run793.py', 'PRE_REGISTRATION.md',
                '../PHASE_792_A_JUNCTION_WORD_PAIRS/scripts/wp792.py',
                '../PHASE_791_A_JUNCTION_COUPLING/scripts/wj791.py',
                '../PHASE_786_LINE_START_AVOIDANCE/scripts/ls786.py',
                '../../data/transcriptions/reference/ZL_official.txt',
                '../../sources/antidotarium_nicolai/antidotarium_nicolai_latin_plain.txt',
                '../../sources/antidotarium_nicolai/antidotarium_nicolai_dutch.txt']
Q = {'Q1': ('J', 'J_norm', 'J_coarse'), 'Q2': ('T2', 'T2_norm', 'T2_coarse')}


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def check_lock():
    for f in LOCKED_FILES:
        full = (PHASE / f).resolve().relative_to(R.ROOT).as_posix()
        if subprocess.run(['git', 'cat-file', '-e', f'{TAG}:{full}'], cwd=R.ROOT).returncode != 0:
            sys.exit(f'{full} not in {TAG}')
    if subprocess.run(['git', 'diff', '--quiet', TAG, '--'] + LOCKED_FILES, cwd=PHASE).returncode != 0:
        sys.exit(f'{TAG} missing, or locked files changed since it')
    if (PHASE / 'results' / FINAL).exists():
        sys.exit('the locked run has already been made')


def val(m, key):
    """Scalar value of a statistic in a measure dict (excess for test results, the number for normalised ones)."""
    x = m[key]
    return x['excess'] if isinstance(x, dict) else float(x)


# ------------------------------------------------------------------ workers
_D = {}


def setup():
    """Small per-worker state only. Texts are never loaded here: each task carries its own slice."""
    if _D:
        return _D
    idle()
    a = W1.usable(W1.load_zl('A'))
    cnt = np.array(sorted(Counter(w for l in a for w in l).values(), reverse=True), float)
    _D.update(skelA=R.skeleton('A'), skelB=R.skeleton('B'), share=float(cnt[:R.A_TOP].sum() / cnt.sum()))
    return _D


def text_words(raw, name, clean=None):
    ws = R.stream(raw) if clean is None else R.stream(raw, clean)
    if DRY:
        o = np.random.default_rng(int(hashlib.md5(name.encode()).hexdigest()[:8], 16)).permutation(len(ws))
        ws = [ws[i] for i in o]
    return ws


def task(args):
    kind, name, start, i, seg, attested = args
    d = setup()
    rng = np.random.default_rng([SEED, sum(map(ord, name)) % 100003, i, len(kind)])
    t0 = time.time()
    skel = d['skelB'] if kind == 'bskel' else d['skelA']
    inter = [l[1:-1] for l in R.wrap(seg, skel)]
    if kind == 'main':
        out = R.measure(inter, list, rng, NPERM_T, d['share'], attested=attested)
        out['chunked'] = R.measure([l[1:-1] for l in R.wrap(R.rechunk(seg, rng), skel)], list, rng, NPERM_V,
                                   d['share'], full=False)['J']
    else:  # 'desc', 'nfc', 'bskel'
        out = R.measure(inter, list, rng, NPERM_V * (2 if kind == 'desc' else 1), d['share'])
    out['start'] = start
    out['seconds'] = time.time() - t0
    return kind, name, i, out


# ------------------------------------------------------------------ labels
def place(a, vals, nseg, sd, lenient):
    """A's value among the texts' values, with a margin for sampling error and the band null's leniency in A."""
    vals, nseg = np.asarray(vals, float), np.asarray(nseg)
    hi, lo = int(np.argmax(vals)), int(np.argmin(vals))
    m_hi = 2 * sd * np.sqrt(1 + 1 / nseg[hi]) + lenient
    m_lo = 2 * sd * np.sqrt(1 + 1 / nseg[lo]) + lenient
    if a > vals[hi] + m_hi:
        lab = 'ABOVE EVERY LANGUAGE TEXT'
    elif a < vals[lo] - m_lo:
        lab = 'BELOW EVERY LANGUAGE TEXT'
    elif abs(a - vals[hi]) <= m_hi:
        lab = 'AT THE TOP EDGE OF THE RANGE'
    elif abs(a - vals[lo]) <= m_lo:
        lab = 'AT THE BOTTOM EDGE OF THE RANGE'
    else:
        lab = 'WITHIN THE RANGE OF LANGUAGE TEXTS'
    return {'label': lab, 'A': float(a), 'rank': int(1 + (vals > a).sum()), 'of': len(vals) + 1,
            'max': float(vals[hi]), 'min': float(vals[lo]), 'median': float(np.median(vals)),
            'margin_hi': float(m_hi), 'margin_lo': float(m_lo), 'sd_seg': float(sd)}


def final_label(per_unit):
    """per_unit: {unit choice: {scale: placing}}. All six placings agree -> that label; the three scales agree within
    each unit choice but the unit choices differ -> DEPENDS ON UNITS; otherwise DEPENDS ON SCALE."""
    within = {u: {p['label'] for p in sc.values()} for u, sc in per_unit.items()}
    if all(len(s) == 1 for s in within.values()):
        labs = {next(iter(s)) for s in within.values()}
        return labs.pop() if len(labs) == 1 else 'DEPENDS ON UNITS'
    return 'DEPENDS ON SCALE'


def main():
    if LOCKED:
        check_lock()
    if not R.gb_sha_ok():
        sys.exit('reference corpus zip does not have the recorded SHA-256')
    idle()
    res_dir = PHASE / 'results' / ('dryrun' if DRY else '')
    res_dir.mkdir(parents=True, exist_ok=True)
    log = open(res_dir / 'phase793_log.txt', 'w', encoding='utf-8')
    out = {'mode': 'dry' if DRY else 'locked', 'seed': SEED, 'nperm': [NPERM_A, NPERM_T, NPERM_V]}

    def say(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + '\n')
        log.flush()

    def save():
        json.dump(out, open(res_dir / (FINAL + '.partial'), 'w'), indent=1, default=float)

    d = setup()
    needA, needB = sum(d['skelA']), sum(d['skelB'])
    say(f'Currier A skeleton: {len(d["skelA"])} lines, {needA} words; B skeleton {len(d["skelB"])} lines, {needB} words; '
        f'frequent-word share {d["share"]:.4f}')

    def line(name, m):
        s = f'{name[:62]:62s} K {m["K"]:3d} cut {m["k_cut"]:3d}  J {val(m, "J"):+.4f} (z {m["J"]["z"]:+5.1f})'
        if 'T2' in m:
            s += (f'  T2 {val(m, "T2"):+.4f} (z {m["T2"]["z"]:+5.1f}, N {m["T2"]["N_obs"]}/{m["T2"]["N_null_mean"]:.0f}'
                  f'->{m["T2"]["N_star"]})  norm {m["J_norm"]:+.4f} {m["T2_norm"]:+.4f}  coarse {val(m, "J_coarse"):+.4f} '
                  f'{val(m, "T2_coarse"):+.4f}  H z {m["H"]["z"]:+5.1f}')
        return s + f'  D {val(m, "D"):+.4f}'

    # ---- Currier A on the same code path
    rng = np.random.default_rng(SEED)
    attested = {w for lang in ('A', 'B') for l in W1.load_zl(lang) for w in l}
    variants = {'A': (W1.load_zl('A'), L6.eva_units), 'A_eva_characters': (W1.load_zl('A'), list),
                'A_split_uncertain_spaces': (W1.load_zl('A', merge=False), L6.eva_units)}
    for key, (lines, units) in variants.items():
        inter = W1.usable(lines)
        if DRY:
            inter = [list(rng.permutation(l)) for l in inter]
        out[key] = R.measure(inter, units, rng, NPERM_A if key == 'A' else NPERM_T, d['share'],
                             attested=attested if key == 'A' else None)
        say(line(key, out[key]))
        if key == 'A':
            q = out[key]
            say(f'  A: T2 as in PHASE_792 (unequal counts) {val(q, "T2_plugin"):+.4f}; T1 equal counts {val(q, "T1"):+.4f}; '
                f'J without junctions whose joined form is an attested word {val(q, "J_noconcat"):+.4f} '
                f'({q["J_noconcat"]["N_obs"]} junctions)')
        save()

    # ---- reference texts, one at a time in the parent; each job carries only its slice
    texts = R.gb_texts()
    texts.update(R.antidotarium_texts())
    primary, desc, short, info, jobs = [], [], [], {}, []
    for n in sorted(texts):
        ws = text_words(texts[n], n)
        cat = R.category(n)
        info[n] = {'words': len(ws), 'dropped_share': R.dropped_share(texts[n]),
                   'median_len': float(np.median([len(w) for w in ws])) if ws else 0.0,
                   'max_len': max((len(w) for w in ws), default=0), 'language': n.split(' - ')[1]}
        if len(ws) < needA:
            short.append(n)
            continue
        is_primary = (cat in ('Historical', 'Modern') and '(Pinyin)' not in n and 'project source' not in n
                      and info[n]['dropped_share'] <= MAX_DROPPED)
        starts = R.segment_starts(len(ws), needA)
        if is_primary:
            primary.append(n)
            att = set(ws)
            jobs += [('main', n, s, i, ws[s:s + needA], att) for i, s in enumerate(starts)]
            if len(ws) >= needB:
                jobs.append(('bskel', n, 0, 0, ws[:needB], None))
        else:
            desc.append(n)
            jobs += [('desc', n, s, i, ws[s:s + needA], None) for i, s in enumerate(starts)]
        if cat in ('Historical', 'Modern'):
            wn = text_words(texts[n], n, R.clean_nfc)
            if len(wn) >= needA:
                jobs.append(('nfc', n, 0, 0, wn[:needA], None))
        del ws
    del texts
    out.update(primary=primary, descriptive=desc, too_short=short, text_info=info)
    say(f'primary language texts {len(primary)} ({len({info[n]["language"] for n in primary})} languages); '
        f'descriptive {len(desc)}; too short {len(short)}; {len(jobs)} jobs')
    for n in sorted(info, key=lambda n: -info[n]['dropped_share']):
        if info[n]['words'] >= needA:
            say(f'  {n[:74]:74s} words {info[n]["words"]:7d}  dropped {info[n]["dropped_share"]:.3f}  '
                f'len median {info[n]["median_len"]:.0f} max {info[n]["max_len"]:3d}  '
                f'{"PRIMARY" if n in primary else "descriptive"}')
    save()

    seg = {}
    t0 = time.time()
    with Pool(WORKERS, initializer=setup) as pool:
        for k, (kind, name, i, m) in enumerate(pool.imap_unordered(task, jobs)):
            seg.setdefault(kind, {}).setdefault(name, {})[i] = m
            if (k + 1) % 20 == 0 or k + 1 == len(jobs):
                say(f'  {k + 1}/{len(jobs)} jobs  [{time.time() - t0:.0f}s]')
                out['segments'] = seg
                save()

    # ---- per-text values (mean over segments) and between-segment SDs
    keys = ('J', 'J_norm', 'J_coarse', 'T2', 'T2_norm', 'T2_coarse', 'D', 'H', 'T1', 'T2_plugin', 'J_noconcat')

    def text_value(ms):
        ms = [ms[i] for i in sorted(ms)]
        v = {'n_segments': len(ms), 'K': float(np.mean([m['K'] for m in ms])),
             'k_cut': float(np.mean([m['k_cut'] for m in ms]))}
        for key in keys:
            if key in ms[0]:
                xs = [val(m, key) for m in ms]
                v[key], v[key + '_segsd'] = float(np.mean(xs)), float(np.std(xs, ddof=1)) if len(xs) > 1 else None
                if isinstance(ms[0][key], dict) and 'z' in ms[0][key]:
                    v[key + '_z'] = float(np.mean([m[key]['z'] for m in ms]))
        if 'chunked' in ms[0]:
            v['chunked_J'] = float(np.mean([m['chunked']['excess'] for m in ms]))
        return v
    tv = {kind: {n: text_value(ms) for n, ms in by.items()} for kind, by in seg.items()}
    out['text_values'] = tv
    save()

    mv = tv['main']
    say('--- primary language texts (mean over segments), by J excess')
    for n in sorted(mv, key=lambda n: -mv[n]['J']):
        v = mv[n]
        say(f'  {n[:66]:66s} s{v["n_segments"]} K {v["K"]:3.0f} cut {v["k_cut"]:3.0f}  J {v["J"]:+.4f} (z {v["J_z"]:+5.1f})  '
            f'T2 {v["T2"]:+.4f}  norm {v["J_norm"]:+.4f} {v["T2_norm"]:+.4f}  coarse {v["J_coarse"]:+.4f} {v["T2_coarse"]:+.4f}  '
            f'T2pl {v["T2_plugin"]:+.4f}  H z {v["H_z"]:+5.1f}  D {v["D"]:+.4f}  chunked {v["chunked_J"]:+.3f}')

    # ---- the pre-registered questions
    four = [n for n in primary if mv[n]['n_segments'] == 4]
    sd = {k: float(np.sqrt(np.mean([mv[n][k + '_segsd'] ** 2 for n in four]))) for k in keys if k in mv[primary[0]]}
    out['segment_sd'] = sd
    say('between-segment SD (pooled over the ' + str(len(four)) + ' four-segment texts): '
        + '  '.join(f'{k} {sd[k]:.4f}' for k in ('J', 'J_norm', 'J_coarse', 'T2', 'T2_norm', 'T2_coarse')))
    nseg = [mv[n]['n_segments'] for n in primary]
    for qn, ks in Q.items():
        per_unit = {}
        for u in ('A', 'A_eva_characters'):
            a = out[u]
            normA = min(a['H_first'], a['H_last'])
            per_unit[u] = {k: place(val(a, k), [mv[n][k] for n in primary], nseg, sd[k],
                                    LENIENCY / normA if k.endswith('_norm') else LENIENCY) for k in ks}
        lab = final_label(per_unit)
        out[qn] = {'label': lab, 'placings': per_unit}
        say(f'--- {qn} ({"size, J" if qn == "Q1" else "beyond the frequent words, T2 at equal junction counts"})')
        for u, sc in per_unit.items():
            for k, p in sc.items():
                say(f'  {u:17s} {k:10s} A {p["A"]:+.4f}  rank {p["rank"]:2d} of {p["of"]}  texts median {p["median"]:+.4f}, '
                    f'range {p["min"]:+.4f} to {p["max"]:+.4f}, margin {p["margin_hi"]:.4f}: {p["label"]}')
        say(f'  VERDICT {qn}: {lab}')
        save()

    # ---- descriptive
    langs = {}
    for n in primary:
        langs.setdefault(info[n]['language'], []).append(mv[n]['J'])
    out['per_language_max_J'] = {lg: float(max(v)) for lg, v in langs.items()}
    say(f'--- per language, largest J excess (descriptive; {len(langs)} languages): '
        + ', '.join(f'{lg} {v:+.3f}' for lg, v in sorted(out['per_language_max_J'].items(), key=lambda x: -x[1])))
    for kind, title in (('desc', 'descriptive texts (excluded by the inclusion rule, project sources, conlangs)'),
                        ('nfc', 'language texts, marks and digits kept (one segment)'),
                        ('bskel', "primary texts on Currier B's skeleton (one segment)")):
        if kind not in tv:
            continue
        say(f'--- {title}')
        for n in sorted(tv[kind], key=lambda n: -tv[kind][n]['J']):
            v = tv[kind][n]
            say(f'  {n[:66]:66s} K {v["K"]:3.0f}  J {v["J"]:+.4f} (z {v["J_z"]:+5.1f})  T2 {v["T2"]:+.4f}  '
                f'norm {v["J_norm"]:+.4f} {v["T2_norm"]:+.4f}  coarse {v["J_coarse"]:+.4f} {v["T2_coarse"]:+.4f}  H z {v["H_z"]:+5.1f}')
    rng = np.random.default_rng(SEED + 1)
    lb = W1.usable(W1.load_zl('B'))
    if DRY:
        lb = [list(rng.permutation(l)) for l in lb]
    out['B'] = R.measure(lb, L6.eva_units, rng, NPERM_T, d['share'])
    say(line("Currier B (descriptive; its own skeleton)", out['B']))
    save()
    os.replace(res_dir / (FINAL + '.partial'), res_dir / FINAL)
    say('done')


if __name__ == '__main__':
    main()
