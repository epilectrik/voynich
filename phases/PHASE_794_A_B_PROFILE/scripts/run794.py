#!/usr/bin/env python3
"""PHASE_794 run.

  python run794.py --calib    null splits: random page halves of one group (six groups, 20 splits each), compared
                              with the contrast machinery at 0.5 x the smaller half; logs only the rates of 95% and
                              99% intervals clear of zero, interval widths, and the interval level each statistic
                              earns under the pre-registered rule. -> results/calib/
  python run794.py --dry      page contents shuffled among all A and B pages before grouping (every group a random
                              mixture): checks the code path. -> results/dryrun/
  python run794.py --locked   the one confirmatory run (tag phase794-lock; locked files unchanged; no final results,
                              partial results or log in results/). Results go to a .partial file, renamed at the end.
"""
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent
sys.path.insert(0, str(HERE))
import ab794 as S  # noqa: E402

MODE = [m for m in ('--calib', '--dry', '--locked') if m in sys.argv]
if len(MODE) != 1:
    sys.exit('give exactly one of --calib, --dry, --locked')
MODE = MODE[0][2:]
R = {'calib': 300, 'dry': 100, 'locked': 1000}[MODE]
CHUNK = 50
WORKERS = 4
SEED = 7940
TAG = 'phase794-lock'
FRACTION = 0.5      # a contrast's W = FRACTION x its smaller group's words (rounded down to 50)
RATIO = 0.5         # a contrast carries the A-B difference if |delta| >= RATIO x the reference difference at its W
# Interval level per classified statistic, set from the calibration before the lock (95, 99, or None = descriptive)
# (results/calib, 120 null splits: 95% false rate <= 7.5% -> 95; else 99% rate <= 5% -> 99; else None)
LEVELS = {'WLEN': 99, 'TOP20': 95, 'HF': None, 'HL': 99, 'J': 95, 'JT2': 95, 'START': 95, 'END': 95, 'REP': 95}
LEVELS_SET = True
FINAL = 'phase794_results.json'
LOCKED_FILES = ['scripts/ab794.py', 'scripts/run794.py', 'PRE_REGISTRATION.md',
                '../PHASE_786_LINE_START_AVOIDANCE/scripts/ls786.py',
                '../../data/transcriptions/reference/ZL_official.txt']
CALIB_GROUPS = ('A_H1', 'A_P1', 'B_H', 'B_H2', 'B_B2', 'B_S3')


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def check_lock():
    root = PHASE.parents[1]
    for f in LOCKED_FILES:
        full = (PHASE / f).resolve().relative_to(root).as_posix()
        if subprocess.run(['git', 'cat-file', '-e', f'{TAG}:{full}'], cwd=root).returncode != 0:
            sys.exit(f'{full} not in {TAG}')
    if subprocess.run(['git', 'diff', '--quiet', TAG, '--'] + LOCKED_FILES, cwd=PHASE).returncode != 0:
        sys.exit(f'{TAG} missing, or locked files changed since it')
    res = PHASE / 'results'
    for f in (FINAL, FINAL + '.partial', 'phase794_log.txt'):
        if (res / f).exists():
            sys.exit(f'results/{f} exists: the locked run has already been started')
    if not LEVELS_SET:
        sys.exit('interval levels not set from the calibration')


_D = {}


def setup():
    if _D:
        return _D
    idle()
    pages = S.load_pages()
    if MODE == 'dry':
        keys = sorted(p for p, d in pages.items() if d['L'] in ('A', 'B'))
        perm = np.random.default_rng(1).permutation(len(keys))
        contents = [(pages[keys[i]]['lines'], pages[keys[i]]['cut']) for i in perm]
        for k, (c, cu) in zip(keys, contents):
            pages[k] = dict(pages[k], lines=c, cut=cu)
    _D['pages'] = pages
    _D['groups'] = {g: sorted(S.group_pages(pages, g)) for g in S.GROUPS}
    return _D


def task(args):
    """Subsample replicates of one contrast: (name, list1, list2, W, seed, n) -> (name, list of (s1, s2))."""
    name, l1, l2, W, seed, n = args
    d = setup()
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        a = S.stats(*S.subsample(d['pages'], l1, W, rng), rng)
        b = S.stats(*S.subsample(d['pages'], l2, W, rng), rng)
        out.append((a, b))
    return name, out


def summarise(reps, W, n1, n2):
    """reps: (s1, s2) pairs, each from m words drawn without replacement from groups of n1 and n2 words (m = W, or
    min(HEAD, W) for the head statistics). A group's value is the mean over replicates; the uncertainty of that mean
    is estimated by scaling replicate deviations by sqrt(m / (n - m)) (half-sampling / delete-d estimator). The
    interval of the difference is the percentile interval of the scaled differences."""
    res = {}
    for k in S.STATS:
        a = np.array([r[0][k] for r in reps], float)
        b = np.array([r[1][k] for r in reps], float)
        ok = ~np.isnan(a) & ~np.isnan(b)
        if ok.sum() < 10:
            res[k] = None
            continue
        a, b = a[ok], b[ok]
        m = min(S.HEAD, W) if k in S.HEAD_STATS else W
        c1, c2 = np.sqrt(m / max(n1 - m, 1)), np.sqrt(m / max(n2 - m, 1))
        ma, mb = a.mean(), b.mean()
        dlt = (mb + (b - mb) * c2) - (ma + (a - ma) * c1)
        lv = LEVELS.get(k) or 99
        res[k] = {'g1': float(ma), 'g2': float(mb), 'delta': float(mb - ma), 'level': lv, 'n': int(ok.sum()),
                  'lo95': float(np.percentile(dlt, 2.5)), 'hi95': float(np.percentile(dlt, 97.5)),
                  'lo99': float(np.percentile(dlt, 0.5)), 'hi99': float(np.percentile(dlt, 99.5)),
                  'scale': [float(c1), float(c2)]}
        res[k]['lo'], res[k]['hi'] = res[k][f'lo{lv}'], res[k][f'hi{lv}']
    return res


def clear(r, which=''):
    return r is not None and (r['lo' + which] > 0 or r['hi' + which] < 0)


def state(r, sign, size):
    """CARRIES / DOES NOT CARRY / INCONCLUSIVE, against a reference difference of the given sign and size."""
    if r is None:
        return 'INCONCLUSIVE'
    if clear(r) and np.sign(r['delta']) == sign and abs(r['delta']) >= RATIO * size:
        return 'CARRIES'
    bound = r['hi'] if sign > 0 else -r['lo']          # the interval's bound in the reference direction
    if bound < RATIO * size:
        return 'DOES NOT CARRY'
    return 'INCONCLUSIVE'


def classify(res):
    out = {}
    for k in S.CLASSIFIED:
        if LEVELS_SET and LEVELS.get(k) is None:
            out[k] = {'label': 'DESCRIPTIVE ONLY (failed calibration)'}
            continue
        ref = res['all'][k]
        if ref is None or not clear(ref):
            lab = ('NO OVERALL A-B DIFFERENCE, BUT HERBAL A AND B DIFFER (MASKED)' if clear(res['HH'][k])
                   else 'NO A-B DIFFERENCE')
            out[k] = {'label': lab}
            continue
        sign = np.sign(ref['delta'])
        st = {'HH': state(res['HH'][k], sign, abs(res['all_HH'][k]['delta'])),
              's1': state(res['s1'][k], sign, abs(res['all_s'][k]['delta'])),
              's2': state(res['s2'][k], sign, abs(res['all_s'][k]['delta']))}
        subj_c = [c for c in ('s1', 's2') if st[c] == 'CARRIES']
        if st['HH'] == 'CARRIES' and all(st[c] == 'DOES NOT CARRY' for c in ('s1', 's2')):
            lab = 'FOLLOWS LANGUAGE/SCRIBE'
        elif subj_c and st['HH'] == 'DOES NOT CARRY':
            lab = 'FOLLOWS SUBJECT'
        elif subj_c and st['HH'] == 'CARRIES':
            lab = 'BOTH'
        else:
            lab = 'UNRESOLVED'
        out[k] = {'label': lab, 'states': st}
    fam = {}
    for f, members in S.FAMILIES.items():
        members = [m for m in members if not out[m]['label'].startswith('DESCRIPTIVE')]   # descriptive-only dropped
        if not members:
            fam[f] = 'DESCRIPTIVE ONLY'
            continue
        labs = {out[m]['label'] for m in members}
        fam[f] = labs.pop() if len(labs) == 1 else 'MIXED (' + ', '.join(f'{m} {out[m]["label"]}' for m in members) + ')'
    differing = [f for f, l in fam.items() if not (l.startswith('NO ') or l.startswith('DESCRIPTIVE'))]
    n = len(differing)
    lang = sum(fam[f] == 'FOLLOWS LANGUAGE/SCRIBE' for f in differing)
    subj = sum(fam[f] == 'FOLLOWS SUBJECT' for f in differing)
    if n and lang >= 2 * n / 3:
        overall = 'MOSTLY FOLLOWS LANGUAGE/SCRIBE'
    elif n and subj >= 2 * n / 3:
        overall = 'MOSTLY FOLLOWS SUBJECT'
    elif n:
        overall = 'MIXED'
    else:
        overall = 'NO A-B DIFFERENCE IN ANY FAMILY'
    return out, fam, {'overall': overall, 'families_with_difference': n, 'language': lang, 'subject': subj}


def main():
    if MODE == 'locked':
        check_lock()
    idle()
    sub = {'calib': 'calib', 'dry': 'dryrun', 'locked': ''}[MODE]
    res_dir = PHASE / 'results' / sub
    res_dir.mkdir(parents=True, exist_ok=True)
    log = open(res_dir / 'phase794_log.txt', 'w', encoding='utf-8')
    out = {'mode': MODE, 'seed': SEED, 'R': R, 'levels': LEVELS, 'ratio': RATIO, 'head': S.HEAD}

    def say(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + '\n')
        log.flush()

    def save():
        json.dump(out, open(res_dir / (FINAL + '.partial'), 'w'), indent=1, default=float)

    d = setup()
    pages, groups = d['pages'], d['groups']
    sizes = {}
    for g in S.GROUPS:
        ls = [l for p in groups[g] for l in pages[p]['lines']]
        cu = [c for p in groups[g] for c in pages[p]['cut']]
        sizes[g] = {'pages': len(groups[g]), 'words': S.n_words(pages, groups[g]), 'lines': len(ls),
                    'words_per_line': float(np.mean([len(l) for l in ls])) if ls else 0.0,
                    'cut_lines': int(sum(cu))}
    out['sizes'] = sizes
    for g, v in sizes.items():
        say(f'  {g:6s} pages {v["pages"]:3d}  lines {v["lines"]:5d}  words {v["words"]:6d}  '
            f'words/line {v["words_per_line"]:.1f}  lines cut at a drawing {v["cut_lines"]}')

    def wpair(n1, n2):
        return int(FRACTION * min(n1, n2) // 50 * 50)
    say(f'each contrast at W = {FRACTION} x its smaller group (rounded down to 50); TOP20, HF, HL, REP on the first '
        f'{S.HEAD} words of each sample')

    rng = np.random.default_rng(SEED)
    jobs = []
    if MODE == 'calib':
        out['splits'] = []
        for g in CALIB_GROUPS:
            pl = groups[g]
            for i in range(20):
                p = list(rng.permutation(pl))
                h1, h2 = sorted(p[:len(p) // 2]), sorted(p[len(p) // 2:])
                n1, n2 = S.n_words(pages, h1), S.n_words(pages, h2)
                Wc = wpair(n1, n2)
                name = f'{g}_split{i}'
                out['splits'].append({'name': name, 'W': Wc, 'n1': n1, 'n2': n2})
                jobs += [(name, h1, h2, Wc, int(rng.integers(2**31)), CHUNK) for _ in range(R // CHUNK)]
    else:
        Wc = {}
        for c, (g1, g2, _, _, rule) in S.CONTRASTS.items():
            if rule == 'half':
                Wc[c] = wpair(sizes[g1]['words'], sizes[g2]['words'])
        Wc['all_HH'] = Wc['HH']
        Wc['all_s'] = min(Wc['s1'], Wc['s2'])
        out['W_contrast'] = Wc
        for c, (g1, g2, _, _, _) in S.CONTRASTS.items():
            if groups[g1] and groups[g2]:
                jobs += [(c, groups[g1], groups[g2], Wc[c], int(rng.integers(2**31)), CHUNK) for _ in range(R // CHUNK)]
    say(f'{len(jobs)} jobs of {CHUNK} replicates')
    reps = {}
    t0 = time.time()
    with Pool(WORKERS, initializer=setup) as pool:
        for k, (name, r) in enumerate(pool.imap_unordered(task, jobs)):
            reps.setdefault(name, []).extend(r)
            if (k + 1) % 10 == 0 or k + 1 == len(jobs):
                say(f'  {k + 1}/{len(jobs)} jobs  [{time.time() - t0:.0f}s]')

    if MODE == 'calib':
        cal = {k: {'clear95': 0, 'clear99': 0, 'w95': [], 'w99': [], 'by_group95': {}} for k in S.CLASSIFIED}
        n = 0
        for sp in out['splits']:
            res = summarise(reps[sp['name']], sp['W'], sp['n1'], sp['n2'])
            n += 1
            g = sp['name'].split('_split')[0]
            for k in S.CLASSIFIED:
                r = res[k]
                if r is None:
                    continue
                cal[k]['clear95'] += clear(r, '95')
                cal[k]['clear99'] += clear(r, '99')
                cal[k]['w95'].append(r['hi95'] - r['lo95'])
                cal[k]['w99'].append(r['hi99'] - r['lo99'])
                cal[k]['by_group95'][g] = cal[k]['by_group95'].get(g, 0) + clear(r, '95')
        say(f'null splits (random page halves of the same group, {n} splits): intervals clear of zero')
        level = {}
        for k in S.CLASSIFIED:
            v = cal[k]
            r95, r99 = v['clear95'] / n, v['clear99'] / n
            level[k] = 95 if r95 <= 0.075 else (99 if r99 <= 0.05 else None)
            v.update(n=n, median_width95=float(np.median(v.pop('w95'))), median_width99=float(np.median(v.pop('w99'))),
                     level=level[k])
            say(f'  {k:6s} 95%: {v["clear95"]:3d} of {n} ({r95:.3f}; by group {v["by_group95"]})  99%: {v["clear99"]:3d} '
                f'({r99:.3f})  widths {v["median_width95"]:.4f} / {v["median_width99"]:.4f}  -> level {level[k]}')
        out['calibration'] = cal
        out['levels_earned'] = level
    else:
        res = {c: summarise(r, out['W_contrast'][c], sizes[S.CONTRASTS[c][0]]['words'],
                            sizes[S.CONTRASTS[c][1]]['words']) for c, r in reps.items()}
        out['contrasts'] = res
        for c in S.CONTRASTS:
            if c not in res:
                continue
            g1, g2, desc = S.CONTRASTS[c][:3]
            say(f'--- {c}: {g1} -> {g2}  ({desc}; W {out["W_contrast"][c]})')
            for k in S.STATS:
                r = res[c][k]
                if r is None:
                    say(f'  {k:6s} (too few)')
                    continue
                say(f'  {k:6s} {r["g1"]:+9.4f} -> {r["g2"]:+9.4f}   delta {r["delta"]:+.4f}   95% {r["lo95"]:+.4f} to '
                    f'{r["hi95"]:+.4f}   99% {r["lo99"]:+.4f} to {r["hi99"]:+.4f}' + ('  *' if clear(r) else ''))
        cls, fam, overall = classify(res)
        out['classification'], out['families'], out['overall'] = cls, fam, overall
        say('--- classification (pre-registered rule)')
        for k in S.CLASSIFIED:
            say(f'  {k:6s} {cls[k]["label"]}' + (f'   {cls[k]["states"]}' if 'states' in cls[k] else ''))
        say('--- families')
        for f, l in fam.items():
            say(f'  {f:13s} {l}')
        say(f'  OVERALL: {overall["overall"]}  ({overall["language"]} language/scribe, {overall["subject"]} subject, '
            f'of {overall["families_with_difference"]} families with an A-B difference)')
        save()

        full = {g: [l for p in groups[g] for l in pages[p]['lines']] for g in S.GROUPS if groups[g]}
        desc = {}
        for c, (g1, g2, _, _, _) in S.CONTRASTS.items():
            if g1 in full and g2 in full and c not in ('all_HH', 'all_s'):
                desc[c] = {'JS_first': S.js(S.edge_counts(full[g1], 'first'), S.edge_counts(full[g2], 'first')),
                           'JS_last': S.js(S.edge_counts(full[g1], 'last'), S.edge_counts(full[g2], 'last')),
                           'overlap_2_in_1': S.overlap(full[g1], full[g2]),
                           'overlap_1_in_2': S.overlap(full[g2], full[g1])}
        out['descriptive'] = desc
        say('--- whole groups (descriptive): edge-unit JS divergence (bits), vocabulary overlap')
        for c, v in desc.items():
            say(f'  {c:4s} JS first {v["JS_first"]:.4f}  JS last {v["JS_last"]:.4f}  '
                f'tokens of g2 whose type is in g1 {v["overlap_2_in_1"]:.3f}  of g1 in g2 {v["overlap_1_in_2"]:.3f}')
    save()
    os.replace(res_dir / (FINAL + '.partial'), res_dir / FINAL)
    say('done')


if __name__ == '__main__':
    main()
