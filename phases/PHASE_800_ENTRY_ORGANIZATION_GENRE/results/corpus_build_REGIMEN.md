# PHASE_800 corpus build: REGIMEN (health rules, diet, regimen, women's medicine)

Built to `CORPUS_SPEC.md` **v2**. Eleven works, one JSON each in `external/phase800_corpora/_clean/` (git-ignored).
Segmenter scripts: `phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/corpus/build_<work_id>.py`, regex/logic only,
run with `python -I`.

All eleven files pass `validate800.py` with no ERROR. Counts below are the validator's. No PHASE_800 feature was
computed and no Voynich data was read. Nothing was committed.

## Summary table

| work_id | family | lang | entries | tokens | median tok/entry | sub-entries | break_basis | attested breaks | validator | quality notes | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| boorde_dyetary_1542 | boorde_dyetary_1542 | en | 40 | 17,167 | 296 | yes: per-food parts in 10 chapters, else 1 (median 1) | printer | 40/40 | OK, 0 WARN | 3 illegible letters and 1 illegible line (ch. xix) left as gaps | USABLE |
| elyot_castel_1539 | elyot_castel_1539 | en | 76 | 37,916 | 452 | yes: paragraphs and per-food parts (median 1) | printer | 76/76 | OK, 0 WARN | book 1 (9 entries, `group` book1) is printed as synoptic outlines; the outline was cut and its ¶ items kept as text; 3 book-1 entries have no head; many single-letter TCP gaps | USABLE WITH CAVEAT |
| paynell_regimen_1528 | paynell_regimen_1528 | en (+la verse) | 107 | 52,238 | 314 | yes: commentary paragraphs (median 1) | printer | 107/107 | OK, 2 WARN (the commentator's inline citations "cap. de menta") | Latin verse in `heading_verse`; `heading` empty (basis none); Latin quotations inside the commentary stay; one page missing (e0104 opens mid-sentence) | USABLE WITH CAVEAT |
| byrth_mankynde_1540 | roesslin | en | 43 | 27,590 | 215 | yes: paragraphs (median 2) | printer | 43/43 | OK, 1 WARN ("Item" opener, author's text) | a missing page leaves e0033 with 14 tokens; ch. iiii opens "T such" (letters illegible) | USABLE |
| roesslin_rosengarten | roesslin | de | **12** | 24,193 | 1,403 | yes: printer's ¶ paragraphs and inner rubrics (median 22.5) | printer | 12/12 | OK, 2 WARN (fewer than 20 entries; "Capitel" at e0009 start is the chapter's own first sentence) | below the 20-entry minimum; ch. 12 alone has 110 sub-entries | NOT USABLE at chapter level (12 < 20); written for family completeness |
| nunez_parto_1580 | roesslin | es | 48 | 34,717 | 191 | no (subentry_basis none; 3 chapters split) | printer | 48/48 | OK, 1 WARN (Avicenna citation "3 cap" at e0041 end) | `group` libro 1 (11) / libro 2 (37); book 1 ch. 2 printed without its label (attested by rubric) | USABLE |
| tacuinum_1531 | tacuinum | la | 41 | 12,033 | 297 | no (one TEI paragraph per canon) | printer | 41/41 | OK, 0 WARN | prose canons only, tables excluded; diplomatic splits joined where marked (949) | USABLE |
| herr_schachtafeln_1533 | tacuinum | de | 41 | 15,126 | 368 | no (one block per rule) | printer | 41/41 | OK, 0 WARN | translation of the Tacuinum canons, rule = canon one to one; marginal notes, margin letters and page markers removed | USABLE WITH CAVEAT (dependent; research_only) |
| sevillana_medicina_1545 | sevillana_medicina_1545 | es | 69 | 75,252 | 827 | yes: per-food parts (25 fruits, 44 herbs, 31 fish), else 1 (median 1) | printer | 69/69 | OK, 1 WARN (author's "capitulo" cross-references) | 69 chapters, not the inventory's 53: chs. 45–60 and .lxj. are run-in inside one rubric; 5 run-in titles cut by eye; irregular print numbering kept in `heading_label` | USABLE |
| carbon_comadres_1541 | carbon_comadres_1541 | es | 69 | 53,988 | 641 | yes, sparse (median 1, up to 6) | printer | 69/69 | OK, 1 WARN (author's "capitulo" cross-references) | `group` libro 1 (55) / libro 2 (14); Latin quotations kept; mis-bracketed rubric markup of book 2 chs. 1–3 repaired | USABLE |
| mendez_exercicio_1553 | mendez_exercicio_1553 | es | 40 | 38,177 | 919 | no (subentry_basis none; 1 chapter split) | printer | 40/40 | OK, 1 WARN (author's "capitulo") | `group` tratado 1–4 (12/12/9/7); treatise 1 chs. I–II segmented from their own ¶ label paragraphs; argumentative, borderline TREATISE | USABLE WITH CAVEAT (genre borderline) |

Attested-break share is 100% in every file: every entry starts at a printed rubric, heading or verse.

Licences:
- open: the four EEBO-TCP works, Tacuinum (Würzburg, CC BY-SA 4.0) and Rösslin (Wikisource).
- research_only: Herr (Gloning) and the four HSMS works.

Subtypes:
- regimen: Boorde, Elyot, Paynell, Tacuinum, Herr, Sevillana, Méndez.
- womens: Byrth, Rosengarten, Núñez, Carbón.

## Break checks (spec v2 two-level rule)

- Every work was checked with 20 random breaks at seed 800, using `random.Random(800).sample`. Each break was
  compared by eye with the raw source. The results are recorded in each file's `notes`.
- **Ten works: 20/20.**
- **Rösslin:** all 12 breaks were checked, since fewer than 20 exist; 12/12.
- **Paynell:** its first draft scored 19/20, because the "Ossa ducenta" verse is a quotation inside the commentary,
  not a section start.
  - The builder then added a rule: a verse that the commentary introduces as a quotation, and that is followed by
    continuing commentary, goes back inline. This merged 4 verses (111 → 107 sections).
  - It then scored 20/20 on the same seed. That re-check is not independent, so I ran a fresh seed (801): 20/20.
- **Levels:** the primary level is the chapter, canon, rule or section in every file. Only Rösslin fails the
  20-entry minimum.
- **`group`:** used only as a record of the coarser unit:
  - Elyot (book), Byrth (book), Núñez and Carbón (libro), Méndez (tratado);
  - none of these is a two-level entry case in the sense of the rule.

## Edge residue

The validator's 15 most frequent entry-initial and entry-final tokens were read for every work. No running heads,
@@DIV, page, folio or signature marks, catchwords, margin letters, site footers or marginal notes are left.

Every remaining WARN is the author's own text:
- cross-references and citations ("capitulo", "cap. de menta", "3 cap");
- an "Item" opener;
- Rösslin ch. 9, whose text restates its rubric as its first sentence.

Each is explained in the file's `notes`. Entry-final "c" in Boorde and Paynell is "&c." (etc.).

## What a reader must know

1. **Families follow the v2 table, not the original task brief.**
   - The brief's names (boorde_dyetary, elyot_castel, regimen_salerni, sevillana_medicina, carbon_comadres,
     mendez_exercicio) were replaced by family_id = work_id, as v2 requires.
   - `roesslin` holds Byrth (en), Rosengarten (de) and Núñez (es). Jonas translated the Latin *De partu hominis*,
     itself a translation of Rösslin, and Núñez cites "Euchario Rhodio".
   - `tacuinum` holds the Latin canons and Herr's German.
   - Translations in a family do not count as a second language.
   - **Further dependence (report for the table):**
     - Paynell is the English of the Arnaldian commentary on the *Regimen sanitatis Salernitanum*, so any other
       *Regimen Salernitanum* edition or commentary should join its family.
     - No other dependence was found.

2. **Abbreviations are not expanded, so token counts differ from the inventory.** Expansions are dropped and the
   letters as written are kept:
   - TCP: the stroke is removed; Paynell's -que sign is written as "q".
   - HSMS: `<..>` is dropped ("q", "d", "dla", "co").
   - Gloning: the italic expansions are dropped ("vn", "de").
   - Rösslin is an exception. Wikisource shows no abbreviation marks, and the page does not say whether nasal
     strokes were silently expanded; this was not checked against the scans.

3. **"As written" also governs editorial corrections.** The print's reading is kept:
   - Tacuinum: `<sic>`, e.g. "CCTAVVS" in the head of canon 8;
   - Herr: Gloning's bracketed print form, about 80 places, e.g. "vnd [vud]" → "vud";
   - HSMS: `(x)[y]` → x;
   - Rösslin: Wikisource "Vorlage:" readings, 4 words.

   Editors' bracketed insertions are dropped.

4. **Sub-entries are missing in four works:** Tacuinum, Herr, Núñez and Méndez have one string per entry (no
   paragraphing in the source or transcription). A first-sub-entry feature can be computed only on the other seven.

5. **Language spread:** English 4, Castilian 4, German 2 (of which Rösslin falls below 20 entries), Latin 1. Latin
   is Tacuinum only, and its German twin is in the same family. Genre and language stay partly confounded
   (inventory finding 4).

6. **Rösslin is below the minimum (12 chapters).**
   - Chapter 12 is a remedy collection: 34 ailment rubrics such as "Der stein in der plasen", each with ¶ Item
     recipes.
   - If a finer entry level is ever wanted, those rubric parts or the ¶ paragraphs are the candidates. They are
     already split as sub-entries, but they are not used as entries here, as instructed.
   - Wikisource transcludes print p. 66 twice. The duplicate at the end of ch. 8 is cut, and the script asserts that
     exactly this one duplicate is found.

7. **Paynell:**
   - Each entry is one verse (`heading_verse`) plus its commentary. The print has no title words besides the verse,
     so `heading` is empty with basis none.
   - break_basis is printer: the print sets each section off by its verse lemma. The inventory had called the
     sections editorial; on the TCP evidence they are the print's own units.
   - Paynell has 107 sections, not the inventory's 117.

8. **Elyot book 1** is printed as synoptic outlines (the author calls them "tables"). The outline itself was removed
   as a table, and the ¶ items under it are kept as 9 entries (`group` book1). Run the analysis with and without
   book1.

9. **Sevillana:**
   - The print's "partidas" are never printed as headings, so `group` is empty.
   - Three rubric titles that run on past the rubric markup are completed in `heading`.

10. **Méndez:**
    - Treatise 1 chs. I–II, flagged in the brief as lacking rubrics, have their label and title as their own ¶
      paragraph; the running heads confirm the division. Both are attested, with original headings.
    - The text is argumentative and borderline TREATISE.

11. **Herr:**
    - Each rule's cross-reference to the tables and leaves ("Zuo der xxxv. Taflen. Am. lxx. blatt.") sits in
      `heading_label` after "; ", not in `heading`.
    - Tacuinum does the same with "Ad Tacuinum n."

## Files

Builders (all in `phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/corpus/`):
- `build_boorde_dyetary_1542.py`, `build_elyot_castel_1539.py`, `build_paynell_regimen_1528.py`,
  `build_byrth_mankynde_1540.py`
- `build_roesslin_rosengarten.py`, `build_nunez_parto_1580.py`, `build_tacuinum_1531.py`,
  `build_herr_schachtafeln_1533.py`
- `build_sevillana_medicina_1545.py`, `build_carbon_comadres_1541.py`, `build_mendez_exercicio_1553.py`

How the builders work:
- The TCP builders parse with xml.etree after refusing any DOCTYPE or ENTITY.
- The others use regex and string parsing.
- The four HSMS builders share one identical cleaning core. Edit each script directly; there is no shared module,
  since `python -I` drops the script folder from the import path.

Outputs: `external/phase800_corpora/_clean/<work_id>.json` for the eleven works above.
