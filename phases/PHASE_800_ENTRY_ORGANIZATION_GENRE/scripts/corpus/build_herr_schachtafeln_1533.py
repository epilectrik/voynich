# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Michael Herr, Regelbuch in 'Schachtafelen der Gesuntheyt' (Strasbourg: Schott 1533).

Source: Gloning corpus (Univ. Giessen; transcription N. Hoeller), external/phase800_corpora/herr_schachtafeln_1533/herr1.html
(non-profit scholarly use -> research_only). Regex/string parsing only. Run with python -I.

  python -I build_herr_schachtafeln_1533.py [--show]

Layout of the source page: one HTML table row per rule; cell 1 = the print's marginal notes and margin letters
(A-D), cell 2 = rule head + rule text. Entry = one Regel (41). Cell 1 is dropped entirely.
Transcription conventions handled (stated in the source header):
  u:o, o:e, a:e, u:e   superscript letter -> rejoined without the colon (zu:o -> zuo)
  <i>..</i>            editor's expansion of an abbreviation -> letters dropped (expand nothing; vn<i>d</i> -> vn)
  word [form]          editor's correction, print's faulty form kept in brackets -> the print's form is used
  [frag] at page top   continuation of a word the editor already joined at the previous page end -> dropped
  << ... ; 172 >>      page marker -> dropped;   '=' print hyphen at line end -> word joined;  '|' line break in a
                       bracketed print form -> joined
"""
import html
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'external', 'phase800_corpora', 'herr_schachtafeln_1533', 'herr1.html')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'herr_schachtafeln_1533.json')

LABEL = re.compile(r'^(Die\s+.+?\s+Regel)\b\s*/?\s*')
# trailing cross-reference to the tables / leaves: 'Zu:o der xxxv. Taflen. Am. lxx. blatt.'
# (also 'Vnd gehoert zuo der fuenfften Schachtafelen Am. x. blatt', 'zuo der eylfften Tafele gehoerig')
XREF = re.compile(r'\s*(?:(?:[Vv]nd\s+)?[Gg]ehoert\s+)?[Zz]u[oe]?\s+der\b.{0,90}?(?:[Tt]af|[Ss]chach\s*taf).*$')


def fix_brackets(s):
    def bracket_form(t):
        t = t.replace('=|', '').replace(' | ', '').replace('|', '')
        return re.sub(r'<i>.*?</i>', '', t)
    # 1. 'word [print form]' on the same line: the print's form replaces the editor's correction
    s = re.sub(r'((?:[^\s<>\[\]]|<i>[^<]*</i>)+)[ \t ]+\[([^\]<>]*(?:<i>[^<]*</i>[^\]<>]*)*)\]',
               lambda m: bracket_form(m.group(2)), s)
    # 2. bracket attached to a word ('wuerckt[.]') or left at a page top (continuation already joined): drop
    s = re.sub(r'\[[^\]]*\]', ' ', s)
    return s


def clean(s):
    s = re.sub(r'&lt;&lt;.*?&gt;&gt;', ' ', s, flags=re.S)          # page markers
    s = re.sub(r'<a\b[^>]*>|</a>|<hr\b[^>]*/?>|</?tt>|</?h3>', ' ', s)
    s = fix_brackets(s)
    s = re.sub(r'<i>[^<]*</i>', '', s)                                  # expansions: drop letters
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = re.sub(r'=\s*', '', s)                                          # print hyphen '=' at line end: join
    s = re.sub(r'([A-Za-zÀ-ſ]):([oe])', r'\1\2', s)           # superscript letter rejoined
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def main():
    raw = open(SRC, encoding='utf-8').read()
    a = raw.index('Textgrundlage')
    b = raw.index('viewlet-below-content-body')
    body = raw[a:b]
    entries, dropped = [], []
    for row in re.findall(r'<tr\b.*?</tr>', body, flags=re.S):
        tds = re.findall(r'<td\b[^>]*>(.*?)</td>', row, flags=re.S)
        if len(tds) < 2:
            continue
        cell = tds[1]
        m = re.search(r'(?:<b>.*?</b>\s*(?:<br\s*/?>\s*|<tt>.*?</tt>\s*)*)+', cell, flags=re.S)   # part 1: head in <b> runs
        if m and 'Regel' in m.group(0)[:200]:
            head_html, text_html = m.group(0), cell[m.end():]
        else:
            m = re.search(r'<p align="center">(.*?)</p>', cell, flags=re.S)   # part 2: centred head
            if not m:
                dropped.append(clean(cell)[:60])
                continue
            head_html, text_html = m.group(1), cell[m.end():]
        head = clean(head_html)
        lm = LABEL.match(head)
        if not lm:
            dropped.append(head[:60])                                       # title row, explicit
            continue
        label = lm.group(1)
        words = head[lm.end():]
        xm = XREF.search(words)
        if xm:
            label += '; ' + xm.group(0).strip()
            words = words[:xm.start()]
        text = clean(text_html)
        if not text:
            raise SystemExit('empty rule text: ' + head[:60])
        entries.append({'id': 'e%04d' % (len(entries) + 1), 'heading': words.strip(), 'heading_label': label,
                        'heading_verse': '', 'group': '', 'heading_basis': 'original', 'break_attested': True,
                        'subentries': [text]})
    if '--show' in sys.argv:
        for e in entries:
            print(e['id'], '|', e['heading_label'][:70], '|', e['heading'][:80])
        print('dropped rows:', dropped)
    doc = {
        'work_id': 'herr_schachtafeln_1533',
        'family_id': 'tacuinum',
        'title': 'Schachtafelen der Gesuntheyt, Teil II: Regelbuch (Regelbuoch ueber die Schachtafelen der sechs neben '
                 'natuerlichen ding)',
        'author': 'Ibn Butlan (Eluchasem Elimitar), German translation by Michael Herr (Hero)',
        'language': 'de',
        'date': '1533',
        'genre': 'REGIMEN',
        'subtype': 'regimen',
        'genre_basis': 'catalogue subject: regimen of health (rules on the six non-naturals: foods, drink, air, '
                       'bath, sleep, exercise)',
        'source': 'external/phase800_corpora/herr_schachtafeln_1533/herr1.html  (Gloning corpus, Univ. Giessen, '
                  'line-true transcription by N. Hoeller of the Strasbourg: Schott 1533 print (reprint 1988), '
                  'non-profit scholarly use)',
        'licence_class': 'research_only',
        'entry_level': 'rule',
        'break_basis': 'printer',
        'subentry_basis': 'none',
        'entries': entries,
        'removed': 'web page header, navigation and footer; the transcriber\'s header; the title row (Regelbuoch ... '
                   'Das Erst Teyl, with the [ZEIGHAND] placeholder); the closing explicit (Hye mit enden sich die '
                   'Regelen ...); all marginal notes and margin letters A-D (first table cell of every row); page '
                   'markers (<<clxxj | clxxij; 172>>); rule numbers (to heading_label); the editor\'s corrections '
                   '(replaced by the print\'s bracketed form); the editor\'s expansions of abbreviations (italic '
                   'letters)',
        'notes': 'Entries are the 41 Regeln of the Regelbuch (Die Erst Regel ... Die Einvnd Fyertzigst Regel), the '
                 'print\'s own divisions (break_basis printer). The source gives each rule as one block with no '
                 'paragraphing, so each entry has one sub-entry (subentry_basis none). heading = the rubric words '
                 'after \'Die ... Regel/\'; heading_label = \'Die <ordinal> Regel\', followed after \'; \' by the '
                 'rubric\'s cross-reference to the tables and leaves where printed (\'Zuo der xxxv. Taflen. Am. lxx. '
                 'blatt.\'). Abbreviations are left unexpanded: the editor\'s italic expansions are dropped (vn<d> '
                 '-> vn, de<m> -> de, d<er> -> d), consistent with the TCP and HSMS files. Superscript letters are '
                 'rejoined (zu:o -> zuo, a:e -> ae). Where the editor corrected an obvious misprint and kept the '
                 'print\'s form in brackets (about 80 places, e.g. vnd [vud]), the print\'s form is used, as written; '
                 'bracketed word ends at a page top, which the editor had already joined to the previous page\'s '
                 'word, are dropped. Rule texts open with the print\'s two-capital initial (DJe, WJr, NAtur), '
                 'kept as written. break check (rule): 20/20 correct, seed 800 (each sampled break is a new '
                 'table row with a "Die ... Regel" rubric; the preceding rule ends with a full sentence). Edge '
                 'residue: validator flags none; no page markers, margin letters, brackets, digits or "=" left '
                 'in the text. The 41 rules match the Tacuinum canons one to one in order (rule 36 = canon 36 on '
                 'the bath; rule 41 = canon 41 on valley dwellers). Dependent text: Herr translates the Tacuinum canons (tacuinum_1531), one rule '
                 'per canon in the same order (41 = 41); family_id tacuinum (spec v2), hold out together; does not '
                 'count as a second language. Gloning terms: non-profit scholarly use only, keep local.',
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    print('wrote', OUT, len(entries), 'entries')


if __name__ == '__main__':
    main()
