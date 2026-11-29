"""Exploratory: do consecutive lines of a paragraph avoid starting with the same glyph unit? ZL, paragraph text."""
import re
import sys
from collections import Counter, defaultdict

import numpy as np

ZL = 'C:/git/epilectrik/voynich/data/transcriptions/reference/ZL_official.txt'
UNIT = re.compile(r'c[tkpf]h|ch|sh|@|.')


def clean(t):
    t = re.sub(r'<![^>]*>', '', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = re.sub(r'@\d+;', '@', t)
    t = re.sub(r'\{[^}]*\}', '@', t)
    t = t.replace('<->', '.').replace('<%>', '').replace('<$>', '')
    t = re.sub(r"<[^>]*>", '', t)
    t = t.replace("'", '').replace('?', '@')
    return t.strip()


def load():
    paras, lang, cur, page = [], {}, None, None
    for line in open(ZL, encoding='utf-8'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if m:
            page = m.group(1)
            l = re.search(r'\$L=(\w)', m.group(2))
            lang[page] = l.group(1) if l else '?'
            cur = None
            continue
        m = re.match(r'<(f\w+)\.(\d+),([@+=*])(\w+)>\s+(.*)', line)
        if not m:
            continue
        pg, _, mark, typ, raw = m.groups()
        if not typ.startswith('P'):
            continue
        words = [w for w in re.split(r'[.,]', clean(raw)) if w]
        if not words:
            continue
        if mark == '@' or cur is None or '<%>' in raw:
            cur = {'page': pg, 'lines': []}
            paras.append(cur)
        cur['lines'].append(words)
        if '<$>' in raw:
            cur = None
    return paras, lang


def units(w):
    return UNIT.findall(w)


def feat(words, kind):
    try:
        if kind == 'w1u1':
            return units(words[0])[0]
        if kind == 'w1u2':
            return units(words[0])[1]
        if kind == 'w2u1':
            return units(words[1])[0]
        if kind == 'w1':
            return words[0]
        if kind == 'wLu-1':
            return units(words[-1])[-1]
        if kind == 'w1u12':
            return ''.join(units(words[0])[:2])
    except IndexError:
        return None


def run(paras, lang, L, kind, lag, rng, nperm=2000):
    seqs = []
    for p in paras:
        if lang.get(p['page']) != L:
            continue
        s = [feat(w, kind) for w in p['lines'][1:]]  # drop the paragraph's first line
        if len(s) > lag + 1:
            seqs.append(s)

    def count(ss):
        return sum(1 for s in ss for i in range(len(s) - lag) if s[i] is not None and s[i] == s[i + lag])
    npairs = sum(len(s) - lag for s in seqs)
    obs = count(seqs)
    null = np.empty(nperm)
    for k in range(nperm):
        null[k] = count([list(rng.permutation(np.array(s, dtype=object))) for s in seqs])
    return obs, null.mean(), null.std(), (np.sum(null <= obs) + 1) / (nperm + 1), (np.sum(null >= obs) + 1) / (nperm + 1), npairs


paras, lang = load()
print('paragraphs', len(paras), 'lines', sum(len(p['lines']) for p in paras), Counter(lang[p['page']] for p in paras))
rng = np.random.default_rng(1)
for L in ('A', 'B'):
    for kind in ('w1u1', 'w1u12', 'w1', 'w1u2', 'w2u1', 'wLu-1'):
        for lag in (1, 2, 3):
            o, m, s, plo, phi, n = run(paras, lang, L, kind, lag, rng)
            print(f'{L} {kind:6s} lag{lag}: same {o:5d} of {n:5d}  null {m:7.1f} ± {s:5.1f}  z {(o - m) / s:+5.2f}  p_low {plo:.4f}  p_high {phi:.4f}', flush=True)
