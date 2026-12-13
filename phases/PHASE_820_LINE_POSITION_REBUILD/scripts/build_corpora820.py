#!/usr/bin/env python3
"""PHASE_820 v2: corpora for the corrected re-test (PRE_REGISTRATION §2). PHASE_810's build_corpora810.py is imported
unedited.

1. Scan: every NL source file build_corpora810 reads, for line-end hyphenation marks (after the page-marker removal the
   build applies): line ends, how many follow a letter, and how many are word continuations (after a letter, next
   non-empty line starting with a lowercase letter). The PHASE_691 corpora (LAT-691, ENG-691) are pre-tokenized JSONL;
   the rejoin does not apply to them.
2. PRIMARY, in-place repair (data/): PHASE_810's exact built GER-BR1500 corpus (the lines, units, splits and order
   PHASE_819 scored). The built lines are mapped back to the raw source: build_corpora810.raw_lines is reconstructed
   chunk by chunk (verified equal), and PHASE_810's corpus is verified equal to raw_lines[run_start : run_start + n].
   For every raw line ending in '=' directly after a letter whose next non-empty raw line starts with a letter, the
   first word of that next line (the continuation fragment) is moved onto the end of the last word of the '=' line.
   No line is merged or dropped; every line keeps its unit and split. A chain (a one-word line that is itself the
   middle of a word) passes the fragment on to the line that received the previous piece. Lines are kept or not by
   PHASE_810's original word counts. A line emptied by the repair would be excluded from scoring in both the repaired
   and the reference version (recorded). The other seven corpora are byte copies of PHASE_810's data/.
   data_ref/GER-BR1500.json: the reference, PHASE_810's GER-BR1500 with the same exclusions (a byte copy if none).
3. DESCRIPTIVE, re-drawn rebuild (data_redrawn/): build_corpora810.main() with its rejoin pattern extended to the
   hyphen-type marks with word continuations ('-', '¬', '='; dashes and tilde are never added). The override is a proxy
   on build_corpora810's `re` that swaps that single pattern in re.sub. GER-BR1500's run window moves, so its blocks and
   splits are re-drawn: not attributable.
Report: results/build820_report.json (scan, pattern, rejoin counts, the in-place record, sha256 identity of data/ and
data_redrawn/ against PHASE_810's data/ and PHASE_819's locked checksums); results/inplace_repair820.json (every
repaired line, before and after).
Usage: python build_corpora820.py [--scan-only]. No work at import. Idle priority. Writes data, no statistic.
"""
import hashlib
import json
import re as _re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
P810 = ROOT / 'phases' / 'PHASE_810_GLYPH_UNIT_COMPRESSION'
P819 = ROOT / 'phases' / 'PHASE_819_LM_PROBE_RETESTS'
DATA820 = PH / 'data'
DATA_REF = PH / 'data_ref'
DATA_REDRAWN = PH / 'data_redrawn'
REPORT = PH / 'results' / 'build820_report.json'
REPAIR = PH / 'results' / 'inplace_repair820.json'
CHECKSUMS819 = P819 / 'results' / 'input_checksums819.json'
if str(P810 / 'scripts') not in sys.path:
    sys.path.insert(0, str(P810 / 'scripts'))
import build_corpora810 as B810  # noqa: E402  imported unedited

OLD_PATTERN = r'[-¬]\s*\n\s*'
CANDIDATES = {  # candidate line-end marks (hyphen-type, plus dashes and tilde for the record)
    'hyphen-minus': '-', 'not sign': '¬', 'equals': '=', 'double oblique hyphen U+2E17': '⸗',
    'hyphen U+2010': '‐', 'non-breaking hyphen U+2011': '‑', 'en dash': '–', 'em dash': '—',
    'soft hyphen U+00AD': '­', 'double hyphen U+2E40': '⹀', 'small hyphen-minus U+FE63': '﹣',
    'fullwidth hyphen-minus U+FF0D': '－', 'tilde': '~',
}
HYPHEN_TYPE = {'-', '¬', '=', '⸗', '‐', '‑', '­', '⹀', '﹣', '－'}
CORPORA = ('VOY-ALL', 'VOY-ALL__B', 'LAT-691', 'ENG-691', 'LAT-EBEN', 'LAT-PICC', 'GER-BR1500', 'ITA-DANTE')
TARGET = 'GER-BR1500'
UNCHANGED = tuple(n for n in CORPORA if n != TARGET)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT.resolve())).replace('\\', '/')


# ---------------------------------------------------------------- 1. scan
def scan_text(text):
    lines = text.split('\n')
    out = {}
    for name, ch in CANDIDATES.items():
        n = after = cont = word = 0
        examples = []
        for i, ln in enumerate(lines):
            s = ln.rstrip()
            if not s.endswith(ch):
                continue
            n += 1
            prev = s[:-1].rstrip(ch)
            a = bool(prev) and prev[-1].isalpha()
            after += a
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            nxt = lines[j].lstrip() if j < len(lines) else ''
            c = bool(nxt) and nxt[0].isalpha()
            cont += c
            word += bool(a and c and nxt[0].islower())
            if len(examples) < 3:
                examples.append(f"{s[-12:]} | {nxt[:12]}")
        if n:
            out[name] = {'mark': ch, 'hyphen_type': ch in HYPHEN_TYPE, 'line_ends': n, 'after_letter': after,
                         'followed_by_letter': cont, 'word_continuations': word, 'examples': examples}
    return out


def scan_sources():
    res = {}
    for name, path in B810.RAW_SOURCES.items():
        text = B810.PAGE_MARK.sub('\n', path.read_text(encoding='utf-8', errors='ignore'))
        res[name] = {'file': rel(path), 'kind': 'raw text (rejoin applies)',
                     'non_empty_lines': sum(1 for ln in text.split('\n') if ln.strip()), 'marks': scan_text(text)}
    for name, d in B810.P691_SOURCES.items():
        files = [d / f'corpus_{s}.jsonl' for s in ('train', 'val', 'test')]
        marked = 0
        for f in files:
            for line in open(f, encoding='utf-8'):
                marked += sum(1 for t in json.loads(line)['tokens'] if any(c in t for c in CANDIDATES.values()))
        res[name] = {'file': [rel(f) for f in files], 'kind': 'pre-tokenized JSONL (rejoin does not apply)',
                     'tokens_containing_a_mark': marked}
    return res


def rejoin_class(scan):
    chars = ['-', '¬']
    for r in scan.values():
        for m in r.get('marks', {}).values():
            if m['hyphen_type'] and m['word_continuations'] > 0 and m['mark'] not in chars:
                chars.append(m['mark'])
    return chars


def new_pattern(chars):
    return '[' + ''.join(_re.escape(c) for c in chars) + r']\s*\n\s*'


# ---------------------------------------------------------------- 2. in-place repair (primary)
def chunks_of(path):
    """build_corpora810.raw_lines, step by step, keeping every chunk (kept or not)."""
    text = path.read_text(encoding='utf-8', errors='ignore')
    text = B810.PAGE_MARK.sub('\n', text)
    text = _re.sub(OLD_PATTERN, '', text)
    text = B810.fold(text)
    chunks = B810.SENT_SPLIT.split(text)
    return chunks, [B810.WORD.findall(c) for c in chunks]


def inplace_repair():
    path = B810.RAW_SOURCES[TARGET]
    chunks, words = chunks_of(path)
    orig = [list(w) for w in words]
    kept = [ci for ci, w in enumerate(orig) if 3 <= len(w) <= 30]
    if [orig[ci] for ci in kept] != B810.raw_lines(path):
        raise AssertionError('reconstruction differs from build_corpora810.raw_lines')
    built = json.load(open(P810 / 'data' / f'{TARGET}.json', encoding='utf-8'))
    s0 = json.load(open(P810 / 'data' / 'build_report.json', encoding='utf-8'))[TARGET]['run_start_line']
    run = kept[s0:s0 + len(built['lines'])]
    if [r['words'] for r in built['lines']] != [orig[ci] for ci in run]:
        raise AssertionError("PHASE_810's built lines are not raw_lines[run_start : run_start + n]")
    pos_in_run = {ci: j for j, ci in enumerate(run)}
    breaks, unmapped, chains = [], [], 0
    dest = {}                                     # chunk -> chunk that received its leading word
    for ci, c in enumerate(chunks):
        s = c.rstrip()
        if not (s.endswith('=') and len(s) >= 2 and s[-2].isalpha()):
            continue
        j = ci + 1
        while j < len(chunks) and not chunks[j].strip():
            j += 1
        if j >= len(chunks) or not chunks[j].lstrip()[:1].isalpha() or not words[j]:
            unmapped.append({'chunk': ci, 'reason': 'no continuation word'})
            continue
        tgt = ci
        while not words[tgt] and tgt in dest:     # chain: this line's only word already moved up
            tgt = dest[tgt]
            chains += 1
        if not words[tgt]:
            unmapped.append({'chunk': ci, 'reason': 'no word to extend'})
            continue
        frag = words[j].pop(0)
        words[tgt][-1] += frag
        dest[j] = tgt
        breaks.append({'from_chunk': j, 'to_chunk': tgt, 'fragment': frag, 'word': words[tgt][-1],
                       'to_in_corpus': tgt in pos_in_run, 'from_in_corpus': j in pos_in_run})
    lines, changed, emptied = [], [], []
    for r, ci in zip(built['lines'], run):
        w = words[ci]
        if w != r['words']:
            changed.append({'line': pos_in_run[ci], 'unit': r['unit'], 'split': r['split'], 'before': r['words'],
                            'after': w})
        if not w:
            emptied.append(pos_in_run[ci])
        lines.append({'unit': r['unit'], 'split': r['split'], 'words': w})
    rec = {
        'source': rel(path), 'run_start_line': s0, 'lines': len(lines),
        'breaks_in_source': len(breaks) + len(unmapped), 'repaired_in_source': len(breaks),
        'pairs_both_lines_in_corpus': sum(1 for b in breaks if b['to_in_corpus'] and b['from_in_corpus']),
        'pairs_only_extended_line_in_corpus': sum(1 for b in breaks if b['to_in_corpus'] and not b['from_in_corpus']),
        'pairs_only_fragment_line_in_corpus': sum(1 for b in breaks if b['from_in_corpus'] and not b['to_in_corpus']),
        'unmapped': unmapped, 'unmapped_in_corpus_span': sum(1 for u in unmapped if run[0] <= u['chunk'] <= run[-1]),
        'chains': chains, 'emptied_lines': emptied, 'lines_changed': len(changed),
        'lines_changed_by_split': {s: sum(1 for c in changed if c['split'] == s) for s in ('train', 'val', 'test')},
        'excluded_from_scoring_both_versions': emptied,
    }
    keep = [k for k in range(len(lines)) if k not in set(emptied)]
    rep_rec = {'name': TARGET, 'meta': {**built['meta'], 'phase820_inplace_repair': {
        k: v for k, v in rec.items() if k not in ('unmapped',)}}, 'lines': [lines[k] for k in keep]}
    return rec, rep_rec, keep, built, changed, breaks


def write_primary():
    rec, rep_rec, keep, built, changed, breaks = inplace_repair()
    for d in (DATA820, DATA_REF):
        d.mkdir(parents=True, exist_ok=True)
    for n in UNCHANGED:
        shutil.copyfile(P810 / 'data' / f'{n}.json', DATA820 / f'{n}.json')
    (DATA820 / f'{TARGET}.json').write_text(json.dumps(rep_rec), encoding='utf-8')
    if len(keep) == len(built['lines']):
        shutil.copyfile(P810 / 'data' / f'{TARGET}.json', DATA_REF / f'{TARGET}.json')
    else:
        ref = {**built, 'lines': [built['lines'][k] for k in keep]}
        (DATA_REF / f'{TARGET}.json').write_text(json.dumps(ref), encoding='utf-8')
    REPAIR.parent.mkdir(parents=True, exist_ok=True)
    REPAIR.write_text(json.dumps({'record': rec, 'changed_lines': changed, 'breaks': breaks}, indent=1,
                                 ensure_ascii=False), encoding='utf-8')
    return rec


# ---------------------------------------------------------------- 3. re-drawn rebuild (descriptive)
class ReProxy:
    """Stands in for build_corpora810's `re`: re.sub with OLD_PATTERN uses the extended pattern; every other call is
    passed through. Records (old count, new count) per call, in call order."""

    def __init__(self, pattern):
        self.pattern = pattern
        self.calls = []

    def __getattr__(self, a):
        return getattr(_re, a)

    def sub(self, pattern, repl, string, *a, **k):
        if pattern == OLD_PATTERN:
            old = len(_re.findall(OLD_PATTERN, string))
            out, n = _re.subn(self.pattern, repl, string, *a, **k)
            self.calls.append({'old_pattern_matches': old, 'new_pattern_matches': n})
            return out
        return _re.sub(pattern, repl, string, *a, **k)


def write_redrawn(pattern):
    proxy = ReProxy(pattern)
    real_re, real_data = B810.re, B810.DATA
    B810.re, B810.DATA = proxy, DATA_REDRAWN
    try:
        B810.main()
    finally:
        B810.re, B810.DATA = real_re, real_data
    if len(proxy.calls) != len(B810.RAW_SOURCES):
        raise AssertionError('the rejoin pattern was not applied once per raw source')
    return {n: c for n, c in zip(B810.RAW_SOURCES, proxy.calls)}


def identity(data_dir):
    locked = json.loads(CHECKSUMS819.read_text(encoding='utf-8')) if CHECKSUMS819.exists() else {}
    rows = {}
    for n in CORPORA:
        new, old = data_dir / f'{n}.json', P810 / 'data' / f'{n}.json'
        h = sha(new) if new.exists() else None
        rows[n] = {'sha256': h, 'identical_to_810': bool(h and old.exists() and h == sha(old)),
                   'identical_to_819_lock': bool(h and h == locked.get(rel(old)))}
    return rows


def main():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    scan = scan_sources()
    chars = rejoin_class(scan)
    pat = new_pattern(chars)
    for n, r in scan.items():
        if 'marks' in r:
            print(f"{n:<11s} {r['file']}: " + '; '.join(
                f"{k} {m['line_ends']} line ends ({m['after_letter']} after a letter, {m['word_continuations']} word "
                f"continuations{'' if m['hyphen_type'] else '; not hyphen-type, excluded'})" for k, m in r['marks'].items()))
        else:
            print(f"{n:<11s} {r['kind']}; tokens containing a mark: {r['tokens_containing_a_mark']}")
    print(f"rejoin class {chars!r} -> pattern {pat!r}")
    if '--scan-only' in sys.argv:
        return
    rec = write_primary()
    print(f"in-place repair of {TARGET}: {rec['repaired_in_source']} breaks repaired in the source "
          f"({len(rec['unmapped'])} unmapped, {rec['unmapped_in_corpus_span']} of them in the corpus span); in the corpus: "
          f"{rec['pairs_both_lines_in_corpus']} pairs with both lines, {rec['pairs_only_extended_line_in_corpus']} with "
          f"only the extended line, {rec['pairs_only_fragment_line_in_corpus']} with only the fragment line; "
          f"{rec['lines_changed']} lines changed {rec['lines_changed_by_split']}; chains {rec['chains']}; emptied "
          f"{rec['emptied_lines']}")
    rejoins = write_redrawn(pat)
    rep = {'scan': scan, 'rejoin_class': chars, 'old_pattern': OLD_PATTERN, 'new_pattern': pat,
           'inplace_repair': rec, 'identity_primary': identity(DATA820), 'redrawn_rejoins': rejoins,
           'identity_redrawn': identity(DATA_REDRAWN),
           'redrawn_build_report': json.loads((DATA_REDRAWN / 'build_report.json').read_text(encoding='utf-8'))}
    tmp = REPORT.with_name(REPORT.name + '.tmp')
    tmp.write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding='utf-8')
    tmp.replace(REPORT)
    for lab in ('identity_primary', 'identity_redrawn'):
        print(lab + ': ' + ', '.join(f"{n} {'same' if r['identical_to_810'] and r['identical_to_819_lock'] else 'CHANGED'}"
                                     for n, r in rep[lab].items()))
    print(f"wrote {REPORT} and {REPAIR}")


if __name__ == '__main__':
    main()
