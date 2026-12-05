# PHASE_800 corpus build: RECIPE genre

**Date:** 2026-12-04. **Spec:** `CORPUS_SPEC.md` v2 (heading_label, heading_verse, group, two levels, edge residue,
families). No Voynich data was read. No statistic beyond the validator's output was computed; segmentation is
blind to feature values. Cleaned files are in the git-ignored `external/phase800_corpora/_clean/`; nothing was
committed.

## Works

| work_id | family | lang | entries | tokens | median tok/entry | sub-entries | break_basis | attested breaks | validator | quality notes | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| antidotarium_nicolai | antidotarium_nicolai | la | 141 | 17,781 | 104 | no | printer | 141/141 (1.00) | 0 errors. WARN: 8 titled recipes repeat their title as the opening words (the print's wording); edge "1" ×3 are quantities (".ʒ.1.") | Rebuilt from the pdftotext dump, not from `_latin_plain.txt`. The 7 recipes the editor inserted from the 1581 edition are dropped. The print's order is restored. Hexameters go in heading_verse (21). heading holds only the separate title lines (9). | USABLE |
| liber_de_coquina | liber_de_coquina | la | 174 | 8,656 | 38.5 | yes (editor's paragraphs; 67 continuation paragraphs) | editor | 136/174 (0.78) | 0 errors. WARN: 5 rubric repeats (source wording); "Item" at edges is part of the text | Breaks are Mulon's numbering. The rubric before " : " is the heading and counts as an attested break. Research use only; the header is kept in `source`. | USABLE WITH CAVEAT (editorial breaks) |
| brunschwig_1512_v | brunschwig_thesaurus | de | 651 | 67,680 | 74 | few (preparation + ingredients merged; list lines) | printer | 648/651 (0.995) | 0 errors. Edge words are text: Item ×17, fol (= voll), in-text "capitel", quantities | Source is an agent transcription, not an edition. Overlapping chunks were de-duplicated (20 blocks); 296 page-split paragraphs rejoined. The print's chapter numbers are erratic. About a fifth of the paragraphs are diagnosis or regimen, not recipes. | USABLE WITH CAVEAT |
| buch_guter_speise | buch_guter_speise | gmh | 96 | 7,293 | 60 | no | author | 96/96 (1.00) | 0 errors. WARN: 4 title repeats (manuscript wording) | Small. Research use only. Verse prologue and explicit skipped. Superscript vowels rejoined (uo, ue). | USABLE (small) |
| treasure_pore_men_1526 | brunschwig_thesaurus | en | 362 | 19,235 | 40 | rare (Latin verse as a second subentry) | printer | 362/362 (1.00) | 0 errors. WARN: 5 head repeats (print wording) | EEBO-TCP. 23 chapters in group. 211 illegible letters kept as TCP "•". Abbreviation strokes kept as combining macrons. | USABLE |
| forme_of_cury | forme_of_cury | enm | 195 | 10,881 | 49 | rare (Pegge's paragraphs) | author | 195/195 (1.00) | clean (no warnings) | Pegge's footnotes and [n] markers removed. Roll numbers are in heading_label. "Ancient Cookery" is excluded. | USABLE |
| henslow_1899 | henslow_1899 | enm | 446 | 28,000 | 37 | no | author | 442/446 (0.99) | 0 errors. Edge numerals are mostly figures in the text; 1–2 stray footnote or OCR digits remain | **Poor OCR** (see below). 4 manuscripts in group. A few entries hold two recipes. Includes dye recipes and some charms (MS A, D). | USABLE WITH CAVEAT (OCR) |

Every file has `break check (<level>): k/20 correct, seed 800` in its notes:
- Recipe level: 20/20 in all seven works.
- Group level:
  - Treasure: 20/20 (of 22 chapter breaks).
  - Brunschwig V: 20/20 (of 45).
  - Liber de coquina: 4/4 parts, which is all there are.
  - Henslow: 3/3 manuscripts, which is all there are.

The group levels of Liber de coquina (5 parts) and Henslow (4 manuscripts) have fewer than 20 units, so the recipe
is the primary level in every work.

## What a reader must know

1. **Antidotarium.**
   - **Not built from the derived plain file.** `sources/antidotarium_nicolai/antidotarium_nicolai_latin_plain.txt`
     has three faults: footnote digits fused to words ("avellane1"), folio residue ("()", stray "v."/"r."), and the
     editor's L2 insertions.
   - **Order and numbering.** The 1917 edition sets the Latin facing the Dutch manuscript's order. The entries were
     put back in the 1471 print's alphabetical order, using the sequence number each recipe carries. That number was
     written in the margin of the copy by a later hand, and it is kept in heading_label. Inline variants that carry
     only a marginal number stay inside their recipe; number 104, which falls mid-sentence, was merged into 103.
   - **Headings.** Most recipes have no separate title: the name opens the first sentence ("Aurea alexandrina dicta
     est …"). It stays in the text, and heading is empty.
   - **Other users of the derived files.** Earlier work that used `_latin_plain.txt` or `_latin.txt` (Section S
     matching) inherited the faults listed above and the edition's facing-page order.
2. **Brunschwig V.**
   - **Defect in the shared source file.** `sources/brunschwig_1512/brunschwig_1512_assembled.txt` concatenates
     overlapping transcription chunks. Some pages appear twice: the possession pages of chapter IX, two chapter
     headings, and the Book V epilogue. The page numbers and folio labels in its page markers are not reliable: in the chunk
     files, the same page number can hold different text in different chunks. Other phases that count words in this file count
     those passages twice.
   - **What the builder did.** It removes duplicates by word 5-gram containment, drops running heads, and rejoins
     paragraphs split at page breaks. Chapter headings were all found in the text, and none was invented.
   - **Gaps in the transcription.** Three chapter openings were lost: their first entries begin mid-sentence and are
     marked break_attested false. Chapter V's opening paragraph, under its woodcut initial, is missing.
3. **Henslow.**
   - **OCR spelling.** þ is often read as b or p ("bou", "clob"); those readings cannot be repaired by rule and were
     left. Safe misreadings were repaired to þ and ȝ. Some italic debris remains. Spelling-level and hapax-based
     features are therefore inflated for this text.
   - **Breaks.** They are the manuscripts' rubrics. Recipes without a rubric stay inside the entry before them.
   - **Removed sections.** The editor's material, the moon-book, sun-sign forecasts, herb-gathering times, a monthly
     regimen and the symbol list.
4. **Liber de coquina.**
   - **Breaks.** The numbering is the editor's.
   - **Rubrics.** Detection is by colon, so a few headings are incipits ("Crispellas sic fac").
   - **Item.** "Item" opening a recipe is the text's own word and is kept.
5. **Treasure.**
   - **Chapters.** The chapter division follows TCP's `div type="part"`. The eye remedies sit inside the
     "waters of Hippocrates" chapter. Whether the print starts a new chapter there could not be checked against page
     images.
   - **Count.** There are 362 recipes, not the inventory's 363, because the ear chapter's heading has no text of its
     own.
6. **Headings repeated in text** (validator WARN in four works). In each case this is the source's own wording: a title
   line followed by text that opens with the same words. Nothing was duplicated in cleaning.

## Families and dependences

- **brunschwig_thesaurus.** brunschwig_1512_v and treasure_pore_men_1526 carry this family, as the spec table
  requires. Book V names Petrus Hispanus' *Thesaurus pauperum* as its model.
- **Henslow, inside the work.** Henslow says MSS A and B derive from a common source. Some remedies recur across A–D:
  Gratia dei, Saue, and the drink of Antioch. MS C opens with the same verse preface as Sloane 1314, which is not in
  the corpus.
- **Henslow and Treasure.** No word-for-word overlap was noticed while reading, but it was not checked systematically.
  Both belong to the English remedy-book tradition, and a check before Stage 1 is advisable.
- **Everything else.** No dependence was found for antidotarium_nicolai, liber_de_coquina, buch_guter_speise or
  forme_of_cury. Two parallel texts were not used:
  - the Middle Dutch Antidotarium printed beside the Latin;
  - the Dessau witness of the *Buch von guter Speise*.

## Files

Scripts are in `phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/corpus/`. They contain regex and logic only and run
with `python -I`:
- `build_antidotarium_nicolai.py`
- `build_liber_de_coquina.py`
- `build_brunschwig_1512_v.py`
- `build_buch_guter_speise.py`
- `build_treasure_pore_men_1526.py`
- `build_forme_of_cury.py`
- `build_henslow_1899.py`
- `break_check.py`, the seeded by-eye break sampler (`--seed 800 --level entry|group`)

Outputs are in `external/phase800_corpora/_clean/`, one `<work_id>.json` per work.
