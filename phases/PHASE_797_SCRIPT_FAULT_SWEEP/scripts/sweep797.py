# -*- coding: utf-8 -*-
"""PHASE_797 stage 1: static scan of phase scripts for known fault patterns, mapped to live registry rows.

Faults scanned (each found in a registered row in PHASE_790/795/796):
  F1  line ids ordered as text. token.line / line_number are strings ('10' < '2'; ids like '9a' make pandas columns
      object dtype too). Flags sorted()/.sort()/min()/max()/sort_values()/groupby() calls whose key or iterable
      involves line ids, without a numeric conversion in the call. F1 is downgraded when the file converts line ids
      with int() somewhere (keys may be numeric).
  F2  header lookups by quoted name in the raw transcript (header fields are quoted, so .index('folio') fails and a
      fallback column is used; the CAS loader fault).
  F3  the raw transcript read without an H-track filter.
  F4  a fixed chance baseline in code (0.5 / 'random expectation'), a lead for comparisons made against 50% instead
      of a shuffle. Weak; text pattern only.
Semantic faults (null at the wrong level; a label computed from the tokens it is compared on) are not visible to a
static scan; stage 2 (agent review) reads the flagged scripts for them.

Output: results/static_scan.json, results/row_map.json, results/candidates.json, results/candidates.tsv.
Reading only; no data computation beyond parsing source files.
"""
import ast
import json
import re
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / 'results'
CTX = ROOT / 'context'

LINE_TOK = re.compile(r"""(?<![A-Za-z_])line(?![a-z])|(?<![A-Za-z_])lines?_\w+|(?<![A-Za-z])lines(?![a-z])|\w+_lines?_(?:dict|keys|map|groups)|\.line\b|\(folio, *line\)|\bln\b|\bline_number\b""", re.I)
NOT_LINE = re.compile(r"line_initial|line_final|line_pos|line_position|line_len|line_length|newline|linewidth|linestyle|lineno|line_type", re.I)
FOLIO_ONLY = re.compile(r"""sorted\(\s*\w*folio\w*\.keys\(\)\s*\)|sorted\(\s*set\(\s*\w+\[?['"]?folio|sorted\(\s*\w*folio\w*\s*\)""", re.I)
NUMERIC = re.compile(r"\bint\(|line_key|natural|numeric|_num_key|nsort|natsort|parse_line|line_sort|split_line|re\.match\(r?['\"]\(?\\d|isdigit", re.I)
FILE_INT_LINE = re.compile(r"""\bint\(\s*[\w.\[\]'"]*line(?:_number|_num)?['"\]]*\s*\)|['"]line(?:_number)?['"]\s*:\s*int\(|\bline\w*\s*=\s*int\(|\bline_key\b|natsort|def\s+\w*line\w*key""", re.I)
F2_RE = re.compile(r"""\.index\(\s*['"](folio|line|line_number|word|transcriber|placement|language|section)['"]\s*\)""")
QUOTE_STRIP = re.compile(r"""strip\(\s*['"]\\?"['"]\s*\)|replace\(\s*['"]\\?"['"]|quotechar|csv\.(Dict)?[Rr]eader|read_csv|pd\.read_table""")
RAW = re.compile(r"interlinear_full_words|interlinear_full|interlinear\.txt")
HFILTER = re.compile(r"""transcriber['"]?\]?\s*[!=]=\s*['"]H['"]|==\s*['"]H['"]|['"]H['"]\s*==|\bh_only\b|\.currier_[ab]\(|Transcript\(\)|transcriber.*\bH\b""")
F4_RE = re.compile(r"random expectation|vs\.? ?50 ?%|50% random|chance\s*=\s*0\.5|expected\s*=\s*0\.5|baseline\s*=\s*0\.5|>\s*0\.5\s*#.*(chance|random)", re.I)
# F5 (stage 3): a column name the raw transcript does not have, read with a silent default. The raw file's columns are
# word, complex_word, folio, section, quire, panel, language, hand, misc, d.hand, placement, line_number, transcriber,
# line_initial, line_final, par_initial, par_final. row.get('line', '') returns '' for every token (the C1379 fault).
RAW_COLS = {'word', 'complex_word', 'folio', 'section', 'quire', 'panel', 'language', 'hand', 'misc', 'd.hand',
            'placement', 'line_number', 'transcriber', 'line_initial', 'line_final', 'par_initial', 'par_final'}
F5_RE = re.compile(r"""\brow\.get\(\s*['"]([A-Za-z_.]+)['"]""")


def call_name(node):
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def scan_file(path):
    src = path.read_text(encoding='utf-8', errors='replace')
    res = {'F1': [], 'F2': [], 'F3': False, 'F4': [], 'parse_error': False}
    file_int = bool(FILE_INT_LINE.search(src))
    res['file_converts_line'] = file_int
    try:
        tree = ast.parse(src)
        lines = src.split('\n')
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = call_name(node)
            if name not in ('sorted', 'sort', 'min', 'max', 'sort_values', 'groupby', 'sort_index'):
                continue
            seg = ast.get_source_segment(src, node) or ''
            if len(seg) > 400:
                seg = seg[:400]
            if not LINE_TOK.search(seg):
                continue
            if FOLIO_ONLY.search(seg):
                continue
            if name in ('min', 'max') and re.search(r'n_lines|len\(', seg):
                continue
            stripped = NOT_LINE.sub('', seg)
            if not LINE_TOK.search(stripped):
                continue
            if name in ('min', 'max') and 'key=' not in seg and not re.search(r"line", seg[:60], re.I):
                continue
            if name == 'groupby' and 'sort=False' in seg.replace(' ', ''):
                continue
            safe = bool(NUMERIC.search(seg))
            if safe:
                continue
            res['F1'].append({'line': node.lineno, 'call': name, 'code': lines[node.lineno - 1].strip()[:200]})
    except (SyntaxError, ValueError):
        res['parse_error'] = True
        for i, ln in enumerate(src.split('\n'), 1):
            if re.search(r"sorted\(|\.sort\(|sort_values\(", ln) and LINE_TOK.search(NOT_LINE.sub('', ln)) \
                    and not NUMERIC.search(ln):
                res['F1'].append({'line': i, 'call': 'regex', 'code': ln.strip()[:200]})
    for m in F2_RE.finditer(src):
        ln = src[:m.start()].count('\n') + 1
        res['F2'].append({'line': ln, 'field': m.group(1),
                          'quote_handling_in_file': bool(QUOTE_STRIP.search(src))})
    if RAW.search(src) and not HFILTER.search(src):
        res['F3'] = True
    for m in F4_RE.finditer(src):
        ln = src[:m.start()].count('\n') + 1
        res['F4'].append({'line': ln, 'text': src.split('\n')[ln - 1].strip()[:160]})
    res['F5'] = []
    if RAW.search(src):
        for m in F5_RE.finditer(src):
            if m.group(1) not in RAW_COLS:
                ln = src[:m.start()].count('\n') + 1
                res['F5'].append({'line': ln, 'column': m.group(1), 'code': src.split('\n')[ln - 1].strip()[:160]})
    return res


def targets():
    for p in sorted((ROOT / 'phases').rglob('*.py')):
        if '__pycache__' in p.parts:
            continue
        yield p
    for d in ('scratchpad', 'archive/scripts'):
        for p in sorted((ROOT / d).rglob('*.py')) if (ROOT / d).exists() else []:
            yield p


# ---------------------------------------------------------------------------------------------- registry side
def live_rows():
    rows = {}
    for ln in (CTX / 'CONSTRAINT_TABLE.txt').read_text(encoding='utf-8').split('\n'):
        m = re.match(r'^C(\d+(?:\.[a-z])?)\t(.*?)\t(\d)\t', ln)
        if m:
            rows[m.group(1)] = {'tier': int(m.group(3)), 'title': re.sub(r'\*\*\[.*?\]\*\*\s*', '', m.group(2))[:140]}
    return rows


def phase_dirs():
    return {p.name for p in (ROOT / 'phases').iterdir() if p.is_dir()}


def build_row_links(rows, pdirs):
    """row -> {'scripts': set(basenames), 'phases': set(dirnames)} from claim files, INDEX rows and the phase map."""
    links = defaultdict(lambda: {'scripts': set(), 'phases': set()})
    py_re = re.compile(r'([A-Za-z0-9_\-]+\.py)\b')
    ph_re = re.compile(r'phases/([A-Za-z0-9_]+)')
    for f in (CTX / 'CLAIMS').glob('C*.md'):
        m = re.match(r'C(\d+)', f.name)
        if not m:
            continue
        n = m.group(1)
        t = f.read_text(encoding='utf-8', errors='replace')
        links[n]['scripts'] |= set(py_re.findall(t))
        links[n]['phases'] |= {x for x in ph_re.findall(t) if x in pdirs}
        pm = re.search(r'\*\*Phase:\*\*\s*([A-Z0-9_]+)', t)
        if pm and pm.group(1) in pdirs:
            links[n]['phases'].add(pm.group(1))
    idx = (CTX / 'CLAIMS' / 'INDEX.md').read_text(encoding='utf-8')
    for ln in idx.split('\n'):
        m = re.match(r'^\|\s*\*{0,2}(\d+)\*{0,2}\s*\|', ln)
        if not m:
            continue
        n = m.group(1)
        links[n]['scripts'] |= set(py_re.findall(ln))
        links[n]['phases'] |= {x for x in ph_re.findall(ln) if x in pdirs}
        links[n]['phases'] |= {x for x in re.findall(r'\b(PHASE_\d+[A-Z0-9_]*)', ln) if x in pdirs}
    mp = CTX / 'MAPS' / 'claim_to_phase.md'
    if mp.exists():
        for ln in mp.read_text(encoding='utf-8').split('\n'):
            m = re.match(r'^\|\s*C(\d+)(?:\s*[-–]\s*C?(\d+))?\s*\|\s*([^|]+)\|', ln)
            if not m:
                continue
            a = int(m.group(1)); b = int(m.group(2) or a)
            names = {x for x in re.findall(r'[A-Z][A-Z0-9_]{3,}', m.group(3)) if x in pdirs}
            if b - a > 80 or not names:
                continue
            for n in range(a, b + 1):
                links[str(n)]['phases'] |= names
    return {n: v for n, v in links.items() if n in rows}


def citation_counts(rows):
    cnt = Counter()
    files = [p for p in CTX.rglob('*.md') if p.name not in ('EXPERT_CONTEXT.md',)] + list(CTX.rglob('*.yaml'))
    pat = re.compile(r'(?<![A-Za-z0-9])C(\d{2,4})(?![0-9])')
    for p in files:
        own = re.match(r'C(\d+)_', p.name)
        t = p.read_text(encoding='utf-8', errors='replace')
        for m in pat.finditer(t):
            n = m.group(1)
            if own and own.group(1) == n:
                continue
            if n in rows:
                cnt[n] += 1
    return cnt


def main():
    import sys
    sfx = '_s3' if '--stage3' in sys.argv else ''   # stage 3 adds F5; stage-1/2 outputs are kept as they were
    OUT.mkdir(parents=True, exist_ok=True)
    scan = {}
    for p in targets():
        rel = p.relative_to(ROOT).as_posix()
        r = scan_file(p)
        if not sfx:
            r.pop('F5', None)
        if r['F1'] or r['F2'] or r['F3'] or r['F4'] or r.get('F5'):
            scan[rel] = r
    n_files = sum(1 for _ in targets())
    rows = live_rows()
    pdirs = phase_dirs()
    links = build_row_links(rows, pdirs)
    cites = citation_counts(rows)

    by_base = defaultdict(list)
    for rel in scan:
        by_base[Path(rel).name].append(rel)
    cands = []
    for n, L in links.items():
        hits = []
        for b in L['scripts']:
            for rel in by_base.get(b, []):
                hits.append((rel, 'named'))
        for ph in L['phases']:
            for rel in scan:
                if rel.startswith(f'phases/{ph}/') and (rel, 'named') not in hits:
                    hits.append((rel, 'phase'))
        if not hits:
            continue
        flags = Counter()
        detail = []
        for rel, how in hits:
            r = scan[rel]
            f1 = len(r['F1'])
            if f1:
                flags['F1' + ('w' if r['file_converts_line'] else '')] += 1
            if r['F2']:
                flags['F2'] += 1
            if r['F3']:
                flags['F3'] += 1
            if r['F4']:
                flags['F4'] += 1
            if r.get('F5'):
                flags['F5'] += 1
            detail.append({'script': rel, 'link': how, 'F1': f1, 'F1_file_converts': r['file_converts_line'],
                           'F2': len(r['F2']), 'F3': r['F3'], 'F4': len(r['F4']), 'F5': len(r.get('F5', []))})
        strong = any(d['link'] == 'named' and (d['F1'] and not d['F1_file_converts'] or d['F2'] or d['F3'] or d['F5'])
                     for d in detail)
        cands.append({'row': n, 'tier': rows[n]['tier'], 'title': rows[n]['title'], 'citations': cites.get(n, 0),
                      'flags': dict(flags), 'strong': strong, 'scripts': detail,
                      'named_scripts': sorted(L['scripts'])})
    cands.sort(key=lambda c: (-int(c['strong']), -c['citations'], c['row']))

    (OUT / f'static_scan{sfx}.json').write_text(json.dumps({'n_files_scanned': n_files, 'flagged': scan}, indent=1),
                                                encoding='utf-8')
    (OUT / f'row_map{sfx}.json').write_text(json.dumps({n: {'scripts': sorted(v['scripts']), 'phases': sorted(v['phases'])}
                                                        for n, v in links.items()}, indent=1), encoding='utf-8')
    (OUT / f'candidates{sfx}.json').write_text(json.dumps(cands, indent=1), encoding='utf-8')
    with open(OUT / f'candidates{sfx}.tsv', 'w', encoding='utf-8') as f:
        f.write('row\ttier\tcitations\tstrong\tflags\tscripts\ttitle\n')
        for c in cands:
            f.write(f"C{c['row']}\t{c['tier']}\t{c['citations']}\t{int(c['strong'])}\t"
                    f"{','.join(f'{k}:{v}' for k, v in sorted(c['flags'].items()))}\t"
                    f"{';'.join(d['script'] for d in c['scripts'])}\t{c['title']}\n")

    fc = Counter()
    for r in scan.values():
        if r['F1']:
            fc['F1_files' + ('_converts' if r['file_converts_line'] else '')] += 1
        if r['F2']:
            fc['F2_files'] += 1
        if r['F3']:
            fc['F3_files'] += 1
        if r['F4']:
            fc['F4_files'] += 1
        if r.get('F5'):
            fc['F5_files'] += 1
    live ={n for n, v in rows.items() if v['tier'] <= 2}
    linked = {n for n in links if n in live}
    print('scripts scanned', n_files, '| flagged', len(scan), dict(fc))
    print('live T0-2 rows', len(live), '| rows linked to any script/phase', len(linked))
    print('candidate rows', len(cands), '| strong', sum(c['strong'] for c in cands),
          '| by tier', Counter(c['tier'] for c in cands))


if __name__ == '__main__':
    main()
