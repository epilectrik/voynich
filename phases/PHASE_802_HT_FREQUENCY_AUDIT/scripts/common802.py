# -*- coding: utf-8 -*-
"""PHASE_802 shared loaders.

Voynich: H track (Transcript), P placements, '*' tokens dropped, lines in numeric order (PHASE_801 `line_key`), tokens
in file order within a line. Units: lines grouped by folio.
Real works: the PHASE_800 cleaned corpora (outside the repo; research-only text never written to the repo), loaded
with stage1_800.load_works(heading='title') (plain E0 tokens per entry). A real work has no lines; its entries are
the units.
"""
import importlib.util
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PH = Path(__file__).resolve().parents[1]
RES = PH / 'results'
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def line_key(l):
    m = re.match(r'(\d+)(.*)', l)
    return (int(m.group(1)), m.group(2))


def voynich_lines(lang=None):
    """Returns {folio: [line tokens, ...]} for P text; lang None = all, 'A' or 'B'."""
    from scripts.voynich import Transcript
    tx = Transcript()
    by = defaultdict(list)
    meta = {}
    for t in tx.all():
        if not t.placement.startswith('P') or not t.word or '*' in t.word:
            continue
        if lang is not None and t.language != lang:
            continue
        by[t.folio].append(t)
        meta.setdefault(t.folio, (t.language, t.section))
    out = {}
    for f, ts in by.items():
        lines = defaultdict(list)
        for i, t in enumerate(ts):
            lines[t.line].append((i, t.word))
        out[f] = [[w for _, w in sorted(lines[l])] for l in sorted(lines, key=line_key)]
    return out, meta


def voynich_all_words_h():
    """The Phase 20A population: every H-track word of the manuscript, all placements, '*'/'?' words dropped
    (read from the interlinear file exactly as Phase 20A did; see a0_reproduce_phase20a.py)."""
    words = []
    with open(ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt', encoding='utf-8') as f:
        header = None
        for line in f:
            if not line.strip():
                continue
            parts = line.strip().split('\t')
            if header is None:
                header = parts
                continue
            if len(parts) >= 13 and parts[12].strip('"') == 'H':
                w = parts[0].strip('"')
                if '*' not in w and '?' not in w:
                    words.append(w)
    return words


def load_s1():
    p = ROOT / 'phases' / 'PHASE_800_ENTRY_ORGANIZATION_GENRE' / 'scripts' / 'stage1_800.py'
    spec = importlib.util.spec_from_file_location('p802_s1', p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['p802_s1'] = mod
    spec.loader.exec_module(mod)
    return mod


def real_works():
    s1 = load_s1()
    return s1.load_works(heading='title')


def sample_entries(entries, n_tokens):
    """Contiguous entries from the start of the work until n_tokens is reached (last entry cut). None if too short."""
    out, tot = [], 0
    for e in entries:
        if tot >= n_tokens:
            break
        take = e[:n_tokens - tot]
        out.append(take)
        tot += len(take)
    return out if tot >= n_tokens else None
