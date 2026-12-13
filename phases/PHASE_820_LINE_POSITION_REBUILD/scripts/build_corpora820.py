#!/usr/bin/env python3
"""PHASE_820 v3: corpora for the corrected re-test (PRE_REGISTRATION §2). PHASE_810's build_corpora810.py is imported
unedited; the repair rules live in repair820.py.

1. Scan: every NL source file build_corpora810 reads, for line-end hyphenation marks (dashes and tilde are reported,
   never treated as hyphens).
2. PRIMARY (data/): every raw-text NL corpus (LAT-EBEN, LAT-PICC, GER-BR1500, ITA-DANTE) repaired in place on
   PHASE_810's exact lines under the pre-registered rule (repair820: '='-marked continuations, plus the design audit's
   lexical join rule for unmarked breaks). A corpus whose lines do not change is a byte copy of PHASE_810's file, as are
   VOY-ALL, VOY-ALL__B, LAT-691 and ENG-691 (VOY-ALL is the target and is never repaired; LAT-691 and ENG-691 are
   pre-tokenized with random line order, so no adjacency exists).
   data_ref/GER-BR1500.json: the unrepaired reference (PHASE_810's file; nothing is excluded).
3. DESCRIPTIVE: data_marked/GER-BR1500.json (v2's marked-only in-place repair) and data_redrawn/ (v1's re-drawn
   rebuild: build_corpora810.main() with the rejoin class '-', '¬', '=' via a proxy on its `re`; re-drawn split).
Records: results/build820_report.json (scan, lexical census and recall per corpus, repair records, identity),
results/inplace_repair820.json (per corpus: record, changed lines, breaks touching the corpus),
results/data_manifest820.json (sha256 of every data file; the build is deterministic: rerun to regenerate).
Usage: python build_corpora820.py [--scan-only]. No work at import. Idle priority. Writes data, no statistic.
"""
import hashlib
import json
import re as _re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PH = HERE.parent
ROOT = PH.parents[1]
P810 = ROOT / 'phases' / 'PHASE_810_GLYPH_UNIT_COMPRESSION'
P819 = ROOT / 'phases' / 'PHASE_819_LM_PROBE_RETESTS'
DATA820 = PH / 'data'
DATA_REF = PH / 'data_ref'
DATA_MARKED = PH / 'data_marked'
DATA_REDRAWN = PH / 'data_redrawn'
REPORT = PH / 'results' / 'build820_report.json'
REPAIR = PH / 'results' / 'inplace_repair820.json'
MANIFEST = PH / 'results' / 'data_manifest820.json'
CHECKSUMS819 = P819 / 'results' / 'input_checksums819.json'
import repair820 as R  # noqa: E402
B810 = R.B

OLD_PATTERN = R.OLD_PATTERN
CANDIDATES = {
    'hyphen-minus': '-', 'not sign': '¬', 'equals': '=', 'double oblique hyphen U+2E17': '⸗',
    'hyphen U+2010': '‐', 'non-breaking hyphen U+2011': '‑', 'en dash': '–', 'em dash': '—',
    'soft hyphen U+00AD': '­', 'double hyphen U+2E40': '⹀', 'small hyphen-minus U+FE63': '﹣',
    'fullwidth hyphen-minus U+FF0D': '－', 'tilde': '~',
}
HYPHEN_TYPE = {'-', '¬', '=', '⸗', '‐', '‑', '­', '⹀', '﹣', '－'}
CORPORA = ('VOY-ALL', 'VOY-ALL__B', 'LAT-691', 'ENG-691', 'LAT-EBEN', 'LAT-PICC', 'GER-BR1500', 'ITA-DANTE')
TARGET = 'GER-BR1500'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT.resolve())).replace('\\', '/')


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
        res[name] = {'file': rel(path), 'non_empty_lines': sum(1 for ln in text.split('\n') if ln.strip()),
                     'marks': scan_text(text)}
    for name, d in B810.P691_SOURCES.items():
        files = [d / f'corpus_{s}.jsonl' for s in ('train', 'val', 'test')]
        marked = sum(sum(1 for t in json.loads(line)['tokens'] if any(c in t for c in CANDIDATES.values()))
                     for f in files for line in open(f, encoding='utf-8'))
        res[name] = {'file': [rel(f) for f in files], 'kind': 'pre-tokenized JSONL', 'tokens_containing_a_mark': marked}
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


def write_json(path, rec):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec), encoding='utf-8')


def write_primary():
    """data/ (full repair, every raw-text NL corpus), data_ref/ and data_marked/ (GER-BR1500)."""
    for d in (DATA820, DATA_REF, DATA_MARKED):
        d.mkdir(parents=True, exist_ok=True)
    recs, census = {}, {}
    for n in ('VOY-ALL', 'VOY-ALL__B', 'LAT-691', 'ENG-691'):
        shutil.copyfile(P810 / 'data' / f'{n}.json', DATA820 / f'{n}.json')
    for n in R.RAW_CORPORA:
        c = R.audit_pairs(n)
        census[n] = {'flagged': c['flagged'], 'candidates': c['candidates'], 'recall': R.recall(c)}
        rec, built, out, changed, inc = R.repair_corpus(n, mid=c['mid'])
        recs[n] = {'record': rec, 'changed_lines': changed, 'breaks': inc}
        if not changed:
            shutil.copyfile(P810 / 'data' / f'{n}.json', DATA820 / f'{n}.json')
        else:
            write_json(DATA820 / f'{n}.json', {'name': n, 'meta': {**built['meta'], 'phase820_repair': rec},
                                               'lines': out})
    shutil.copyfile(P810 / 'data' / f'{TARGET}.json', DATA_REF / f'{TARGET}.json')
    mrec, mbuilt, mout, mchanged, minc = R.repair_corpus(TARGET, marked=True, lexical=False)
    write_json(DATA_MARKED / f'{TARGET}.json', {'name': TARGET, 'meta': {**mbuilt['meta'], 'phase820_repair': mrec},
                                                'lines': mout})
    recs[TARGET + ' (marked only, descriptive)'] = {'record': mrec, 'changed_lines': mchanged, 'breaks': minc}
    REPAIR.parent.mkdir(parents=True, exist_ok=True)
    REPAIR.write_text(json.dumps(recs, indent=1, ensure_ascii=False), encoding='utf-8')
    return recs, census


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


def manifest():
    out = {}
    for d in (DATA820, DATA_REF, DATA_MARKED, DATA_REDRAWN):
        for p in sorted(d.glob('*.json')):
            out[rel(p)] = sha(p)
    return out


def main():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    scan = scan_sources()
    chars = rejoin_class(scan)
    pat = new_pattern(chars)
    print(f"rejoin class {chars!r} -> pattern {pat!r}")
    if '--scan-only' in sys.argv:
        print(json.dumps(scan, indent=1, ensure_ascii=False))
        return
    recs, census = write_primary()
    for n, c in census.items():
        r = recs[n]['record']
        print(f"{n:<11s} lexical flags in source {c['flagged'].get('none', 0)} of {c['candidates'].get('none', 0)}; recall on "
              f"marked {c['recall']['recovered']}/{c['recall']['marked']}; repairs touching the corpus "
              f"{r['touching_corpus']}; lines changed {r['lines_changed']} {r['lines_changed_by_split']}")
    m = recs[TARGET + ' (marked only, descriptive)']['record']
    print(f"marked-only GER-BR1500 (descriptive): lines changed {m['lines_changed']} {m['lines_changed_by_split']}")
    rejoins = write_redrawn(pat)
    rep = {'scan': scan, 'rejoin_class': chars, 'old_pattern': OLD_PATTERN, 'new_pattern': pat,
           'lexical_census': census, 'repair_records': {k: v['record'] for k, v in recs.items()},
           'identity_primary': identity(DATA820), 'redrawn_rejoins': rejoins, 'identity_redrawn': identity(DATA_REDRAWN),
           'redrawn_build_report': json.loads((DATA_REDRAWN / 'build_report.json').read_text(encoding='utf-8'))}
    tmp = REPORT.with_name(REPORT.name + '.tmp')
    tmp.write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding='utf-8')
    tmp.replace(REPORT)
    MANIFEST.write_text(json.dumps(manifest(), indent=1), encoding='utf-8')
    for lab in ('identity_primary', 'identity_redrawn'):
        print(lab + ': ' + ', '.join(f"{n} {'same' if r['identical_to_810'] and r['identical_to_819_lock'] else 'CHANGED'}"
                                     for n, r in rep[lab].items()))
    print(f"wrote {REPORT}, {REPAIR}, {MANIFEST}")


if __name__ == '__main__':
    main()
