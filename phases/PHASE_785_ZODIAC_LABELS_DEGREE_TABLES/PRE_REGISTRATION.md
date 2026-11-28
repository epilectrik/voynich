# PHASE_785 — Zodiac figure labels against medieval per-degree tables

**Status: v2, LOCKED at the git tag `phase785-lock`.** After the lean-expert design audit (LOCKABLE AFTER EDITS; 12
required edits, all applied; listed at the end) and the full calibration. No label has been compared with any table.

## Why
The zodiac pages carry about 30 labelled figures per sign (298 slots on 10 signs; Capricorn and Aquarius are
missing). Medieval astrology assigns every degree of every sign to categories: masculine or feminine; light, dark,
smoky or void; a term lord; a face lord; a planet by the monomoiria rule. If the figures stand for degrees and a
label says something about its degree, labels of degrees in the same category should be more alike than labels of
degrees in different categories. The categories are fixed by sources outside the manuscript. A positive result
would tie the label set, through spelling similarity pooled over pairs, to an external partition of the degrees
under one reading order. It would not say which labels carry the relation or what they say.

PHASE_773 tried the figures' drawn attributes against the same tables and stopped at design, because the attributes
vary by page and not by figure. The labels do vary by figure. PHASE_772 (C2090) showed they are not one 30-form set
repeated per sign; it did not test category structure.

## Blinding record
- The tables (`phases/PHASE_773_ZODIAC_DEGREE_TABLES/data/degree_tables.json`) were collected for PHASE_773 by an
  agent kept away from all Voynich data. Their per-degree contents have not been read by the designer. The companion
  `SOURCES.md` has been read; it describes sources and variants and quotes some degree lists (pitted, azemena,
  fortune, a few run boundaries).
- The designer has not read the zodiac label forms in this session. Earlier sessions computed label statistics
  (PHASE_772: recurrence across signs, within-sign duplicate share, adjacency) and their results are known; no
  statistic relating labels to degree categories has been computed in any session.
- The library was smoke-tested and code-checked on synthetic labels only (`scripts/audit/smoke785.py`,
  `cal785.py --quick`). Those runs read slot positions, readability flags and the tables through the code; the
  designer saw table shapes and category counts only.
- The design audit (lean-expert) worked on synthetic labels. Its `audit_code.py` read the real forms once, for a
  yes/no check that two loaders return the same labels; nothing was printed or scored. Its `audit_tables.txt`
  holds table structure only (runs per row, identical rows), no per-degree values.

## Data
- **Labels:** ZL (`data/transcriptions/reference/ZL_official.txt`), label loci (`L`) with a clock mark on the twelve
  zodiac pages: 298 slots, 290 readable (lower-case EVA only after cleaning; a rare-glyph code makes a label
  unreadable). Unreadable labels keep their slot and are left out of the comparison. Multi-word labels are joined.
  - Slots per sign: 30, except Pisces 29 (its last label locus on f70v2 has no clock mark and is excluded) and
    Gemini 29.
  - Unreadable slots: Pisces 1, Cancer 2, Leo 1, Libra 3, Sagittarius 1.
- **Rings:** ring 0 is the short top-row arc that precedes the first ring text on three pages; rings 1–3 are the
  bands counted from the outside, in ZL's order.
- **Tables** (primary source fixed here, before the tables are opened):

| Name | Table | Source | Categories |
|---|---|---|---|
| masc_fem | masculine / feminine degrees | Alcabitius, Venice 1485 | 2 |
| light_dark | light / dark / smoky / void | Alcabitius, Venice 1485 | 4 |
| terms | Egyptian terms | Alcabitius, Venice 1485 (= Tetrabiblos I.20 = Leopold) | 5 planets |
| faces | faces (decans) | Alcabitius, Venice 1485 | 7 planets |
| monomoiria | one planet per degree | Paulus Alexandrinus, rule as stated in the text | 7 planets |

  Alcabitius 1485 is the baseline named in `SOURCES.md` (the 1521 printing reproduces it). Pitted, azemena and
  fortune degrees are sparse (a few degrees per sign, some signs empty) and are descriptive only.

## From slots to degrees: the 16 reading conventions
The order in which the figures of a sign would count degrees is unknown. Sixteen conventions are tried, the same one
for all signs in any single evaluation:
- **band order:** outer band first (ZL's order, the top-row arc first) or inner band first;
- **direction:** clockwise (ZL's written order within a ring) or counter-clockwise from the same first figure;
- **ring start:** the ring's first label as written in ZL, or the first label after the clock marks wrap past 12:00
  in written order (rings 1–3 only);
- **page order** for Aries and Taurus (two pages of 15): manuscript order or swapped.

The first figure of the sequence is degree 1. A sign with 29 labelled figures uses degrees 1–29.

Not covered: any other start within a ring, a boustrophedon order, signs read with different conventions, and
figure-to-degree maps that skip or double degrees.

## Statistic
- **Similarity** of two labels: 1 − (edit distance ÷ the longer length), counted in glyph units after the N1
  normalisation of PHASE_772 (runs of e and of i collapsed; ch, sh, benched gallows and i-groups are single units).
- **Centring:** every one-sign and two-sign block of the similarity matrix is centred on its own mean, so neither a
  sign's overall homogeneity nor the overall likeness of two signs can move D. (Audit edit 1: some signs have
  identical rows — three pairs in faces, four in monomoiria — so without centring, signs that are simply alike as
  wholes would favour the real pairing with no degree-level content.)
- **D** for a table, a convention and a pair type: the mean similarity of label pairs whose degrees share a category
  minus the mean similarity of pairs whose degrees do not.
  - **within:** pairs inside one sign;
  - **cross:** pairs from two different signs.
- **Eight tests:** within and cross for masc_fem, light_dark and terms; cross only for faces and monomoiria. The
  faces and the monomoiria rule divide the 30 degrees the same way in every sign, so their within-sign statistic
  cannot respond to the null below. Exchanges between identical rows change nothing.
- One-sided: only D above the null counts.

## What the null is
**The table rows are exchanged between the ten signs** (5,000 random permutations; labels, slots and conventions
stay fixed). The question each permutation answers: do the labels of a sign fit that sign's own row better than
another sign's row?
- This keeps everything on the label side intact: the within-sign palette (PHASE_772's W), drift along the ring,
  page effects on the two-page signs, label length, and any pattern tied to position within a sign.
- It keeps the run structure of the tables, because whole rows move.
- It tests one thing only: the pairing of a sign's labels with that sign's row.
- It would be exact only if the label process treated the ten signs alike. The signs differ in ring sizes, page
  split, 29 or 30 slots and readability, so a layout-tied pattern on the label side could in principle favour or
  disfavour the real pairing. The structured null cells of the calibration measure that departure; the audit's
  own layout nulls gave 9 calls in 1,920 at 0.01 (0.47%) on the uncentred statistic.

**Omnibus.** For every permutation, every test and every convention, D is standardised by its mean and standard
deviation over all rows (the permutations and the real pairing). A test's statistic is the largest standardised D over the 16 conventions; its p is
its rank among the permutations. The omnibus statistic is the smallest of the eight p-values, and the omnibus p is
its rank among the same permutations (each permutation's own smallest p is computed the same way). The maximisation
over conventions and the choice among eight tests are therefore inside the null.

## Verdicts
| Verdict | Rule |
|---|---|
| **DEGREE-TABLE CORRESPONDENCE** | omnibus p < 0.01, and with each sign left out in turn the omnibus p (recomputed on the nine remaining signs, 5,000 permutations each) stays below 0.05 |
| **NOT RESOLVED (leave-one-sign-out)** | omnibus p < 0.01 but some leave-one-sign-out p is 0.05 or more |
| **NOT DETECTED (bounded)** | omnibus p ≥ 0.01 |

One confirmatory test, α = 0.01. The eight per-test p-values, the best convention of each and the D values are
reported as description; none is a result on its own, and the per-test p-values are not individually protected
(under the audit's ring-length null one of them fell below 0.05 in 17% of replicates while the omnibus held). The
run is not repeated with more permutations (Monte Carlo SE at p = 0.01 is about 0.0014).

## Interpretation fixed in advance
- **DEGREE-TABLE CORRESPONDENCE** says: the labels of a sign fit that sign's row of some table better than other
  signs' rows, under one of the 16 conventions, beyond what exchanging rows gives. The table and convention with the
  smallest p are the candidates; they are descriptive. A further test on the named table and convention would use
  the same 290 labels, so it could characterise the relation but not confirm it; confirmation needs evidence outside
  these labels. It is an external-anchor candidate and goes to the user before any registry change.
- **NOT DETECTED (bounded)** is bounded by the calibration: for each table and each coding model below, the smallest
  share φ on the grid at which the verdict DEGREE-TABLE CORRESPONDENCE is reached in at least 55 of 60 planted
  cases (Wilson lower bound 0.82) at that φ and every larger one. The bound is conditional: it holds for a code of
  one of the planted kinds, read under one of the 16 conventions (the plant's convention is drawn from the same 16).
  λ = 1 is calibrated for the name models only. A cell that never reaches 55 of 60 carries no bound. Each cell is
  reported with its count.
- NOT DETECTED does not exclude: codes weaker than the bound; reading orders outside the 16; other tables or other
  versions of these tables; a code carried by something the similarity measure does not see (a two-word structure,
  a property of the drawing); labels that name the figures without reference to degree categories.

## Calibration (before the lock; synthetic labels only)
`scripts/cal785.py`, seed 7851, at the run's settings (5,000 permutations, guard included).
- **Vocabulary:** Currier A paragraph words of 4–8 glyph units (PHASE_772's base pool). No label is used. From the
  real pages the calibration takes slot positions and which slots are readable. (The first draft used the zodiac
  ring text; the audit measured its cross-sign recurrence at about twice the real labels' — R 0.51 against C2090's
  0.23 — so the less repetitive pool was chosen, a priori and without tuning.) Each cell reports its mean R.
  A zodiac-wide two-name code gives R of at least φ by itself, so name cells whose R is far above 0.23 describe
  codes that C2090 already excludes; their bounds add nothing beyond it.
- **Null cells** (400 replicates each):
  - code checks, near-exchangeable by construction: pool draws; a per-sign palette (8 base forms per sign, noisy
    copies); drift (each sign is consecutive words of one Currier B page);
  - stress cells, tied to layout or to sign groups: a palette per page; a palette per group of signs with the same
    domicile lord (the groups that share identical faces or monomoiria rows); one form per written position shared
    by all signs; half position forms and half sign palette.
  - Requirement: omnibus p < 0.01 in at most 8 of 400 replicates in each cell (under a true 1% rate, 9 or more has
    probability 0.021). A cell above that is re-examined, not re-drawn.
- **Planted cells** (60 replicates each), one table at a time under a convention drawn at random from the 16:
  - **name:** each category has two names used zodiac-wide; a share φ of labels are copies of a name of their
    degree's category, with Poisson(λ) spelling edits (the PHASE_772 edit model);
  - **signname:** the same, with names specific to each sign (masc_fem, light_dark, terms only);
  - **ending:** a share φ of labels have their last glyph unit set by the category.
  - φ ∈ {0.1, 0.25, 0.5, 1.0} (ending: 0.25, 0.5, 1.0); λ ∈ {0, 1}.
- The calibration table and the bounds are written into this file before the lock.

### Calibration results (seed 7851; `results/cal785.json`, `results/cal785_log.txt`)
**Null cells: all pass** (the bar is at most 8 of 400).

| Null cell | Replicates | Omnibus p < 0.01 | of which CORRESPONDENCE | Mean R |
|---|---|---|---|---|
| null | 400 | 4 | 1 | 0.29 |
| palette | 400 | 3 | 0 | 0.03 |
| drift | 400 | 2 | 1 | 0.45 |
| page_palette | 400 | 4 | 0 | 0.03 |
| ruler_palette | 400 | 3 | 1 | 0.56 |
| position | 400 | 2 | 1 | 0.79 |
| position_palette | 400 | 4 | 1 | 0.38 |
| **pooled** | 2800 | 22 (0.79%) | | |

**Planted cells: DEGREE-TABLE CORRESPONDENCE verdicts of 60 (mean R in brackets).**

| Table | Model | λ | φ = 0.1 | φ = 0.25 | φ = 0.5 | φ = 1.0 | Bound (≥ 55 of 60) |
|---|---|---|---|---|---|---|---|
| masc_fem | name | 0 | 3 (0.34) | 50 (0.43) | 60 (0.59) | 60 (1.00) | φ = 0.5 |
| masc_fem | name | 1 | 0 (0.32) | 46 (0.39) | 60 (0.54) | 60 (0.94) | φ = 0.5 |
| masc_fem | signname | 0 | 0 (0.25) | 12 (0.20) | 60 (0.13) | 60 (0.00) | φ = 0.5 |
| masc_fem | signname | 1 | 0 (0.26) | 7 (0.20) | 60 (0.12) | 60 (0.01) | φ = 0.5 |
| masc_fem | ending | 0 | — | 16 (0.24) | 60 (0.24) | 60 (0.29) | φ = 0.5 |
| light_dark | name | 0 | 1 (0.34) | 38 (0.43) | 60 (0.60) | 60 (1.00) | φ = 0.5 |
| light_dark | name | 1 | 2 (0.31) | 30 (0.38) | 60 (0.52) | 60 (0.91) | φ = 0.5 |
| light_dark | signname | 0 | 1 (0.25) | 10 (0.20) | 60 (0.12) | 60 (0.00) | φ = 0.5 |
| light_dark | signname | 1 | 1 (0.25) | 6 (0.19) | 59 (0.12) | 60 (0.01) | φ = 0.5 |
| light_dark | ending | 0 | — | 3 (0.23) | 60 (0.20) | 60 (0.22) | φ = 0.5 |
| terms | name | 0 | 1 (0.33) | 55 (0.43) | 60 (0.59) | 60 (1.00) | φ = 0.25 |
| terms | name | 1 | 0 (0.30) | 49 (0.38) | 60 (0.50) | 60 (0.89) | φ = 0.5 |
| terms | signname | 0 | 0 (0.25) | 1 (0.21) | 48 (0.12) | 60 (0.00) | φ = 1 |
| terms | signname | 1 | 0 (0.25) | 0 (0.20) | 43 (0.13) | 60 (0.01) | φ = 1 |
| terms | ending | 0 | — | 17 (0.22) | 60 (0.18) | 60 (0.15) | φ = 0.5 |
| faces | name | 0 | 0 (0.32) | 49 (0.43) | 60 (0.59) | 60 (1.00) | φ = 0.5 |
| faces | name | 1 | 0 (0.29) | 32 (0.36) | 60 (0.48) | 60 (0.84) | φ = 0.5 |
| faces | ending | 0 | — | 8 (0.21) | 60 (0.15) | 60 (0.10) | φ = 0.5 |
| monomoiria | name | 0 | 1 (0.33) | 58 (0.43) | 60 (0.59) | 60 (1.00) | φ = 0.25 |
| monomoiria | name | 1 | 0 (0.30) | 50 (0.36) | 60 (0.48) | 60 (0.86) | φ = 0.5 |
| monomoiria | ending | 0 | — | 16 (0.21) | 60 (0.15) | 60 (0.11) | φ = 0.5 |

**Bounds that a NOT DETECTED carries** (conditional on a code of the planted kind under one of the 16
conventions):
- a zodiac-wide name code (two names per category) on any of the five tables, carried by half the labels or
  more, at λ = 0 and λ = 1. At a quarter of the labels detection is 30–58 of 60, below the bar except terms and
  monomoiria at λ = 0. These name cells have mean R of 0.5 or more at φ = 0.5, far above the labels' 0.23, so
  C2090 already excludes most of them; the bound adds little there.
- a sign-specific name code on masc_fem or light_dark carried by half the labels or more; on terms only when
  every label carries it. These cells have R of 0.0–0.2, so C2090 does not cover them: this is new.
- an ending code (the last glyph unit set by the category) on any table, carried by half the labels or more.
  R is 0.15–0.29, so C2090 does not cover these either.
- Nothing at φ = 0.1 or, mostly, 0.25. A code on a quarter of the labels is not bounded.
- In the weak cells the guard turns many omnibus calls into NOT RESOLVED (for example ending on faces at
  φ = 0.25: 25 below 0.01, 8 CORRESPONDENCE).

## Descriptive (no verdict)
- The eight per-test results.
- The same statistic for other sources of the same tables (Bonatti 1491, Lilly 1647, al-Biruni where a table
  exists) and for the sparse tables (pitted, azemena, fortune; Alcabitius 1485), each with its own row-exchange p.
  Bonatti and Lilly largely reproduce the Alcabitius lists, so they are not independent replications.
- The best test of each leave-one-sign-out run, if the guard runs.
- N2 normalisation in place of N1.

## Procedure
1. Design audit (lean-expert). Edits applied.
2. Full calibration; table into this file. Done. (The audit asked for the stress cells to be re-run after the
   centring edit and locked; it did not ask for a confirmation pass.)
3. Lock: commit and tag `phase785-lock`, with input checksums.
4. One run (`scripts/run785.py`, seed 7852). Raw results committed before any write-up.

## Audit record
**Design audit** (lean-expert): LOCKABLE AFTER EDITS. Code checks passed (loader against PHASE_772's and PHASE_773's
slot list; positions; the vectorised edit distance against a plain one; the block algebra against brute force to
1e-14; ties and floors). Required edits, all applied:
1. similarity blocks centred (whole-sign likeness moved the faces and monomoiria cross tests: omnibus p 0.001 on a
   noise-free same-ruler structure; 1.0 after centring; power unchanged on six planted cells);
2. the exactness claims reworded;
3. standardisation over all rows;
4. the noon start defined by the clock wrap (changes one ring, Libra ring 1);
5. the null-cell rule set to at most 8 of 400 with its correct justification;
6. structured stress cells added to the calibration;
7. the bound quoted only at 55 of 60 or more, "on the grid", and conditional on the planted kinds and conventions;
8. the background pool changed to Currier A words; mean R reported per cell with the C2090 caveat;
9. interpretation wording (what a positive says; a second test on the same labels cannot confirm; Bonatti and Lilly
   are not independent);
10. the verdict renamed NOT RESOLVED (leave-one-sign-out);
11. slot and unreadable counts and the identical-row pairs stated;
12. audit files committed before the lock; blinding record extended; quick check re-run.

Optional suggestions taken: per-test p-values flagged as unprotected; the guard reports each run's best test; a
no-guard evaluation is labelled as such; no re-run with more permutations. Not taken: a second plant background with
a per-sign palette.
The audit's scripts and outputs are in `scripts/audit/`.
