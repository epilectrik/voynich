# PHASE_800 corpus build: TREATISE and RECORDS

**Date:** 2026-12-04. **Spec:** `CORPUS_SPEC.md` v2. All files were brought up to v2: `heading_label`,
`heading_verse` and `group`; break checks; edge-residue review.

**Where things are:**
- Cleaned files: `external/phase800_corpora/_clean/<work_id>.json`. The folder is git-ignored; nothing was committed.
- Builders: `scripts/corpus/build_<work_id>.py`, all run with `python -I`.
- Break-check helper: `scripts/corpus/breakcheck_tr800.py`. It prints 20 random breaks (seed 800) for reading by eye.

**Blindness:**
- No Voynich data was read.
- No PHASE_800 feature was computed.
- Figures are the validator's, plus cleaning checks: searches for English words and page residue, and a comparison
  of chapter openings to find shared text.

## Table

Tokens and medians are the validator's counts, which include numerals. "Attested" is `break_attested` true over all
entries. Every file has 0 validator errors.

| work_id | family | genre | lang | entries | tokens | median tok/entry | sub-entries | break_basis | attested | validator | quality notes | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rupescissa_quinta_essentia | rupescissa_quinta_essentia | TREATISE | la | 66 (Book I 46, Book II 20) | 18,046 | 206.5 | no (1 per chapter: OCR paragraphs unreliable) | printer | 66/66 (1.00) | 0 err, 2 WARN (explained) | poor archive.org OCR of the 1561 print: run-together words, garbled italic titles and initials; long s repaired only where certain, residual f/s confusion; break check 20/20 | USABLE WITH CAVEAT |
| theophilus_diversis_artibus | theophilus_diversis_artibus | TREATISE | la | 185 (I 40, II 31, III 114) | 33,038 | 120 | yes, Hendrie's paragraphs (median 1) | author | 185/185 (1.00) | 0 err, 1 WARN (explained) | Latin pages separated from the English; no English left (word search); footnotes and reference digits out; good OCR; last ~16 chapters attributed to Eraclius by Hendrie; break check 20/20 | USABLE |
| pseudo_lull_testamentum | pseudo_lull | TREATISE | la | 129 (Theorica 97, Practica 32) | 58,332 | 386 | yes, print paragraphs (median 1) | printer | 129/129 (1.00) | 0 err, 1 WARN (explained) | agent transcription from page images, not checked against an edition; rubric before every label; break check 20/20 | USABLE WITH CAVEAT |
| pseudo_lull_liber_mercuriorum | pseudo_lull | TREATISE | la | 51 | 19,924 | 260 | yes (median 1) | printer | 51/51 (1.00) | 0 err, 1 WARN (explained) | **chapters XXVII–LII (~4/5 of the tokens) are another version of the Practica de furnis text**; labels XXXIV and XLI missing (merged); poorly transcribed pages around XLIX–L; break check 20/20 | USABLE WITH CAVEAT (not independent of furnis) |
| pseudo_lull_practica_de_furnis | pseudo_lull | TREATISE | la | 29 | 13,828 | 433 | yes (median 1) | printer | 29/29 (1.00) | 0 err, 1 WARN (explained) | the print is *Testamentum novissimum* II (de practica); entries are printed titles/labels, the numbering is irregular; shares text with Mercuriorum XXVII–LII; break check 20/20 | USABLE WITH CAVEAT |
| della_pittura | della_pittura | TREATISE | it | 62 (§§1–63, no §49) | 16,270 | 263 | no | editor | 3/62 (0.05: book starts only) | 0 err, 0 WARN | clean; dedication and prologue cut; `group` = book; break check 20/20 | USABLE WITH CAVEAT (editorial breaks) |
| acta_facultatis_medicae | acta_facultatis_medicae | RECORDS | la (+ some ENHG documents) | 1,109 dated items (meetings etc.) in 296 dean's terms (`group`) | 173,872 | 100 | yes, edition paragraphs (median 1) | author | 1,104/1,109 (0.995) | 0 err, 3 WARN (explained) | Google OCR, misread names and numerals; covers 1399–1558, all three volumes; break check: meeting 20/20 (final), term 20/20 | USABLE WITH CAVEAT |
| tichtel_diary | tichtel_diary | RECORDS | la (German words) | 611 dated records ("days") in 18 diarist's years (`group`) | 18,940 | 20 | yes (136 entries have >1) | author | 378/611 (0.62) | 0 err, 1 WARN (explained) | long s read as f (closed-list repair only); many "days" are weekly or monthly fee tallies; some dated records missed; 38% of entries <16 tokens; break check: day 20/20 (final), year 17/17 | USABLE WITH CAVEAT |
| cakchiquel_annals | cakchiquel_annals | RECORDS | cak | 34 years (revolt years 1–34) | 4,181 | 55 | yes, Brinton's §§ + the year formula | author | 34/34 (1.00) | 0 err, 1 WARN (digit 4 = letter) | 10 years are the year-end formula alone (24 years have events); small; digits 4 and 9 kept as letters; break check 20/20 | USABLE WITH CAVEAT |
| annales_fuldenses (optional) | annales_fuldenses | RECORDS | la | 196 years (714–901) | 32,096 | 88.5 | no (except 863) | author | 194/196 (0.99) | 0 err, 0 WARN | openMGH TEI (CC BY 4.0 / PD text), clean; years by two annalists are separate entries (sequence not monotone); 863 ~1.7K tokens (a quoted decree); break check 20/20 | USABLE |
| limburger_chronik (optional) | limburger_chronik | RECORDS | gmh | 209 dated items ("Item") | 24,353 | 84 | yes (29 items have further "Item" parts) | author | 204/209 (0.98) | 0 err, 1 WARN (explained) | openMGH TEI (Wyss 1883), clean; items are dated, but the years sit inside the text, not one entry per year; songs kept; break check 20/20 | USABLE WITH CAVEAT |

## What a reader must know

**Stocking**
- **TREATISE:** 4 families (rupescissa, theophilus, pseudo_lull, della_pittura) in 2 languages (la, it). Italian
  rests on Della pittura alone, and its breaks are editorial.
- **RECORDS:** 5 families (acta, tichtel, annales_fuldenses, limburger_chronik, cakchiquel_annals) in 3 languages
  (la, gmh, cak). Every RECORDS work has at least 20 entries at its primary level.
- **Cakchiquel is the weakest.** It has 34 entries, but only 24 if the formula-only years are dropped, and 4.2K tokens.
- **Tichtel's fallback level fails.** If its day level were rejected, `group` (18 years) is below 20 and fails the
  stocking rule. The day level passed its break check, so this applies only if it is rejected later.

**Families and dependences found**
- **Liber Mercuriorum and Practica de furnis share text.** Mercuriorum chapters XXVII–LII and the *Practica de
  furnis* (*Testamentum novissimum* II, Basel 1600) are two versions of one text, chapter for chapter. 16 chapter
  openings match closely and most rubrics correspond.
  - They are already one family, pseudo_lull.
  - Counted as two works, they double-count about 16.7K tokens.
  - Recommendation: use one of them, or cut Mercuriorum at CAPVT XXVI.
  - The Testamentum shares no chapter openings with either.
- **Annales Fuldenses Pars I** derives from the *Annales regni Francorum* tradition. No work in the set comes from
  it, so no family change.
- **Theophilus' last chapters** (about XCVI–CXI and two unnumbered ones) are attributed by Hendrie's footnotes to
  Eraclius. No Eraclius text is in the set. For a Theophilus-only run, drop the entries from CAPUT XCVI on.

**Entry-level choices**
- **Cakchiquel annals.** Entry = the annal year, closed by the author's own year-count formula ("on day N Ah, year K
  of the revolt was completed"). Brinton's §§ were not used as entries.
  - break_basis is therefore `author`, not `editor` as the brief assumed.
  - The annal part starts at the subtitle before Brinton §99 (the revolt at Iximche). The author reckons every later
    year from this revolt, and from there the year formulas run 1–34 complete and in order. Before it the text is
    undated legend and narrative.
  - Brinton's § numbers are kept in an extra field `editor_sections`, so a §-level cut (about 66 entries) can be
    rebuilt.
  - The formula is kept as the last subentry (author text). Entry-final tokens are dominated by it.
- **Acta.** Entry = any item the dean dates himself, mostly meetings but also elections, examinations and dated
  payments. Undated paragraphs are subentries; the dean's election paragraph opens each term.
  - The file holds all three volumes, 1399–1558, not only 1436–1501. The overlapping volumes II and III do not repeat
    text.
  - The first meeting-level draws scored 18, 17 and 18 of 20 (seeds 800–802). The rules were fixed, then 20/20 at
    seeds 803 and 805; all draws are recorded in the file's notes.
  - The builder estimates that about 7 in 100 entries still hold a second, unsplit dated item. The break check cannot
    see missed breaks.
- **Tichtel.** Entry = a dated record opened by "Item" or a date formula. `group` = the diarist's own doctoral year
  (16 Dec–15 Dec), taken from his closing and opening statements. Karajan's margin dates were misplaced by the OCR.
  - Day check: first draw 19/20; after fixes 20/20, twice.
  - "Item" opening a day goes to `heading_label`, but later "Item"s inside a day stay in the text. This asymmetry
    matters for first-subentry features.
  - Breaks at a sentence start are marked not attested (233), because they depend on Karajan's punctuation.
- **Limburger Chronik.** Entry = the editor's numbered item; 204 of 209 open with the author's "Item". It is a
  chronicle of dated items, not a year-per-entry annal.

**Cleaning caveats that affect features**
- **Rupescissa: residual f/s confusion.** Long s was repaired only where certain: f before t, p, c, q, m, plus a
  closed word list. Forms like "fubtiles", "fecundum" and "fine" (for sine) remain, so hapax and spelling features
  are affected. Words run together or split by the OCR are not repaired.
- **Rupescissa: junk at chapter starts.** Decorative initials leave junk at chapter starts (stray letters and digits).
  The validator's edge flags on digits are this debris, not page or note numbers.
- **Theophilus.**
  - Some note references were OCR'd as letters ("quae x latior") and could not be told from the text.
  - The Æ ligature was restored only in capitalised words. The lowercase "se" form (quadrse) remains.
- **Pseudo-Lull.**
  - The transcriber's "[?]" marks were removed; supplied letters were kept without brackets.
  - [DIAGRAM], [MARGINAL NOTE] and [HEBREW TEXT] insertions were removed.
  - In Theorica, CAP. III is printed twice; in Mercuriorum, CAPVT XLV is printed twice; in furnis, chapter XI is
    labelled "Cap. II.".
- **Della pittura.** There is no §49 in this transcription (the numbering jumps). Only the starts of the three books
  are author breaks.
- **Edge-residue review.** Every work's validator output was read, and all flagged items were traced. The remaining
  flags are source text, explained in each file's notes:
  - item dates and money sums (Acta, Tichtel, Limburger);
  - "capitulo" and "Item" in the author's prose;
  - Kaqchikel letters 4 and 9;
  - Rupescissa's OCR debris.

**Scripts and spec notes**
- **Pseudo-Lull scripts.** One shared builder, `build_pseudo_lull_testamentum.py`, writes the three files (one
  source file holds all three works). `build_pseudo_lull_liber_mercuriorum.py` and
  `build_pseudo_lull_practica_de_furnis.py` are thin wrappers that run it for one work.
- **Della pittura `group`** holds the book: 3 books, not an alternative entry level.
- **Rupescissa and Theophilus `group`** hold the book as well. The Testamentum's holds the part (Theorica/Practica).
- **Licences:**
  - research_only: Della pittura and Cakchiquel (G&B, no explicit licence); Acta (Google OCR usage guidelines).
  - open: Rupescissa, Theophilus, Pseudo-Lull, Tichtel, Annales Fuldenses, Limburger Chronik.
- **Optional search.**
  - Built:
    - `external/phase800_corpora/annales_fuldenses/`: openMGH bsb00000760, MGH SS rer. Germ. 7;
    - `external/phase800_corpora/limburger_chronik/`: openMGH bsb00000777, MGH Dt. Chron. 4,1.
  - Downloaded but not built:
    - `annales_altahenses/`: survives only in Aventinus' copy; usable as a third Latin annal if wanted;
    - `annales_hildesheimenses/`: opens with a world chronicle; little section markup.
  - Set aside: the *Annales regni Francorum* (versions printed in parallel; source of Fuldenses I) and the
    Anglo-Saxon Chronicle (parallel manuscripts; not needed).
- **Not built, as instructed:** Codicillus, De odoribus and Ebendorfer.
