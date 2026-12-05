# -*- coding: utf-8 -*-
"""PHASE_801 (exploratory): do the opening words of an entry recur in that entry more than words from its interior?

In real entry books the heading names the topic (a plant, a disease, a month) and the name recurs in the entry. The
probe measures that "head echo" on the PHASE_800 comparison works, in plain form and under the PHASE_800 encoding
forms, then on Voynich units (folios and paragraphs).

Statistic, per entry (identical rule on both sides):
  entries shorter than MIN_LEN tokens are dropped; longer ones are cut to their first MAX_LEN tokens.
  windows of H tokens: the head [0, H) and every full interior window [jH, jH + H), j >= 1.
  private: the key occurs in no other entry of the work (or Voynich unit set).
  echo(W) = share of W's positions whose key is private and occurs again in the entry outside W.
  D = echo(head) - mean echo(interior windows).
  Also reported: priv(W) (share private) and rec(W) = echo / priv (recurrence of the private keys).
Levels (match keys): real books -- exact; open (opening mark 'O:' removed); stem (opening mark and spelling variant
removed). Voynich -- exact; open (the library's articulator removed); middle (the library's MIDDLE).

Usage: python probe801.py --real | --voynich | --all
"""
import argparse
import importlib.util
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
PH = Path(__file__).resolve().parents[1]
OUT = PH / 'results'
sys.path.insert(0, str(ROOT))

H = 8
MIN_LEN, MAX_LEN = 40, 120
SEEDS = (801, 802, 803, 804, 805)
N_BOOT = 2000


def _idle():
    try:
        import psutil
        p = psutil.Process()
        p.nice(psutil.IDLE_PRIORITY_CLASS if hasattr(psutil, 'IDLE_PRIORITY_CLASS') else 19)
    except Exception:
        pass


def load_s1():
    p = ROOT / 'phases' / 'PHASE_800_ENTRY_ORGANIZATION_GENRE' / 'scripts' / 'stage1_800.py'
    spec = importlib.util.spec_from_file_location('p801_s1', p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['p801_s1'] = mod
    spec.loader.exec_module(mod)
    return mod


# ================================================================================================ statistic
def prep(entries):
    return [e[:MAX_LEN] for e in entries if len(e) >= MIN_LEN]


def entry_stats(entries, keyf):
    """entries: lists of tokens (already cut). Returns per-entry arrays (echo_head, echo_int, priv_head, priv_int)."""
    keyed = [[keyf(t) for t in e] for e in entries]
    df = Counter()
    for e in keyed:
        df.update(set(e))
    rows = []
    for e in keyed:
        cnt = Counter(e)
        nwin = len(e) // H
        vals = []
        for j in range(nwin):
            w = e[j * H:(j + 1) * H]
            cw = Counter(w)
            priv = [df[k] == 1 for k in w]
            echo = [p and (cnt[k] - cw[k]) >= 1 for k, p in zip(w, priv)]
            vals.append((sum(echo) / H, sum(priv) / H))
        head = vals[0]
        inter = np.array(vals[1:])
        rows.append((head[0], inter[:, 0].mean(), head[1], inter[:, 1].mean()))
    return np.array(rows)


def summarize(rows, rng=None):
    eh, ei, ph, pi = rows.T
    d = eh - ei
    out = {'n': int(len(rows)), 'echo_head': float(eh.mean()), 'echo_int': float(ei.mean()), 'D': float(d.mean()),
           'priv_head': float(ph.mean()), 'priv_int': float(pi.mean()),
           'rec_head': float(eh.sum() / ph.sum()) if ph.sum() else float('nan'),
           'rec_int': float(ei.sum() / pi.sum()) if pi.sum() else float('nan'),
           'share_D_pos': float((d > 0).mean()), 'share_D_neg': float((d < 0).mean())}
    if rng is not None and len(d) > 1:
        bs = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(N_BOOT)])
        out['D_ci'] = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
    return out


# ================================================================================================ real books
REAL_LEVELS = {
    'exact': lambda t: t,
    'open': lambda t: t[2:] if t.startswith('O:') else t,
    'stem': lambda t: (t[2:] if t.startswith('O:') else t).split('#', 1)[0],
}


def run_real():
    s1 = load_s1()
    res = {}
    for heading in ('title', 'none'):
        works = s1.load_works(heading=heading)
        stocked, ok, info = s1.stocking(works)
        for w in ok:
            for form in s1.FORMS:
                seeds = SEEDS if form in s1.RANDOM_FORMS else SEEDS[:1]
                for lev, kf in REAL_LEVELS.items():
                    if form == 'E0' and lev != 'exact':
                        continue
                    if form in ('E1', 'E2', 'E3') and lev == 'open':
                        continue
                    if form == 'E2' and lev == 'stem':
                        continue
                    acc = []
                    for sd in seeds:
                        ents = prep(s1.apply_form(w['entries'], form, random.Random(sd)))
                        if len(ents) < 15:
                            break
                        acc.append(entry_stats(ents, kf))
                    if not acc:
                        continue
                    rows = np.mean(acc, axis=0)        # seed average per entry (same entries in every seed)
                    sm = summarize(rows, np.random.default_rng(801))
                    sm.update({'genre': w['genre'], 'language': w['language'], 'family': w['family']})
                    res[f"{heading}|{w['work_id']}|{form}|{lev}"] = sm
        print('real', heading, 'done', flush=True)
    json.dump(res, open(OUT / 'real801.json', 'w'), indent=1)
    return res


# ================================================================================================ Voynich
def line_key(l):
    m = re.match(r'(\d+)(.*)', l)
    return (int(m.group(1)), m.group(2))


def voynich_units():
    from scripts.voynich import Transcript
    tx = Transcript()
    by_folio = defaultdict(list)
    meta = {}
    for t in tx.all():
        if not t.placement.startswith('P') or not t.word or '*' in t.word:
            continue
        by_folio[t.folio].append(t)
        meta.setdefault(t.folio, (t.language, t.section))
    folios, paras = defaultdict(list), defaultdict(list)
    for f, ts in by_folio.items():
        order = {l: i for i, l in enumerate(sorted({t.line for t in ts}, key=line_key))}
        ts = sorted(enumerate(ts), key=lambda it: (order[it[1].line], it[0]))
        ts = [t for _, t in ts]
        lang, sec = meta[f]
        folios[(lang, sec)].append([t.word for t in ts])
        cur = []
        for t in ts:
            if t.par_initial and cur:
                paras[(lang, sec)].append(cur)
                cur = []
            cur.append(t.word)
        if cur:
            paras[(lang, sec)].append(cur)
    return folios, paras


def run_voynich():
    from scripts.voynich import Morphology
    morph = Morphology()
    cache = {}

    def m(t):
        if t not in cache:
            a = morph.extract(t)
            cache[t] = a
        return cache[t]

    def k_open(t):
        a = m(t)
        return t[len(a.articulator):] if a.articulator else t

    def k_mid(t):
        a = m(t)
        return a.middle if a.middle else t
    levels = {'exact': lambda t: t, 'open': k_open, 'middle': k_mid}
    folios, paras = voynich_units()
    units = {}
    for (lang, sec), ents in folios.items():
        units[f'folio|{lang}-{sec}'] = ents
    for (lang, sec), ents in paras.items():
        units[f'para|{lang}-{sec}'] = ents
    res = {}
    rng = np.random.default_rng(801)
    for name, ents in sorted(units.items()):
        e = prep(ents)
        if len(e) < 10:
            continue
        for lev, kf in levels.items():
            sm = summarize(entry_stats(e, kf), rng)
            res[f'{name}|{lev}'] = sm
            print(f"{name:14s} {lev:7s} n {sm['n']:4d}  echo head {sm['echo_head']:.3f} int {sm['echo_int']:.3f}  "
                  f"D {sm['D']:+.3f} [{sm['D_ci'][0]:+.3f},{sm['D_ci'][1]:+.3f}]  priv {sm['priv_head']:.2f}/"
                  f"{sm['priv_int']:.2f}  rec {sm['rec_head']:.2f}/{sm['rec_int']:.2f}", flush=True)
    json.dump(res, open(OUT / 'voynich801.json', 'w'), indent=1)
    return res


# ================================================================================================ size-matched sensitivity
def variants(entries, k, rng):
    """k random spellings per type (no chunking)."""
    return [[f'{t}#{rng.randrange(k)}' for t in e] for e in entries]


def private_repeat(entries, keyf):
    """share of entry-private types (keyed) that occur at least twice in their entry; pooled over entries."""
    keyed = [[keyf(t) for t in e] for e in entries]
    df = Counter()
    for e in keyed:
        df.update(set(e))
    n_priv = n_rep = 0
    for e in keyed:
        for k, c in Counter(e).items():
            if df[k] == 1:
                n_priv += 1
                n_rep += c >= 2
    return n_rep / n_priv if n_priv else float('nan')


def run_sens(max_len=80, n_entries=95):
    """Real entries cut to max_len (Voynich A-H median 81) and subsampled to n_entries (A-H folios: 95); forms E0-E4
    plus heavy spelling variation V8/V16/V32 (k spellings per word, no chunking)."""
    global MAX_LEN
    MAX_LEN = max_len
    s1 = load_s1()
    res = {}
    forms = list(s1.FORMS) + ['V8', 'V16', 'V32']
    for heading in ('title', 'none'):
        works = s1.load_works(heading=heading)
        stocked, ok, info = s1.stocking(works)
        for w in ok:
            for form in forms:
                lev = {'E0': 'exact', 'E2': 'exact'}.get(form, 'exact')
                rows_acc, pr_acc = [], []
                for sd in SEEDS:
                    rng = random.Random(sd)
                    base = [e for e in w['entries'] if len(e) >= MIN_LEN]
                    if len(base) < 15:
                        break
                    if len(base) > n_entries:
                        base = rng.sample(base, n_entries)
                    if form.startswith('V'):
                        ents = variants(base, int(form[1:]), rng)
                    else:
                        ents = s1.apply_form(base, form, rng)
                    ents = prep(ents)
                    if len(ents) < 15:
                        break
                    rows_acc.append(summarize(entry_stats(ents, REAL_LEVELS[lev])))
                    pr_acc.append(private_repeat(ents, REAL_LEVELS[lev]))
                if not rows_acc:
                    continue
                sm = {k: float(np.mean([r[k] for r in rows_acc])) for k in rows_acc[0] if k != 'n'}
                sm.update({'n': rows_acc[0]['n'], 'priv_repeat': float(np.nanmean(pr_acc)), 'genre': w['genre'],
                           'language': w['language'], 'family': w['family']})
                res[f"{heading}|{w['work_id']}|{form}|{lev}"] = sm
        print('sens', heading, 'done', flush=True)
    json.dump(res, open(OUT / f'real801_sens_L{max_len}_N{n_entries}.json', 'w'), indent=1)
    rows = defaultdict(list)
    for k, v in res.items():
        heading, wid, form, lev = k.split('|')
        rows[(heading, v['genre'], form)].append(v)
    print(f"{'heading':7s} {'genre':9s} {'form':4s} {'works':>5s} {'D med':>7s} {'D min':>7s} {'echoH':>6s} {'echoI':>6s} "
          f"{'privH':>6s} {'privI':>6s} {'recH':>5s} {'recI':>5s} {'privRep':>7s} {'pR min':>6s}")
    for key in sorted(rows, key=lambda k: (k[0], k[1], forms.index(k[2]))):
        vs = rows[key]
        print(f"{key[0]:7s} {key[1]:9s} {key[2]:4s} {len(vs):5d} {np.median([v['D'] for v in vs]):+7.3f} "
              f"{min(v['D'] for v in vs):+7.3f} "
              f"{np.median([v['echo_head'] for v in vs]):6.3f} {np.median([v['echo_int'] for v in vs]):6.3f} "
              f"{np.median([v['priv_head'] for v in vs]):6.3f} {np.median([v['priv_int'] for v in vs]):6.3f} "
              f"{np.nanmedian([v['rec_head'] for v in vs]):5.2f} {np.nanmedian([v['rec_int'] for v in vs]):5.2f} "
              f"{np.nanmedian([v['priv_repeat'] for v in vs]):7.3f} {min(v['priv_repeat'] for v in vs):6.3f}")
    return res


def voynich_private_repeat():
    from scripts.voynich import Morphology
    morph = Morphology()
    folios, paras = voynich_units()
    out = {}
    for (lang, sec), ents in sorted(folios.items()):
        e = prep(ents)
        if len(e) < 10:
            continue
        out[f'folio|{lang}-{sec}'] = {
            'exact': private_repeat(e, lambda t: t),
            'middle': private_repeat(e, lambda t: morph.extract(t).middle or t), 'n': len(e)}
        print(f'folio|{lang}-{sec}', out[f'folio|{lang}-{sec}'], flush=True)
    return out


def table_real(res):
    rows = defaultdict(list)
    for k, v in res.items():
        heading, wid, form, lev = k.split('|')
        rows[(heading, v['genre'], form, lev)].append(v)
    print(f"{'heading':7s} {'genre':9s} {'form':4s} {'level':6s} {'works':>5s} {'D med':>7s} {'D>0 CI':>7s} "
          f"{'echoH':>6s} {'echoI':>6s} {'privH':>6s} {'privI':>6s} {'recH':>5s} {'recI':>5s}")
    for key in sorted(rows):
        vs = rows[key]
        npos = sum(v.get('D_ci', [0])[0] > 0 for v in vs)
        print(f"{key[0]:7s} {key[1]:9s} {key[2]:4s} {key[3]:6s} {len(vs):5d} "
              f"{np.median([v['D'] for v in vs]):+7.3f} {npos:3d}/{len(vs):<3d} "
              f"{np.median([v['echo_head'] for v in vs]):6.3f} {np.median([v['echo_int'] for v in vs]):6.3f} "
              f"{np.median([v['priv_head'] for v in vs]):6.3f} {np.median([v['priv_int'] for v in vs]):6.3f} "
              f"{np.nanmedian([v['rec_head'] for v in vs]):5.2f} {np.nanmedian([v['rec_int'] for v in vs]):5.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--real', action='store_true')
    ap.add_argument('--voynich', action='store_true')
    ap.add_argument('--table', action='store_true')
    ap.add_argument('--sens', action='store_true')
    ap.add_argument('--maxlen', type=int, default=80)
    ap.add_argument('--nent', type=int, default=95)
    a = ap.parse_args()
    _idle()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.sens:
        run_sens(a.maxlen, a.nent)
        json.dump(voynich_private_repeat(), open(OUT / f'voynich801_privrep_L{a.maxlen}.json', 'w'), indent=1)
    if a.real:
        table_real(run_real())
    if a.table:
        table_real(json.load(open(OUT / 'real801.json')))
    if a.voynich:
        run_voynich()


if __name__ == '__main__':
    main()
