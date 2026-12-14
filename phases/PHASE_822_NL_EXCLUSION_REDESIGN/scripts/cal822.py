"""PHASE_822 calibration (PRE_REGISTRATION v2, section 6; labels of section 7). NL texts and plants only; B is never
loaded here.

Panel (section 2): PHASE_821's 20 decisive texts (classes L and N; its built JSONs and hashes) and PHASE_822's class S
(results/build822_report.json 'decisive_S'), asserted equal to PANEL_LN + PANEL_S below; N = 1,800 is asserted.
Text index = position in that list (B = 0); seeds SeedSequence([text_index, replicate, arm]).

Usage: PYTHONHASHSEED=0 python cal822.py [--smoke] [--workers 4]
  --smoke: synthetic texts only (no corpus file is read), small R, guard skipped; writes *_smoke files.
  Smoke-only test hooks: --crash-after K (simulated crash after K finished tasks), --resume (restart from the task file).
Outputs: results/cal822[_smoke].json, cal822[_smoke]_log.txt, cal822[_smoke]_reps.jsonl.gz (every replicate, in task
order). During the run every finished task is appended to results/cal822[_smoke]_tasks.jsonl (flushed, fsynced); after
a crash one deterministic restart (same seeds) reuses it [D10]. The guard refuses only if cal822.json exists.
"""
from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

if sys.flags.hash_randomization and __name__ == '__main__':
    sys.exit('refused: run with PYTHONHASHSEED=0')

HERE = Path(__file__).resolve().parent
PH = HERE.parent
RES = PH / 'results'
ROOT = PH.parents[1]
P821 = ROOT / 'phases/PHASE_821_NL_EXCLUSION_BASIS'

if 'g822' in sys.modules:
    G = sys.modules['g822']
else:
    _spec = importlib.util.spec_from_file_location('g822', HERE / 'g822.py')
    G = importlib.util.module_from_spec(_spec)
    sys.modules['g822'] = G
    _spec.loader.exec_module(G)

# ------------------------------------------------------------------------------------------------ section 6 settings
R_REAL = {'main': 1000, 'c1': 200, 'c2': 10, 'c5': 20, 'c6': 20, 'curve': 100, 'host': 200, 'c4': 400, 'sens': 1000}
R_SMOKE = {'main': 40, 'c1': 40, 'c2': 4, 'c5': 3, 'c6': 3, 'curve': 10, 'host': 20, 'c4': 30, 'sens': 40}
CHUNK_REAL, CHUNK_SMOKE, CHUNK_C5 = 100, 20, 2
P_GRID = (0.05, 0.1, 0.2, 0.4, 1.0)
HOST_SEEDS = 3
HOST_LEVELS = {'p0.4': (0.4, 0.4), 'p1.0': (1.0, 1.0), 'p_B': (0.14, 0.20)}
POWER_MIN = 0.80
MODEL_SIZE_MAX = 0.05
MODEL_DRAWS = 10000
C5_TOL, C5_G_TOL, C6_TOL = 1e-4, 1e-3, 0.002   # C5: Laplace objective shortfall, AGH g difference [v2.1 A2]
PURE_RUNON = ('ren_spieghel', 'ren_veckinchusen', 'syr_onb1_gospels')
ARM = {'main': 0, 'c1': 1, 'c2': 2, 'c4': 3, 'sens': 4, 'curve': 10, 'host': 100}
SEED_C1, SEED_C2, SEED_MODEL = 901, 902, 950
FEAS = {'texts': 20, 'languages': 6, 'hands': 12, 'genres': 3, 'compilations': 1}
CLASS_MIN = {'texts': 5, 'languages': 3, 'hosts': 3}
MARK_I, MARK_F = '⁩I', '⁩F'
PANEL_LN = ['ref_F069_ring', 'ref_F002_runtinger', 'ref_F024_maerterbuch', 'ren_hartebok', 'ren_spieghel',
            'ren_veckinchusen', 'hsms_RIM', 'hsms_ALX', 'hsms_BAE', 'petrarchive_rvf', 'htr_ita79_dante',
            'htr_ita583_teseida', 'laeme_havelok', 'mvn_bs', 'mvn_vds', 'cremma_lat6395_medea', 'htr_arsenal1046_ovid',
            'galli_fr1376_erec', 'dm_kaufmann', 'syr_onb1_gospels']
PANEL_S = ['mvn_hbsr', 'ref_F161_die_24_alten', 'ref_F118_facetien', 'ref_F286_hedwigslegende', 'ren_alexander_helmst',
           'ren_gott_liebesbr', 'ren_nd_apok_tf', 'hsms_CIS', 'hsms_SEC', 'hsms_RAM', 'laeme_ayenbite']
N_FROZEN = 1800
SUMM_KEYS = ('G', 'Gn', 'e_init', 'e_fin', 'en_init', 'en_fin')
LOG = None


def log(msg):
    line = f'[{time.strftime("%H:%M:%S")}] {msg}'
    print(line, flush=True)
    if LOG is not None:
        LOG.write(line + '\n'); LOG.flush()


def set_idle():
    """Section 10: run at Idle priority; spawned workers inherit the priority class on Windows."""
    try:
        if os.name == 'nt':
            import ctypes
            k = ctypes.windll.kernel32
            k.SetPriorityClass(k.GetCurrentProcess(), 0x40)
        else:
            os.nice(19)
    except Exception:
        pass


# ------------------------------------------------------------------------------------------------ variants and plants
def variant(built, fold=False, drop_fillers=False):
    out = {k: v for k, v in built.items() if k != 'pages'}
    pages = []
    for pg in built['pages']:
        lines = []
        for ln in pg['lines']:
            toks = list(ln['tokens'])
            if drop_fillers and ln.get('filler_idx'):
                fi = set(ln['filler_idx']); toks = [t for i, t in enumerate(toks) if i not in fi]
            if fold:
                toks = [t.lower() if isinstance(t, str) else t for t in toks]
            lines.append({**ln, 'tokens': toks})
        pages.append({'page': pg['page'], 'lines': lines})
    out['pages'] = pages
    return out


def s_split_variant(built):
    """Section 2 S sensitivity: every line that ends in a rejoined split (flags.split_end == 'rejoined') is dropped, and
    the next text line (the next line not already excluded, as in PHASE_821's split-boundary variant)."""
    out = {k: v for k, v in built.items() if k != 'pages'}
    pages, drop_next = [], False
    for pg in built['pages']:
        lines = []
        for ln in pg['lines']:
            f = dict(ln.get('flags') or {})
            if drop_next and not f.get('excluded'):
                f['excluded'] = 'after a rejoined split'; drop_next = False
            if (ln.get('flags') or {}).get('split_end') == 'rejoined':
                f['excluded'] = f.get('excluded') or 'ends in a rejoined split'; drop_next = True
            lines.append({**ln, 'flags': f})
        pages.append({'page': pg['page'], 'lines': lines})
    out['pages'] = pages
    return out


class Plant:
    """Fixed per-type line-initial / line-final variants, applied to edge tokens with probability p_init / p_fin."""

    def __init__(self, p_init, p_fin):
        self.pi, self.pf = p_init, p_fin

    def __call__(self, units, rng):
        out = []
        for u in units:
            nu = []
            for ln in u:
                ln = list(ln)
                if self.pi and rng.random() < self.pi and ln[0] is not None:
                    ln[0] = ln[0] + MARK_I
                if self.pf and rng.random() < self.pf and ln[-1] is not None:
                    ln[-1] = ln[-1] + MARK_F
                nu.append(ln)
            out.append(nu)
        return out


def relabel(pages, rng):
    types, seen = [], set()
    for _, lines in pages:
        for ln in lines:
            for t in ln:
                if t is not None and t not in seen:
                    seen.add(t); types.append(t)
    perm = rng.permutation(len(types))
    mp = {t: f'u{int(perm[i])}' for i, t in enumerate(types)}
    return [(pid, [[None if t is None else mp[t] for t in ln] for ln in lines]) for pid, lines in pages]


def permuted_copy(pages, rng):
    return [(pid, [G.permute_line(ln, rng) for ln in lines]) for pid, lines in pages]


# ------------------------------------------------------------------------------------------------ tasks and workers
_REG = {}


def _init(reg):
    global _REG
    _REG = reg


def _worker(job):
    t0 = time.perf_counter()
    pages = _REG[job['pages']]
    if job['kind'] == 'run':
        plant = Plant(*job['plant']) if job.get('plant') else None
        recs = G.run_text(pages, job['N'], job['idx'], job['R'], arm=job['arm'], r0=job['r0'], plant=plant,
                          min_count=job.get('min_count', 1), check=job.get('check'))
        res = {'recs': recs}
    elif job['kind'] == 'c2':
        rng = np.random.default_rng(np.random.SeedSequence([job['idx'], 0, SEED_C2]))
        a = G.run_text(pages, job['N'], job['idx'], job['R'], arm=job['arm'])
        b = G.run_text(relabel(pages, rng), job['N'], job['idx'], job['R'], arm=job['arm'])
        res = {'identical': bool(len(a) == len(b) and all(x == y for x, y in zip(a, b))), 'n': len(a)}
    else:
        raise ValueError(job['kind'])
    res['secs'] = time.perf_counter() - t0
    res['n_reps'] = job['R'] * (2 if job['kind'] == 'c2' else 1)
    return job['id'], res


def add_run(jobs, key, pages, N, idx, R, arm, chunk, plant=None, check=None, min_count=1):
    for r0 in range(0, R, chunk):
        jobs.append({'id': '|'.join(map(str, key)) + f'|{r0}', 'key': list(key), 'kind': 'run', 'pages': pages, 'N': N,
                     'idx': idx, 'r0': r0, 'R': min(chunk, R - r0), 'arm': arm, 'plant': plant, 'check': check,
                     'min_count': min_count})


def load_tasks(sink):
    done = {}
    if sink is not None and Path(sink).exists():
        with open(sink, encoding='utf-8') as f:
            for line in f:
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:              # a line cut by the crash: recomputed
                    continue
                done[d.pop('id')] = d
    return done


CRASH_AFTER = None          # smoke-only test hook (--crash-after K): simulate a crash after K finished tasks


def run_jobs(jobs, reg, workers, sink=None, done=None, worker=None):
    """Runs the jobs not already in `done` on a pool of `workers` processes; every finished job is appended to `sink`
    as one JSON line (flushed and fsynced). Results are keyed by job id, so they do not depend on the worker count or
    the completion order. On any exception the pending tasks are cancelled and the exception propagates."""
    out = dict(done or {})
    todo = [j for j in jobs if j['id'] not in out]
    if not todo:
        return out
    fh = open(sink, 'a', encoding='utf-8') if sink is not None else None
    step = max(1, len(todo) // 10)
    ex = ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(reg,))
    try:
        futs = [ex.submit(worker or _worker, j) for j in todo]
        for n, f in enumerate(as_completed(futs), start=1):
            jid, res = f.result()
            out[jid] = res
            if fh is not None:
                fh.write(json.dumps({'id': jid, **res}) + '\n'); fh.flush(); os.fsync(fh.fileno())
            if n % step == 0 or n == len(todo):
                log(f'  tasks {n}/{len(todo)}')
            if CRASH_AFTER is not None and len(out) >= CRASH_AFTER:
                raise RuntimeError(f'simulated crash after {len(out)} tasks (smoke test hook)')
    except BaseException:
        ex.shutdown(wait=True, cancel_futures=True)
        raise
    else:
        ex.shutdown(wait=True)
    finally:
        if fh is not None:
            fh.close()
    return out


def recs_of(results, jobs, key):
    key = list(key)
    parts = sorted((j['r0'], j['id']) for j in jobs if j['key'] == key)
    if not parts:
        raise KeyError(key)
    return [r for _, jid in parts for r in results[jid]['recs']]


def summ(recs):
    return {k: G.summarise(recs, k) for k in SUMM_KEYS}


def diag(recs):
    """Optimiser and sampling log summary per text (sections 4-5) [D5]."""
    n = len(recs)
    fits = ('init', 'fin')
    return {
        's_median': {f'{c}{t}': float(np.median([r[f's{c}_{t}'] for r in recs])) for c in ('', '0') for t in fits},
        'share_hit_upper3_any': sum(any(r[f'hit3{c}_{t}'] for c in ('', '0') for t in fits) for r in recs) / n,
        'share_hit_upper3': {f'{c}{t}': sum(r[f'hit3{c}_{t}'] for r in recs) / n for c in ('', '0') for t in fits},
        'share_cap8_any': sum(any(r[f'cap{c}_{t}'] for c in ('', '0') for t in fits) for r in recs) / n,
        'max_logs_evaluated': max(max(r[f'lsmax{c}_{t}'] for c in ('', '0') for t in fits) for r in recs),
        'share_hit_lower_any': sum(r['hit_lo'] > 0 for r in recs) / n,
        'newton_it_max': max(r['newton_it_max'] for r in recs),
        'grad_at_s_max': max(r['grad_at_s'] for r in recs),
        'nonconverged_fits': sum(r['nonconv'] for r in recs),
        'share_whole_text': sum(r['whole'] for r in recs) / n,
        'units_median': float(np.median([r['n_units'] for r in recs])),
        'distinct_units_median': float(np.median([r['distinct_units'] for r in recs])),
        'types_median': float(np.median([r['n_types'] for r in recs])),
        'hapax_types_median': float(np.median([r['n_hapax'] for r in recs])),
        'mean_L_median': float(np.median([r['mean_L'] for r in recs])),
        'hb_reldiff_max': max(r['hb_reldiff'] for r in recs),
    }


def panel_entry(t, s):
    return {'text_id': t['text_id'], 'cls': t['cls'], 'lang': t['lang'], 'p5_lt8': bool(t['p5_lt8']), **s}


# ------------------------------------------------------------------------------------------------ panel
def _synth_built(seed, q, V=6000, a=1.0, n_pages=30, lines_per_page=20, case_kept=0.0, filler_rate=0.0,
                 split_rate=0.0, unread=0.01):
    """Synthetic text in the built schema (smoke only): Zipf words, lines of 5-12 tokens, with probability q a
    line-initial (line-final) word from a fixed 60-type set; unit edges every 10 lines; optional upper-cased line-initial
    words (share case_kept of lines), line-final fillers and rejoined-split flags."""
    rng = np.random.default_rng(seed)
    p = 1.0 / np.arange(1, V + 1) ** a; p /= p.sum()
    ini = rng.choice(600, size=60, replace=False); fin = rng.choice(600, size=60, replace=False)
    pages, n = [], 0
    for pg in range(n_pages):
        lines = []
        for li in range(lines_per_page):
            L = int(rng.integers(5, 13))
            toks = [f'w{int(i)}' for i in rng.choice(V, size=L, p=p)]
            if rng.random() < q:
                toks[0] = f'w{int(ini[rng.integers(60)])}'
            if rng.random() < q:
                toks[-1] = f'w{int(fin[rng.integers(60)])}'
            for i in range(1, L - 1):
                if rng.random() < unread:
                    toks[i] = None
            if case_kept and rng.random() < case_kept:
                toks[0] = toks[0].upper()
            fi = []
            if filler_rate and rng.random() < filler_rate:
                toks.append('·'); fi = [len(toks) - 1]
            flags = {'excluded': None, 'unit_first': li % 10 == 0, 'unit_last': li % 10 == 9, 'interrupted': False,
                     'interior_gap': False, 'unreadable_edge': False,
                     'split_end': 'rejoined' if (split_rate and rng.random() < split_rate) else None,
                     'fragment_start': False}
            lines.append({'n': str(n), 'tokens': toks, 'filler_idx': fi, 'flags': flags}); n += 1
        pages.append({'page': f'p{pg}', 'lines': lines})
    return {'pages': pages}


#           cls  lang   q     case  filler split p5<8  runon  genre                        compilation
SMOKE_SPEC = [('L', 'la', 0.34, 0.0, 0.0, 0.0, True, False, 'literary verse', False),
              ('L', 'la', 0.30, 0.0, 0.0, 0.0, True, False, 'literary verse', False),
              ('L', 'it', 0.37, 0.0, 0.0, 0.0, True, False, 'literary verse', False),
              ('L', 'it', 0.32, 0.0, 0.0, 0.0, True, False, 'literary verse', False),
              ('L', 'nl', 0.36, 0.0, 0.0, 0.0, True, False, 'literary verse', True),
              ('L', 'fr', 0.31, 0.1, 0.0, 0.0, False, False, 'literary verse', False),
              ('L', 'de', 0.30, 0.0, 0.1, 0.0, False, False, 'literary verse', False),
              ('L', 'de', 0.35, 0.0, 0.0, 0.0, False, False, 'literary verse', False),
              ('N', 'de', 0.00, 0.0, 0.0, 0.0, False, True, 'documentary', False),
              ('N', 'nds', 0.00, 0.0, 0.0, 0.0, False, True, 'religious/didactic prose', False),
              ('N', 'syr', 0.00, 0.0, 0.0, 0.0, False, True, 'scripture', False),
              ('N', 'he', 0.33, 0.0, 0.0, 0.0, False, False, 'legal/learned compilation', True),
              ('N', 'nds', 0.36, 0.0, 0.0, 0.0, False, False, 'documentary', False),
              ('N', 'de', 0.31, 0.0, 0.0, 0.0, False, False, 'documentary', False),
              ('S', 'de', 0.33, 0.0, 0.0, 0.1, True, False, 'religious/didactic prose', False),
              ('S', 'nds', 0.30, 0.0, 0.0, 0.1, True, False, 'literary prose', False),
              ('S', 'es', 0.36, 0.0, 0.0, 0.1, True, False, 'technical', False),
              ('S', 'de', 0.31, 0.0, 0.0, 0.1, True, False, 'literary prose', False),
              ('S', 'nds', 0.35, 0.0, 0.0, 0.1, True, False, 'scripture', False),
              ('S', 'en', 0.32, 0.0, 0.0, 0.1, False, False, 'religious/didactic prose', False)]


def synthetic_b():
    """Smoke stand-in for B (never real B): a synthetic text with strong edge structure."""
    return _synth_built(seed=82200, q=0.6)


def synthetic_alternates():
    return [('ALT1', 'fr', _synth_built(seed=82291, q=0.33)), ('ALT2', 'fr', _synth_built(seed=82292, q=0.35))]


def smoke_panel():
    panel = []
    for k, (cls, lang, q, case, fill, split, p5, runon, genre, comp) in enumerate(SMOKE_SPEC):
        built = _synth_built(seed=82200 + k + 1, q=q, case_kept=case, filler_rate=fill, split_rate=split)
        panel.append({'text_id': f'SYN{k:02d}', 'lang': lang, 'cls': cls, 'pure_runon': runon, 'p5_lt8': p5,
                      'hand': f'hand{k}', 'genre': genre, 'compilation': comp, 'in_period': k % 2 == 0,
                      'built': built})
    return panel


def load_panel(smoke):
    """Returns (panel, N). Real: refuses unless the frozen lists equal PANEL_LN and PANEL_S and N == 1800."""
    if smoke:
        panel, N = smoke_panel(), N_FROZEN
    else:
        r1 = json.loads((P821 / 'results/build821_report.json').read_text(encoding='utf-8'))
        r2 = json.loads((RES / 'build822_report.json').read_text(encoding='utf-8'))
        if list(r1['decisive_final']) != PANEL_LN or list(r2['decisive_S']) != PANEL_S:
            sys.exit('refused: the panel differs from PRE_REGISTRATION section 2')
        N = int(r1['proposed_N']['N'])
        if N != N_FROZEN:
            sys.exit(f'refused: N = {N}, not {N_FROZEN}')
        meta = {t['text_id']: t for t in r1['texts']}
        meta.update({t['text_id']: t for t in r2['texts'] if t['text_id'] in PANEL_S})
        panel = []
        for tid in PANEL_LN + PANEL_S:
            m = meta[tid]
            cls = 'S' if tid in PANEL_S else m['class']
            assert m['class'] == cls, (tid, m['class'])
            base = PH if tid in PANEL_S else P821
            built = json.loads((base / 'data/built' / f'{tid}.json').read_text(encoding='utf-8'))
            panel.append({'text_id': tid, 'lang': m['language'], 'cls': cls, 'pure_runon': tid in PURE_RUNON,
                          'p5_lt8': not m['p5']['phrase_repeating'], 'hand': m.get('hand_cluster'),
                          'genre': m.get('genre_class'),
                          'compilation': (bool(m['compilation']) if 'compilation' in m else None),
                          'in_period': m.get('in_period'), 'built': built})
    for k, t in enumerate(panel, start=1):
        t['index'] = k
        t['pages'], t['retain_counts'] = G.retain(t['built'])
    return panel, N


# ------------------------------------------------------------------------------------------------ guard [D10]
def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True)


def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_hashes():
    """Every file of results/freeze822_hashes.json (both build reports and their hash files, ZL_official.txt, the B
    loaders units821.py and core782.py, the PHASE_821 scripts and calibration the descriptives reuse) and every built
    JSON listed in the two build hash files must match; the frozen panel list and N must equal this script's."""
    fh = RES / 'freeze822_hashes.json'
    if not fh.exists():
        sys.exit('refused: results/freeze822_hashes.json missing')
    h = json.loads(fh.read_text(encoding='utf-8'))
    for k, v in h['files'].items():
        if sha256(ROOT / k) != v:
            sys.exit(f'refused: {k} differs from its frozen hash')
    if h.get('panel') != PANEL_LN + PANEL_S or h.get('N') != N_FROZEN:
        sys.exit('refused: frozen panel list or N differs')
    for base, hf in ((P821, P821 / 'results/build821_hashes.json'), (ROOT, RES / 'build822_hashes.json')):
        for k, v in json.loads(hf.read_text(encoding='utf-8'))['built_json'].items():
            if sha256(base / k) != v:
                sys.exit(f'refused: {k} differs from its frozen hash')
    return h


def freeze_guard():
    """Section 6 / [D10]: tag phase822-freeze; no cal822.json (the only run-once file); scripts, PRE_REGISTRATION.md and
    freeze822_hashes.json unchanged since the freeze (the hash file committed at the tag); no untracked or modified file
    in scripts/; all frozen hashes match."""
    if git('rev-parse', '-q', '--verify', 'refs/tags/phase822-freeze').returncode != 0:
        sys.exit('refused: tag phase822-freeze not found')
    if (RES / 'cal822.json').exists():
        sys.exit('refused: results/cal822.json exists (calibration runs once)')
    fz = rel(RES / 'freeze822_hashes.json')
    if git('cat-file', '-e', f'phase822-freeze:{fz}').returncode != 0:
        sys.exit('refused: freeze822_hashes.json is not committed at phase822-freeze')
    if git('diff', '--quiet', 'phase822-freeze', '--', rel(HERE), rel(PH / 'PRE_REGISTRATION.md'), fz).returncode != 0:
        sys.exit('refused: scripts, PRE_REGISTRATION.md or freeze822_hashes.json changed since phase822-freeze')
    st = git('status', '--porcelain', '--untracked-files=all', '--', rel(HERE))
    if st.returncode != 0 or st.stdout.strip():
        sys.exit('refused: untracked or modified files in scripts/:\n' + st.stdout)
    check_hashes()


# ------------------------------------------------------------------------------------------------ size, power, selection
def loo_size(texts, count_callable):
    """Section 6 [D1], leave-one-out: every decisive text's main summary is "B", judged against the rest, per rule.
    size[c] = share of class-c texts labelled OUTSIDE_c; attributable[c] = share of all texts labelled OUTSIDE_c;
    family_wise = share labelled OUTSIDE in any count-callable class (rule applied in every class). Judged on the rule
    over G and Gn (an upper bound for the full label, which adds the P5 subset rule and the S agreement)."""
    per = {}
    for j in texts:
        rest = [t for t in texts if t['text_id'] != j['text_id']]
        parts = {k: G.rule_parts(j[k], G.panel_model(rest, k)) for k in G.STATS}
        per[j['text_id']] = {'cls': j['cls'],
                             'outside': {r: [c for c in sorted(parts['G']) if G.holds_both(parts, c, r)] for r in G.RULES},
                             'z_min_own_G': parts['G'][j['cls']]['z_min'],
                             'lo_minus_bound95_own_G': j['G']['lo'] - parts['G'][j['cls']]['bound95']}
    classes = sorted(set(t['cls'] for t in texts))
    tab = {}
    for r in G.RULES:
        size, attrib, offenders = {}, {}, {}
        for c in classes:
            own = [v for v in per.values() if v['cls'] == c]
            size[c] = float(np.mean([c in v['outside'][r] for v in own]))
            offenders[c] = sorted(tid for tid, v in per.items() if c in v['outside'][r])
            attrib[c] = len(offenders[c]) / len(per)
        fw = float(np.mean([any(c in count_callable for c in v['outside'][r]) for v in per.values()]))
        tab[r] = {'size': size, 'attributable': attrib, 'offenders': offenders, 'family_wise': fw}
    return per, tab


def loo_fw_config(per, config):
    return float(np.mean([any(r is not None and c in v['outside'][r] for c, r in config.items()) for v in per.values()]))


def select_rules(classes, power, loo_tab, texts, count_callable):
    """Section 6 selection [D1, D2, D16; v2.1 A1, A3]. Per class, the most stringent rule (R1, R2', R3') with pooled power
    >= 0.80 at p = 0.4 and size within the criteria; else the most stringent with power >= 0.80 at p = 1.0 and size
    within the criteria, flagged low-power; else not callable.
    Size within the criteria, per class c and rule r: (i) leave-one-out size_c = 0 (no held-out class-c text labelled
    OUTSIDE_c); (ii) model-based size_c <= 0.05 (class-c draws labelled OUTSIDE_c).
    A text of another class labelled OUTSIDE_c is a correct statement that it is not of class c, not a false alarm: those
    shares (LOO 'attributable', model 'cross' and 'union') are reported and do not gate. Since the overall OUTSIDE
    requires every class callable and OUTSIDE (section 7), its false-OUTSIDE rate is bounded by the own-class sizes."""
    model = G.model_based_size(texts, count_callable, MODEL_DRAWS, SEED_MODEL)
    sel = {}
    for c in classes:
        size_ok = {r: bool(loo_tab[r]['size'][c] == 0 and model['rules'][r]['size'][c] <= MODEL_SIZE_MAX)
                   for r in G.RULES}
        chosen, low, reason = None, False, None
        if c not in count_callable:
            reason = 'class minimums not met (texts, languages or power hosts)'
        else:
            chosen = next((r for r in G.RULES if power[c]['pooled']['p0.4'][r] >= POWER_MIN and size_ok[r]), None)
            if chosen is None:
                chosen = next((r for r in G.RULES if power[c]['pooled']['p1.0'][r] >= POWER_MIN and size_ok[r]), None)
                low = chosen is not None
                reason = 'low-power fallback (p = 1.0)' if low else 'no rule with power >= 0.80 and size within criteria'
        sel[c] = {'selected': chosen, 'low_power': low, 'callable': chosen is not None, 'size_ok': size_ok,
                  'reason': reason}
    config = {c: sel[c]['selected'] for c in classes}
    cfg = G.model_based_size(texts, count_callable, MODEL_DRAWS, SEED_MODEL, config=config)
    return sel, model, cfg


def loo_overall_outside(per, config):
    """Share of held-out texts that would read overall OUTSIDE under the selected rules (every class callable and the
    text OUTSIDE in each); reported. Zero whenever every own-class leave-one-out size is zero."""
    classes = sorted(config)
    if not classes or any(config[c] is None for c in classes):
        return 0.0
    return float(np.mean([all(c in v['outside'][config[c]] for c in classes) for v in per.values()]))


# ------------------------------------------------------------------------------------------------ main
def main(smoke=False, workers=4, resume=False):
    global LOG
    set_idle()
    RES.mkdir(exist_ok=True)
    tag = '_smoke' if smoke else ''
    sink = RES / f'cal822{tag}_tasks.jsonl'
    restart = False
    if smoke:
        if resume:                                         # smoke test of the restart path
            restart = sink.exists()
        else:
            sink.unlink(missing_ok=True)                   # smokes otherwise start fresh
    else:
        freeze_guard()
        restart = sink.exists()
        if restart:                                        # one deterministic restart after a crash [D10]
            cf = RES / 'cal822_restarts.txt'
            n = int(cf.read_text().strip() or 0) if cf.exists() else 0
            if n >= 1:
                sys.exit('refused: calibration was already restarted once')
            cf.write_text(str(n + 1))
    LOG = open(RES / f'cal822{tag}_log.txt', 'a' if restart else 'w', encoding='utf-8')
    T0 = time.time()
    R = R_SMOKE if smoke else R_REAL
    chunk = CHUNK_SMOKE if smoke else CHUNK_REAL
    panel, N = load_panel(smoke)
    log(f'{"RESTART " if restart else ""}panel {len(panel)} texts (L {sum(t["cls"] == "L" for t in panel)}, '
        f'N {sum(t["cls"] == "N" for t in panel)}, S {sum(t["cls"] == "S" for t in panel)}), N {N}, '
        f'workers {workers}, smoke {smoke}, R {R}')
    byid = {t['text_id']: t for t in panel}
    reg = {f'main:{t["text_id"]}': t['pages'] for t in panel}
    by_size = sorted(panel, key=lambda t: (G.n_tokens(t['pages']), t['index']))
    ctrl = [by_size[0], by_size[len(by_size) // 2], by_size[-1]]
    for t in ctrl:
        reg[f'c1:{t["text_id"]}'] = permuted_copy(t['pages'],
                                                 np.random.default_rng(np.random.SeedSequence([t['index'], 0, SEED_C1])))
    c4set = [t for t in panel if t['cls'] == 'L' or t['pure_runon']]
    for t in c4set:
        reg[f'c4:{t["text_id"]}'] = G.retain(variant(t['built'], fold=True, drop_fillers=True))[0]
    sset = [t for t in panel if t['cls'] == 'S']
    for t in sset:
        reg[f'sens:{t["text_id"]}'], t['sens_counts'] = G.retain(s_split_variant(t['built']))

    jobs = []
    for t in ctrl:                                                         # C5 first: the most expensive tasks
        add_run(jobs, ('c5', t['text_id']), f'main:{t["text_id"]}', N, t['index'], R['c5'], ARM['main'], CHUNK_C5,
                check='c5')
    for t in panel:
        add_run(jobs, ('main', t['text_id']), f'main:{t["text_id"]}', N, t['index'], R['main'], ARM['main'], chunk)
    for t in sset:
        add_run(jobs, ('sens', t['text_id']), f'sens:{t["text_id"]}', N, t['index'], R['sens'], ARM['sens'], chunk)
    for t in ctrl:
        add_run(jobs, ('c6', t['text_id']), f'main:{t["text_id"]}', N, t['index'], R['c6'], ARM['main'], chunk,
                check='c6')
        add_run(jobs, ('c1', t['text_id']), f'c1:{t["text_id"]}', N, t['index'], R['c1'], ARM['c1'], chunk)
        jobs.append({'id': f'c2|{t["text_id"]}', 'key': ['c2', t['text_id']], 'kind': 'c2',
                     'pages': f'main:{t["text_id"]}', 'N': N, 'idx': t['index'], 'r0': 0, 'R': R['c2'],
                     'arm': ARM['c2']})
    for t in panel:
        for ai, arm in enumerate(('init', 'fin', 'both')):
            for j, p in enumerate(P_GRID):
                pl = (p if arm != 'fin' else 0.0, p if arm != 'init' else 0.0)
                add_run(jobs, ('curve', t['text_id'], arm, p), f'main:{t["text_id"]}', N, t['index'], R['curve'],
                        ARM['curve'] + 5 * ai + j, chunk, plant=pl)
    for t in c4set:
        add_run(jobs, ('c4', t['text_id']), f'c4:{t["text_id"]}', N, t['index'], R['c4'], ARM['c4'], chunk)

    done = load_tasks(sink) if restart else {}
    if restart:
        log(f'restart: {len(done)} finished tasks reused from {sink.name}')
    log(f'stage 1: {len(jobs)} tasks')
    results = run_jobs(jobs, reg, workers, sink, done)

    import scipy
    out = {'smoke': smoke, 'N': N, 'R': R, 'panel': [t['text_id'] for t in panel], 'texts': {}, 'texts_s_sens': {},
           'env': {'python': sys.version, 'numpy': np.__version__, 'scipy': scipy.__version__},
           'gates': {}, 'control_texts': [t['text_id'] for t in ctrl]}
    for t in panel:
        recs = recs_of(results, jobs, ('main', t['text_id']))
        t['summ'] = summ(recs)
        out['texts'][t['text_id']] = {'lang': t['lang'], 'cls': t['cls'], 'index': t['index'], 'p5_lt8': t['p5_lt8'],
                                      'tokens': G.n_tokens(t['pages']), 'retain': t['retain_counts'], **t['summ'],
                                      'diag': diag(recs)}
        s = t['summ']['G']
        log(f"{t['text_id']} [{t['cls']}]: G_EB {s['median']:+.4f} [{s['lo']:+.4f}, {s['hi']:+.4f}]  "
            f"Gn {t['summ']['Gn']['median']:+.4f}  hit3 {out['texts'][t['text_id']]['diag']['share_hit_upper3_any']:.3f}")
    for t in sset:
        recs = recs_of(results, jobs, ('sens', t['text_id']))
        t['summ_sens'] = summ(recs)
        out['texts_s_sens'][t['text_id']] = {'retain': t['sens_counts'], **t['summ_sens'], 'diag': diag(recs)}

    # code checks C1, C2, C5, C6 (a failure stops the phase before B)
    c1 = {}
    for t in ctrl:
        s = G.summarise(recs_of(results, jobs, ('c1', t['text_id'])), 'G')
        c1[t['text_id']] = {**s, 'covers_0': bool(s['lo'] <= 0 <= s['hi'])}
    out['gates']['C1'] = {'per_text': c1, 'pass': all(v['covers_0'] for v in c1.values())}
    c2 = {t['text_id']: results[f'c2|{t["text_id"]}']['identical'] for t in ctrl}
    out['gates']['C2'] = {'per_text': c2, 'replicates': R['c2'], 'pass': all(c2.values())}
    c5, c6 = {}, {}
    for t in ctrl:
        main_recs = recs_of(results, jobs, ('main', t['text_id']))
        r5 = recs_of(results, jobs, ('c5', t['text_id']))
        c5[t['text_id']] = {'max_abs_g_diff': max(r['c5_maxdiff'] for r in r5),
                            'max_abs_laplace_gain_diff': max(abs(r[f'lapdiff{c}_{x}']) for r in r5 for c in ('', '0')
                                                             for x in G.TARGETS),
                            'max_laplace_shortfall': max(max(-r[f'lapdiff{c}_{x}'], 0.0) for r in r5
                                                         for c in ('', '0') for x in G.TARGETS),
                            'max_abs_logs_diff': max(abs(r[f'lsfine{c}_{x}'] - r[f'lsopt{c}_{x}']) for r in r5
                                                     for c in ('', '0') for x in G.TARGETS),
                            'recomputes_main': all(a['G'] == b['G'] for a, b in zip(r5, main_recs)),
                            'replicates': len(r5)}
        r6 = recs_of(results, jobs, ('c6', t['text_id']))
        c6[t['text_id']] = {'max_abs_G_diff': max(abs(r['G'] - r['G_alt']) for r in r6),
                            'recomputes_main': all(a['G'] == b['G'] for a, b in zip(r6, main_recs)),
                            'replicates': len(r6)}
    out['gates']['C5'] = {'per_text': c5, 'tol_laplace_bits': C5_TOL, 'tol_g_bits': C5_G_TOL, 'fine_step': G.FINE_STEP,
                          'pass': all(v['max_laplace_shortfall'] <= C5_TOL and v['max_abs_g_diff'] <= C5_G_TOL
                                      and v['recomputes_main'] for v in c5.values())}
    out['gates']['C6'] = {'per_text': c6, 'tol_bits': C6_TOL, 'nodes': [G.AGH_NODES, G.AGH_NODES_CHECK],
                          'pass': all(v['max_abs_G_diff'] <= C6_TOL and v['recomputes_main'] for v in c6.values())}
    log(f"C1 {out['gates']['C1']['pass']}  C2 {out['gates']['C2']['pass']}  C5 {out['gates']['C5']['pass']} "
        f"(Laplace shortfall {max(v['max_laplace_shortfall'] for v in c5.values()):.2e}, "
        f"g {max(v['max_abs_g_diff'] for v in c5.values()):.2e})  C6 {out['gates']['C6']['pass']} "
        f"(max {max(v['max_abs_G_diff'] for v in c6.values()):.2e})")

    # power curves (report) and P1 (code check)
    curves, p1 = {}, {}
    for t in panel:
        hi, med = t['summ']['G']['hi'], t['summ']['G']['median']
        cv = {}
        for arm in ('init', 'fin', 'both'):
            rates = {}
            for p in P_GRID:
                recs = recs_of(results, jobs, ('curve', t['text_id'], arm, p))
                rates[str(p)] = float(np.mean([r['G'] > hi for r in recs]))
                if arm == 'both' and p == 1.0:
                    p1[t['text_id']] = bool(np.median([r['G'] for r in recs]) > med)
            cv[arm] = {'rates': rates, 'p80': next((p for p in P_GRID if rates[str(p)] >= 0.8), None)}
        curves[t['text_id']] = cv
    out['power_curves'] = curves
    out['gates']['P1'] = {'per_text': p1, 'pass': all(p1.values())}
    log(f"power curves done; P1 {out['gates']['P1']['pass']}")

    # stage 2: power hosts (class texts at or below the class median G_EB) [D1]
    texts = [panel_entry(t, t['summ']) for t in panel]
    classes = sorted(set(t['cls'] for t in panel))
    hosts = {}
    host_jobs = []
    for c in classes:
        tc = [t for t in panel if t['cls'] == c]
        cm = float(np.median([t['summ']['G']['median'] for t in tc]))
        hosts[c] = [t['text_id'] for t in tc if t['summ']['G']['median'] <= cm]
        for h in hosts[c]:
            ht = byid[h]
            for li, (lev, pl) in enumerate(HOST_LEVELS.items()):
                for sd in range(HOST_SEEDS):
                    add_run(host_jobs, ('host', c, h, lev, sd), f'main:{h}', N, ht['index'], R['host'],
                            ARM['host'] + 10 * li + sd, chunk, plant=pl)
    log(f'stage 2: {len(host_jobs)} host tasks; hosts {hosts}')
    results = run_jobs(host_jobs, reg, workers, sink, results)
    jobs_all = jobs + host_jobs

    class_info = {}
    for c in classes:
        tc = [t for t in panel if t['cls'] == c]
        class_info[c] = {'n_texts': len(tc), 'n_langs': len(set(t['lang'] for t in tc)), 'hosts': hosts[c],
                         'n_hosts': len(hosts[c])}
        class_info[c]['count_callable'] = bool(class_info[c]['n_texts'] >= CLASS_MIN['texts'] and
                                               class_info[c]['n_langs'] >= CLASS_MIN['languages'] and
                                               class_info[c]['n_hosts'] >= CLASS_MIN['hosts'])
    count_callable = [c for c in classes if class_info[c]['count_callable']]

    power = {}
    for c in classes:
        pooled = {lev: {r: [] for r in G.RULES} for lev in HOST_LEVELS}
        pooled_main = {lev: {r: [] for r in G.RULES} for lev in HOST_LEVELS}
        per_host = {}
        for h in hosts[c]:
            rest = [t for t in texts if t['text_id'] != h]
            models = {k: G.panel_model(rest, k) for k in G.STATS}
            ph = {}
            for lev in HOST_LEVELS:
                hits = {r: [] for r in G.RULES}
                for sd in range(HOST_SEEDS):
                    recs = recs_of(results, jobs_all, ('host', c, h, lev, sd))
                    bs = {k: G.summarise(recs, k) for k in G.STATS}
                    parts = {k: G.rule_parts(bs[k], models[k]) for k in G.STATS}
                    for r in G.RULES:
                        v = G.holds_both(parts, c, r)
                        # full label (confirmation S2): the P5 subset rule as well, with the host out of the subset
                        p5 = G.p5_subset(bs, rest, {c: {'rule': r}})
                        if p5['required'] and c in p5['classes_present']:
                            p5c = p5['per_class'].get(c)
                            vf = bool(v and p5c is not None and p5c['holds'])
                        else:
                            vf = v
                        hits[r].append(vf); pooled[lev][r].append(vf); pooled_main[lev][r].append(v)
                ph[lev] = {r: float(np.mean(hits[r])) for r in G.RULES}
            per_host[h] = ph
        power[c] = {'per_host': per_host, 'power_is': 'full label: main rule and the P5 subset rule (section 6, S2)',
                    'pooled': {lev: {r: float(np.mean(v)) if v else 0.0 for r, v in d.items()} for lev, d in pooled.items()},
                    'pooled_main_rule_only': {lev: {r: float(np.mean(v)) if v else 0.0 for r, v in d.items()}
                                              for lev, d in pooled_main.items()},
                    'effective_n_hosts': len(hosts[c]), 'seeds_per_host': HOST_SEEDS, 'R_host': R['host'],
                    'R_B': R['main']}
        log(f"class {c}: pooled power p0.4 {power[c]['pooled']['p0.4']}  p1.0 {power[c]['pooled']['p1.0']}  "
            f"p_B {power[c]['pooled']['p_B']}")

    # size [D1]
    loo_per, loo_tab = loo_size(texts, count_callable)
    sel, model_tab, model_cfg = select_rules(classes, power, loo_tab, texts, count_callable)
    for r in G.RULES:
        log(f"size {r}: LOO size {loo_tab[r]['size']} attributable {loo_tab[r]['attributable']} family-wise "
            f"{loo_tab[r]['family_wise']:.3f}; model size {model_tab['rules'][r]['size']}")
    config = {c: sel[c]['selected'] for c in classes}
    fw_cfg = loo_fw_config(loo_per, config)                  # cross-class shares: reported, not gating (A1)
    overall_cfg = loo_overall_outside(loo_per, config)
    assert all(loo_tab[config[c]]['size'][c] == 0 for c in classes if config[c] is not None)
    assert overall_cfg == 0.0, overall_cfg
    for c in classes:
        sel[c].update(class_info[c])
        sel[c]['power_pooled'] = power[c]['pooled']
        log(f"class {c}: selected {sel[c]['selected']} low-power {sel[c]['low_power']} ({sel[c]['reason']})")
    out['power'] = power
    out['size'] = {'loo': {'per_text': loo_per, 'per_rule': loo_tab}, 'model': model_tab,
                   'selected_config': {'config': config, 'loo_any_class_outside_report': fw_cfg,
                                       'loo_overall_outside': overall_cfg,
                                       'model_union_report': model_cfg['config_union']}}
    out['rule_selection'] = sel

    # C4 (gate) [D11]
    c4 = {}
    for t in c4set:
        recs = recs_of(results, jobs_all, ('c4', t['text_id']))
        c4[t['text_id']] = {'cls': t['cls'], 'pure_runon': t['pure_runon'],
                            **{k: G.summarise(recs, k) for k in ('G', 'e_init', 'e_fin')}}
    gl = [v for v in c4.values() if v['cls'] == 'L']
    gr = [v for v in c4.values() if v['pure_runon']]
    medL = float(np.median([v['G']['median'] for v in gl])) if gl else float('nan')
    medR = float(np.median([v['G']['median'] for v in gr])) if gr else float('nan')
    sdL = float(np.median([math.sqrt(v['G']['var']) for v in gl])) if gl else float('nan')
    sdR = float(np.median([math.sqrt(v['G']['var']) for v in gr])) if gr else float('nan')
    margin = 2.0 * max(sdL, sdR)
    out['gates']['C4'] = {'per_text': c4, 'median_L': medL, 'median_pure_runon': medR, 'median_sd_L': sdL,
                          'median_sd_pure_runon': sdR, 'margin': margin, 'difference': medL - medR,
                          'pass': bool(medL - medR > margin)}
    log(f'C4 median L {medL:+.4f} - pure run-on {medR:+.4f} = {medL - medR:+.4f} vs margin {margin:.4f}: '
        f'{out["gates"]["C4"]["pass"]}')

    # panel-wide feasibility [D15]
    feas = {'n_texts': len(panel), 'n_languages': len(set(t['lang'] for t in panel)),
            'n_hands': len(set(t['hand'] for t in panel if t['hand'])),
            'n_genres': len(set(t['genre'] for t in panel if t['genre'])),
            'n_compilations': sum(t['compilation'] is True for t in panel),
            'compilation_field_missing': [t['text_id'] for t in panel if t['compilation'] is None],
            'thresholds': FEAS, 'class_minimums': CLASS_MIN, 'by_class': class_info,
            'callable_classes': [c for c in classes if sel[c]['callable']]}
    feas['any_class_callable'] = bool(feas['callable_classes'])
    feas['pass'] = bool(feas['n_texts'] >= FEAS['texts'] and feas['n_languages'] >= FEAS['languages'] and
                        feas['n_hands'] >= FEAS['hands'] and feas['n_genres'] >= FEAS['genres'] and
                        feas['n_compilations'] >= FEAS['compilations'] and feas['any_class_callable'])
    out['gates']['feasibility'] = feas
    out['all_gates_pass'] = bool(all(out['gates'][k]['pass'] for k in ('C1', 'C2', 'C5', 'C6', 'P1', 'C4', 'feasibility')))

    # timing (excluded from determinism comparisons)
    tm = {}
    for j in jobs_all:
        res = results[j['id']]
        kind = j['key'][0]
        d = tm.setdefault(kind, {'secs': 0.0, 'reps': 0})
        d['secs'] += res['secs']; d['reps'] += res['n_reps']
    for d in tm.values():
        d['secs_per_rep'] = d['secs'] / max(d['reps'], 1)
    out['timing'] = {'per_kind': tm, 'workers': workers}
    out['runtime_s'] = time.time() - T0
    (RES / f'cal822{tag}.json').write_text(json.dumps(out, indent=1), encoding='utf-8')

    # every replicate, in task order (byte-identical across worker counts)
    with open(RES / f'cal822{tag}_reps.jsonl.gz', 'wb') as raw:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as gz:
            for j in jobs_all:
                res = results[j['id']]
                if j['kind'] == 'c2':
                    gz.write((json.dumps({'task': j['key'], 'identical': res['identical']}) + '\n').encode('utf-8'))
                    continue
                for i, r in enumerate(res['recs']):
                    gz.write((json.dumps({'task': j['key'], 'r': j['r0'] + i, **r}) + '\n').encode('utf-8'))
    sink.unlink(missing_ok=True)
    log(f'ALL GATES PASS {out["all_gates_pass"]}; runtime {out["runtime_s"]:.0f} s')
    LOG.close()
    LOG = None
    return out


if __name__ == '__main__':
    w = 4
    if '--workers' in sys.argv:
        w = int(sys.argv[sys.argv.index('--workers') + 1])
    sm = '--smoke' in sys.argv
    if '--crash-after' in sys.argv:
        if not sm:
            sys.exit('refused: --crash-after is a smoke test hook')
        CRASH_AFTER = int(sys.argv[sys.argv.index('--crash-after') + 1])
    if '--resume' in sys.argv and not sm:
        sys.exit('refused: --resume is a smoke test hook (a real restart is automatic)')
    main(smoke=sm, workers=w, resume='--resume' in sys.argv)
