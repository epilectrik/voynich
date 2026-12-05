# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Eucharius Roesslin, Der Swangern frawen vnd hebammen roszgarten ([Hagenau: Gran, 1515]).

Source: de.wikisource (proofread 'korrigiert'; text PD, CC BY-SA), rendered Parsoid HTML
external/phase800_corpora/roesslin_rosengarten/rendered.html. Regex/string parsing only. Run with python -I.

  python -I build_roesslin_rosengarten.py [--show]

Entry = one Capitel (12; the Wikisource sections 'Kapitel n' coincide with the print's rubrics 'Das erst Capitel
sagt ...'). The section's first paragraph is the print's rubric -> heading_label ('Das erst Capitel') + heading
(the rest). Sub-entries: the print's paragraphs (<p>) split further at every paragraph sign; a paragraph that is all
bold (an inner rubric such as an ailment name in chapter 12) is put at the start of the following sub-entry.
Removed: Privilegium, Widmung, Vorrede, Inhaltsverzeichnis, the closing 'Tafel', Wikisource page numbers, figures and
their captions, Wikisource notes (a note that records a different single-word print reading -> the print's form is
used; notes recording a line split are ignored). Superscript letters rejoined (u + sup o -> uo).
"""
import html
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'external', 'phase800_corpora', 'roesslin_rosengarten', 'rendered.html')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'roesslin_rosengarten.json')

LABEL = re.compile(r'^(Das\s+\S+\s+[Cc]apitel)\s*')
PILCROW = '¶'


def vorlage_notes(s):
    notes = {}
    for m in re.finditer(r'id="mw-reference-text-cite_note-(\d+)"[^>]*>(.*?)</span>', s, flags=re.S):
        t = re.sub(r'<[^>]+>', '', m.group(2)).replace('Vorlage:', '').strip()
        if ' / ' not in t:                       # a different print reading, not a line-split note
            notes[m.group(1)] = t.rstrip('-')
    return notes


def apply_notes(s, notes):
    def rep(m):
        n = m.group(2)
        return notes[n] if n in notes else m.group(1)
    return re.sub(r'([^\s<>/]+)<sup\b[^>]*id="cite_ref-(\d+)".*?</sup>', rep, s, flags=re.S)


def inline(s):
    s = re.sub(r'<span class="PageNumber"[^>]*>.*?\]</span></span>', ' ', s, flags=re.S)
    s = re.sub(r'<span style="display:none;">\s*</span>', ' ', s)
    s = re.sub(r'</?(?:span|b|a|tt|i)\b[^>]*>', '', s)       # inline tags: no space (superscript o rejoined)
    s = re.sub(r'\[[^\]]*\]', '', s)                         # editor's bracketed insertion ('d[u]nn')
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()


def main():
    raw = open(SRC, encoding='utf-8').read()
    notes = vorlage_notes(raw)
    raw = apply_notes(raw, notes)
    marks = [(int(m.group(1)), m.start()) for m in re.finditer(r'id="Kapitel_(\d+)"', raw)]
    end = raw.index('id="Tafel"')
    secs = []
    for k, (num, pos) in enumerate(marks):
        sec = raw[pos:marks[k + 1][1] if k + 1 < len(marks) else end]
        secs.append(sec[sec.index('</h3>') + 5:])
    # A boundary page transcluded whole into both sections (Wikisource omitted the |1/|2 section split; this happens
    # for print p. 66 at the chapter 8/9 boundary): if the text after a section's last page marker opens with the
    # next chapter's rubric, exactly as the next section opens, cut this section there.
    page_rx = re.compile(r'<span class="PageNumber" id="(Seite_\d+)"')
    dedup = []
    for k in range(len(secs) - 1):
        ids = list(page_rx.finditer(secs[k]))
        if ids:
            tail = inline(secs[k][ids[-1].start():])
            head = inline(secs[k + 1])
            if tail[:60] == head[:60] and LABEL.match(tail):
                secs[k] = secs[k][:ids[-1].start()] + '</p>'
                dedup.append((marks[k][0], ids[-1].group(1)))
    if dedup != [(8, 'Seite_66')]:
        raise SystemExit('unexpected duplicate pages: %r' % dedup)
    entries = []
    for k, (num, pos) in enumerate(marks):
        sec = secs[k]
        sec = re.sub(r'<div class="[^"]*thumbcaption[^"]*".*?</div>', ' ', sec, flags=re.S)   # figure + caption
        sec = re.sub(r'<div class="center">.*?</div>', ' ', sec, flags=re.S)                  # centred figure
        sec = re.sub(r'</dl>(?:\s|<p>\s*</p>|<span class="PageNumber"[^>]*>.*?\]</span></span>)*<dl>', ' ', sec,
                     flags=re.S)                                                             # list split by a page
        sec = re.sub(r'<dl>(.*?)</dl>', lambda m: '<p>' + m.group(1) + '</p>', sec, flags=re.S)  # list -> one para
        paras = []
        for p in re.findall(r'<p\b[^>]*>(.*?)</p>', sec, flags=re.S):
            body = re.sub(r'<span class="PageNumber"[^>]*>.*?\]</span></span>', ' ', p, flags=re.S)
            body = re.sub(r'<span style="display:none;">\s*</span>', ' ', body).strip()
            t = inline(p)
            if not t:
                continue
            # an inner rubric: a short paragraph that opens in bold (some rubrics are bold on their first line only)
            all_bold = body.startswith('<b>') and len(t) < 150
            paras.append((t, all_bold))
        if not paras:
            raise SystemExit('Kapitel %d: no text' % num)
        rubric = paras[0][0]
        lm = LABEL.match(rubric)
        if not lm:
            raise SystemExit('Kapitel %d: no rubric: %s' % (num, rubric[:60]))
        subs, pending = [], ''
        for t, all_bold in paras[1:]:
            if all_bold and len(t) < 120 and PILCROW not in t:
                pending = (pending + ' ' + t).strip()
                continue
            parts = [x.strip() for x in re.split(r'(?=%s)' % PILCROW, t) if x.strip()]
            for j, x in enumerate(parts):
                if j == 0 and pending:
                    x, pending = pending + ' ' + x, ''
                subs.append(x)
        if pending:
            raise SystemExit('Kapitel %d: rubric without text: %s' % (num, pending))
        entries.append({'id': 'e%04d' % (len(entries) + 1), 'heading': rubric[lm.end():].strip(),
                        'heading_label': lm.group(1), 'heading_verse': '', 'group': '',
                        'heading_basis': 'original', 'break_attested': True, 'subentries': subs})
    if '--show' in sys.argv:
        for e in entries:
            print(e['id'], '|', e['heading_label'], '|', e['heading'][:80], '| subs', len(e['subentries']))
        print('print readings restored from notes:', notes)
    doc = {
        'work_id': 'roesslin_rosengarten',
        'family_id': 'roesslin',
        'title': 'Der Swangern frawen vnd hebammen roszgarten',
        'author': 'Eucharius Roesslin (the elder)',
        'language': 'de',
        'date': '[1515]',
        'genre': 'REGIMEN',
        'subtype': 'womens',
        'genre_basis': 'catalogue subject: midwifery and the care of pregnant women and newborn children',
        'source': 'external/phase800_corpora/roesslin_rosengarten/rendered.html  (de.wikisource, proofread '
                  'transcription of the [Hagenau: Heinrich Gran, 1515] print, VD16 R 2849; first ed. 1513; text PD, '
                  'Wikisource CC BY-SA)',
        'licence_class': 'open',
        'entry_level': 'chapter',
        'break_basis': 'printer',
        'subentry_basis': 'printer',
        'entries': entries,
        'removed': 'Privilegium; Widmung; Vorrede (rhymed prologue); Inhaltsverzeichnis; closing Tafel (glossary of '
                   'plant names) and Wikisource notes section; Wikisource page numbers [15] etc.; figures (woodcuts of '
                   'birth positions, title figure) with captions; chapter numbers from the rubrics (to heading_label)',
        'notes': 'ONLY 12 ENTRIES (< 20): written as instructed; dropped by the stocking rule at chapter level. The 12 '
                 'Capitel are the print\'s own divisions, each opened by a rubric \'Das erst Capitel sagt ...\' '
                 '(heading_label \'Das erst Capitel\', heading = the rest of the rubric, \'sagt wie ...\'). '
                 'Sub-entries follow the print: each <p> of the transcription, split again at every paragraph sign '
                 '(the print runs many ¶ Item paragraphs on inside one block); inner bold rubrics (\'Das ander '
                 'regiment zu der stund\' in ch. 4, \'Nun volgen hie nach zeichen\' in ch. 8, and the 34 ailment '
                 'rubrics of ch. 12 such as \'Der stein in der plasen\') are kept at the start of the sub-entry they '
                 'head. Chapter 12 (children\'s diseases) is a remedy collection of 34 ailment sections with '
                 '¶ Item recipes and is far longer than the others; if a finer entry level is wanted, those '
                 'rubric parts or the ¶ paragraphs are the candidates (not used here, per instruction). Ch. 9 '
                 'text opens by restating its rubric (\'Das neuendt Capitel sagt von einem todten kind in muoter '
                 'leib. Vnd werden zwoelff zeichen hie vnden beschriben. Das erst ...\'): this is the first sentence '
                 'of the chapter\'s text in the print, not a running head, so it is kept; it is the one '
                 '\'Capitel\' edge token the validator flags. Wikisource transcludes print p. 66 twice (at the end of '
                 'ch. 8 and at the start of ch. 9, without the usual section split); the copy in ch. 8 is cut (the '
                 'script checks that exactly this one duplicate is found). The list of children\'s diseases at the '
                 'start of ch. 12 (a <dl> in the transcription) is kept as text; it falls in two sub-entries because '
                 'a page break splits it. One editorial bracketed letter (d[u]nn) is removed. break check (chapter): '
                 '12/12 correct, all breaks checked since fewer than 20 exist (seed 800 irrelevant); each break is a '
                 'print rubric \'Das ... Capitel sagt ...\' and the preceding chapter ends with a full sentence. Edge '
                 'residue: no page numbers, figure captions or note marks left; only the ch. 9 \'Capitel\' noted '
                 'above. The last sentence of ch. 12 (\'Vnd hie mit hat dis buechlin ein end.\') is the print\'s own '
                 'closing line inside the last paragraph and is kept. Wikisource notes giving a different print reading are applied '
                 '(sentfftiklichen, neb, qunitlins, vmk: the print as written); notes recording a line split are '
                 'ignored (Wikisource already joins split words). Abbreviations are as Wikisource transcribed them: '
                 'the text has no abbreviation marks, and the page does not say whether nasal strokes were '
                 'silently expanded (not checked against the scans; the TCP/HSMS/Gloning files drop expansions). Family roesslin (spec v2): the English Byrth of Mankynde (1540) is a '
                 'translation via the Latin De partu hominis, and Nunez 1580 is a Castilian derivative; hold out '
                 'together.',
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    print('wrote', OUT, len(entries), 'entries')


if __name__ == '__main__':
    main()
