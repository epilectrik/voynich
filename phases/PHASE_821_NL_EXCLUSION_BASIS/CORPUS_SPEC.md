# PHASE_821 corpus specification (build v1, 2026-12-13)

**What this is.** The parsing specification for the natural-language (NL) texts of PRE_REGISTRATION §2, applying the
written-form rules (§1) and the line and unit rules (§3). Per source: the layer used; how abbreviations, case,
fillers, punctuation, numerals and line-end splits are handled; how the §3 unit rule maps onto the markup; which lines
are excluded and why; known problems; the licence.

**Where things are.**
- Build scripts: `scripts/build/build821_<source>.py`, run with `python -I`.
- Shared code: `scripts/build/common821.py`, which holds the schema, the written-form rules, the unit rule, the split
  rejoining and the ALTO/sourceDoc layout. The CorA reader is `scripts/build/cora821.py`.
- Report: `scripts/build/report821.py` writes `results/build821_report.{json,md}` and `results/build821_hashes.json`.
- Built texts: `data/built/<text_id>.json` (git-ignored).
- Downloads: `data/raw/<source>/` and `data_scout/<source>/` (git-ignored).

**Status.** Built and counted. No statistic conditioned on a token's line position was computed, except the split
screen, which reports counts only. No Voynich data was read except the slot patterns of `data/b_skeleton_slots.json`,
used for P5.

---

## 1. Common rules (all sources)

### 1.1 Schema
Each built text is one JSON object:

```
{"text_id", "title", "language", "class": "L" | "N" | null, "source", "layer", "case_kept": bool,
 "meta": {status, panel_no, alt_rank, work, hand_cluster, genre, genre_class, compilation, date, in_period, script,
          shelfmark, inclusion{5 bools}, case_policy, abbr_policy, notes},
 "build": {script, source_files, counts},
 "pages": [{"page", "continues": bool,
            "lines": [{"n", "tokens": [form | null], "filler_idx": [int],
                       "flags": {unit_first, unit_last, interrupted, unreadable_edge, interior_gap,
                                 excluded: null | reason, split_end: null | "rejoined" | "unrejoined",
                                 fragment_start}}]}]}
```

- **Order.** Tokens, lines and pages are in manuscript order.
- **Tokens.** `null` is an unreadable token. It counts toward L and is never scored.
- **`filler_idx`** (coordinator addition) lists the line fillers by token index. The fillers stay in `tokens`.
- **`case_kept`** (coordinator addition) records the per-source case decision below.
- **`page.continues`** is false when a page's text does not directly follow the previous page's. This happens on the
  first page, at a gap in a sampled page set, at a lost leaf, and at an excerpt start. A text zone ends there (§3).
- **Excluded lines** are kept in the file, never deleted, and carry a reason. Reasons come in two kinds:
  - **Boundary reasons** (`heading`, `rubric`, `blank`) also close the current unit and open the next.
  - **Aside reasons** (`margin`, `running_head`, `catchword`, `interlinear`, `label`, `other_hand`, `numbering`,
    `quire_mark`, `drop_capital`, `speaker`, `gloss`, `other_language`, `editorial`, `colophon`, `other_text`,
    `damaged`) are skipped. They are neither text nor a unit boundary.

### 1.2 Written forms (§1)
- **Layer.** The most diplomatic layer the source offers.
- **Abbreviations.** The sign's shape is kept where the source keeps it (MUFI characters, combining marks, CorA
  `utf`, TEI `<g>` mapped through the charDecl). Where the source marks an expansion but loses the sign's shape, one
  generic mark **U+2058** is placed where the expansion stood. This applies to HSMS `<…>`, ReN `{R_/L_/X_/A_…}`,
  Serrure `<ex>` and LAEME empty `<am/>`.
- **Case.** Kept where the source documents manuscript case; folded otherwise. Every Latin-script source here
  documents manuscript case, so all keep it. Hebrew, Syriac and Arabic have no case (`case_kept` false).
- **Numerals and fillers.** Both are kept as written forms. A filler with no written content gets U+2015.
- **Punctuation and editorial marks** are removed: every Unicode punctuation character (category P*), plus the
  source-specific editorial marks listed per source. `&` and the Tironian et (U+204A) are words, not punctuation, and
  are kept. Forms are NFC-normalised (canonical equivalence only).
- **Marked line-end splits** are rejoined onto the line where the word begins. The continuation is taken from the next
  text line of the same text zone; aside lines are skipped, and boundary lines and zone ends block. A split that cannot
  be rejoined is flagged `split_end = "unrejoined"`.

### 1.3 Units and line filters (§3)
- **Unit opening.** A unit opens at a text line that begins a visually marked block **as encoded**: a drop capital, a
  decorated or enlarged initial, a line-initial paraph, or the first text line after a heading, rubric or blank line.
- **Unit end.** A unit ends at the text line before the next opening, before a boundary line, or at the end of a text
  zone.
- **What does not count.** Metrical stanzas without an encoded visual opening are not units. Neither are per-line
  conventions (every verse-initial letter touched in red or written as a Lombard), guide marks for the rubricator, or
  mid-line paraphs and initials.
- **Retained lines** (computed in the report, not in the build): not excluded; L ≥ 5 tokens; not unit-first or
  unit-last; not interrupted; no unreadable or uncertain edge token; no interior gap of unknown length.
- **Analysable tokens** are the non-null tokens of retained lines.

### 1.4 Split screen and the raw split rate (report)
- **Residue (PRE_REGISTRATION §2).** Marked splits that could not be rejoined, plus unmarked splits detected by
  PHASE_820's lexical rule, plus lines the source marks as beginning with a fragment, all per text line. It must be
  ≤ 0.03.
  - The lexical rule: with l = last token of line i and f = first token of line i+1 (case-folded, at boundaries
    without a marked split), a boundary is flagged iff len(f) ≥ 2, f never occurs inside a line, and l+f occurs ≥ 2
    times inside lines.
- **Raw split rate (SCOPING §9 Q1, frozen into the pre-registration).** The same counts plus the marked splits that
  were rejoined, per text line. It must also be ≤ 0.03. This keeps the decisive panel to the no-split convention that
  R_NL attributes to B's writer.
  - The CorA build pointed out that the §2 wording (residue after rejoining) would, on its own, admit fully marked
    high-split texts. The report therefore applies both conditions. In the present panel the extra condition removes
    only the German alternate Landregister Sorau (raw 0.0315).
- **Fragment starts are structural only.** No heuristic count of line-initial "fragments" was made, because such a
  count would be a line-initial exclusivity statistic.

### 1.5 P5 (report)
The analysable stream is poured into B's line skeleton, using the first min(n, 21,610) certain slots. P5 counts the
within-line 5-token windows, with no blocker inside, whose sequence occurs ≥ 2 times. A text is phrase-repeating iff
P5 ≥ 8·min(n, 21,610)/21,610. This is `gen774.plaintext_p5` with `hr768.pour`.

---

## 2. Sources

### 2.1 ReF: Referenzkorpus Frühneuhochdeutsch v1.0.2 (CorA-XML), `build821_ref.py`
- **Texts.**
  - Decisive:
    - F069 (Wittenwiler, *Der Ring*, cgm 9300);
    - F002 (Runtingerbuch, Runtinger's entries only);
    - F024 (Märterbuch, Klosterneuburg Cod. 713).
  - German alternates, in order: F243 Erfurter Moralität, F219 Mondbuch, F281 Landregister Sorau, F092 Appenwiler
    chronicle, F262 Ältestes Stadtbuch Dresden.
  - Descriptive: F116 Iatromathematisches Hausbuch.
- **Source.** Zenodo 10.5281/zenodo.5793616, `ReF-v1.0.2.tar.gz`. The members are extracted to `data/raw/ref/`; the
  tarball, the members and the documentation are hashed.
- **Layer.** The diplomatic segment (`tok_dipl`) in its rendered form (`utf`).
  - One CorA token is one modern word form.
  - Segments of one token on the same line were written apart by the scribe (pre-editing `#`), so they are separate
    words.
  - `|`-separated parts inside one segment were written together, so they stay one word.
- **Abbreviations.** Sign shapes are kept as rendered: nasal stroke, r-hook, superscript letters, and the per-text
  signs `\&n`. No generic mark is needed.
- **Case.** Kept. ReF transcribes majuscules as in the manuscript, and takes the majuscule when in doubt (Dokumentation
  II.2.7).
  - F069: every line-initial letter is transcribed as a capital; the header says each carries a red stroke.
  - F024: every verse begins with a red-marked Lombard, which is not encoded.
- **Fillers.** None encoded.
- **Punctuation and editorial marks.** Removed: low and mid points, virgule, comma, `!`, `?`, alinea, `=`, the
  zero-width joiner of `_` ligatures, and editorial brackets.
- **Numerals.** Kept, including half-numerals.
- **Uncertain, unreadable and deleted text.**
  - `<x>` (hard to read) is uncertain.
  - `[x]` and `[[x]]` (letters from the edition or the editor) are reconstructed and marked uncertain.
  - A bracket of dots (unknown letters) makes the token null.
  - A wholly deleted segment `*[..*]` is dropped; a partly deleted one is kept and marked uncertain.
- **Splits.**
  - A token whose segments lie on different layout lines is joined onto the line where it begins. This covers
    `(=)`, a split the scribe did not mark, and `=`, a scribal hyphen.
  - `=|` (a superfluous scribal hyphen) is not a split.
  - Raw marked split rates: F002 0.021; F024 0.001; F069 0.
- **Units (§3).**
  - **Openers at line start:**
    - decorative initials `*{X*n}`;
    - majuscules or Lombards spanning several lines (`*(X*n)` / `*<X*n>`, n ≥ 2);
    - the alinea `*C` (none occur);
    - the line after a K-comment recording a blank line (AbsLZ, Leerzeile, rest of the page empty);
    - the line after "folgt … Bild";
    - a line with space left for an unexecuted initial.
  - **Not openers:** one-line Lombards, Versalien, and rubricated line-initial letters. These are per-line conventions
    in F069, F024 and F219.
  - Title and rub shifttag lines are heading and rubric boundaries.
  - **Zone ends:** excerpt starts, page-number jumps, gaps in line numbering, and comments saying that the following
    lines or the rest of the page are by another hand. A zone end inside a page becomes a page record `<page>~k` with
    `continues: false`.
- **Excluded lines.**
  - A line holding a title token is a heading; a line holding a rub token is a rubric (F281, F116).
  - F243: the rubricated Latin speaker names and stage directions (shifttag `lat`) are rubrics. Elsewhere Latin
    passages are kept.
  - F002: lines by another hand are `other_hand`; one line in cipher, taken from the edition, is `editorial`.
  - F262: marginal text that was inserted into the stream is `margin`.
  - Marginalia, catchwords and running heads are not in the ReF token stream.
- **Known problems.**
  - F069 has three gaps in line numbering, treated as zone ends (conservative).
  - F069 encodes no initials or headings, so it has almost no units.
  - F002 has 33 page jumps and 49 zone ends caused by another hand.
- **Licence.** CC BY-SA 4.0 (README, LICENSE and project page; the Zenodo field says CC BY 4.0, and ShareAlike is
  followed). The data stays out of git.

### 2.2 ReN: Referenzkorpus Mittelniederdeutsch/Niederrheinisch v1.1 (CorA-XML), `build821_ren.py`
- **Texts.**
  - Decisive: Hartebok (Hamburg SUB 102c), Spieghel der leyen (Münster G4 57), Veckinchusen letters (Tallinn Bh 81).
  - Middle Low German alternates, in order:
    - Valentin vnde Namelos (Stockholm Vu 73; one hand cluster with that codex's other ReN texts);
    - Livländische Sammlung (Berlin mgo 186);
    - Gandersheimer Reimchronik (Wolfenbüttel 503 Helmst.);
    - Meister Stephan's rhymed *Disticha Catonis* (Gdańsk PAN Ms. 2416). MANIFEST's "Schachbuch" is a different item:
      the ReN Schachbuch is the Lübeck print of 1499, which was not built.
- **Source.** Hamburg FDR doi 10.25592/uhhfdm.9195, `CorAXML_1.1.zip`. The members are extracted to `data/raw/ren/`.
- **Layer.** The diplomatic segment's transcription (`dipl/@trans`). ReN's `utf` expands abbreviations, so it is not
  used.
  - `#` (written apart) separates words; `§` (written together) joins them.
  - ReN is letter-faithful, not sign-faithful: s/z and r variants are not distinguished (Handbuch 10.2–10.3).
- **Abbreviations.**
  - `{R_x}`, `{L_x}`, `{X_x}` and `{A_x}` each become one U+2058 at the expansion's position; base letters stay.
  - `{E_x}` (an extension of a short form with no sign written) is editorial and dropped.
  - The sign's shape is not recoverable.
- **Case.** Kept: "Die Groß- und Kleinschreibung erfolgt entsprechend der Vorlage" (Handbuch 3).
- **Fillers.** `$Zeilenfüllmaterial$` becomes a filler token (U+2015, listed in `filler_idx`). Only Livländische
  Sammlung has any (6).
- **Punctuation and editorial marks.** Removed: `. , ? : / | || ( ) - =`, `¶`, and `$…$`.
- **Numerals.** Kept.
- **Struck text, notes and corrections.**
  - Struck text `ǂ…ǂ` and notes `*IN_ *LN_ *RN_ *ON_ *UN_` are dropped.
  - Interlinear and in-text corrections are kept.
  - Marginal corrections are dropped and the line is flagged interrupted.
  - Continuations written on the line above or below are kept, and both lines are flagged interrupted.
- **Uncertain and unreadable text.** `[x]` is uncertain; `[…]` is null; `$Lücke$` gives a null token plus
  `interior_gap`.
- **Splits.** Segments of one token on different lines (`#` at a line end, or a scribal `-`/`=`) are joined onto the
  starting line. Raw rates: Spieghel 0.020; Veckinchusen 0.008; Hartebok 0.0002.
- **Units (§3).**
  - ReN does not encode simple initials, Lombards or blank space (Handbuch 5, 9.3).
  - **Openers:**
    - a line-initial alinea, in the text or in the margin;
    - the line after a note of a free or empty line or leaf;
    - a drawing between lines;
    - "Beginn …";
    - Veckinchusen postscripts.
  - A mid-line drawing flags the line interrupted.
  - **Zone ends:** page jumps, missing leaves or text, and each letter of Veckinchusen. Its page ids are
    `B<letter>-<folio>`.
- **Excluded lines.**
  - Lines written wholly as in-text notes are headings (Gandersheim chapter headings, Livländische speaker lines).
  - Lines by a hand other than the text's majority hand are `other_hand`. Hartebok's Hand 2 is limited to its noted
    pages.
  - Veckinchusen:
    - address superscriptions are `label`;
    - letters 9–11, duplicate exemplars of letter 8, are `other_text`;
    - letter 26, a bond by another writer, is `other_hand`.
- **Known problems.**
  - Hartebok encodes almost no unit openers (2).
  - Meister Stephan's red Latin verses are not marked, so they cannot be excluded as rubrics.
- **Licence.** CC BY 4.0 (FDR record). The data stays out of git.

### 2.3 HSMS / OSTA (Old Spanish), `build821_hsms.py`
- **Texts.**
  - Decisive:
    - RIM (BNE MSS/4055, c. 1426–50);
    - ALX (BNE VITR/5/10, 14th c., Juan Lorenzo de Astorga);
    - BAE (BnF esp. 37, c. 1445–50).
  - Castilian alternates, in order:
    - *Libro de buen amor*, one work in three witnesses: BAS (Salamanca 2663), BAG (RAE 19), BAT (BNE VITR/6/1);
    - BER (RAE 4);
    - CID (BNE VITR/7/17);
    - APO (Escorial K-III-4).
  - All are manuscripts, none a print.
- **Source.**
  - `data_scout/hsms_osta/TEXT.<ABBR>.txt` (GitHub hispanicseminary/OSTA; Zenodo 10.5281/zenodo.18931375), with
    `codices.tsv` and `obras.tsv`.
  - Rules: Mackenzie & Buelow, *A Manual of Manuscript Transcription for the Dictionary of the Old Spanish Language*,
    in `data/raw/hsms/HSMS-manual.pdf`. Section numbers below refer to it.
- **Layer.** Semi-paleographic transcription, "line by line, respecting the layout".
  - One physical line of the file is one manuscript line.
  - Each `[fol. Nr]` folio side is a page. Column blocks are taken in transcription order (a before b).
  - The foliation is continuous in all nine files.
- **Abbreviations.** `< >` marks an editorial expansion, and the source loses the sign's shape, so each expansion
  becomes one U+2058 (`q<ue>` → `q⁘`). Superscript letters `<< >>` are written letters and are kept. Generic marks
  added: RIM 10,445; ALX 13,664; BAE 18,247.
- **Editorial interventions reverted to the written form.**
  - `[ ]` (an editorial insertion) is dropped, which restores the manuscript's spacing (3.221b).
  - `( )` (an editorial deletion of something written) is kept.
  - A scribal insertion `[^ ]` is kept; a scribal deletion `(^ )` is dropped.
  - An insertion by another hand `[^2# ]` is dropped; a deletion by another hand `(^2# )` is kept.
  - `[* ]` (a reconstruction) and `[??]` make the token null; `[???]` gives a null token plus `interior_gap`.
  - Supplied letters at a line's start or end give `unreadable_edge`.
- **Case.** Kept. §3.211 reproduces the manuscript's letter forms, capitals included.
- **Fillers.** None. The manual excludes them: "marks used for line filler … should not be transcribed" (3.214b).
  This is a source limitation; the rival's filler mechanism is absent here.
- **Punctuation.** Removed: `. : ; /. ./ ? /`, the calderón ¶, `%2`, `%3`, ≺ ≻ and ⇒.
- **Numerals.** Roman numerals are kept with their framing points removed (`.xij.` → `xij`). Arabic digits, `&` and
  ⅋ are kept. Language tags keep their content.
- **Splits.**
  - A line-final `-` is always the transcriber's split marker (3.214c, 3.221c), so marking is complete.
  - Rejoined: RIM 1, ALX 26, BAE 174, BAS 13. None were unrejoinable.
  - A `-` inside a token, marking a segment already brought back, is removed.
- **Units (§3).**
  - A text line opens a unit if it begins with a calderón (scribal, or editorial `[¶]`, which means space left for
    one) or an initial `{IN#.}`.
  - So does the first line after a rubric line, a `{BLNK.}` line, or a stand-alone `{MIN.}`/`{ILL.}`/`{DIAG.}`.
  - Mid-line calderones open nothing.
  - Stanzas that carry a calderón are units, because the calderón is a visual opening. In ALX (cuaderna vía) every
    stanza carries one, which halves the retained lines.
- **Excluded lines.**
  - Any line holding rubric text is a rubric; in BAE that covers the prose rubrics.
  - `{HD.}` → `running_head`; `{CW.}` → `catchword`; `{SG.}` → `quire_mark`; `{GL.}` → `gloss`; `{AD.}` →
    `other_text`; `{BLNK.}` → `blank`.
  - Inline glosses, addenda and remarks are removed.
- **Interrupted lines.** A line with `%2` or `%3` (a displaced line part) is flagged interrupted, with its partner. So
  is a line with an inline miniature. An inline `{BLNK.}` sets `interior_gap`.
- **Known problems.**
  - Prose inside verse codices is kept as text (BAE dedication, prologue and table; ALX *Testamento* and *Carta*;
    RIM's table of contents), because prose is not in the §3 exclusion list.
  - Where the scribe's intention is unclear, the transcriber decides word separation from the scribe's pattern
    (3.221).
  - Two source errors were repaired: a BAS unclosed `<`, and a BAG colon-form blank tag.
- **Licence.** CC BY-NC-SA 4.0.

### 2.4 Petrarchive (Vat. lat. 3195), `build821_petrarchive.py`
- **Source.** `data_scout/petrarchive/content/c*.xml`: 104 files from GitHub Petrarchive/The-Petrarchive. The test
  files `c026r_donna` and `c026r_test` are skipped. Documentation is in `data/raw/petrarchive/` (`encodingDesc.xml`,
  `glossary.xml`).
- **Layer and lines.** `<orig>` / `<abbr>` / `<sic>`. Dropped: `<reg>`, `<expan>`, `<corr>`, `<supplied>`, `<note>`.
  Lines are Petrarch's ruled 31-line canvas lines:
  - each `<lg type="dblvrs|trplvrs|single">` is one line (3,522 / 127 / 129);
  - each lone `<l>` is one line (394; sestine and some canzoni are written in columns, taken in column order);
  - one `<p>` gives 2 lines.
- **Pages.** 144 charta sides, with no discontinuity.
- **Erasures and placeholders.** `<del>` is dropped, including the erased first version of Rvf 121. 84 empty `<l sameAs>`
  placeholders in c069v–c070r are skipped.
- **Abbreviations.** Sign shapes are kept as encoded (combining macron and tilde, ꝑ, ⁊, ꝗ, ꝓ, ꝣ).
- **Case.** Kept. The orig layer keeps manuscript case; the reg layer regularises it.
- **Fillers.** None encoded.
- **Punctuation.** Removed: virgula, punctus, punctus elevatus, virgula suspensiva, punctus interrogativus, the MUFI
  punctuation block, and stray encoding characters. U+254E (the scribe's word-separating stroke) splits the token (16
  cases).
- **Corrections and margins.** `<add>` (Petrarch's corrections) is kept. Marginal `<add>` and in-line `<fw>` are
  dropped. Three marginal-note line elements are excluded as `margin`.
- **Splits.** None.
- **Units (§3).**
  - A line opens a unit if it begins with an encoded enlarged or rubricated initial, or a rubricated paragraph marker
    (531).
  - A pilcrow-shaped guide mark also opens one (6), as does the first line after a heading or a blank.
  - The glossary: "in addition to the rubricated initial of the first verse, the individual stanzas of sestine,
    canzoni and ballate are signaled by a red or a blue paragraph marker."
  - Small rubricator guide marks at sestet and stanza starts (231) are instructions, not executed openings, so they
    do not open units. Each sonnet is therefore one unit.
- **Excluded lines.**
  - The title `<head>` on c. 1r is a heading.
  - Each `<space>` (a blank canvas line) is `blank` (272), a boundary.
  - `<fw type="catch">` is `catchword` (5).
- **Hand cluster.** Malpaghini and Petrarch, one codex. Counted as a compilation (an author's anthology).
- **Licence.** CC BY 4.0 (site footer); the repository LICENSE is TEI Boilerplate's CC BY 3.0.

### 2.5 CATMuS-guideline ALTO ground truth: CREMMA, HTRomance, Gallicorpora (`build821_cremma.py`, `build821_htromance.py`, `build821_gallicorpora.py`)
**Texts.**

| Text | Status | Notes |
|---|---|---|
| CREMMA Medii Aevi: BnF lat. 6395, Seneca, *Medea* | decisive 16 | |
| HTRomance: BnF ita. 79, Dante | decisive 11 | |
| HTRomance: BnF ita. 583, Boccaccio, *Teseida* | decisive 12 | |
| HTRomance: BnF Arsenal 1046, Ovid, *Met.* I | decisive 17 | |
| HTRomance: BnF lat. 8001, Ovid, *Met.* XI | Latin alternate 1 | Can replace only Arsenal 1046 (same work) |
| cremma-medieval: UPenn Codex 909, Saint-Gelais | decisive 18 | Fails word division (below) |
| cremma-medieval: Bodmer 168, *Otinel* | decisive 20 | Fails word division (below) |
| cremma-medieval: Vatican Reg. lat. 1616, *Otinel* | descriptive | Second witness |
| Gallicorpora: BnF fr. 1376, *Erec et Enide* | decisive 19 | |

- **Sources.** Raw ALTO from GitHub at fixed commits:
  - HTR-United/cremma-medieval@bc4a105f;
  - HTR-United/CREMMA-Medieval-LAT@29252596;
  - HTRomance-Project/medieval-latin@fe25eb9f;
  - HTRomance-Project/medieval-italian@af3644de.
  - They were downloaded to `data/raw/<text>/`; the file list is `data/raw/alto_download_list.tsv` (135 files, about
    8 MB).
  - Gallicorpora: the assembled TEI `data_scout/gallicorpora/full_btv1b10549431k.xml`.
- **Layer.**
  - The raw page ALTO (`<page>.xml`), not the ChocoMufin copy (`<page>.chocomufin.xml`). The ChocoMufin copy merges
    u/v and i/j: lat. 6395 raw `Vnꝰ`, `regij`, `varia` versus ChocoMufin `Unꝰ`, `regii`, `uaria`.
  - For fr. 1376, the sourceDoc line text. Whether a normalisation was applied to it is not stated.
- **Abbreviations.** Kept unexpanded with their signs (MUFI, combining marks, PUA such as U+F1AC). No generic mark is
  needed. CATMuS: "Abbreviations MUST be reproduced and MUST NOT be expanded."
- **Case.** Kept. CATMuS: "Capital letters MUST be preserved" (catmus-guidelines.github.io, letters_numbers).
- **Fillers.** None encoded.
- **Punctuation.** Removed (category P*, which includes ¶, ⁋, ‸ and the editorial brackets). `&`, ⁊, ÷ (est), ł and ⁹
  are kept.
- **Numerals.** Kept; points framing Roman numerals are removed.
- **Brackets in lat. 8001.** `[[…]]` (deleted letters) is removed; single-bracket insertions are kept.
- **Splits.** A line-final `-`, `=`, `¬` or `⸗` after a letter is a marked split (CATMuS: "A hyphenation symbol MUST
  NOT be added if it is not present in the source"). None occur in these texts. The lexical screen finds none.
- **Reading order** (geometry only, never word identity):
  1. **Columns.** Each main-zone block is split where consecutive sorted left edges jump by more than half the median
     line width, because one block can hold two columns (Penn 909, f. 69v). Clusters whose median horizontal ranges
     overlap by more than half are then merged: stacked blocks, and an indented run beside a drop capital (fr. 1376,
     f. 197).
  2. **Small clusters** (≤ 5 lines and < 20% of the largest) join the column whose range holds their left edge:
     half-lines and insertions written to the right (lat. 6395). Outside every column they are `margin` (a book
     numeral, a note).
  3. **Lines** within a column are sorted top to bottom.
  4. **One manuscript line in several segments.** Segments on the same row (vertical offset < 0.35 of the median line
     spacing) that sit side by side are merged into one line and flagged `interrupted`, because there is a gap inside
     the line. Examples: lat. 6395 half-lines split between speakers, and text interrupted by a miniature.
     - If the left segment is a single letter, it is an untyped initial instead: the line opens a unit and the letter
       is joined to the next token.
  5. **Line ids.** Build-assigned: `<column letter><nn>` for text lines, `x<nn>` for asides. Asides follow the page's
     text lines.
- **Text zones.**
  - Pages continue only when the next page directly follows:
    - lat. 6395: three consecutive double-page spreads;
    - Arsenal 1046: Gallica views f5–f14;
    - ita. 79: f113–f117;
    - ita. 583: f85–f89;
    - lat. 8001: f106–f110;
    - Bodmer 168: 23 consecutive eScriptorium page ids, folios 211–222.
  - Penn 909 has three zones: 49r–53v, 63r–73r and 75r.
  - Reg. lat. 1616 has gaps in 093r–124v.
  - fr. 1376 runs f197–f205, then f207; f206 (f. 99v) was not transcribed.
- **Units (§3).**
  - A drop capital (DropCapitalLine, or a DropCapitalZone with or without a transcribed letter) opens the first line
    of the strongly indented run nearest the capital's box. "Strongly indented" means indent > half the capital's
    width. The rule was checked by eye against the drop capitals of Bodmer 168 (ff. 424 and 426), ita. 79, ita. 583
    and fr. 1376 (ff. 197–198), where the boxes are offset from their lines.
  - A HeadingLine in the main zone is a `rubric` boundary; a TitlePageZone line is a `heading` boundary.
  - A line-initial paraph opens a unit.
  - lat. 6395: each marginal speaker label opens with a paraph (`¶ Creon`, `⁋ Medea`). It is excluded as `speaker`
    and opens the main line on its row (the nearest within one line spacing).
  - Stanza-initial outdented capitals (ita. 583) are not typed as initials, so stanzas are not units. Where the
    transcriber separated an outdented initial letter by a space, the transcription is kept as written.
- **Excluded zones and lines.**

  | Zone or line type | Reason |
  |---|---|
  | MarginTextZone | `margin` (lat. 6395 speaker labels: `speaker`) |
  | RunningTitleZone | `running_head` |
  | NumberingZone | `numbering` |
  | QuireMarksZone | `catchword` |
  | StampZone | `other_text` |
  | DamageZone | `damaged` |
  | DropCapital lines | `drop_capital` |
  | InterlinearLine | `interlinear` |
  | GraphicZone | `label` |

  - A verse line filed inside a DropCapitalZone (Bodmer f. 438) is moved back to the main text.
  - lat. 6395: the act heading "Tertius Actus nutrix" is an untyped DefaultLine. A declared content rule excludes it
    as a heading (one line).
- **Otinel's detached initial letter (Bodmer 168; Reg. lat. 1616 descriptive).** The verse-initial letter stands apart
  in a letter column and is transcribed as a separate token (`d ũt`, `o re`). Per PRE_REGISTRATION §2 it is rejoined:
  a text line whose first token is a single letter (one base letter plus combining marks) is joined to its second
  token. That covered 1,860 of 1,908 lines in Bodmer 168. A one-letter word standing in the column (e.g. `a paris`)
  is fused too; this is a known error of the rule.
- **Word division (inclusion rule; flagged).**
  - The CATMuS guidelines: "Word segmentation MUST be transcribed as closely as possible to the source …; when unclear,
    … SHOULD follow modernized conventions."
  - The cremma-medieval dataset documentation, in both its README and its HTR-United `transcription-guidelines`: "The
    spaces in the dataset are not homogeneously represented, sometimes transcriptions reproduce the manuscript spacing
    while others use lexical spaces." It does not say which manuscripts are which. The Geste project README, for the
    Otinel transcriptions, says nothing on spacing.
  - So Penn 909, Bodmer 168 and Reg. lat. 1616 fail "word division not stated as editorial or unclear in the source
    documentation". Under the replacement rule no French alternate exists, and French keeps fr. 1376 only.
  - Bodmer's retained detached letters suggest manuscript spacing, but that is evidence from the data, not the
    documentation. The report's sensitivity table gives the panel under the other reading.
  - The HTRomance, CREMMA-LAT and Gallicorpora documentation makes no such statement, so those texts pass.
- **Hand-made status.** All are HTR ground truth transcribed or corrected by hand. lat. 6395's transcription is
  credited to the SCTA project, with corrections for abbreviations; fr. 1376 was transcribed by Noé Leroy.
- **Known problems.**
  - These are sampled page sets, so the texts are small: ita. 583 has 1,862 analysable tokens, ita. 79 2,190,
    lat. 6395 2,164 and Arsenal 1046 2,418.
  - Penn 909 has no encoded headings or initials, so its only units are zone ends.
  - One duplicate segment on Penn 909, f. 72r (`sy i`, over a full line) stays in as a short line.
  - Arsenal f. 7: a book numeral in the top margin sits on a line's row and flags that line interrupted.
- **Licences.** CC BY 4.0 for CREMMA, HTRomance and Gallicorpora (`availability n="cc-by"`).

### 2.6 MVN (Middeleeuwse Verzamelhandschriften uit de Nederlanden, Huygens ING), `build821_mvn.py`
- **Texts.** Decisive mvn_bs (Den Haag KB 75 H 57, panel 14) and mvn_vds (Brussel KBR II 116, panel 15).
  Descriptive mvn_serrure (KBR II 144, hand A, ff. 1r–113v, Dutch only) and mvn_hbsr (Gent UB 1374).
- **Source.** `github.com/HuygensING/mvn-xml` (bs.xml, vds.xml, serrure.xml, hbsr.xml); CC BY-SA 4.0 in every file
  header. The sign table `charDecl.xml` comes from xmlschema.huygens.knaw.nl and is stored in `data/raw/mvn/`.
- **Layer.** TEI diplomatic.
  - Kept: `<abbr>` in `<choice>`, `<orig>`, `<sic>`, `<add>`, `<damage>`, `<num>`, `<foreign>` and `<mentioned>`
    text.
  - Dropped:
    - `<expan>`, `<reg>`, `<corr>` and `<del>`;
    - editor notes and editor titles (`<head type="assigned">`);
    - `<c type="guide">` (letters for the rubricator);
    - `<supplied>` (in Serrure, ditto words the scribe did not write).
- **Abbreviations.**
  - Shapes are kept: `<g ref>` is mapped through `charDecl.xml` (standard, then MUFI, then Junicode). Three signs
    missing from the table are mapped from its notes: #ccurl → U+F198, #dtail → U+0256, #rrot → U+A75B.
  - Superscript letters become combining letters.
  - An `<ex>` outside `<choice>` becomes U+2058 (Serrure's whole system, 11,735 marks).
- **Case.** Kept. The guidelines prescribe imitating majuscule and minuscule forms (VDS §15.8). Roman numerals are
  minuscule by guideline.
  - VDS exception: the edition renders word-initial majuscule i as "I" at verse start and "j" mid-verse, a
    position-dependent editorial rendering. It is undone: every token-initial j becomes I (60 tokens).
- **Punctuation.** Removed, including hbsr's verse-end marks (11,010), ⸫ and ¶. Numerals are kept.
- **Fillers.** None marked.
- **Splits.** Rejoined onto the starting line:
  - `<c type="shy">` before `<lb/>` (scribal);
  - `<supplied><c type="shy"/></supplied>` (editor-supplied);
  - a plain-text hyphen at a line end (Serrure);
  - a word with no whitespace either side of `<lb/>` (none in bs or vds).
  - hbsr: 1,393 rejoined and 5 not rejoinable (669 scribal, 753 editor-supplied).
- **Units (§3).**
  - A line opens a unit if its first content is `<hi rend="capitalsizeN">` (an initial or lombard), a paraph (`¶`,
    `#para`, or the stand-in `//`), or a horizontal `<space>` (left for an initial).
  - So does the first line after a heading, rubric or blank.
  - Not openers: mid-line initials and paraphs (hbsr is run-on verse, with 274 mid-line initials), stanzas (`<lg>`),
    and VDS's rubricated verse-initial letters.
- **Excluded lines.**
  - `<head>` → `heading`; lines wholly in red → `rubric` (VDS: the 118 red Latin psalm verses of the Berijmde
    boetpsalmen); `<fw type="header">` → `running_head`; `<fw type="footer">` → `catchword`; `<closer>` →
    `colophon`; empty lines → `blank`.
  - Marginal `<note type="ms">` → `margin`; Serrure Latin, German and French lines → `other_language`; VDS later
    additions on 39v, iir and ir → `other_hand`.
- **Gaps.** A gap inside a word makes the token null. A free-standing gap gives a null token plus `interior_gap`.
  `<unclear>` is uncertain.
- **Page continuity.** False at the first page and at VDS 7r, where a leaf is lost.
- **Known problems.**
  - bs: the editor resolves ambiguous letter forms (a/o, n/u, s/t) from context.
  - VDS: paraphs mark every other line in its proverb texts, so units are one or two lines and §3 drops most of those
    lines. Retained fraction 0.58.
  - Serrure: word division "vaak onduidelijk", so it is descriptive.
  - hbsr: raw split rate about 0.21, so it is in the descriptive split class.

### 2.7 Vanden Stock (KBR II 116): resolution
Sources: the edition's introduction at vds.mvn.huygens.knaw.nl (robots.txt empty). Copies are in `data/raw/mvn_web/`.
- **Layout: verse, one verse per manuscript line. Class L (verified).**
  - Karakteristiek: "Behalve een stukje Vers-Lucidarius en een excerpt uit Seghelijn van Jherusalem bevat de codex
    vooral rijmspreuken en enkele korte verhalende versteksten." No text is described as prose.
  - The first text "grotendeels bestaat uit tweeregelige spreuken, waarin in het eerste vers een vraag wordt gesteld
    en in het tweede een antwoord" (https://vds.mvn.huygens.knaw.nl/inleiding/karakteristiek/).
  - 3.3 Opmaak: "De teksten in het handschrift-Vanden Stock zijn geschreven in één kolom." The scribe adds verses in
    the lower margin as extra lines, so that "een tweeregelige spreuk volledig op één bladzijde zou staan"
    (https://vds.mvn.huygens.knaw.nl/inleiding/3-beschrijving-van-het-handschrift/opmaak/).
  - 3.5 Decoratie: "Iedere eerste letter van een versregel is opgehoogd met een rood streepje of vlekje."
  - TEI check: 1,722 `<l>` against 1,731 `<lb/>`, and no `<l>` spans a line break. The 4 `<p>` are short Latin
    prayers.
  - The earlier summary's "prose" label is not supported.
- **Abbreviations: the low rate is the manuscript's, not the encoding's.** 6 Afkortingen: "In het
  handschrift-Vanden Stock komen weinig afkortingen voor. In de hele codex zijn er slechts enkele tientallen tildes te
  vinden" (https://vds.mvn.huygens.knaw.nl/inleiding/afkortingen/). Signs keep their shape.
- **Word division: ruled to pass; flagged.**
  - 5 Verantwoording §17: "Op meerdere plaatsen is het onduidelijk of de kopiist een woord aan elkaar wilde schrijven
    of dat hij een te kleine spatie open liet. Waar dit leidde tot vreemde samenstellingen is besloten om de woorden te
    scheiden" (https://vds.mvn.huygens.knaw.nl/inleiding/verantwoording-van-deze-editie/).
  - The ruling reads this as a local rule for ambiguous spaces. Every CATMuS-guideline source has the same kind of
    fallback. It is not a statement that word division is editorial or generally unclear; contrast Serrure ("vaak
    onduidelijk") and RASAM (segmentation by the transcribers).
  - Under the strict reading the decisive panel falls to 19 and the feasibility gate fails (report, sensitivity
    table). The judgement should be confirmed before the freeze.

### 2.8 LAEME (Linguistic Atlas of Early Middle English), `build821_laeme.py`
- **Texts.** laeme_havelok (Oxford, Bodl. Laud Misc 108, ff. 204r–219va, hand C, whole text; panel 13). Descriptive
  laeme_ayenbite (BL Arundel 57, autograph, LAEME tagged sample only).
- **Lines and pages.** `<locus>` opens a column; pages are folio sides; line ids are "col.n"; each `<lb/>` opens a
  line. A page continues unless the folio sequence jumps.
- **Written forms follow the manuscript's word division.** LAEME tokenises lexical words (`<w>`), so:
  - a `<space/>` inside a `<w>` gives two written forms (Havelok 563);
  - `join="right|left|both"` merges forms written together (Havelok 54);
  - `<m>` segmentation is ignored.
- **Abbreviations.** A superscript letter in `<am>` becomes a combining letter; a tilde or `<g rend>` gives that sign.
  An empty `<am/>` becomes U+2058 (Havelok 957). `<ex>` is dropped.
- **Case.** Kept. The transcriber states: "only capitalise where the manuscript has capitals or littorae notabiliores –
  mostly only at the beginnings of lines."
- **Punctuation.** `<pc>` is removed; Havelok has none.
- **Numerals.** Kept.
- **Fillers.** Not delimited.
- **Splits.** A `<w>` containing `<lb/>` is rejoined. Havelok has none; Ayenbite 481 rejoined and 4 not rejoinable.
- **Units (§3).** Openers: an initial note on the line ("Two-line blue initial … decorated with red"), a line-initial
  paraph, or the first line after a heading.
- **Excluded lines.**
  - `<head>` → `heading`.
  - Lines wholly in a non-English `<seg>` → `other_language`.
  - Other-hand additions → `other_hand`.
  - Marginal additions → `margin` (Havelok's three margin insertions).
- **Dropped.** `<del>` and `<seg type="conjectured">` (Havelok 44).
- **Known problems.** The Havelok transcriber follows Smithers' c/t emendations without marking them and resolves
  ambiguous minims by the expected spelling. Ayenbite's raw split rate is about 0.22 (descriptive).
- **Licence.** None stated; citation requested.

### 2.9 Digital Mishnah: Kaufmann A 50, `build821_mishnah.py`
- **Source and layer.**
  - `umd-mith/mishnah-data`, `S07326_kaufmann_A50.xml`, Preliminary Edition v0.9 (2013).
  - Transcribed by hand from images (Stoekl Ben Ezra, Lapin, Siegel).
  - Lines are the `<lb n>` of `<body>`; a page is a folio side; a line id is column letter + line number. The whole
    codex is transcribed (570 pages).
- **Abbreviations.** Not expanded (header). The sign is kept as transcribed: the stroke `'` and the `<am>` sign U+05F3.
  `<abbr>` is kept and `<expan>` dropped; gershayim are kept.
- **Case.** None.
- **Later hand.** The Tiberian pointing of the second hand (`<add rend="pointing">`, 459) and inline vowel and
  cantillation marks (U+0591–U+05C7, 92) are dropped.
- **Corrections.**
  - `<del>` content is kept (2,748): the first hand's letters stay visible, and most deletions are by `#h2`. An empty
    `<del>` (an erasure) adds nothing.
  - In-line additions are kept. Interlinear and marginal additions are dropped (2,610).
- **Fillers.** `<surplus reason="fill">` becomes a token listed in `filler_idx` (2,292), or U+2015 if empty. Two
  untagged runs of U+FB29 ornaments are also fillers.
- **Punctuation.** `<pc>`, `:` and `.` are removed.
- **Numerals.** Kept, including the scribe's ornamented mishnah numerals in `<label>`. The TEI describes their size,
  padding and ornamentation, so they are written forms, not editorial labels; the main session accepted this.
- **Editorial matter.** `<note>`, milestones, metamarks, editorial reference numbers and 11 Latin-letter tokens
  (modern quire numerals, an English note) are dropped.
- **Splits.** `_` at a token end (a bound particle joined to the next written word) at a line end is a marked split.
  Together with one `<lb break="no">`, 89 marked splits are all rejoined. An in-line `_` joins its two pieces.
- **Unreadable text.**
  - A word containing `<gap>`, `?` or U+05FA becomes null.
  - A free-standing `<gap>` gives a null token plus `interior_gap` (127).
  - `<unclear>` is uncertain.
- **Units (§3).**
  - A line holding only `<head>` is a `heading`; only `<trailer>` is a `rubric` (chapter and tractate trailers,
    counts, tables); an empty line is `blank`. All three are boundaries.
  - A text line that also holds heading or trailer material has it removed, is flagged interrupted (252), and the
    next text line opens a unit.
  - A line beginning with an ornamented mishnah numeral opens a unit (772).
  - Editorial `<div>`, `<ab>` and `<milestone>` boundaries are not units.
- **Known problems.**
  - The release is preliminary: "not all project tagging reflecting damage or scribal intervention has been
    implemented."
  - The stroke versus the `<am>` sign may reflect transcription phases, not sign shapes.
  - Out of period (11th–13th c.).
  - Other Mishnah witnesses were not built: the local `part_*.xml` files are truncated downloads.
- **Licence.** CC BY 4.0 inside `<availability status="restricted">`; the repository has no licence file. The
  conflict is recorded.

### 2.10 Syriac HTR Winter School: ÖNB Cod. Syr. 1 (decisive 22); St Mark's 36 (descriptive), `build821_syriac.py`
- **Source and layer.**
  - Zenodo 14714089 (`onb_syr1_page.zip`) and 18157525 (`smmj36_page.zip`), extracted to `data/raw/syriac/`.
  - The layer is PAGE XML line text. It is ground truth: participants corrected a Kraken pre-transcription by hand in
    Transkribus.
  - Cod. Syr. 1 contributes 140 folios, a sample with 13 gaps. A page continues only when its image is the next.
- **Letters.** As transcribed: syome and distinguishing dots are kept. Vowels and qushoyo/rukokho were never
  transcribed.
- **Abbreviations.** U+070F is kept as the sign's shape.
- **Case.** None.
- **Fillers.** No filler markup, so `filler_idx` is empty. 5 line-final anticipatory letters that work like fillers
  stay as written tokens.
- **Punctuation.** Removed: `.`, `:`, U+0700–U+070D, ZWNJ, ZWJ and BOM.
- **Numerals.** Kept.
- **Splits.** None marked; the lexical screen finds 2 (residue 0.0008).
- **Unreadable text.** Transkribus "unclear" makes the overlapping tokens uncertain (22).
- **Units and exclusions.**
  - MainZone is text.
  - MainZone-gold (gold display letters) is a `rubric` boundary (3 unit starts).
  - MarginTextZone → `margin`; NumberingZone and 10 modern folio-number lines → `numbering`.
  - Red lection rubrics, if any, are not distinguished in the markup.
- **Known problems.**
  - Each folio was corrected by one participant, with no second review documented.
  - Out of period (1545).
  - St Mark's 36 has short lines (retained fraction 0.05) and is descriptive.
- **Licence.** CC BY 4.0.

### 2.11 RASAM 1: BULAC MS.ARA.1977, 609, 417 (descriptive), `build821_rasam.py`
- **Source and layer.**
  - `calfa-co/rasam-dataset`, `page/rasam1` (in `data_scout/rasam/by_ms_<ms>/`).
  - The layer is PAGE XML line text, collaboratively proofread. These are sampled page sets.
- **Word division.** Word spaces are the transcribers' segmentation, so the texts fail the §2 word-division rule and
  are descriptive, as pre-registered.
- **Letters.** As transcribed.
- **Unreadable text.** `#` stands for an illegible character, so a token containing it is null.
- **Punctuation.** Punctuation and bidi controls are removed.
- **Numerals.** Kept.
- **Case and abbreviations.** No case; no abbreviation markup.
- **Exclusions.** Marginalia → `margin`; catchwords → `catchword`.
- **Units.** No headings or initials are typed, so only zone ends close units.
- **Licence.** Conflict: Apache-2.0 (LICENSE), MIT (Hugging Face card), CC BY (BnF slides).

---

## 3. Not built, and why
- **CATMuS Latin prose (descriptive).** Not built. The Hugging Face parquet shuffles lines within a shelfmark, so
  continuous text cannot be rebuilt from it. Rebuilding from the ~20 source repositories (CREMMA, HTRomance, HTRogène,
  DEEDS, ANR LIBER) is a separate job. These texts are descriptive only and high-split (MANIFEST d2).
- **Aberdeen Bestiary (descriptive).** Not built. Its split model is ambiguous (MANIFEST a). It sits outside the phase
  folder, and its licence is "research use".
- **Extra Mishnah witnesses (descriptive).** Not built: the local files are truncated downloads.
- **Currier A (descriptive).** Not built here, because it is Voynich data (outside this build's remit).
- **Menota, MEG-C (optional).** Not built: these need a download made by a person (MANIFEST Q7).
- **Middle Low German "Schachbuch".** Not built: the ReN item is a print (Lübeck 1499).
- **Corpus Middelnederlands.** Excluded (robots.txt); nothing was fetched.

## 4. Judgements to confirm before the freeze
1. **cremma-medieval word division** (Penn 909, Bodmer 168): fail, on the dataset's statement that spacing is lexical
   in some transcriptions. If reversed, the panel has 22 texts, with French 3.
2. **Vanden Stock word division:** pass, read as a local rule for ambiguous spaces. Under the strict reading the panel
   has 19 texts and the gate fails.
3. **Raw split rate (SCOPING Q1) applied in addition to the §2 residue.** In this panel it affects only the alternate
   F281.
4. **Kaufmann's ornamented mishnah numerals:** kept as numerals and treated as unit openers.
5. **Petrarchive rubricator guide marks:** not unit openers.
6. **HSMS prose kept as text inside verse codices:** prose is not a §3 exclusion.
7. **Otinel verse-initial letter rule** (pre-registered): it also fuses one-letter words standing in the letter
   column.
8. **Veckinchusen duplicate exemplars and letter 26:** excluded.
9. **Hartebok Hand 2:** limited to its noted pages.
10. **F069 line-number gaps:** treated as zone ends.
11. **Syriac (ÖNB Cod. Syr. 1) word division:** passes on documentary silence (spaces from a Kraken pre-transcription
    corrected by participants, in a connected script). Added at the confirmation pass (PRE_REGISTRATION v2.3 §2); class
    N and C4 depend on it.
