# PHASE_800 corpus build: HERBAL

**Date:** 2026-12-04. **Spec:** `CORPUS_SPEC.md` v2. That means `heading_label`, `heading_verse` and `group` are
filled, edges were checked for residue, families follow the spec table, and every work has a 20-break check by eye
(seed 800).

What was not done:
- No Voynich data was read.
- No PHASE_800 feature was computed. The only figures used are the ones `validate800.py` prints.
- Nothing was committed.

The cleaned files are in `external/phase800_corpora/_clean/` (git-ignored). The scripts are in
`scripts/corpus/build_<work_id>.py`. They share the helper `scripts/corpus/herbal800.py`.

## Summary

Column notes:
- **Tokens** use the validator's count.
- **Attested** is the share of entries whose start the source itself marks.
- **Sub-entries**: "yes" means the source divides most entries. The median number of sub-entries is in brackets.

| work_id | family | lang | entries | tokens | median tok/entry | sub-entries | break_basis | attested | validator | quality notes | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| brunschwig_1500_herbal | brunschwig_thesaurus | de | 258 | 78,305 | 225 | yes (6): description + lettered virtues A, B, ... AA | printer | 0.981 | 0 errors; WARNs explained in notes | Project transcription with page seams: about 10 entries needed repair or have an unattested start. Some OCR word splits remain. A few waters have no lettered virtues. | USABLE WITH CAVEAT |
| puff_1501 | **brunschwig_thesaurus** (see below) | de | 52 | 3,648 | 60 | partly (1): Item paragraphs | printer | 0.981 | 0 errors | Small. Agent transcription, unchecked against an edition. Diacritics are thin from p. 24 on. The scan lacks a leaf after p. 26. | USABLE WITH CAVEAT (small; family shared with Brunschwig) |
| hildegard_physica | hildegard_physica | la | 289 (Book I 226 + Book III 63) | 35,996 | 89 | no (subentry_basis none) | author | 1.000 | 0 errors | 4 chapters dropped: stubs or editor's cross-references. All brackets and footnotes removed. Licence research_only. | USABLE |
| pseudo_apuleius | pseudo_apuleius | la | 131 | 12,225 | 67 | yes (2): numbered cures + Nomina herbae | author | 1.000 | 0 errors | Heavy, automatic OCR cleanup. All 131 chapters found; the chapter breaks are reliable. Cure splitting is imperfect. OCR misreadings throughout. About 2 apparatus words per 1,000 tokens left. Some text lost at page feet. | USABLE WITH CAVEAT |
| livre_des_simples | livre_des_simples | fro | 224 | 53,709 | 198 | yes (4): numbered paragraphs (editor's numbering, removed) | author | 0.996 | 0 errors | 220 footnote blocks removed by their markers; a sample read by eye showed all were footnotes. Headings are OCR'd as read. Letter-spacing OCR noise. | USABLE WITH CAVEAT |
| copland_herbal_1552 | copland_herbal_1552 | en | 207 | 20,841 | 59 | no (1) | printer | 1.000 | 0 errors | Clean TCP text. One verse line that TCP keyed as a herb was merged back into Portum. | USABLE |
| turner_herbal_1568 | turner_herbal_1568 | en | 453 | 232,806 | 367 | yes (2): paragraphs, with "The vertues of ..." heads | printer | 1.000 | 0 errors | Clean TCP text. Greek words are absent (TCP gaps). A few articles are cut by missing pages. | USABLE |

Break check (20 random breaks per work, seed 800, read by eye): **20/20 correct for all seven works**. Each file
records the result in its `notes`. At entry level, breaks are reliable everywhere. Sub-entry boundaries are less
reliable in Pseudo-Apuleius and Brunschwig: a lost rubric number or letter mark merges two cures or virtues.

## What a reader must know

### Family dependence found: Puff 1501 and Brunschwig 1500
Brunschwig takes over Puff's virtues, often word for word. Example: Puff's *Saurampfer wasser* "kulet vnd leschet
alle hitzige … ynnwendig oder außwendig … sant Anthonis plag" against Brunschwig's *Ampffer wasser* H "kulet vnd
loschet alle ding die heiss sint inwendig oder vsswendig" and F "sant Anthonius plag".

I set `puff_1501` to family `brunschwig_thesaurus`, so it is held out with Brunschwig. **The spec's family table
should add Puff to that row.** The other four HERBAL works keep family = work_id; I found no dependence among them.

Consequence for stocking: the German herbal evidence is one family. Brunschwig and Puff count as one text for the
"3 texts in 2 languages" rule.

### `heading_label` is not handled the same way in German and English
I followed the coordinator's example for German: "Von" goes to `heading_label`, and the heading becomes
"ampfer wasser". For Turner I followed the spec's own example, which keeps "Of Follfoote or Asarabacca" as the
heading.

Other labels:
- Copland's ordinal formula "Et primo de" / "and fyrst of" is in `heading_label`.
- Hildegard's "CAP. II." is in `heading_label`.
- Pseudo-Apuleius's chapter numeral is in `heading_label`. It is rebuilt from the chapter sequence, because the OCR
  garbles the printed numerals.

**A ruling is needed:** should English "Of" also be a label? The primary analysis does not use the field, but it
decides what counts as heading text.

### Validator "subentries appear to repeat the heading" WARNs
These WARNs come from the label split, not from copying:
- Brunschwig: about 143.
- Puff: 29.
- Livre: 46.
- Copland, Hildegard, Pseudo-Apuleius: a few each.

These sources open each entry by naming the plant again ("Von alant krut wasser" / "Alant krut wasser das krut
…"). Once "Von" moves to the label, the heading equals the opening words of the text. No heading text was copied
into sub-entries.

### Other validator WARNs that were left in place
Each is explained in the work's `notes`:
- **"caput"** (Hildegard, Pseudo-Apuleius): the Latin word for head, not a label.
- **"Item"** (Puff e0042): the source paragraph opens with Item.
- **"1"** (Pseudo-Apuleius): OCR digits inside words ("1dropicos", "1n").
- **"chapter number left in text"** (Turner, 6 entries): Turner's own source citations, such as "lib. 25. cap. 5.".

### Per-work points

**Brunschwig 1500.** All waters from Andorn to Zytlosen, book II only. PHASE_780's 148 woodcut entries index the same
file, and all 148 are among the 258 starts.

How entries start:
- 202 single-line "Von" headings and 29 two-line ones.
- 14 headings without "Von".
- 5 first waters of a letter chapter. These have no heading in the print, so the heading is empty.

Seams in the transcription, all handled by rule and listed in `notes`:
- **2 stacked headings** (two-column pages): the second heading is placed where its virtues restart.
- **5 lost headings**: found where the virtues restart at A under a new plant name. The heading is empty and the
  break is marked unattested.
- **2 waters whose opening the transcription put after the next heading** (gamander, sanickel): moved back to their
  own water.
- **1 heading with no text of its own** (gemeyn gruen nuss): dropped.

Repairs:
- 496 hyphen joins.
- 1,359 unhyphenated line-split joins. These use the book's own in-line vocabulary; a sample of 60 joins was read
  and all were correct.
- 30 lost drop caps restored where the heading shows the letter.

From page 195 on, the transcription is one paragraph per line and less checked.

**Puff 1501.**
- The index pages and the introduction were removed.
- Paragraphs split by a page break were rejoined (7).
- After page 26 the scan lacks a leaf; I checked this on the page images. The heading "Von Maseron oder Meyeron
  wasser" has no text, so it was dropped. The last entry (the gebrannter wein paragraphs on page 27) has no heading
  and an unattested start.

**Hildegard.**
- Book I is followed by Book III as one work (extra field `book`).
- Removed:
  - all bracketed matter, including multi-line 1533 additions;
  - footnote blocks and their indented continuations;
  - editorial queries in parentheses ("(?)", "( sic )").
- Four chapters were dropped:
  - CXCVIII and CCII: stubs whose text was only a 1533 addition;
  - CL Linsamo and CCIV Brionia: their only content is the editor's cross-reference.
- Book I includes non-plant simples (honey, sugar, milk). Book III includes DE FUMO, an ointment chapter and CONTRA
  SCROPHULAS. All were kept in source order.

**Pseudo-Apuleius.** The OCR interleaves text and apparatus page by page.
- Lines are classified by how many sigla, apparatus words and numbers they hold.
- Short runs of plain-looking lines that sit between apparatus lines are treated as apparatus. I read a sample of
  40 of these by eye: nearly all were apparatus, and a few were real text.
- "Interpolationes ex Diosc." passages are dropped to the end of their chapter.
- The text is about 12K tokens, against roughly 36K raw. About two thirds of the raw OCR is apparatus, testimonia and
  Dioscorides interpolations.
- Use it at entry level with confidence. Use the cure sub-entries with care.

**Livre des simples.**
- The edition starts at ACHE, which lacks its opening. The heading is supplied by the editor: `heading_basis`
  editorial and break not attested.
- The text ends at TAPSE BARBASTE, where the manuscript breaks off.
- Removed:
  - Footnotes: they restart at 1 on each page and continue across page breaks. They were identified by "Ms.",
    an em dash plus a number, and the editor's vocabulary.
  - The manuscript's own chapter lists at the head of each letter (13): these are tables of contents.
  - Folio references, including the OCR-garbled forms.
  - The editor's short bracketed insertions.
  - All Arabic numerals: they are footnote calls. The manuscript's numerals are Roman.
- `subentry_basis` is editor, because Dorveaux paragraphed and numbered the text.

**Copland 1552.**
- 208 TCP herb divs became 207 entries: a verse line ("Fracturas solidat …") that TCP keyed as a herb was merged
  into Portum.
- The appended parts were excluded: stilled waters, time of gathering, general rule.
- Abbreviation strokes:
  - kept as precomposed letters where Unicode has one (ā, ē, ō, ū);
  - dropped over m, n and p, where Unicode has no precomposed letter, so the tokenizer does not split the word.
- Illegible letters (TCP gap and bullet) are dropped, and the rest of the word is joined.

**Turner 1568.**
- Parts I–III are in one file (extra field `part`).
- 453 articles in all, including two that TCP keyed as body-level part divs. One article that holds only a
  missing-page gap was skipped.
- Removed: figures with their captions, margin notes, FINIS, closers, and all front and back matter of the three
  parts (including part III's treatise on degrees).
- Drop caps were rejoined ("A Bsinthium" → "Absinthium"; an all-capital rest such as "T HE" stays "THE").

### For the coordinator: a problem in another agent's helper
`scripts/corpus/tei800.py` (the ASTRO set's helper, not mine) renders a TCP `<gap>` as its `<desc>` text. It does
not affect the HERBAL files: Copland and Turner use `herbal800.tei_inline`, which handles both cases below. Any work
built with `tei800` should be checked for two effects:
- Foreign-script gaps insert the words "in non-Latin alphabet".
- Illegible-letter gaps insert "•", which splits the word.

## Files
- `phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/corpus/herbal800.py`: shared helper. It provides the v2 writer,
  tidy, TCP renderer, line joiner and break sample.
- Build scripts: `build_brunschwig_1500_herbal.py`, `build_puff_1501.py`, `build_hildegard_physica.py`,
  `build_pseudo_apuleius.py`, `build_livre_des_simples.py`, `build_copland_herbal_1552.py`,
  `build_turner_herbal_1568.py`, all in `phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/corpus/`.
  - Run each with `python -I build_<work_id>.py [--check] [--show]`.
  - `--check` prints the 20-break sample.
- Output: `external/phase800_corpora/_clean/<work_id>.json` for the seven works.
