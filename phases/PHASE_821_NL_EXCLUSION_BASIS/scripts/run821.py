"""PHASE_821 locked run (PRE_REGISTRATION v2.2, sections 5 and 7): B (ZL) placed once, then descriptives.

Guard: refuses unless the tag phase821-lock exists, results/cal821.json is a non-smoke calibration with every gate
passed, and results/run821.json does not exist. NL texts are recomputed with the calibration seeds and must match the
calibration summaries exactly (fidelity check) before B is computed.
Usage: python run821.py [--smoke]   (smoke: guard skipped, synthetic B and panel, small R; writes *_smoke files)
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

if sys.flags.hash_randomization and __name__ == '__main__':          # audit S1: hash seed actually fixed
    os.environ['PYTHONHASHSEED'] = '0'
    os.execv(sys.executable, [sys.executable] + sys.argv)

HERE = Path(__file__).resolve().parent
PH = HERE.parent
RES = PH / 'results'
ROOT = PH.parents[1]


def _imp(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


G = _imp('g821', HERE / 'g821.py')
CAL = _imp('cal821', HERE / 'cal821.py')
U = _imp('units821', HERE / 'units821.py')

R_MAIN, R_DESC = 1000, 200
LOG = None


def log(msg):
    line = f'[{time.strftime("%H:%M:%S")}] {msg}'
    print(line, flush=True)
    if LOG is not None:
        LOG.write(line + '\n'); LOG.flush()


def guard():
    ok = subprocess.run(['git', 'rev-parse', '-q', '--verify', 'refs/tags/phase821-lock'], cwd=ROOT,
                        capture_output=True).returncode == 0
    if not ok:
        sys.exit('refused: tag phase821-lock not found')
    cal = json.loads((RES / 'cal821.json').read_text(encoding='utf-8'))
    if cal.get('smoke') or not cal.get('all_gates_pass'):
        sys.exit('refused: calibration missing, smoke, or a gate failed')
    if (RES / 'run821_decisive.json').exists() or (RES / 'run821_log.txt').exists():
        sys.exit('refused: run821 outputs exist (run once)')
    import hashlib
    h = json.loads((RES / 'build821_hashes.json').read_text(encoding='utf-8'))
    zl = ROOT / h['zl_official']['path']
    if hashlib.sha256(zl.read_bytes()).hexdigest() != h['zl_official']['sha256']:
        sys.exit('refused: ZL_official.txt differs from its frozen hash')
    for k, v in h['built_json'].items():
        if hashlib.sha256((PH / k).read_bytes()).hexdigest() != v:
            sys.exit(f'refused: {k} differs from its frozen hash')
    if subprocess.run(['git', 'diff', '--quiet', 'phase821-lock', '--', str(HERE), str(RES / 'cal821.json')],
                      cwd=ROOT).returncode != 0:
        sys.exit('refused: scripts or cal821.json changed since phase821-lock')
    return cal


# ------------------------------------------------------------------------------------------------ B variants
def b_h_track():
    """H track, Currier B, P placement, from interlinear_full_words.txt; '*' tokens -> None; paragraph edges from
    par_initial == 1 / par_final == 1. No '<->' information in this file (declared)."""
    path = ROOT / 'data/transcriptions/interlinear_full_words.txt'
    lines = defaultdict(list)
    order = []
    with open(path, encoding='utf-8') as f:
        hdr = [h.strip('"') for h in f.readline().rstrip('\n').split('\t')]
        ix = {h: i for i, h in enumerate(hdr)}
        for raw in f:
            r = [c.strip('"') for c in raw.rstrip('\n').split('\t')]
            if r[ix['transcriber']] != 'H' or r[ix['language']] != 'B' or not r[ix['placement']].startswith('P'):
                continue
            w = r[ix['word']]
            if not w.strip():
                continue
            key = (r[ix['folio']], r[ix['placement']], r[ix['line_number']])
            if key not in lines:
                order.append(key)
            lines[key].append((None if '*' in w else w, r[ix['par_initial']] == '1', r[ix['par_final']] == '1',
                               r[ix['section']]))
    pages, cur = [], None
    for key in order:
        toks = lines[key]
        rec = {'n': len(order), 'tokens': [t[0] for t in toks], 'section': toks[0][3],
               'flags': {'unit_first': any(t[1] for t in toks), 'unit_last': any(t[2] for t in toks),
                         'interrupted': False, 'unreadable_edge': toks[0][0] is None or toks[-1][0] is None,
                         'interior_gap': False, 'excluded': False}}
        if cur is None or cur['page'] != key[0]:
            cur = {'page': key[0], 'lines': []}
            pages.append(cur)
        cur['lines'].append(rec)
    return {'text_id': 'B_H', 'pages': pages}


def b_agreeing_edges(bz, bh):
    """ZL lines whose first and last tokens read identically in H (matched by folio and order within folio)."""
    hp = {p['page']: [ln['tokens'] for ln in p['lines']] for p in bh['pages']}
    out = {'text_id': 'B_ZL_agree', 'pages': []}
    kept = dropped = 0
    for p in bz['pages']:
        hl = hp.get(p['page'], [])
        lines = []
        for i, ln in enumerate(p['lines']):
            ht = hl[i] if i < len(hl) else None
            agree = bool(ht) and ln['tokens'] and ht[0] == ln['tokens'][0] and ht[-1] == ln['tokens'][-1]
            f = dict(ln['flags'])
            if not agree:
                f['excluded'] = 'edge disagreement ZL/H'
                dropped += 1
            else:
                kept += 1
            lines.append({**ln, 'flags': f})
        out['pages'].append({'page': p['page'], 'lines': lines})
    return out, kept, dropped


def b_by_section(bz):
    secs = defaultdict(list)
    for p in bz['pages']:
        s = Counter(ln.get('section') for ln in p['lines']).most_common(1)[0][0]
        secs[s].append(p)
    return {s: {'text_id': f'B_sec_{s}', 'pages': pg} for s, pg in secs.items()}


def currier_a():
    """ZL Currier A paragraph text, P placement, same cleaning as core782.load_b, unit flags as units821."""
    core = sys.modules.get('core782') or U._core()
    src = open(core.ZL, encoding='utf-8', errors='replace').read().splitlines()
    lang = None
    pages, cur, prev_last_idx = [], None, None
    recs = []
    for raw in src:
        m = re.match(r'^<(f\w+)>\s+<!(.*)>', raw)
        if m:
            L = re.search(r'\$L=(\w)', m.group(2)); lang = L.group(1) if L else None
            continue
        m = re.match(r'^<(f\w+)\.(\d+),([@+=*&~])(\w+)>\s+(.*)$', raw)
        if not m or lang != 'A' or not m.group(4).startswith('P'):
            continue
        body = m.group(5)
        text, para = core._clean_zl(body)
        segs = text.split('<->')
        toks, brk = [], False
        for si, seg in enumerate(segs):
            seg = re.sub(r'<[^>]*>', '', seg).strip()
            parts = re.split(r'([.,])', seg)
            st, sep = [], None
            for q in parts:
                if q in ('.', ','):
                    sep = q
                elif q:
                    if sep == ',' and st:
                        st[-1] = st[-1] + q
                    else:
                        st.append(q)
                    sep = None
            for t in st:
                toks.append(None if ('?' in t or '*' in t) else ''.join(core.GLYPH_RE.findall(t)))
            if si > 0:
                brk = True
        if not toks:
            continue
        recs.append({'page': m.group(1), 'tokens': toks, 'first': para,
                     'last': m.group(3) == '=' or '<$>' in body, 'brk': brk})
    for i in range(1, len(recs)):
        if recs[i]['first'] and not recs[i - 1]['last']:
            recs[i - 1]['last'] = True
    for r in recs:
        if cur is None or cur['page'] != r['page']:
            cur = {'page': r['page'], 'lines': []}; pages.append(cur)
        cur['lines'].append({'tokens': r['tokens'], 'flags': {
            'unit_first': r['first'], 'unit_last': r['last'], 'interrupted': r['brk'],
            'unreadable_edge': r['tokens'][0] is None or r['tokens'][-1] is None, 'interior_gap': False,
            'excluded': False}})
    return {'text_id': 'A_ZL', 'pages': pages}


# ------------------------------------------------------------------------------------------------ helpers
def run_summ(pages, N, idx, R, arm=0, **kw):
    recs = G.run_text(pages, N, idx, R, arm=arm, **kw)
    return recs, {k: G.summarise(recs, k) for k in ('G', 'Gn', 'e_init', 'e_fin', 'en_init', 'en_fin')}


def decide(bsum, panel_summ, keys=('G', 'Gn')):
    per, bounds = {}, {}
    for key in keys:
        y = [t[key]['median'] for t in panel_summ]
        s2 = [t[key]['var'] for t in panel_summ]
        b, info = G.prediction_bounds(y, [t['lang'] for t in panel_summ], [t['cls'] for t in panel_summ], s2)
        bounds[key] = {'bound': b, 'reml': info}
        per[key] = G.class_labels(bsum[key], panel_summ, key, b)
    return G.overall(per), per, bounds


def leaf_of(pid):
    m = re.match(r'^(.*?)([rv])(\d*)$', str(pid))
    return m.group(1) + m.group(3) if m else str(pid)


def replicate_by_leaf(pages, N, rng, prior_sd=G.PRIOR_SD, x_cover=G.X_COVER):
    """As g821.replicate, but halves are assigned by leaf (recto and verso of one leaf in the same half)."""
    window, whole = G.draw_window(pages, N, rng)
    if len(window) >= G.MIN_PAGES:
        leaves = {}
        for pid, _ in window:
            leaves.setdefault(leaf_of(pid), len(leaves))
        units = [lines for _, lines in window]
        side = [leaves[leaf_of(pid)] % 2 for pid, _ in window]
    else:
        units = G.as_units(window)
        side = [i % 2 for i in range(len(units))]
    null_units = G.permute_lines(units, rng)
    ia = [i for i, s in enumerate(side) if s == 0]
    ib = [i for i, s in enumerate(side) if s == 1]
    ra, na = G.resample_half(ia, units, null_units, N / 2, rng)
    rb, nb = G.resample_half(ib, units, null_units, N / 2, rng)
    gr, *_ = G.gains(ra, rb, prior_sd, x_cover)
    gn, *_ = G.gains(na, nb, prior_sd, x_cover)
    e = {t: gr[t][0] - gn[t][0] for t in ('init', 'fin')}
    return {'G': e['init'] + e['fin']}


def rewrap(tokens, width, abbreviate, lines_per_page=30):
    """Greedy no-split wrap of a token stream to `width` characters (spaces count 1). With abbreviate, a word that does
    not fit is written as its first ceil(len/2) characters plus the abbreviation mark if that fits."""
    lines, cur, w = [], [], 0
    for t in tokens:
        L = len(t)
        need = L + (1 if cur else 0)
        if w + need <= width:
            cur.append(t); w += need; continue
        if abbreviate and cur:
            short = t[:math.ceil(L / 2)] + '⁘'
            if w + len(short) + 1 <= width:
                cur.append(short); lines.append(cur); cur, w = [], 0; continue
        if cur:
            lines.append(cur)
        cur, w = [t], L
    if cur:
        lines.append(cur)
    pages = [(f'pp{i // lines_per_page}', [ln for ln in lines[i:i + lines_per_page] if len(ln) >= G.L_MIN])
             for i in range(0, len(lines), lines_per_page)]
    return [p for p in pages if p[1]]


def first_unit_stat(pages, glyph_units, seed, group=None):
    """PHASE_782 first unit x zone excess (core782.ChunkSet, 30-line chunks, 60 medial), on the same retained lines."""
    core = sys.modules.get('core782') or U._core()
    lines = []
    for pid, lns in pages:
        for ln in lns:
            if any(t is None for t in ln):
                toks = [None if t is None else (tuple(core.GLYPH_RE.findall(t)) if glyph_units else tuple(t)) for t in ln]
            else:
                toks = [tuple(core.GLYPH_RE.findall(t)) if glyph_units else tuple(t) for t in ln]
            lines.append(core.Line(pid, False, toks, None, group))
    rng = np.random.default_rng(seed)
    try:
        cs = core.ChunkSet(lines, rng, L=30, K=60, within_groups=False)
        ex = cs.excess(200, rng)
        return {'median_excess_bits': float(np.median(ex)), 'n_chunks': int(len(ex))}
    except Exception as exc:                                       # descriptive only
        return {'error': repr(exc)}


# ------------------------------------------------------------------------------------------------ main
def nl_split_variant(built):
    """NL variant (section 7): drop each line flagged split_end and the next text line (marked splits only; lexically
    detected splits carry no per-line flag)."""
    out = {k: v for k, v in built.items() if k != 'pages'}
    pages, drop_next = [], False
    for pg in built['pages']:
        lines = []
        for ln in pg['lines']:
            f = dict(ln.get('flags', {}))
            if drop_next and not f.get('excluded'):
                f['excluded'] = 'beside a split boundary'; drop_next = False
            if (ln.get('flags') or {}).get('split_end'):
                f['excluded'] = f.get('excluded') or 'split boundary'; drop_next = True
            lines.append({**ln, 'flags': f})
        pages.append({'page': pg['page'], 'lines': lines})
    out['pages'] = pages
    return out


def panel_summaries(panel, N, R, arm, **kw):
    ps = []
    for t in panel:
        _, s = run_summ(t['pages'], N, t['index'], R, arm=arm, **kw)
        ps.append({'text_id': t['text_id'], 'cls': t['cls'], 'lang': t['lang'], **s})
    return ps


def decisive(smoke=False):
    """B placed once; writes run821[_smoke]_decisive.json and B's replicate log."""
    global LOG
    tag = '_smoke' if smoke else ''
    cal = None if smoke else guard()
    LOG = open(RES / f'run821{tag}_log.txt', 'w', encoding='utf-8')
    T0 = time.time()
    panel, N = CAL.load_panel(smoke)
    R1 = 60 if smoke else R_MAIN
    out = {'smoke': smoke, 'N': N, 'R': R1}
    panel_summ, fid = [], True
    for t in panel:
        _, summ = run_summ(t['pages'], N, t['index'], R1, arm=CAL.ARM['main'])
        if not smoke:
            c = cal['texts'][t['text_id']]
            fid &= all(abs(summ[k]['median'] - c[k]['median']) < 1e-12 and abs(summ[k]['var'] - c[k]['var']) < 1e-12
                       for k in ('G', 'Gn'))
        panel_summ.append({'text_id': t['text_id'], 'cls': t['cls'], 'lang': t['lang'], **summ})
    out['fidelity_ok'] = bool(fid)
    log(f'NL fidelity {fid}')
    if not fid:
        (RES / f'run821{tag}_decisive.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
        sys.exit('fidelity failed: NL summaries differ from calibration')
    if smoke:
        bpages = panel[0]['pages']
    else:
        bpages, bcounts = G.retain(U.build_b())
        out['B_counts'] = bcounts
    brecs, bsum = run_summ(bpages, N, 0, R1, arm=0)
    with open(RES / f'run821{tag}_B_reps.jsonl', 'w', encoding='utf-8') as f:
        for r in brecs:
            f.write(json.dumps(r) + '\n')
    lab, per, bounds = decide(bsum, panel_summ)
    out.update({'B': bsum, 'labels': lab, 'per_statistic': per, 'bounds': bounds, 'panel': panel_summ})
    log(f"B G {bsum['G']['median']:+.4f} [{bsum['G']['lo']:+.4f}, {bsum['G']['hi']:+.4f}]  Gn {bsum['Gn']['median']:+.4f}")
    log(f"LABEL {lab['overall']}  classes {lab['classes']}  below {lab['below']}")
    if not smoke:
        rep = json.loads((RES / 'build821_report.json').read_text(encoding='utf-8'))
        meta = {t['text_id']: t for t in rep['texts']}
        sub = [t for t in panel_summ if not meta[t['text_id']]['p5']['phrase_repeating']]
        out['p5_subset'] = {'texts': [t['text_id'] for t in sub], 'n_langs': len(set(t['lang'] for t in sub)),
                            'required': len(sub) >= 10 and len(set(t['lang'] for t in sub)) >= 5}
        try:
            l2, p2, _ = decide(bsum, sub)
            out['p5_subset'].update({'labels_report_only': l2, 'per_statistic': p2})
        except Exception as exc:
            out['p5_subset']['error'] = repr(exc)
    out['runtime_s'] = time.time() - T0
    (RES / f'run821{tag}_decisive.json').write_text(json.dumps(out, indent=1, default=str), encoding='utf-8')
    log(f"decisive part written; runtime {out['runtime_s']:.0f} s")


def descriptives(smoke=False):
    """Second invocation: reads the decisive file, never recomputes B's decisive summary (audit S3)."""
    global LOG
    tag = '_smoke' if smoke else ''
    dpath = RES / f'run821{tag}_decisive.json'
    if not dpath.exists():
        sys.exit('refused: decisive file missing')
    if (RES / f'run821{tag}_desc.json').exists() and not smoke:
        sys.exit('refused: descriptive outputs exist')
    D = json.loads(dpath.read_text(encoding='utf-8'))
    LOG = open(RES / f'run821{tag}_desc_log.txt', 'w', encoding='utf-8')
    T0 = time.time()
    panel, N = CAL.load_panel(smoke)
    Rd = 30 if smoke else R_DESC
    bsum, lab, panel_summ, per = D['B'], D['labels'], D['panel'], D['per_statistic']
    desc = {'R': Rd}
    desc['components'] = {k: bsum[k] for k in ('e_init', 'e_fin', 'en_init', 'en_fin')}
    desc['widths'] = {t['text_id']: t['G']['hi'] - t['G']['lo'] for t in panel_summ}
    desc['widths']['B'] = bsum['G']['hi'] - bsum['G']['lo']
    desc['nonoverlap_rule'] = {key: {c: v['a_nonoverlap'] for c, v in per[key].items()} for key in per}
    bpages = panel[0]['pages'] if smoke else G.retain(U.build_b())[0]

    # robustness grid at R_DESC; every cell compared with the R_DESC default cell (audit B4, declared in section 7)
    grid = {}
    for sd in (0.5, 1.0, 2.0):
        for xc in (0.5, 0.6, 0.7):
            ps = panel_summaries(panel, N, Rd, CAL.ARM['main'], prior_sd=sd, x_cover=xc)
            _, s = run_summ(bpages, N, 0, Rd, arm=0, prior_sd=sd, x_cover=xc)
            grid[f'sd{sd}_X{xc}'] = {'label': decide(s, ps)[0], 'B_G': s['G']['median']}
    default = grid['sd1.0_X0.6']['label']['overall']
    desc['robustness'] = grid
    desc['robustness_default_cell'] = default
    desc['fragile'] = any(v['label']['overall'] != default for v in grid.values())
    desc['default_cell_matches_decisive'] = default == lab['overall']
    log(f"robustness: default cell {default}, decisive {lab['overall']}, fragile {desc['fragile']}")
    if smoke:
        desc['runtime_s'] = time.time() - T0
        (RES / f'run821{tag}_desc.json').write_text(json.dumps(desc, indent=1, default=str), encoding='utf-8')
        log('smoke descriptives done'); return

    rep = json.loads((RES / 'build821_report.json').read_text(encoding='utf-8'))
    meta = {t['text_id']: t for t in rep['texts']}
    bz = U.build_b()
    bh = b_h_track()
    hp, hc = G.retain(bh)
    _, s = run_summ(hp, N, 0, Rd, arm=101)
    desc['B_H'] = {'counts': hc, 'G': s['G'], 'Gn': s['Gn'], 'label': decide(s, panel_summ)[0]}
    ag, kept, dropped = b_agreeing_edges(bz, bh)
    ap, _ = G.retain(ag)
    _, s = run_summ(ap, N, 0, Rd, arm=102)
    desc['B_ZL_agreeing_edges'] = {'kept': kept, 'dropped': dropped, 'G': s['G'], 'Gn': s['Gn']}
    desc['B_by_section'] = {}
    for sec, tx in b_by_section(bz).items():
        sp, _ = G.retain(tx)
        n = G.n_tokens(sp)
        if n >= 500:
            _, s = run_summ(sp, min(N, (n // 100) * 100), 0, Rd, arm=103)
            desc['B_by_section'][sec] = {'tokens': n, 'G': s['G'], 'Gn': s['Gn']}
        else:
            desc['B_by_section'][sec] = {'tokens': n, 'note': 'fewer than 500 analysable tokens'}
    apg, acn = G.retain(currier_a())
    na = G.n_tokens(apg)
    _, s = run_summ(apg, min(N, (na // 100) * 100), 0, Rd, arm=104)
    desc['Currier_A'] = {'counts': acn, 'G': s['G'], 'Gn': s['Gn']}
    log('B variants done')

    # S7: labels on the case-folded, fillers-dropped panel, and under the alternate judgement readings
    folded = []
    for t in panel:
        pg = G.retain(CAL.variant(t['built'], fold=True, drop_fillers=True))[0]
        _, s = run_summ(pg, N, t['index'], Rd, arm=CAL.ARM['main'])
        folded.append({'text_id': t['text_id'], 'cls': t['cls'], 'lang': t['lang'], **s})
    _, bs = run_summ(bpages, N, 0, Rd, arm=0)
    desc['labels_folded_fillers_dropped'] = decide(bs, folded)[0]
    alt = [m for m in rep['texts'] if m['status'] == 'decisive' and m['text_id'] not in rep['decisive_final']]
    adm = list(panel_summaries(panel, N, Rd, CAL.ARM['main']))
    for k, m in enumerate(alt, start=1):
        fp = PH / 'data/built' / f"{m['text_id']}.json"
        if fp.exists():
            pg = G.retain(json.loads(fp.read_text(encoding='utf-8')))[0]
            _, s = run_summ(pg, N, 800 + k, Rd, arm=CAL.ARM['main'])
            adm.append({'text_id': m['text_id'], 'cls': m['class'], 'lang': m['language'], **s})
    desc['labels_alternates_admitted'] = {'admitted': [m['text_id'] for m in alt], 'labels': decide(bs, adm)[0]}
    novds = [t for t in panel_summaries(panel, N, Rd, CAL.ARM['main']) if t['text_id'] != 'mvn_vds']
    desc['labels_vds_removed'] = decide(bs, novds)[0]

    # leaf split
    def by_leaf(pages, idx):
        v = []
        for r in range(Rd):
            rng = np.random.default_rng(np.random.SeedSequence([idx, r, 300]))
            v.append(replicate_by_leaf(pages, N, rng)['G'])
        v = np.array(v)
        return {'median': float(np.median(v)), 'lo': float(np.percentile(v, 2.5)), 'hi': float(np.percentile(v, 97.5))}
    desc['leaf_split'] = {'B': by_leaf(bpages, 0), **{t['text_id']: by_leaf(t['pages'], t['index']) for t in panel}}

    # pairwise matched N
    pw = {}
    for t in panel:
        Nj = int(min((G.n_tokens(t['pages']) // 100) * 100, 6000))
        _, st = run_summ(t['pages'], Nj, t['index'], Rd, arm=400)
        _, sb = run_summ(bpages, Nj, 0, Rd, arm=400)
        pw[t['text_id']] = {'N_j': Nj, 'B_G': sb['G']['median'], 'text_G': st['G']['median'],
                            'z': (sb['G']['median'] - st['G']['median']) / math.sqrt(sb['G']['var'] + st['G']['var'])}
    desc['pairwise_N'] = pw

    # NL variants
    nlv = {}
    for t in panel:
        r1 = {}
        for name, bl in (('fillers_dropped', CAL.variant(t['built'], drop_fillers=True)),
                         ('case_folded', CAL.variant(t['built'], fold=True)),
                         ('split_boundary_lines_dropped', nl_split_variant(t['built']))):
            pg = G.retain(bl)[0]
            _, s = run_summ(pg, N, t['index'], Rd, arm=500)
            r1[name] = s['G']['median']
        nlv[t['text_id']] = r1
    desc['NL_variants'] = nlv
    desc['NL_variants_not_built'] = ['punctuation kept (the build removes punctuation; declared dropped in v2.3)']

    # descriptive texts, and no-split re-wrap of high-split prose
    dd = {}
    for t in rep['texts']:
        if t['text_id'] in rep['decisive_final']:
            continue
        fpath = PH / 'data/built' / f"{t['text_id']}.json"
        if not fpath.exists():
            continue
        pg = G.retain(json.loads(fpath.read_text(encoding='utf-8')))[0]
        n = G.n_tokens(pg)
        if n < 500:
            continue
        _, s = run_summ(pg, min(N, (n // 100) * 100), 900 + len(dd), Rd, arm=600)
        row = {'status': t['status'], 'language': t['language'], 'tokens': n, 'G': s['G']['median'],
               'Gn': s['Gn']['median']}
        if (t.get('split_screen') or {}).get('raw_split_rate_per_line', 0) > 0.03:
            stream = [tok for _, lns in pg for ln in lns for tok in ln if tok is not None]
            width = int(np.median([sum(len(x or '') for x in ln) + len(ln) - 1 for _, lns in pg for ln in lns]))
            for ab in (False, True):
                rp = rewrap(stream, width, ab)
                nn = G.n_tokens(rp)
                if nn >= 500:
                    _, s2 = run_summ(rp, min(N, (nn // 100) * 100), 950 + len(dd), Rd, arm=601 + int(ab))
                    row[f'rewrap_{"abbrev" if ab else "plain"}'] = s2['G']['median']
        dd[t['text_id']] = row
    desc['descriptive_texts'] = dd
    desc['P5'] = {t['text_id']: meta[t['text_id']]['p5'] for t in panel}
    fu = {'B': first_unit_stat(bpages, True, 7)}
    for t in panel:
        fu[t['text_id']] = first_unit_stat(t['pages'], False, 7)
    desc['first_unit_782'] = fu
    desc['in_period_order'] = sorted(
        [(t['text_id'], t['G']['median']) for t in panel_summ if meta[t['text_id']].get('in_period')] +
        [('B', bsum['G']['median'])], key=lambda x: -x[1])
    desc['runtime_s'] = time.time() - T0
    (RES / f'run821{tag}_desc.json').write_text(json.dumps(desc, indent=1, default=str), encoding='utf-8')
    log(f"descriptives done; runtime {desc['runtime_s']:.0f} s")


if __name__ == '__main__':
    sm = '--smoke' in sys.argv
    if '--desc' in sys.argv:
        descriptives(sm)
    else:
        decisive(sm)
