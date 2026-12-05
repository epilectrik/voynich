# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Michael Puff von Schrick, Ain guts nutzlichs buchlin von den ausgeprenten wassern (Ulm:
Hans Hochspringen 1501), from the project's own page-by-page transcription.

  python -I build_puff_1501.py [--check] [--show]

Entry = one water: an isolated heading line 'Von X wasser.' (the first one 'Jn dem ersten von dem Rosen wasser.').
heading_label = the opening formula ('Von', 'Von dem', 'Jn dem ersten von dem'); heading = the rest.
Sub-entries = the transcription's paragraphs inside the entry; a paragraph cut by a page break (no closing stop
before the page marker) is rejoined with its continuation. Removed: header comments, the index pages, the
introduction, page markers, the colophon. Logic only; no source text here.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import herbal800 as H  # noqa: E402

SRC = H.raw('sources', 'puff_von_schrick', 'puff_1501_german.txt')
PAGE = re.compile(r'^---\s*Page\s+(\d+)')
HEAD = re.compile(r'^(?P<label>Jn dem ersten von dem|Von dem|Von den|Von)\s+(?P<head>.{2,80}?)\s*$')
COLOPHON = re.compile(r'^Getruckt zu')
FIRST_TEXT_PAGE = 14          # pages 11-13 of the transcription are the index and the introduction

META = {
    'work_id': 'puff_1501', 'family_id': 'brunschwig_thesaurus',
    'title': 'Ain guts nutzlichs buchlin von den ausgeprenten wassern',
    'author': 'Michael Puff von Schrick', 'language': 'de', 'date': '1501 (Ulm print; text c.1455-1473)',
    'genre': 'HERBAL', 'genre_basis': 'distilled-water herbal: one water per plant (or simple) with its virtues',
    'source': 'sources/puff_von_schrick/puff_1501_german.txt  (project transcription, April 2026, from the NLM copy '
              '2285019R, Internet Archive)',
    'licence_class': 'open', 'entry_level': 'plant', 'break_basis': 'printer', 'subentry_basis': 'printer',
}


def main():
    L = open(SRC, encoding='utf-8').read().split('\n')
    page = None
    paras = []          # (kind, text, page): kind 'head' | 'para' | 'page'
    for ln in L:
        s = ln.strip()
        m = PAGE.match(s)
        if m:
            page = int(m.group(1))
            paras.append(('page', '', page))
            continue
        if not s or s.startswith('#') or page is None or page < FIRST_TEXT_PAGE or COLOPHON.match(s):
            continue
        mh = HEAD.match(s)
        if mh and len(s) <= 80 and s.endswith(('.', 'wasser', 'steend')):
            paras.append(('head', s, page))
        else:
            paras.append(('para', s, page))
    joiner = H.LineJoiner([p[1] for p in paras if p[0] == 'para'])
    # rejoin paragraphs cut by a page break
    merged, njoin = [], 0
    pending_break = False
    for kind, txt, pg in paras:
        if kind == 'page':
            pending_break = True
            continue
        if (kind == 'para' and pending_break and merged and merged[-1][0] == 'para'
                and not re.search(r'[.:!?]\s*$', merged[-1][1])):
            prev = merged[-1][1]
            t, _, _ = H.join_lines([prev, txt], joiner)
            merged[-1] = ('para', t, merged[-1][2])
            njoin += 1
        else:
            merged.append((kind, txt, pg))
        pending_break = False
    entries, cur, orphan = [], None, []
    dropped_heads = []
    for kind, txt, pg in merged:
        if kind == 'head':
            if cur is not None:
                if cur['subs']:
                    entries.append(cur)
                else:
                    dropped_heads.append(cur['raw'])
            mh = HEAD.match(txt)
            cur = {'label': mh.group('label'), 'heading': H.tidy_heading(mh.group('head')), 'raw': txt,
                   'subs': [], 'attested': True}
        else:
            if cur is None:
                orphan.append(txt)
                continue
            cur['subs'].append(txt)
    if cur is not None:
        entries.append(cur)
    # the transcription has no text between the last heading (page 26) and page 27, which opens mid-sentence: a
    # leaf is missing in the scanned copy. The heading is kept out (no text); page 27 becomes an entry without a
    # heading whose start is lost.
    last = entries[-1]
    if last['subs'] and last['subs'][0][:1].islower():
        dropped_heads.append(last['raw'])
        last.update({'label': '', 'heading': '', 'attested': False})
    out = [H.entry(i, e['heading'], 'original', e['attested'], e['subs'], label=e['label'])
           for i, e in enumerate(entries, 1)]
    meta = dict(META)
    meta['removed'] = ('transcriber header; index pages (pages 11-13 of the transcription) and the introduction '
                       '(Hie nach volget ...); page markers; colophon (Getruckt zu Vlm ...).')
    meta['notes'] = ('One entry per water heading (Von X wasser.), source order; the opening formula is kept in '
                     'heading_label. Transcription made from page images by an agent (2026), not checked against a '
                     'scholarly edition; from about page 24 on it drops many diacritics (vn for vñ, gut for gut with '
                     'superscript), so spelling is less faithful there. Paragraphs are the transcriber\'s, which '
                     'follow the print\'s paragraph marks; a paragraph cut by a page break is rejoined '
                     f'({njoin} joins). The scanned copy lacks a leaf after page 26: the heading Von Maseron oder '
                     'Meyeron wasser has no text and is dropped, and the last entry (page 27: the end of a passage '
                     'and the paragraphs on gebrannter wein) has no heading and an unattested start. '
                     f'Headings without text dropped: {dropped_heads}. Small work (< 60 entries). '
                     'Validator heading-repeat WARNs: the print\'s own first sentence names the water again (heading '
                     'Von Sparig wasser, text Sparig wasser ist ...); with Von moved to heading_label the heading '
                     'matches that sentence. Nothing was copied. Edge flag Item (e0042): the source text opens with '
                     'Item. break check (plant): 20/20 correct, seed 800. '
                     'family: brunschwig_thesaurus. Reason: Brunschwig 1500 takes over Puff\'s virtues, often word '
                     'for word (Puff Saurampfer wasser ... kulet vnd leschet alle hitzige ... ynnwendig oder '
                     'aussewendig ... sant Anthonis plag; Brunschwig Ampffer wasser H ... kulet vnd loschet alle ding '
                     'die heiss sint inwendig oder vsswendig ... and F ... sant Anthonius plag), so Puff and '
                     'Brunschwig must be held out together.')
    H.write(meta, out)
    print('page-break joins:', njoin, '| orphan paragraphs before the first heading:', len(orphan),
          '| headings dropped:', dropped_heads)
    if '--check' in sys.argv:
        H.break_sample(out, seed=800)
    if '--show' in sys.argv:
        n = len(out)
        H.show(out, [0, 1, 2, n // 2, n // 2 + 1, n - 2, n - 1], width=300)


if __name__ == '__main__':
    main()
