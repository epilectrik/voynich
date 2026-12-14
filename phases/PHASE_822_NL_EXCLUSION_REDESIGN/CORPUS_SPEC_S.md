# PHASE_822 corpus specification, class S (build v1, 2026-12-13)

**What this is.** The build specification for class S of PRE_REGISTRATION §2: run-on prose manuscripts whose line-end
word splits are completely marked in the transcription, with every split word rejoined onto the line where it begins.
For each source: the layer, the split marking and the evidence that it is complete, abbreviation and case handling,
the unit mapping, the exclusions, the licence and the judgement calls. The counts are in `results/build822_report.md`
and `.json`; the hashes are in `results/build822_hashes.json`.

**Status.** Built and counted. Counts only:
- No statistic conditioned on a token's line position was computed, except the split screen, which reports counts.
- No list of line-initial or line-final words was computed, printed or stored.
- Layout was checked by eye on one sample page per text and by line-length profiles (tokens per line), never by word
  position.
- No Voynich data was read except the slot patterns of PHASE_821's `data/b_skeleton_slots.json`, used for P5.

**Where things are.**
- Build scripts (run with `python -I`) are in `scripts/build/`:
  - `common822.py` is a marked copy of PHASE_821's `common821.py`. Its header lists the four changes: paths, `rel()`,
    class S, and an override hook.
  - `s822.py` registers `common822` under the name `common821`, so the PHASE_821 builders are imported **unchanged**.
  - The wrappers are `build822_cora.py` (ReF, ReN), `build822_hsms.py` (HSMS) and `build822_laeme_mvn.py` (LAEME
    *Ayenbite*, MVN Heber-Serrure).
  - The report is `report822.py`. It imports PHASE_821's `report821.text_lines`, `retained`, `split_screen` and `p5`
    unchanged.
- Built texts are in `data/built/<text_id>.json` (git-ignored). The schema is PHASE_821's, with class `"S"` and extra
  meta keys `s_rules`, `s_judgement` and `s_notes`.
- Sources are the PHASE_821 downloads, read only:
  - `../PHASE_821_NL_EXCLUSION_BASIS/data_scout/`;
  - the HSMS manual and MVN sign table under `../PHASE_821_NL_EXCLUSION_BASIS/data/raw/`.
- Archive members are extracted to `data/raw/ref/` and `data/raw/ren/`, which are git-ignored. **No new download was
  made.** Only Zenodo record metadata for the Padeřov Bible was read (see §4).
- **Run order** (two passes, so that `meta.status` in each built file matches the selection):
  1. `build822_cora.py all`, `build822_hsms.py`, `build822_laeme_mvn.py`;
  2. `report822.py`;
  3. the three builders again, which stamp status, panel number and alternate rank from the report;
  4. `report822.py` again. The selection is unchanged between the passes.

---

## 1. Rules

### 1.1 Common rules (from PHASE_821, unchanged)
- **Written forms (PHASE_821 §1, CORPUS_SPEC 1.2).**
  - The most diplomatic layer.
  - Abbreviation sign shapes are kept where the source keeps them. Otherwise one generic mark U+2058 stands per marked
    expansion.
  - Case is kept, since every source here documents manuscript case.
  - Numerals and fillers are kept; punctuation and editorial marks are removed; forms are NFC.
- **Split rejoining.** Every marked line-end split is rejoined onto the line where the word begins (`common821.rejoin_splits`,
  or the CorA token structure).
  - The starting line carries `flags.split_end = "rejoined"`.
  - A split that cannot be rejoined carries `"unrejoined"`. This happens when a boundary line (heading, rubric, blank)
    or a zone end blocks the continuation.
- **Units and retained lines (PHASE_821 §3), from `report821.retained`:**
  - not excluded;
  - L ≥ 5;
  - not unit-first or unit-last;
  - not interrupted;
  - no unreadable or uncertain edge token;
  - no interior gap.
  - Analysable tokens are the readable tokens of retained lines.
  - Lines with an unrejoined split are not dropped by this rule. Most of them are unit-last lines before a boundary,
    and §3 drops those anyway. The report counts the ones that remain (`split_end_unrejoined_lines_retained`).
- **Split screen** (`report821.split_screen`, counts only). It reports:
  - marked splits rejoined;
  - marked splits not rejoinable;
  - unmarked splits flagged by PHASE_820's lexical rule, at boundaries without a marked split;
  - fragment-start lines;
  - all per text line.
- **P5** (`report821.p5`). The analysable stream is poured into the first min(n, 21,610) certain slots of B's line
  skeleton. A text is phrase-repeating iff P5 ≥ 8·min(n, 21,610)/21,610.

### 1.2 The S rules (report822)
| Rule | Content | Basis |
|---|---|---|
| S1 | Layout run-on (text written continuously across lines), not verse or line-unit | metadata, header notes, layout inspection |
| S2 | Split marking complete in the transcription, stated by the documentation | documentation |
| S3 | Lexically detected unmarked splits ≤ 0.01 per text line | the build's screen |
| S4 | PHASE_821 split residue (not rejoinable + lexical + fragment starts) ≤ 0.03 per text line | the build's screen |
| S5 | The five PHASE_821 inclusion flags: manuscript lines, splits recoverable, abbreviations unexpanded or marked, hand-corrected transcription, word division not editorial (operative reading of PHASE_821 PRE_REGISTRATION v2.3 §2) | documentation |
| S6 | ≥ 1,500 analysable tokens after §3. PRE_REGISTRATION §5 then asks S texts to hold at least N (expected 1,800); the report flags this | counts |
| S7 | One witness per work, within S and against the PHASE_821 decisive panel | metadata |
| S8 | At most 3 texts per language and per hand cluster, within S. MHG and ENHG count as German; Middle Low German is separate | metadata |

**Selection (declared in `report822.py` before any count was computed).**
- Texts passing S1–S6 are ranked by P5/threshold ascending, so every P5 < 8 text ranks before every phrase-repeating
  one. Ties go to the larger analysable count, then to text_id.
- Texts are taken in that order unless S7 or S8 would be broken.
- The other passing texts are S alternates, in rank order.
- A size-first ordering among the P5 < 8 texts is reported as a sensitivity only (§3, J6).

---

## 2. Sources

### 2.1 ReF: Referenzkorpus Frühneuhochdeutsch v1.0.2 (German), `build822_cora.py ref`
- **Source.** `ReF-v1.0.2.tar.gz` (Zenodo 10.5281/zenodo.5793616), from PHASE_821's `data_scout/ref/`. The candidate
  members are extracted to `data/raw/ref/<subcorpus>__<sig>.xml`.
- **Candidates** (header metadata only):
  - subcorpus `ref-mlu` or `ref-rub`. `ref-up` is left out: it holds TIGER duplicates of ReF.MLU texts and has no CorA
    header;
  - medium Handschrift;
  - genre P (prose);
  - time 14th or 15th c.;
  - reference by manuscript leaf and line (`Hs.: …`);
  - not a PHASE_821 decisive-panel work (F069, F002 and F024 are left out).
  - This gives **53 candidates**, all built.
- **Layer.** The diplomatic segment `tok_dipl` in its rendered form `utf`, as in PHASE_821 CORPUS_SPEC 2.1:
  - segments of one token written apart by the scribe are separate words;
  - `|`-joined parts stay one word.
- **Split marking: complete.**
  - Dokumentation II.2.9: `(=)` means "nicht sichtbar realisierte Trennung am Zeilenende" (a split the scribe did not
    mark), and `=` means "sichtbar realisierte Trennung" (a scribal hyphen).
  - Every split is one CorA token whose diplomatic segments lie on two layout lines. The build joins it onto the
    starting line.
  - Check on F218: all 196 split markers coincide with structural splits (147 `=`, 46 `(=)`, 3 `=|`).
  - Lexical screen, all 53 texts: 0–25 unmarked per text, at most 0.0071 per line (F202).
- **Abbreviations.** Sign shapes are kept (nasal stroke, r-hook, superscripts, per-text signs `\&n`). No generic mark
  is needed.
- **Case.** Kept (Dokumentation II.2.7).
- **Units and exclusions.** As PHASE_821 CORPUS_SPEC 2.1:
  - Openers: initials `*{X*n}`, multi-line majuscules or Lombards (n ≥ 2), the alinea `*C`, and comments recording a
    blank line or a picture.
  - Title lines are `heading` and rub lines are `rubric`.
  - Zone ends: excerpt starts, page jumps, line-number gaps, and comments naming another hand.
- **S1 failure found at build.** F008, *Tafeln christlicher Weisheit* (BSB cgm 234), is a catechetical compilation
  (header: "Zusammenstellung aller möglichen Artikel"). It writes enumerations one item per line (f. 129v: the twelve
  months, one per line) mixed with run-on prose, so its layout is not run-on prose.
- **Licence.** CC BY-SA 4.0 (README, LICENSE). The Zenodo field says CC BY 4.0; ShareAlike is followed. The data stays
  out of git.

### 2.2 ReN: Referenzkorpus Mittelniederdeutsch/Niederrheinisch v1.1 (Middle Low German), `build822_cora.py ren`
- **Source.** `CorAXML_1.1.zip` (Hamburg FDR doi 10.25592/uhhfdm.9195), from PHASE_821's `data_scout/ren/`. The
  members are extracted to `data/raw/ren/`.
- **Candidates** (header metadata only):
  - medium Handschrift;
  - genre P. ReN Metadatendokumentation 1.6: P = Prosa, V = Vers, U = Urkunde;
  - time 14th or 15th c.;
  - not a PHASE_821 decisive-panel work (Hartebok, Spieghel der leyen and the Veckinchusen letters are left out).
  - This gives **47 candidates**, all built.
- **Layer.** `dipl/@trans`, as in PHASE_821 CORPUS_SPEC 2.2. `#` (written apart) separates words; `§` (written
  together) joins them.
- **Split marking: complete.** Transkriptionshandbuch §18 and §20.1:
  - the scribe's `-` and `=` are transcribed;
  - breaks the scribe did not mark are joined with `#` in pre-editing, "Dies gilt auch am Ende einer Zeile";
  - every split is a token with segments on two layout lines.
  - Lexical screen, all 47 texts: 0–10 unmarked per text, at most 0.0023 per line.
- **Abbreviations.** `{R_}`, `{L_}`, `{X_}` and `{A_}` each give one U+2058. `{E_}` is dropped. The sign shape is not
  recoverable.
- **Case.** Kept: "entsprechend der Vorlage" (Handbuch 3).
- **Fillers.** `$Zeilenfüllmaterial$` becomes a filler token.
- **Units and exclusions.** As PHASE_821 CORPUS_SPEC 2.2:
  - openers: the alinea, notes of free lines, drawings, "Beginn";
  - other hands: the text's majority hand is kept, and lines by other hands are `other_hand`;
  - zone ends: page jumps and missing text.
- **Build-time rule.** A text averaging more than 60 tokens per layout line has no usable line information (PHASE_821
  MANIFEST). It fails S5 manuscript_lines; *Drie sermones*, at 179 tokens per line, is the case.
- **S1 failures found at build** (layout evidence: line-length profile and split count):
  - *Redentiner Osterspiel* (Karlsruhe K 369) is an Easter play in rhymed verse, although ReN codes it genre P. Its
    1,034 lines hold 12.2 tokens per line and 0 marked splits, which fits verse pairs per line (line-unit layout).
  - *Brandenburger Osterspiel* is an Easter play in rhymed verse with 641 lines, 5.4 tokens per line and 0 splits:
    verse per line. Its header also says it was taken from an edition's diplomatic text without images, with the
    Latin abbreviations silently expanded, so it fails S5 abbreviations as well.
- **Known problem.** *Mandeville* (Berlin mgf 204) holds one `$Lateinische Passage$` placeholder: a Latin passage that
  was not transcribed. The PHASE_821 rule drops it silently. This is noted in its `s_notes`; the text is not selected.
- **Licence.** CC BY 4.0. The data stays out of git.

### 2.3 HSMS / OSTA (Castilian prose), `build822_hsms.py`
- **Source.** The `TEXT.<ABBR>.txt` files already downloaded by PHASE_821 (GitHub hispanicseminary/OSTA; Zenodo
  10.5281/zenodo.18931375), with `codices.tsv`. The manual (Mackenzie & Buelow) is PHASE_821's copy.
- **Candidates.** The 18 downloaded prose manuscripts dated 14th–15th c. by the codex record:
  - CZM (Zifar), TRY (Historia troyana), TAM (Tamorlán), LUC (Conde Lucanor);
  - CMN, ESP, FLO, LCA, MEN, MLS, TES, VIS, CIS, ARP, DTM, MAC;
  - RAM and SEC (Escorial Z-I-2, one codex, one hand cluster).
  - Verse codices and cancioneros are not candidates.
- **Layer.** As PHASE_821 CORPUS_SPEC 2.3:
  - semi-paleographic, line by line;
  - editorial insertions are dropped and editorial deletions kept;
  - scribal insertions are kept;
  - reconstructions and `[??]` make a token unreadable; `[???]` also sets an interior gap.
- **Split marking: complete.** Manual 3.214c and 3.221c: a line-final hyphen is always the transcriber's sign that a
  word is divided over the line boundary. It is added whether or not the scribe wrote one.
  - The build rejoins each such word; 95–100% of marked splits are rejoinable, the rest blocked by rubric lines,
    blanks or zone ends.
  - Lexical screen, all 18 texts: 0–5 unmarked per text, at most 0.0002 per line.
- **Abbreviations.** Each `<…>` expansion becomes one U+2058; superscript letters are kept.
- **Case.** Kept (3.211).
- **Fillers.** Not transcribed by the source (3.214b).
- **Units.** A line-initial calderón or initial opens a unit, as does the first line after a rubric or blank.
- **Exclusions.** Rubric, running head, catchword, quire mark, gloss, addenda and blank lines.
- **Known problems.**
  - Conde Lucanor ends each exemplum with a verse moral, kept as text lines (verse is not a §3 exclusion).
  - RAM has 265 unrejoinable splits, at rubric headings and column ends. Lines carrying them are mostly unit-last and
    dropped; the remainder is reported.
- **Word division.** "Where the scribe's intention is unclear, the transcriber decides word separation from the
  scribe's pattern" (3.221). This is the local fallback that the operative reading passes.
- **Licence.** CC BY-NC-SA 4.0. The data stays out of git.

### 2.4 LAEME: Dan Michel, *Ayenbite of Inwyt* (Middle English), `build822_laeme_mvn.py`
- **Source.** `ayenbitet.xml` (LAEME, Angus McIntosh Centre), from PHASE_821's `data_scout/laeme/`. It is the author's
  autograph of 1340 (BL Arundel 57), as a LAEME tagged sample with non-contiguous folio ranges; each range is a text
  zone.
- **Layer.** As PHASE_821 CORPUS_SPEC 2.8. LAEME `<w>` words are re-segmented to the manuscript word division:
  - `<space/>` splits a word;
  - `join=` merges words.
- **Split marking: complete by construction.**
  - Every word is a `<w>`, and every manuscript line break is an `<lb/>` (documentation: "lb line break in the
    original").
  - A divided word is therefore a `<w>` containing `<lb/>`, for example `huy<lb/>che` and `sa<lb/>bat`.
  - 485 marked splits: 481 rejoined, 4 not rejoinable. Lexical screen: 0.
  - Judgement J11: the completeness rests on the encoding's structure, not on an explicit sentence.
- **Abbreviations.**
  - Superscript and tilde signs are kept as combining characters.
  - An empty `<am/>` becomes U+2058.
  - `<ex>` is dropped.
- **Case.** Kept: "only capitalise where the manuscript has capitals or littorae notabiliores".
- **Punctuation.** Dan Michel's punctus, elevatus, virgule, colon and paraph are removed. A paraph at line start opens
  a unit.
- **Licence.** None stated; citation is requested.

### 2.5 MVN: De Heber-Serrurecodex (Gent, UB, 1374; Middle Dutch), `build822_laeme_mvn.py`
- **Source.** `hbsr.xml` (github.com/HuygensING/mvn-xml), from PHASE_821's `data_scout/mvn_huygens/`. The sign table
  is PHASE_821's `data/raw/mvn/charDecl.xml`.
- **Layer.** As PHASE_821 CORPUS_SPEC 2.6:
  - TEI diplomatic: `<abbr>`, `<orig>`, `<sic>` and `<add>` are kept;
  - `<expan>`, `<reg>`, `<corr>` and `<del>` are dropped;
  - sign shapes are mapped through charDecl.
- **Split marking: complete.** MVN guidelines 5.2.3 and 6.8.3:
  - a scribal hyphen is `<c type="shy">`;
  - a split the scribe did not mark is a word with no whitespace at `<lb/>` ("Uit het ontbreken van 'whitespace' …
    volgt hier dat 'li' en 'chame' hier een enkel woord vormen");
  - in hbsr the editor also supplies `<supplied><c type="shy"/></supplied>` where the scribe wrote none.
  - 1,398 marked splits: 1,393 rejoined, 5 not rejoinable. Lexical screen: 28, which is 0.0041 per line.
- **Case.** Kept: the guidelines prescribe imitating majuscule and minuscule forms.
- **Layout: verse written run-on.** These are rhymed couplets written continuously across the line, with verse ends
  mid-line, marked by punctuation that is removed here. This is judgement J1.
- **Licence.** CC BY-SA 4.0 (file header).

---

## 2.6 Result (from `results/build822_report.json`, counts only)
- **Candidates.** 120 were built: ReF 53, ReN 47, HSMS 18, LAEME 1, MVN 1.
  - 6 fail S1–S6:
    - F008 and the Redentiner Osterspiel fail S1;
    - the Brandenburger Osterspiel fails S1 and S5 abbreviations;
    - *Drie sermones* fails S5 manuscript lines;
    - Hamburger Schiffsrecht and the Lübeck Niederstadtbuch fail S6, with fewer than 1,500 analysable tokens.
  - 103 pass and are S alternates.
- **Split screen.** No candidate fails S3 or S4. The largest lexical rate is 0.0071 per line (F202).
- **decisive_S: 11 texts in 5 languages,** all 14th–15th c., all holding at least N = 1,800.

| # | text | language | date | analysable | lexical unmarked / line | P5 / thr | flag |
|---|---|---|---|---|---|---|---|
| 1 | mvn_hbsr (Heber-Serrure, Gent UB 1374; run-on verse, J1) | Middle Dutch | 2nd half 14th c. | 57,901 | 0.0041 | 0 / 8.00 | P5 < 8 |
| 2 | ref_F161 *Die 24 Alten* (Köln, HA, G.B. fol. 23) | German | 1483 | 14,493 | 0 | 0 / 5.37 | P5 < 8 |
| 3 | ref_F118 *Facetien* (Stuttgart, WLB, HB V 24a) | German | 1486 | 14,202 | 0.0003 | 0 / 5.26 | P5 < 8 |
| 4 | ref_F286 *Hedwigslegende* (Wrocław UB IV F 192) | German | 1451 | 5,595 | 0 | 0 / 2.07 | P5 < 8 |
| 5 | ren *Van Alexander* (Wolfenbüttel, Cod. Guelf. 1203 Helmst.) | Middle Low German | mid-15th c. | 5,479 | 0 | 0 / 2.03 | P5 < 8 |
| 6 | ren *Göttinger Liebesbriefe* (Göttingen StA) | Middle Low German | 1458 | 2,547 | 0 | 0 / 0.94 | P5 < 8 |
| 7 | ren *Niederdeutsche Apokalypse* Tf (Trier StB, fragment) | Middle Low German | c. 1400 | 2,499 | 0 | 0 / 0.93 | P5 < 8 |
| 8 | hsms_CIS Villena, *Arte cisoria* (Escorial f-IV-1) | Castilian | 1423–c. 1500 | 23,494 | 0 | 15 / 8.00 | repeating |
| 9 | hsms_SEC *Secreto de los secretos* (Escorial Z-I-2) | Castilian | 1376–1396 | 15,127 | 0 | 19 / 5.60 | repeating |
| 10 | hsms_RAM Heredia, *Libro de actoridades* (Escorial Z-I-2) | Castilian | 1376–1396 | 24,912 | 0.0001 | 30 / 8.00 | repeating |
| 11 | laeme_ayenbite (BL Arundel 57) | Middle English | 1340 | 29,260 | 0 | 117 / 8.00 | repeating |

- **Target** (at least 5 texts in at least 3 languages): **met.**
- **P5 < 8:** 7 texts in 3 languages (Middle Dutch 1, German 3, Middle Low German 3). No Castilian or Middle English
  candidate is below 8; the lowest Castilian ratio is CIS, at 15 / 8.
- **Without Heber-Serrure (J1):** 10 texts in 4 languages, target met; P5 < 8 drops to 6 texts in 2 languages.
- **Size-first ordering among P5 < 8 (J6, reported only):** the same languages and counts, with a different list.
  - German: F202, F308, F161.
  - Middle Low German: Gerson's *Monotessaron*, Boethius, *Brandan*.
- **Layout inspection.** The five size-first texts outside decisive_S (F202, F308, Monotessaron, Boethius, Brandan) have
  not been inspected by eye. F202 and F308 hold 0.0071 and 0.0005 lexical unmarked splits per line.

## 3. Judgement calls
1. **J1, run-on verse (Heber-Serrure).**
   - The text is verse, but it is written run-on: the page layout is that of prose, and verse ends fall mid-line.
   - It passes S1 on the reading that S1 concerns the page layout (run-on versus line-unit). PRE_REGISTRATION §2 also
     names it as an S source.
   - It is flagged (`s_judgement`), and the report gives S without it.
   - Under the strict reading ("prose" in content, not only in layout), S loses its only Middle Dutch text.
2. **J2, caps within S.**
   - S8 is applied within class S, because S is called as its own class with its own callability minimum.
   - Across the whole panel, German and Middle Low German would then hold 6 texts each: 3 in L/N and 3 in S.
   - The report lists the PHASE_821 counts per language.
3. **J3, split residue.**
   - S3 (lexical ≤ 0.01) is the completeness test. S4 (PHASE_821 residue ≤ 0.03) is applied as well.
   - Marked splits that cannot be rejoined are counted in S4 and not capped separately.
   - Lines with an unrejoined split are kept or dropped by the PHASE_821 retain rule, unchanged.
4. **J4, entry-structured prose** (letters, town books, registers) is admitted as run-on prose: the text runs on within
   entries, and entry starts are units that §3 drops.
5. **J5, layout inspection.**
   - S1 was judged from the corpus classification and the header notes for every candidate.
   - Texts that reached the selection were also inspected: the line-length profile and one sample page.
   - This removed F008 (list layout) and the two ReN Easter plays (verse, line-unit layout, from 0 splits and the
     line-length profile).
   - The failures are recorded in the build script (`REF_S1_FAIL`, `REN_S1_FAIL`), so the rule acts in the build.
   - S alternates below the selection were not inspected by eye.
6. **J6, selection ordering.**
   - The declared ordering puts the lowest P5/threshold first. Among P5 = 0 texts that favours the larger text, but it
     ranks a 2,500-token text with P5 = 0 above a 10,000-token text with P5 = 2 under a threshold of 3.7.
   - The size-first ordering among P5 < 8 texts is reported as a sensitivity only, with its list. It was not
     substituted after the counts were seen.
7. **J7, one witness per work.** Translations of one Latin work into different languages are different texts. An
   example is the *Historia destructionis Troiae* in Castilian (HSMS TRY) and German (ReF F046); neither is selected.
8. **J8, shared codex.** HSMS RAM and SEC are two works in one codex (Escorial Z-I-2, Heredia scriptorium), so one hand
   cluster. They are allowed under "at most 3 per hand cluster".
9. **J9, ReN genre.** ReN's genre P (Prosa) is trusted unless layout evidence contradicts it, as with the Easter plays.
10. **J10, candidate scope.**
    - ReF and ReN 14th–15th c. prose manuscripts, and the HSMS prose texts PHASE_821 had downloaded. No new download
      was made.
    - ReM (MHG prose) was not built: German is already capped by ReF texts with P5 = 0, so ReM could only add German
      alternates.
11. **J11, Ayenbite completeness.** It rests on LAEME's encoding (every word a `<w>`, every line break an `<lb/>`), not
    on an explicit sentence in the documentation.
12. **J12, small texts.** Two Middle Low German S texts are small: the Göttinger Liebesbriefe (2,547 analysable tokens)
    and the Niederdeutsche Apokalypse fragment (2,499). They are admitted, because they hold at least N (1,800). With windows of N tokens they are used almost whole, as PHASE_821's Teseida (1,862) was.

## 4. Not built, and why
- **BFM, *Queste del saint Graal* (Lyon BM P.A. 77; Old French).**
  - Splits are marked by `<lb/>` inside `<w>` (10,725 line breaks in the compact file), and the text is under an open
    licence (Etalab).
  - Not built, for three reasons:
    1. It needs a new parser for the BFM compact format: `((…))` expansions, `{{…}}` initials, entities from a DTD.
    2. Word division is the editors' lexical tokenisation, with `rend="aggl"` marking forms written together (483) and
       an elision mark (121). The reconstruction rule (the scope and direction of `aggl`) is in the BFM-Mss encoding
       manual, which is not in the package. So S5 word division cannot be checked from the documentation at hand.
    3. It is from the first half of the 13th c.
  - The files extracted to `data/raw/bfm/` were read only for this check.
- **Padeřov Bible (ÖNB Cod. 1175, 1432–35; Old Czech).**
  - Zenodo 7467034 (CC BY 4.0, 76 MB). Only the record metadata was read; nothing was downloaded.
  - The record describes "semi-diplomatic transcription rules set by PERO OCR and Směrnice … by Jiří Daňhelka" (edition
    guidelines). Word division is not documented as the manuscript's, and the completeness of the `¬` split marking
    is not documented.
  - It is ground truth made by nine participants on scattered ranges, and it is scripture.
- **ReM (Middle High German).** See J10.
- **MEG-C** needs a manual download. **Middle Welsh** needs permission, and its robots.txt disallows AI agents.
  **Menota** needs a human-mediated download.
- **Corpus Middelnederlands / Hattem C 5:** excluded (robots.txt; never fetched).
- **Herne, CATMuS/CREMMA/HTRomance French and Latin prose, Castilian HTR, CIHAM, Faithful Transcriptions:** splits are
  unmarked or only scribal, so S2 fails (PHASE_821 MANIFEST).
- **Post Scriptum:** word boundaries standardised, and out of period.
- **DocLing, C14NL, LAOS:** short charters needing pooling; DocLing's terms also restrict reuse.
- **papyri.info, CCMH Suprasliensis:** word division is editorial (scriptio continua).
