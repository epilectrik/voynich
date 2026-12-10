# -*- coding: utf-8 -*-
"""PHASE_810: build the Voynich and natural-language corpora (PRE_REGISTRATION.md section 2).

Output: data/<NAME>.json for the full-size set and data/<NAME>__B.json for the B-size secondary.
Each file: {'name', 'meta', 'lines': [{'unit': folio or block id, 'split': train|val|test, 'words': [...]}]}
"""
import json
import random
import re
import sys
import unicodedata
import zlib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PH = Path(__file__).resolve().parents[1]
DATA = PH / 'data'
P691 = ROOT / 'phases' / 'PHASE_691_VOYNICH_CHARLM' / 'data'
SRC = ROOT / 'sources'
sys.path.insert(0, str(ROOT))

SEED = 810
BLOCK = 20
START_FRAC = 0.10
WORD = re.compile(r'[a-z]+')
SENT_SPLIT = re.compile(r'[.!?;]+|\n')
PAGE_MARK = re.compile(r'^\s*-{2,}\s*page\b.*$', re.I | re.M)

RAW_SOURCES = {
    'LAT-EBEN': SRC / 'ebendorfer' / 'ebendorfer_chronica_austriae.txt',
    'LAT-PICC': SRC / 'piccolomini' / 'piccolomini_briefwechsel_vol1_1431_1445.txt',
    'GER-BR1500': SRC / 'brunschwig_1500' / 'brunschwig_1500_corrected.txt',
    'ITA-DANTE': SRC / 'italian_german' / 'dante_inferno.txt',
}
P691_SOURCES = {'LAT-691': P691 / 'lang_latin', 'ENG-691': P691 / 'lang_english'}


def fold(text):
    text = text.replace('ſ', 's').replace('ß', 'ss').replace('æ', 'ae').replace('Æ', 'ae')
    text = text.replace('œ', 'oe').replace('Œ', 'oe')
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    return text.lower()


def raw_lines(path):
    text = path.read_text(encoding='utf-8', errors='ignore')
    text = PAGE_MARK.sub('\n', text)
    text = re.sub(r'[-¬]\s*\n\s*', '', text)          # rejoin words hyphenated across print lines
    text = fold(text)
    out = []
    for chunk in SENT_SPLIT.split(text):
        words = WORD.findall(chunk)
        if 3 <= len(words) <= 30:
            out.append(words)
    return out


def p691_lines(d):
    out = []
    for s in ('train', 'val', 'test'):
        for line in open(d / f'corpus_{s}.jsonl', encoding='utf-8'):
            words = [w for w in json.loads(line)['tokens'] if WORD.fullmatch(w)]
            if words:
                out.append(words)
    return out


def voynich():
    from scripts.voynich import Transcript
    split691 = json.load(open(P691 / 'split_assignment.json', encoding='utf-8'))['folio_to_split']
    lines = defaultdict(list)
    first_seen = {}
    lang_of = {}
    dropped = {'label': 0, 'uncertain': 0, 'empty': 0, 'non_az': 0}
    for i, t in enumerate(Transcript().all(h_only=True)):
        if t.is_label:
            dropped['label'] += 1
            continue
        if not t.word or not t.word.strip():
            dropped['empty'] += 1
            continue
        if t.is_uncertain:
            dropped['uncertain'] += 1
            continue
        if not WORD.fullmatch(t.word):
            dropped['non_az'] += 1
            continue
        k = t.line_key
        if k not in first_seen:
            first_seen[k] = (i, t.line_seq)
            lang_of[k] = t.language
        lines[k].append(t.word)
    folio_order = {}
    for k, (i, _) in sorted(first_seen.items(), key=lambda kv: kv[1][0]):
        folio_order.setdefault(k[0], len(folio_order))
    keys = sorted(lines, key=lambda k: (folio_order[k[0]], first_seen[k][1], first_seen[k][0]))
    shares = {'test': 0, 'val': 0, 'train': 0}
    for v in split691.values():
        shares[v] += 1
    tot = sum(shares.values())
    missing = 0

    def split_of(f):
        nonlocal missing
        if f in split691:
            return split691[f]
        missing += 1
        u = (zlib.crc32(f.encode()) % 10000) / 10000
        return 'test' if u < shares['test'] / tot else ('val' if u < (shares['test'] + shares['val']) / tot else 'train')

    allx = [{'unit': k[0], 'split': split_of(k[0]), 'words': lines[k], 'lang': lang_of[k]} for k in keys]
    meta = {'dropped': dropped, 'folios_not_in_691_split': missing}
    return allx, meta


def take_run(lines, need, start_frac=START_FRAC):
    """Contiguous run from start_frac into the source until `need` words; if the remainder falls short, the run is moved
    back so that it ends at the source's end; if the whole source is short, all of it."""
    start = int(len(lines) * start_frac)
    rem = sum(len(w) for w in lines[start:])
    if rem < need:
        acc, start = 0, len(lines)
        while start > 0 and acc < need:
            start -= 1
            acc += len(lines[start])
    out, acc = [], 0
    for w in lines[start:]:
        if acc >= need:
            break
        out.append(w)
        acc += len(w)
    return out, start


def block_split(lines, shares, seed=SEED):
    blocks = [lines[i:i + BLOCK] for i in range(0, len(lines), BLOCK)]
    order = list(range(len(blocks)))
    random.Random(seed).shuffle(order)
    total = sum(len(w) for w in lines)
    assign, acc = {}, {'test': 0, 'val': 0}
    for b in order:
        n = sum(len(w) for w in blocks[b])
        if acc['test'] < shares['test'] * total:
            assign[b] = 'test'
            acc['test'] += n
        elif acc['val'] < shares['val'] * total:
            assign[b] = 'val'
            acc['val'] += n
        else:
            assign[b] = 'train'
    return [{'unit': f'blk{b:04d}', 'split': assign[b], 'words': w} for b in range(len(blocks)) for w in blocks[b]]


def word_shares(lines):
    s = defaultdict(int)
    for r in lines:
        s[r['split']] += len(r['words'])
    tot = sum(s.values())
    return {k: s[k] / tot for k in ('train', 'val', 'test')}, dict(s)


def summary(lines):
    sh, n = word_shares(lines)
    return {'lines': len(lines), 'words': sum(n.values()), 'words_by_split': n,
            'units_by_split': {k: len({r['unit'] for r in lines if r['split'] == k}) for k in ('train', 'val', 'test')}}


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    vall, vmeta = voynich()
    vb = [r for r in vall if r['lang'] == 'B']
    sh_all, _ = word_shares(vall)
    sh_b, _ = word_shares(vb)
    need_all = sum(len(r['words']) for r in vall)
    need_b = sum(len(r['words']) for r in vb)
    report = {}

    def save(name, lines, meta):
        rec = {'name': name, 'meta': {**meta, **summary(lines)}, 'lines': lines}
        (DATA / f'{name}.json').write_text(json.dumps(rec), encoding='utf-8')
        report[name] = rec['meta']
        print(name, json.dumps(rec['meta']), flush=True)

    save('VOY-ALL', [{k: r[k] for k in ('unit', 'split', 'words')} for r in vall],
         {'source': 'H track, labels/uncertain/empty/non-a-z excluded; PHASE_691 folio split', **vmeta,
          'word_shares': sh_all})
    save('VOY-ALL__B', [{k: r[k] for k in ('unit', 'split', 'words')} for r in vb],
         {'source': 'Currier B subset of VOY-ALL', 'word_shares': sh_b})
    srcs = {n: (raw_lines(p), str(p.relative_to(ROOT))) for n, p in RAW_SOURCES.items()}
    srcs.update({n: (p691_lines(p), str(p.relative_to(ROOT))) for n, p in P691_SOURCES.items()})
    for name in ('LAT-691', 'ENG-691', 'LAT-EBEN', 'LAT-PICC', 'GER-BR1500', 'ITA-DANTE'):
        lines, src = srcs[name]
        run, start = take_run(lines, need_all)
        save(name, block_split(run, sh_all), {'source': src, 'source_lines': len(lines), 'run_start_line': start,
                                              'source_words': sum(len(w) for w in lines)})
        save(name + '__B', block_split(run_b := take_run_b(run, need_b), sh_b),
             {'source': src, 'note': 'first VOY-B-size words of the full-size run'})
    (DATA / 'build_report.json').write_text(json.dumps(report, indent=1), encoding='utf-8')


def take_run_b(run, need):
    out, acc = [], 0
    for w in run:
        if acc >= need:
            break
        out.append(w)
        acc += len(w)
    return out


if __name__ == '__main__':
    main()
