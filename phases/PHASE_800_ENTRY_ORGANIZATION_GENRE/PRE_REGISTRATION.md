# PHASE_800 — Which kind of book is each section organized like?

**Status:** v2 (2026-12-04): the Stage 1 design, with the second audit's required edits applied (U1–U4, N1–N13,
S1–S5). Stage 1 locks once the corpus files are final. Stage 2 is outlined, with the parts that must not depend on
Stage 1 fixed now. Its rule is completed in v3, after Stage 1 and before any Voynich feature is computed.
- v0 audit: NEEDS REDESIGN (R1–R16).
- v1 audit: STAGE 1 LOCKABLE AFTER REQUIRED EDITS.
- Corpus inventory: `results/corpus_inventory.md`. Corpus specification: `CORPUS_SPEC.md` (v2).
- Changes are listed at the end.

## Question
For each Voynich section with paragraph text, which kind of medieval book is its entry organization most like? Or is
it unlike all of them?

The phase asks what *kind* of book a section is organized like, not which text it matches. Source matching was not
specific (C2052). Organization means how entries open, how they end, how the vocabulary turns over at an entry break,
how private an entry's vocabulary is, and how entries relate to their neighbours. Every feature is defined against the
same tokens with the entry breaks moved, so it measures organization rather than composition.

**Stage 1 uses comparison books only.** It asks whether organization identifies genre in real books, across
languages, under several things a script might do to words. If it does not, the phase stops there. That outcome is
informative in itself: an "organizational fingerprint" could then not place the Voynich either.

## Partial unblinding (R11), declared
Several of the features have registered Voynich counterparts, so their Voynich directions are roughly known already:
- openings: line-1 enrichment and folio specificity (C747, C748, C870, C1079, C794);
- private vocabulary: folio-unique vocabulary (C531);
- neighbours: adjacent-folio sharing (C361, C1839);
- restart at the break: the paragraph drift and its reset (PHASE_799);
- the first paragraph differs (PHASE_799, C844).

The feature list was not chosen to fit these results. But the expected Voynich direction of each feature will be
written down before the lock (v3), with a note on whether those directions already imply a placement. If they do,
Stage 2 adds little beyond the registered rows, and the v3 record will say so.

## Comparison books

### Genres (assigned by subject, before any feature is computed)
Genre is assigned by the book's subject and stated purpose as a catalogue would describe it, never by its form.

| Genre | Subject | Works (one family = one work; see the inventory) |
|---|---|---|
| HERBAL | plants and simples and their virtues | Brunschwig 1500 part 2 (de); Puff 1501 (de); Hildegard, *Physica* I (la); Pseudo-Apuleius (la); *Livre des simples* (fro); Copland herbal (en); Turner (en) |
| RECIPE | preparations: medical, culinary, technical | Antidotarium Nicolai (la); *Liber de coquina* (la); Brunschwig 1512 book V (de); *Buch von guter Speise* (gmh); *Treasure of pore men* (en); *Forme of Cury* (enm); Henslow MSS (enm) |
| ASTRO | astrology, calendar, prognostication | *Compost of Ptholomeus* (en); Godfridus (en); *Kalender of Shepherdes*, astro part (en); Firmicus (la); Hyginus (la); *Repertorio* + *Lunario* (es); *Judizios* (es); *Libro de las cruzes* (es) |
| REGIMEN | health rules, diet, regimen; women's medicine | Boorde, *Dyetary* (en); Elyot (en); Paynell (en); Rösslin family (de / en / es, one family); Tacuinum + Herr (la / de, one family); *Sevillana medicina* (es); Carbón (es); Méndez (es) |
| TREATISE | discursive works on a craft or science | Rupescissa (la); Theophilus (la); Pseudo-Lull family (la); *Della pittura* (it) |
| RECORDS | dated records: minutes, diaries, annals | *Acta facultatis medicae* (la); Tichtel (la); *Annals of the Cakchiquels*, annal part (cak) |

- **Excluded from training, reported descriptively:** works whose subject straddles genres (Alfonso X *Lapidario*,
  *Secreta Alberti*, Aberdeen bestiary); Mesue and Codicillus (not usable); the Gaskell & Bowern Cruydeboeck and
  German herbal (too short).
- **NARRATIVE is dropped.** All the NT translations are one work (R2), so the genre cannot be stocked.
- **Stocking rule (N12):** a genre takes part only if, after cleaning, it has at least 3 families, each with at least
  20 entries at the primary level, and those families cover at least 2 languages. Translations inside one family do
  not count as a second language. Works that fail are listed and dropped, and a genre that fails is reported as
  missing.
  - RECORDS has a named fallback. If Tichtel or the Cakchiquel annals fall under 20 entries, and no added annal makes
    up the third family, RECORDS is missing.
- **Families** are fixed from catalogue facts in `CORPUS_SPEC.md`, before any feature (U4).
- **REGIMEN is a union** of regimen and women's medicine (N13). Each work records its sub-type. Women's medicine
  alone has 2 families (Rösslin, Carbón), so no statement may name it.
- **Bath treatises are not stocked** (none found in any language). Nothing in this phase can say "baths".

### Preparation (fixed before any feature is computed; written in `CORPUS_SPEC.md`)
- **Segmentation.** Each work is cut at its own entry markers, blind to feature values.
  - An entry is one topic item: a plant, a recipe, a sign, month or day, a regimen chapter, a dated term or day, or a
    treatise chapter.
  - Sub-entries are author- or printer-made paragraphs or rubric parts.
  - Each break is recorded as attested by the author or printer, or editorial (R4). Features using breaks are
    computed on all breaks and, as a sensitivity, on works whose breaks are attested.
- **Headings** are kept separately from the entry text, with their chapter numbers removed.
  - Primary analysis: the heading words are the entry's first tokens. A rubric is part of a written entry, and a
    Voynich paragraph has no separate title.
  - Sensitivity: headings removed.
- **Cleaning removes:**
  - front matter, indexes and tables;
  - footnotes, apparatus, running heads and page or folio markers;
  - editorial numbering;
  - bracketed editorial additions.

  It also repairs line-end hyphenation, long s, superscript letters and split drop caps. Original spelling is kept.
- **Tokenizer.** One central tokenizer for all works: lower case, letter runs (with language-specific letters, and
  Kaqchikel's 4 and 9 kept as letters). Numerals, Arabic and Roman, become one class token `<num>` (R15); the
  sensitivity drops them.
- **Two entry levels (U2).** Where a work has two levels, both are stored. The primary level is the finest whose
  breaks pass a 20-break check by eye (at least 18 of 20 true) and that gives at least 20 entries.
- **Edge residue (U3).** Each work's most frequent entry-initial and entry-final tokens are read by a person before
  the file is final.
- **Heading fields (U1).** Label words and ordinals ("Capitulo primero", "The .x. Chapytre", "CANON …") are stored in
  `heading_label`, and opening verses in `heading_verse`.
  - Primary analysis: the title words (`heading`) open the entry. Labels and verses are excluded.
  - Sensitivity 1: headings removed altogether.
  - Sensitivity 2: label words included.

## Encoding forms (comparison works only)
Each work is measured in each of these forms:
- **E0** plain.
- **E1** several spellings: every occurrence of a word type gets one of k spellings at random, with k uniform on
  {2, 3, 4} per type.
- **E2** sub-word units: each word type is cut deterministically, the same way at every occurrence, into chunks of
  2–4 letters, each chunk a token. The cut points come from a seeded hash of the type.
- **E3** E2, then E1 applied to the chunk types.
- **E4** marked openings (R12, N9).
  - Start from E3. Each entry starts a new line; lines hold 10 tokens each.
  - The first 8 tokens of each entry, and the first token of each line, are spelled with an opening variant of
    their type: a separate set per type, which then takes E1 variants of its own.
  - **Bias, stated in advance:** these marks sit on the true breaks, so E4 inflates the moved-break excess roughly in
    proportion to 8 divided by the entry size. Through entry size, that ties E4 to genre. E4 is a robustness form,
    not a reference for placement.
- **Seeds (N8):** E1, E3 and E4 are random. Each work's features are averaged over 5 seeded draws, and the seeds are
  recorded.

E4 models a script that spells openings by its own rules (Voynich gallows openers, articulated line starts; C841,
C843, C1417). E0–E3 cannot produce that kind of opening distinctiveness. A one-to-one letter cipher changes nothing
and is not a separate form.

## Units of analysis
- **Window:** 20 consecutive entries, at a step of 10. A work's (or unit's) feature vector is the mean over its
  windows. Works and units are the units of inference; windows are only an estimating device (R9).
- **Window length:** w = 8 tokens for the opening and ending measures. Entries shorter than 2w are left out of F1–F4
  but kept for F5–F7. F1's privacy reference set is all 20 entries of the window, including entries shorter than 2w
  (N3).
- **Null for the break features:** the moved-break null keeps the window's token stream, applies a random circular
  offset, and redraws the breaks from a random permutation of the window's entry sizes. M = 50 draws per window. A
  feature's value is the observed statistic minus the mean of the same statistic over those draws (R5).

## Features
1. **F1 OPEN-PRIV.** The share of private-type tokens in the first w tokens of each entry, minus the share in the rest
   of the entry. A type is private if it occurs in no other entry of the window. Moved-break excess.
2. **F2 OPEN-FORM.** 1 − normalized entropy of the entry-initial token types across the window's entries, minus the
   same at a random position inside each entry. Moved-break excess.
3. **F3 END-FORM.** As F2, for the entry-final token.
4. **F4 RESTART.** Jaccard overlap of type sets in the two w-token windows that meet at each entry's midpoint, minus
   the overlap in the two that meet at each entry break. Moved-break excess.
5. **F5 TOPICAL.** The share of an entry's tokens whose type is private to it. Moved-break excess.
6. **F6 NEIGHBOUR.** Mean Jaccard overlap of adjacent entries' type sets, minus the mean for entries 5 or more apart.
   Excess over a random permutation of entry order (M = 50).
7. **F7 SIZE.** The coefficient of variation of entry length in tokens. It is descriptive only and never enters the
   classifier (N7): it has no null, and the entry-level choices and page size set it.

F4 is by construction the paragraph-reset measure of PHASE_799, transferred to entries (R11).

**Admission** uses label-free criteria only, decided on comparison works before any classification (R8). Only
F1–F6 are candidates. A feature is admitted if:
- its split-half reliability is at least 0.5 (Spearman over works, E0). The halves are disjoint: windows built from
  the first half of a work's entries against windows from the second half (N3). Works with fewer than 40 entries give
  no estimate; they are left out of this criterion and kept in the analysis;
- the rank order of works is stable between E0 and each of E1–E4 (Spearman ≥ 0.7);
- its correlation with an already-admitted feature, in the order F1…F7, is below 0.8 in absolute value.

At most 6 features.

## Stage 1 — gates (comparison works only; the Voynich untouched)
- **Classifier (R14, N10):** nearest genre centroid.
  - Unit: a family-genre unit, i.e. the works of one family within one genre, averaged. A family that spans genres
    (brunschwig_thesaurus) gives one unit per genre.
  - A centroid is the mean of its genre's family-genre units.
  - Distance is diagonal Mahalanobis, using the pooled between-unit SD within genres.
  - Features are z-scored within each form (R7), and every fold computes its scaling without the held-out family.
- **Validation:** leave one family out. All units of the held-out family are removed from training.
- **Accuracy:** balanced accuracy over family-genre units (each counted once), and per-genre recall with Wilson
  intervals (R9).
- **Chance-corrected comparisons (N5):** genre and language accuracies are compared as balanced accuracy minus
  chance.

| Gate | Requirement | If it fails |
|---|---|---|
| G1 genre | balanced accuracy ≥ 0.50 (chance 1/k for the k stocked genres), in each of E0–E4. Null (N4): genre labels permuted across family-genre units *within language strata* (en+enm, de+gmh, fr+fro, la, es, …; a stratum with one unit keeps its label). 1,000 permutations, the full pipeline rerun each time; p < 0.01 | STOP |
| G2 English | English (en+enm) alone. Each genre needs at least 2 families to enter; at least 3 genres must enter. Leave-one-family-out balanced accuracy above its own label-permutation null, p < 0.05, in E0 and E3 | STOP |
| G2b Latin (N11) | the same test within Latin, where at least 3 genres have at least 2 families each. Latin has at most 2 families in most genres, and its ASTRO is classical | reported only. A failure is stated in the Stage 2 record; it does not stop the phase. Decided now, before any result |
| G3 language control | the same features predicting language (leave one family out), compared with genre as balanced accuracy minus chance | reported. If language beats genre, the Stage 2 record says the features carry language |
| G4 transfer | E0 centroids classify held-out units in E1–E4, balanced accuracy ≥ 0.40 | STOP |
| G5 composition (N1) | (a) a covariate classifier on composition alone, per window: log median entry size, type–token ratio, hapax share and mean word length; its accuracy is reported. (b) G1 rerun with each admitted feature residualized, within form and fold, on log median entry size and type–token ratio | (b) must pass G1's bars. If it does not, the record says the features carry composition, and the phase STOPS |
| G6 attested breaks (N6) | G1 rerun on works whose breaks are attested (author or printer) | if it falls below G1's bars, the record says the result depends on editorial breaks, and the genres that lose recall (< 0.5) are dropped from Stage 2 |

**Entry size (N2).** Each admitted feature's correlation with log median entry size is reported over units. A
size-matched sensitivity is reported for each Voynich unit size L (31, 52, 83, 107 tokens; only the unit sizes are
used):
- F5 computed on each entry's first L tokens;
- F1–F4 computed on entries of at most 4L.

**What passing certifies:** separation of these works by organization, not of the genres in general (R9). With
about 3–8 works per genre, per-genre recall intervals are wide. Stage 2 uses a genre only if its own recall in G1 is
at least 0.5 in every form.

## Stage 2 — placement (outline; the rule is completed in v3, before any Voynich feature is computed)
**Fixed now, independent of Stage 1:**

**Voynich units.** H track, P-text only, numeric line order, paragraphs as in PHASE_799. Paragraphs for Currier A
herbal pages are defined the same way, by par_initial; the A-H paragraph and P-text filtering are pre-registered here.
ZL is reported as a sensitivity.

| Unit | Entry (primary) | Entries | Candidate genres (by illustration type, not by text) |
|---|---|---|---|
| A-H (Currier A herbal) | folio | 95 | HERBAL, RECIPE, REGIMEN |
| B-H (Currier B herbal) | folio | 32 | HERBAL, RECIPE, REGIMEN |
| B-S (stars) | paragraph | 289 | RECIPE, ASTRO, REGIMEN |
| B-Bio (figures in pools) | paragraph | 115 | REGIMEN, ASTRO, RECIPE |

- The other level is reported descriptively.
- B-C and B-T are too small and are reported descriptively only.
- Classification runs over all stocked genres. SITS WITH is issued only for a candidate genre. A nearest
  non-candidate genre is reported as such.

**Organization present (S1).** For each unit, its excess features are compared with their distribution over 1,000
shuffles of tokens within the unit (entry sizes kept). A unit whose excess features are inside that distribution gets
no placement. This replaces the earlier N1 check, which was vacuous: after a shuffle the excess is about 0 by
construction.

**Negative controls (R13):**
- **N2:** the PHASE_779 minimal device, B units only. It builds in page stocks and the paragraph-first line stock, so
  it shows what the built-in stocks alone produce. A-H has no generator.
- **N2b:** Naibbe encryptions of comparison works. These keep their plaintext's organization, so they test E-form
  robustness on a real cipher, not a generator.
- **No feature is computed on N1 or N2 before the lock.**

**Voynich sensitivities (R12, S4).** For every unit, A-H included, the analysis is rerun without each paragraph's
first line, and again with line-edge tokens removed. A placement must hold in both.

**Size (S2, S3).**
- Calibration runs at the unit's size: held-out comparison units are cut to the unit's entry count.
- A candidate genre counts for a unit only if at least 2 of its families have a median entry size within 0.5–2× of
  the unit's median. Otherwise the placement is labelled EXTRAPOLATED.

**Restricted choice (S5).** False placement is calibrated under the same choice restricted to the unit's candidate
genres.

**To be fixed in v3, from Stage 1 results on comparison works only:**
- the placement rule's distance and margin cut-offs;
- their calibration on held-out families, as a work-level bootstrap. Sensitivity is SITS WITH the work's own genre;
  false placement is SITS WITH a wrong one. Calibration also uses N3 and E4 versions, and treats an unknown encoding
  by placing each held-out work in a random form against the centroids of every form;
- false placement ≤ 0.0125 per unit;
- the expected outcome;
- the expected Voynich direction of each feature (R11).

**Forbidden statements (R16):**
- "Section X is a herbal" (or any other genre). The allowed form is "built like G among the tested genres".
- Any statement about word meaning, and any reading of a placement as a decipherment.
- Reading differences between units as genre differences. Unit contrasts bundle Currier language and hand (C2109).
- Treating UNRESOLVED or OUTSIDE as evidence against any genre, or OUTSIDE as evidence of meaninglessness.
- An herbal placement for the herbal units is the fit the drawings already suggest, so framework-as-null applies.
  Each feature's contribution is reported. If F1 or F5 carries the placement alone, the record says that a glossary
  or the page-stock device could do the same.
- Any registry claim tying a section to a genre is echo-class and needs the human's sign-off.

## Changes from v1 (second audit)
- **U1:** heading_label and heading_verse are kept separately; headings carry title words only.
- **U2:** both entry levels stored; primary-level rule with a 20-break check.
- **U3:** edge-residue check read by a person.
- **U4:** families fixed from catalogue facts.
- **N1:** G5 rebuilt as a composition check.
- **N2:** size correlations and size-matched sensitivities.
- **N3:** disjoint split halves; F1's privacy reference set defined.
- **N4:** G1's permutation null within language strata.
- **N5:** chance-corrected comparisons.
- **N6:** an attested-break gate with a consequence.
- **N7:** F7 descriptive only.
- **N8:** 5 seeds for the random forms.
- **N9:** E4 defined, with its bias stated.
- **N10:** family-genre units.
- **N11:** English gate is a STOP; the Latin gate is reported only, decided before results.
- **N12:** stocking counts distinct families; RECORDS fallback named.
- **N13:** REGIMEN sub-types recorded; no statement may name women's medicine.
- **S1–S5:** the organization-present test, calibration at unit size, the extrapolation rule, A-H sensitivities and
  restricted-choice calibration.

## Changes from v0
- **R1:** candidate genres per unit on non-text grounds; stocking rule per genre.
- **R2:** families held out together.
- **R3:** within-language gate and a language control.
- **R4:** attested vs editorial breaks; headings decided.
- **R5:** every break feature is an excess over moved breaks.
- **R6:** a common 20-entry window and fixed absolute token windows.
- **R7:** z-scoring across works within forms; the E4 form; a transfer gate.
- **R8:** label-free feature admission and a label-permutation null through the pipeline.
- **R9:** works as the unit of inference.
- **R10:** placement calibration deferred to v2, before Voynich features.
- **R11:** partial unblinding declared.
- **R12:** the E4 form and the Voynich sensitivities.
- **R13:** each N2 control's role stated per unit.
- **R14:** diagonal Mahalanobis; correlated features handled by admission.
- **R15:** numerals mapped to `<num>`.
- **R16:** forbidden statements extended.
- **Other:** NARRATIVE dropped; the B-Bio entry is the paragraph.
