# PHASE_788 — Does the line-start avoidance survive when line position in the paragraph is held fixed?

**Status: v2, LOCKED at the git tag `phase788-lock`.** After a lean-expert design audit (LOCKABLE AFTER EDITS; ten
required edits, all applied, listed at the end) and a full re-calibration.

## Background
PHASE_786 found that consecutive lines of a paragraph share a first glyph at 0.39 (Currier A) and 0.65 (Currier B) of
the rate given by shuffles of line order inside the paragraph. A reading of the whole ZL transcription (2026-11-29)
suggested that the lines just after a paragraph's head have start preferences of their own: an exploratory count gave,
in A, d at 33% of second lines against 12% of middle lines and q at 6% of second lines against 28% of third lines.
The PHASE_786 null shuffles line order, so it does not hold line position fixed. If start glyphs depend on position,
some of the "avoidance" could be that dependence and not a choice made against the line above.

## Question
1. With each line's position class held fixed, do consecutive lines still share a first glyph less often than chance?
2. How much of the deficit against a single marginal do the position preferences account for? (This deficit is not
   the PHASE_786 shuffle deficit, which keeps each paragraph's own mix of starts.)
3. Does line 2 have its own start distribution, and is that separable from "it follows a line that starts with a gallows"?

## Data and units
As PHASE_786: ZL transliteration (confirmatory), H track (descriptive); paragraphs of locus type P with at least
three lines after the first; first glyph unit of the first word of each line (`ch`, `sh`, benched gallows as single
units; unreadable = no start, never equal to anything). The paragraph's first line (the head) is kept apart.
**Four position classes:** line 2, line 3, interior (line 4 to the line before the last), last line.
**Eight classes:** lines 2, 3, 4, 5, 6, 7 and later, the line before the last, the last line.
Section = the page's illustration type in the ZL page header.

## Tests (code: `scripts/ls788.py`; run: `scripts/run788.py`, seed 7881, one generator per stage)

**T (primary). Permutation within section and position class.** Observed number of adjacent line pairs with the same
start, against 5,000 permutations of the start labels among lines of the same language, section and position class
(four classes), across paragraphs. Exact: every cell keeps its own counts. One-sided p (low). The null keeps what a
preference tied to one of the four classes, in each section, can produce. It does not keep a paragraph's own mix of
starts; such a mix raises the observed count, so the test is conservative for a deficit and can lose all its power
(see calibration).
- p < 0.01 and the eight-class version also p < 0.01: **AVOIDANCE SURVIVES WITH LINE POSITION HELD FIXED**.
- p < 0.01 and the eight-class version not: the same, labelled **DEPENDS ON THE FOUR-CLASS PARTITION**.
- otherwise: **NOT DETECTED ONCE LINE POSITION IS HELD FIXED**.

**S (secondary). The interior alone.** Paragraphs with at least three interior lines; same-start adjacent pairs among
interior lines against 5,000 shuffles of the interior lines' order; ratio to the exact expectation with an interval
from resampling paragraphs (2,000; nominal 95%, about 90 to 95% in the calibration). This keeps the paragraph's own
mix and uses no line from the opening.
- p < 0.01: **AVOIDANCE PRESENT IN THE INTERIOR**. Otherwise **NOT DETECTED IN THE INTERIOR**, printed with its power.
- **F (label on S, not calibrated).** Start glyph by depth inside the interior (lines 4, 5, 6, 7 and later), Pearson
  distance from the shuffle mean, glyphs with expectation under 5 pooled. If the smallest of the four p is under
  0.0025, S is labelled "start glyph varies with depth inside the interior". The calibration could not test this
  threshold (300 permutations) and has no cell for it.

**H (share). How much is position?** Expected same-start pairs under independence with one marginal for the
language, and with a marginal per position class (four classes; both leaving the paragraph out). Share =
(one-marginal expectation − position expectation) / (one-marginal expectation − observed), 95% interval from
resampling paragraphs.
- Read only if fewer than 2.5% of the resamples lack a deficit; otherwise **NO ESTABLISHED DEFICIT; SHARE NOT READ**.
- upper bound < 0.25: **POSITION EXPLAINS LITTLE OF THE DEFICIT AGAINST ONE MARGINAL**; lower bound > 0.5: **MOST**;
  otherwise **PART**.
- The class marginals carry whatever imprint an avoidance leaves on them: with avoidance only and no position
  preference the share is +0.03.
- Reported beside it: observed and position-expected counts for each kind of pair. Descriptive.

**P (line 2).** Start-glyph table of line 2 against 5,000 shuffles of line order inside the paragraph (lines 2 to n;
Pearson distance from the shuffle mean). p < 0.01: line 2 has its own start distribution.
- **G (why).** For each of t and k: lines 2 whose head starts with that glyph against interior lines whose preceding
  line (line 3 or later) starts with it. Pearson two-sample distance summed over the two strata, group labels
  permuted inside each stratum 5,000 times. A stratum is used if both groups have at least 5 lines; within a
  stratum, glyphs with an expected count under 3 in the smaller group are pooled.
  - P fires and G p < 0.01: **… AND NOT ONLY BECAUSE IT FOLLOWS A t OR k LINE (lines 2 after t or k heads)**.
  - P fires and G does not: **… NOT SEPARATED FROM FOLLOWING A GALLOWS LINE**. No stratum usable: **NOT COMPUTABLE**.
  - The same with all four gallows as strata is reported, not judged.
- Line 3 and the last line: the same table test is reported, **not judged** (it fires too often under avoidance alone).

α = 0.01 for each judged test. Confirmatory family: T in A and B. S, H, P and G are secondary.

## Calibration (`scripts/cal788.py`, seed 7882; `results/cal788.json`)
Synthetic start sequences on the manuscript's layout (paragraph lengths, sections, unreadable starts, head glyphs).
Detections at p < 0.01, of 200 (first four rows of each language block and the fitted avoidance) or of 40.

| Cell | Lang | PHASE_786 shuffle ratio | T (and eight-class) | S | P line 2 / line 3 / last | G (t, k) |
|---|---|---|---|---|---|---|
| nothing present | A | 0.99 | 5 (4) | 5 | 2 / 3 / 2 | 2 |
| | B | 1.00 | 4 (2) | 2 | 2 / 4 / 3 | 0 |
| position only (class marginals of the manuscript) | A | 0.98 | 2 (1) | 1 | 200 / 200 / 146 | 70 |
| | B | 1.02 | 0 (1) | 0 | 200 / 97 / 179 | 92 |
| a preference at line 4 only (merged by the four classes) | A | 1.00 | 0 (1) | 1 | 2 / 9 / 5 | 2 |
| | B | 1.00 | 1 (0) | 2 | 7 / 6 / 11 | 8 |
| avoidance only (chain fitted on the interior, line 2 continuing from the head) | A | 0.50 | 200 (200) | 198 | 198 / 31 / 5 | 1 |
| | B | 0.79 | 193 (190) | 115 | 197 / 10 / 16 | 1 |
| avoidance at half strength | A | 0.78 | 39 (38) of 40 | 12 of 40 | | |
| | B | 0.89 | 15 (15) of 40 | 6 of 40 | | |
| avoidance at quarter strength | A | 0.89 | 13 (13) of 40 | 5 of 40 | | |
| | B | 0.94 | 5 (2) of 40 | 1 of 40 | | |
| avoidance, each paragraph with its own mix of starts | A | 0.56 | 40 (40) of 40 | 40 of 40 | | |
| | B | 0.83 | **0 (0) of 40** | 24 of 40 | | |
| both (class marginals at lines 2, 3 and last, on the chain) | A | 0.49 | 40 (40) of 40 | 40 of 40 | 40 / 40 / 25 | 14 of 40 |
| | B | 0.82 | 36 (33) of 40 | 23 of 40 | 40 / 39 / 37 | 29 of 40 |

What the calibration fixes:
- **Position preferences of the manuscript's size make no avoidance by themselves:** the shuffle ratio in the
  position-only cell is 0.98 (A) and 1.02 (B), and neither T nor S fires above its nominal rate there.
- **T** holds its rate with nothing present (5 and 4 of 200 against a nominal 2; not distinguishable from nominal at
  300 permutations), under position only, and under a preference the four classes merge. It is bounded at the
  fitted strength without a paragraph mix (200 and 193 of 200) and in A at half strength (39 of 40).
  **With a paragraph mix of the size planted, T keeps its power in A (40 of 40) and loses all of it in B (0 of 40,
  ratio 1.08).** The manuscript's own mix is not known, so a B result of "not detected" by T would mean "not
  separated from position preferences together with the mix of starts, which T does not keep", not "explained by
  position".
- **S** keeps the paragraph mix. It is bounded in A at the fitted strength only (198 of 200; 40 of 40 with a mix).
  **In B it is not bounded** (115 of 200; 24 of 40 with a mix).
- **H**: where a deficit exists the share is +0.03 with avoidance only, +0.07 ± 0.02 (A) and −0.03 ± 0.05 (B) with
  both; "explains little" fires 40 and 37 of 40 in the both-cell. With nothing present the share is read in 13 and
  7 of 200 replicates (nominal 5).
- **P for line 2** holds its rate with nothing present and fires when line 2 merely continues a chain from the head,
  which is why G exists. **P for line 3 and the last line** fires up to 31 of 200 under avoidance alone: not judged.
- **G**, stratified by the preceding glyph, fires 1 of 200 under avoidance alone in both languages. Its power against
  the manuscript's position marginals is low: 70 and 92 of 200 with position only, 14 and 29 of 40 in the both-cell.
  A G that does not fire is weak evidence.
- Removed before any real value was computed: a version of P against simulations from the fitted chain (fired 165 of
  200 with nothing present); a pooled t-and-k version of G (the audit showed 26% false positives on a constructed
  null; 13 of 200 in B here); a T that drew starts independently from fitted class marginals (replaced by the exact
  permutation within section and class).

## What has been seen (blinding record)
- The PHASE_786 and PHASE_787 results in full, including the observed same-start counts on these same paragraphs and
  units (ZL: 58 of 1,064 pairs in A, 139 of 1,382 in B).
- The exploratory start-glyph table by position class (lines 1, 2, 3, middle, last; same loader and units,
  paragraphs of four or more lines) in both languages. **P is not blind.** No same-start count by kind of pair, or
  for the interior alone, was computed.
- T's observed count is the PHASE_786 count, and the single-marginal and class-marginal expectations follow from the
  table already seen, so the ratios of **T and H are effectively known in advance; only T's null spread and p are
  new. T and H are not blind.**
- The calibration fits a chain to the manuscript's interior transitions; its same-start ratio (0.50 in A, 0.79 in B,
  slightly diluted by smoothing) is an image of the interior statistic. **S is not blind.**
- The sizes of the G groups (printed by the smoke run on the real layout and head glyphs). G's value has not been
  seen.
- `--smoke` has been run several times on the real layout with synthetic starts. Its one B draw gave a high
  same-start count (223 against about 187 expected); thirty further seeds gave 166 to 205, so that draw is a chance
  extreme of the synthetic generator, not a property of the code.

## Readings permitted
| Result | Reading |
|---|---|
| T survives | consecutive lines differ in their first glyph beyond what a preference tied to the four position classes (within a section) produces |
| T survives, depends on the partition | the same, but not once depth is cut into eight classes |
| T not detected | the deficit is not separated from position preferences together with the paragraph's mix of starts, which T does not keep; not a finding that position explains it |
| S present | the avoidance is there among interior lines, with the paragraph's own mix of starts kept |
| S not detected | in A: no avoidance of the fitted strength in the interior; in B: little can be said (power 115 of 200) |
| H little / part / most | that fraction of the deficit against one marginal is arithmetic of the four class marginals, which themselves carry an imprint of any avoidance |
| P with G | lines 2 after t or k heads start differently from interior lines after t or k |
| P without G | line 2 starts differently from the paragraph's other lines; not separated from its following a gallows line (G's power is low) |

None of these says what the text means or why a writer would vary line starts.

## Procedure
Design audit by the lean-expert; edits; calibration re-run; lock at the git tag `phase788-lock`; one run
(`run788.py` refuses a second); results recorded in `INDEX.md`. `--smoke` runs every stage on independent synthetic
starts and asserts the verdict branches on constructed results.

## Design audit, 2026-11-29: LOCKABLE AFTER EDITS
The audit (`scripts/audit/audit_units.py`, 28 checks passed on constructed data; `audit_sims.py`) verified the
indexing of classes and interior, the paragraph-block shuffles, the exact expectation against brute force, the
adjacency count, the leave-one-out share arithmetic, and that the calibration table matched its JSON. Required edits:
1. **G pooled t and k**, whose mixes differ between the two groups: 26% false positives on a constructed null. G is
   now stratified by the preceding glyph with permutation inside each stratum.
2. **The share verdict was issued without an established deficit.** It is now read only if fewer than 2.5% of the
   resamples lack one.
3. **T held only four classes.** The reading is narrowed to the four classes, and an eight-class T is reported and
   enters the verdict label. A cell with a preference at line 4 only was added.
4. **T does not keep the paragraph's mix and its power ignored that.** T is now an exact permutation within section
   and class; a cell with a paragraph mix was added; the "not detected" reading was rewritten.
5. **P and G strings overclaimed.** They now name the t-or-k subset, carry "(not blind)", and have a branch for a
   G that cannot be computed.
6. **S strings** now carry "(not blind)" and, when not detected, the power.
7. **F** is stated to be an uncalibrated label.
8. **H** is stated to be against one marginal, with the imprint of avoidance on the class marginals noted.
9. **Blinding record** rewritten: T and H not blind; what the exploratory table covered; the smoke runs.
10. `cal788.py` and the calibration log added to the locked files; the T string made to match this text.
- Optional items adopted: the smoke run's seed collision removed; the interval described as about 90 to 95%; G's
  pooling rule stated; the ratio column labelled. Not adopted: readable-only marginals in H; unreadable starts held
  in place during the P and S shuffles (kept as in PHASE_786).
