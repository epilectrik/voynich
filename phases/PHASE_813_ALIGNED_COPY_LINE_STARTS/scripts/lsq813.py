#!/usr/bin/env python3
"""PHASE_813 library: does copy-and-modify generation with line starts copied from the line above reproduce
PHASE_811's line-start dependence?

Generator: Timm & Schinner's own released code (GitHub TorstenTimm/SelfCitationTextgenerator, commit TS_COMMIT, MIT
licence; clone in external/timm-selfcitation, gitignored), compiled from source with a portable JDK 17
(external/jdk17), driven by java/de/voynich/text/SkeletonDriver.java on Currier B's skeleton (page breaks = folios,
paragraph breaks, number of readable words per line). Blockers (uncertain words) are put back in place afterwards, so
every member passes lsq812.check_alignment. Ensembles: ENSEMBLES / SPEC.

Statistics, codings, placement and labels are PHASE_812's (lsq812), unchanged. The only change in measurement is the
null sampler: exact813.null_index_hybrid (rejection with a proposal budget, else an exact count), which draws from the
same null N / N_B4 without stalling on a same-start excess. Descriptive addition: each corpus's start-pair table in
Currier B's FK labels (cell excess = observed - null mean). Nothing here is run at import.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parents[1]
ROOT = PH.parent
PHD = HERE.parent
for _p in (PH / 'PHASE_812_LINE_START_GENERATORS' / 'scripts', HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import lsq812 as S  # noqa: E402
import exact813 as X  # noqa: E402

Q = S.Q
TS_DIR = ROOT / 'external' / 'timm-selfcitation'
TS_COMMIT = 'a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7'
JDK_BIN = ROOT / 'external' / 'jdk17' / 'jdk-17.0.21.1+2' / 'bin'
JAVA_DRIVER = PHD / 'java'
BUILD = ROOT / 'external' / 'phase813_build'          # gitignored: compiled classes, run directories
GEN = ROOT / 'external' / 'phase813_gen'              # gitignored: generated members (JSONL), hashed in results

ENSEMBLES = ('ts_page', 'ts_position', 'ts_align25', 'ts_align50', 'ts_align100')
SPEC = {'ts_page': ('page', 0), 'ts_position': ('position', 0), 'ts_align25': ('page', 25),
        'ts_align50': ('page', 50), 'ts_align100': ('page', 100)}
LABEL = {'ts_page': 'Timm & Schinner generator as released (sourceChooser=page, all defaults)',
         'ts_position': 'Timm & Schinner generator, released option sourceChooser=position',
         'ts_align25': 'stress: one aligned offer per line start (start above as source) with p 0.25, else page chooser',
         'ts_align50': 'stress: one aligned offer per line start (start above as source) with p 0.50, else page chooser',
         'ts_align100': 'stress: one aligned offer at every line start (start above as source), else page chooser'}
PER_PAIR = ('G2_FK', 'ASYM_FK')           # per-pair excess = excess / off-diagonal pairs (design audit D5)
NNULL_DEFAULT = 500


# ------------------------------------------------------------------ generator
def _git_head(path):
    return subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=path, capture_output=True, text=True).stdout.strip()


def layout_rows(sk):
    """'page parInitial nWords' per skeleton line; a paragraph starts at par_initial or a new folio (lsq812.paragraphs)."""
    rows, pages, prev = [], {}, None
    for i, (ws, f, p) in enumerate(zip(sk['lines'], sk['folio'], sk['par_initial'])):
        pi = 1 if (i == 0 or p or f != prev) else 0
        rows.append(f'{pages.setdefault(f, len(pages))} {pi} {sum(1 for w in ws if w is not None)}')
        prev = f
    return rows


def java_sources():
    return sorted((TS_DIR / 'source' / 'src' / 'main' / 'java').rglob('*.java')) + sorted(JAVA_DRIVER.rglob('*.java'))


def build_java():
    """Compile the authors' sources and the driver into BUILD/classes; -> classes path. Checks the clone's commit."""
    head = _git_head(TS_DIR)
    assert head == TS_COMMIT, f'timm-selfcitation is at {head}, expected {TS_COMMIT}'
    cls = BUILD / 'classes'
    cls.mkdir(parents=True, exist_ok=True)
    lst = BUILD / 'sources.txt'
    lst.write_text('\n'.join(str(p) for p in java_sources()) + '\n', encoding='utf-8')
    r = subprocess.run([str(JDK_BIN / 'javac'), '-nowarn', '-encoding', 'UTF-8', '-d', str(cls), f'@{lst}'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return cls


def conf_text(chooser):
    """The released executable/conf.properties with method.sourceChooser set (the only edit)."""
    txt = (TS_DIR / 'executable' / 'conf.properties').read_text(encoding='utf-8')
    old = 'method.sourceChooser=page'
    assert txt.count(old) == 1
    return txt.replace(old, f'method.sourceChooser={chooser}')


def gen_seed(e, m):
    return 813_000_000 + 10_000 * e + m


def generate(name, seeds, out_path, classes, sk, idle=True):
    """Run the driver for one ensemble over `seeds` (one JVM, seeds in the given order) -> out_path (JSONL)."""
    chooser, p_align = SPEC[name]
    rd = BUILD / f'run_{name}_{os.getpid()}'
    rd.mkdir(parents=True, exist_ok=True)
    (rd / 'conf.properties').write_text(conf_text(chooser), encoding='utf-8')
    (rd / 'layout.txt').write_text('\n'.join(layout_rows(sk)) + '\n', encoding='utf-8')
    (rd / 'seeds.txt').write_text('\n'.join(str(s) for s in seeds) + '\n', encoding='utf-8')
    flags = 0x00000040 if (idle and os.name == 'nt') else 0          # IDLE_PRIORITY_CLASS
    r = subprocess.run([str(JDK_BIN / 'java'), '-Xmx1g', '-cp', str(classes), 'de.voynich.text.SkeletonDriver',
                        'layout.txt', str(Path(out_path).resolve()), str(p_align), 'seeds.txt'],
                       cwd=rd, capture_output=True, text=True, creationflags=flags)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:])
    return out_path


def place_member(sk, gen_lines, name='member'):
    """Generated readable words -> lines aligned with the skeleton (None at blockers); checked (lsq812)."""
    assert len(gen_lines) == len(sk['lines'])
    out = []
    for ws, gen in zip(sk['lines'], gen_lines):
        assert len(gen) == sum(1 for w in ws if w is not None)
        it = iter(gen)
        out.append([None if w is None else next(it) for w in ws])
    S.check_alignment(sk, out, name)
    return out


def file_sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def skeleton_sha256(sk):
    blob = json.dumps({'lines': sk['lines'], 'folio': list(map(str, sk['folio'])),
                       'par_initial': [bool(x) for x in sk['par_initial']], 'keys': [list(map(str, k)) for k in sk['keys']]})
    return hashlib.sha256(blob.encode('utf-8')).hexdigest()


def interior_line_indices(sk, merged):
    """Skeleton indices of the interior lines (lines 4 to n-1 of paragraphs with 7+ lines that contain no merged
    line), by lsq812.paragraphs' paragraph rule and lsq811's interior definition."""
    out, cur, prev = [], [], None
    bad = False

    def close():
        if cur and not bad and len(cur) >= 7:
            out.extend(cur[3:-1])
    for i, f in enumerate(sk['folio']):
        if i == 0 or sk['par_initial'][i] or f != prev:
            close()
            cur, bad = [], False
        cur.append(i)
        bad = bad or bool(merged[i])
        prev = f
    close()
    return out


def source_shares(sk, gen, merged=None):
    """Realised first-word sources (descriptive; design audit D4/D12, confirmation pass E2), over the skeleton lines
    that are not paragraph-initial and, if merged is given, over the interior lines (what G2 and ASYM see): shares of
    A (aligned offer accepted), I (configured chooser), F (forced suggestion); mean chooser calls per line start; among
    A lines, the share whose first glyph unit equals the first glyph unit of the line above."""
    rows = layout_rows(sk)
    src, calls, lines = gen['src'], gen['calls'], gen['lines']
    first = [S.L6.eva_units(ws[0])[0] if ws and ws[0] else None for ws in lines]

    def tally(idx):
        n = {'A': 0, 'I': 0, 'F': 0}
        same_a = ncalls = 0
        for i in idx:
            n[src[i]] = n.get(src[i], 0) + 1
            ncalls += calls[i]
            if src[i] == 'A' and first[i] is not None and first[i] == first[i - 1]:
                same_a += 1
        tot = max(len(idx), 1)
        return {'A': n['A'] / tot, 'I': n['I'] / tot, 'F': n['F'] / tot, 'calls_mean': ncalls / tot,
                'A_keeps_first_glyph': same_a / n['A'] if n['A'] else float('nan'), 'lines': len(idx)}
    out = tally([i for i, r in enumerate(rows) if r.split()[1] == '0'])
    if merged is not None:
        out['interior'] = tally(interior_line_indices(sk, merged))
    return out


# ------------------------------------------------------------------ per-pair reading (PRE_REGISTRATION section 7)
def _pp_status(p):
    if not p or not p.get('R'):
        return 'no members'
    if p['outside']:
        return f'outside, {p["side"]}'
    if p['in_band']:
        return 'in band'
    return 'tail, B high' if p['B'] > p['q95'] else 'tail, B low'


def per_pair_reading(lab, pp):
    """The section 7 per-pair reading (design audit D5 d; confirmation pass E1, E4). -> dict:
      separated       only for NOT REPRODUCED (B above): at least one of G2_FK and ASYM_FK is outside (B above) on z
                      AND its per-pair excess is outside (B above), and neither statistic's per-pair excess is
                      outside (B below), whether or not it is outside on z;
      counts_as_tail  for the section 7 implication: the label is neither NOT REPRODUCED (B above) nor UNRESOLVED, or
                      it is NOT REPRODUCED (B above) without separation;
      separated_stats the statistics separated on z and per pair; status: each statistic's per-pair placement; text.
    The label itself is never changed."""
    status = {k: _pp_status(pp.get(k)) for k in PER_PAIR}
    st = '; '.join(f'{k} {v}' for k, v in status.items())
    above = [k for k in PER_PAIR if status[k] in ('outside, B below', 'tail, B low')]
    tail_note = (f"; per pair, the setting's dependence is at or above B's on {', '.join(above)}, so B's lead in z "
                 f"reflects the pair count" if above else '')
    if lab['label'] == 'UNRESOLVED':
        return {'separated': False, 'counts_as_tail': False, 'separated_stats': [], 'status': status,
                'text': 'UNRESOLVED: no reading'}
    if not (lab['label'] == 'NOT REPRODUCED' and lab['direction'] == 'B above'):
        return {'separated': False, 'counts_as_tail': True, 'separated_stats': [], 'status': status,
                'text': f'per pair: {st}{tail_note}'}
    sep = [k for k in PER_PAIR if lab['placement'][k].get('outside') and lab['placement'][k].get('side') == 'B above'
           and status[k] == 'outside, B above']
    below = [k for k in PER_PAIR if status[k] == 'outside, B below']
    separated = bool(sep) and not below
    if separated:
        text = f'separation stands: B outside (B above) on z and per pair on {", ".join(sep)}; per pair: {st}'
    else:
        text = f'counts as TAIL for the section 7 implication: B above on z, not separated per pair; per pair: {st}'
    return {'separated': separated, 'counts_as_tail': not separated, 'separated_stats': sep if separated else [],
            'status': status, 'text': text + tail_note}


# ------------------------------------------------------------------ measurement (lsq812.measure, sampler swapped)
def ref_coding(labels):
    """A table coding that keeps the given glyph names (Currier B's FK labels without OTHER), for any corpus."""
    return list(labels[:-1])


def cell_table(D, d, names_keep):
    """(n, K, K) start-pair tables in the fixed glyph labels names_keep (+ OTHER) for draws D of corpus d."""
    inv = {g: c for c, g in d['names'].items()}
    tcode = {inv[g]: i for i, g in enumerate(names_keep) if g in inv}
    dd = {'tcode': tcode, 'other': len(names_keep), 'K': len(names_keep) + 1}
    return Q.tables(D, dd)


def measure(paras, rng, nnull=NNULL_DEFAULT, b4=True, cells=None):
    """lsq812.measure with exact813.null_index_hybrid in place of lsq811.null_index (same RNG order: N draws, then
    N_B4 draws). cells: Currier B's FK labels; if given, out['cells'] = observed and null-mean start-pair tables in
    those labels (descriptive)."""
    d, w2, wl = S.build(paras)
    seqs = d['seqs']
    sst = {}
    idx = X.null_index_hybrid(seqs, nnull, rng, stats=sst)
    idx = [np.vstack([np.arange(len(s))[None, :], i]) for s, i in zip(seqs, idx)]
    D = [s[i] for s, i in zip(seqs, idx)]
    W2 = [x[i] for x, i in zip(w2, idx)]
    WL = [x[i] for x, i in zip(wl, idx)]
    out = {}
    dfk = S.recode(d)
    for tag, dd in (('R15', d), ('FK', dfk)):
        st, pairs = S._stats(D, W2, WL, dd, idx)
        for k, v in st.items():
            out[f'{k}_{tag}'] = Q._summ(v[0], v[1:])
    if b4:
        s4 = {}
        i4 = X.null_index_hybrid(seqs, nnull, rng, size=Q.BLOCK_ROBUST, stats=s4)
        D4 = [s[np.vstack([np.arange(len(s))[None, :], i])] for s, i in zip(seqs, i4)]
        T4 = Q.tables(D4, dfk)
        g4, a4 = Q.g2_quasi(T4, dfk['other']), Q.asym(T4)
        out['G2_B4'] = Q._summ(g4[0], g4[1:])
        out['ASYM_B4'] = Q._summ(a4[0], a4[1:])
        sst['exact_paragraphs_B4'] = s4.get('exact_paragraphs', 0)
        sst['max_dp_states_B4'] = s4.get('max_dp_states', 0)
        sst['exact_sec_B4'] = s4.get('exact_sec', 0.0)
    for k, v in list(out.items()):
        if isinstance(v, dict):
            v['excess'] = v['obs'] - v['null_mean']
    o, e = S.L8.exact_parts(seqs)
    same = int(Q.same_counts([X_[:1] for X_ in D])[0])
    T0 = Q.tables([X_[:1] for X_ in D], dfk)[0]
    offdiag_fk = int(T0.sum() - np.trace(T0))  # the pairs G2_FK and ASYM_FK see (table diagonal, incl. OTHER->OTHER, blanked)
    for k in PER_PAIR:                       # per-pair excess (descriptive reading, audit D5)
        out[k]['excess_per_pair'] = out[k]['excess'] / max(offdiag_fk, 1)
    out['meta'] = {'interiors': len(seqs), 'lines': int(sum(len(s) for s in seqs)), 'pairs': pairs,
                   'same_start': same, 'offdiag_pairs': pairs - same, 'offdiag_pairs_FK': offdiag_fk,
                   'SAME_RATIO': float(o.sum() / e.sum()) if e.sum() > 0 else float('nan'),
                   'K_R15': int(d['K']), 'K_FK': int(dfk['K']), 'labels_FK': dfk['table_labels'],
                   'unreadable_starts': int(sum(int(np.sum(s < 0)) for s in seqs)),
                   'exact_paragraphs': sst.get('exact_paragraphs', 0),
                   'exact_paragraphs_B4': sst.get('exact_paragraphs_B4', 0),
                   'max_dp_states': max(sst.get('max_dp_states', 0), sst.get('max_dp_states_B4', 0)),
                   'exact_sec': sst.get('exact_sec', 0.0) + sst.get('exact_sec_B4', 0.0)}
    if cells is not None:
        T = cell_table(D, d, ref_coding(cells))
        out['cells'] = {'labels': list(cells), 'obs': T[0].tolist(), 'null_mean': T[1:].mean(0).tolist()}
    return out
