# PHASE_818 — Does the lane state at the end of a line predict how the next line starts?

**Status:** PRE-REGISTRATION v1 (2026-12-13), draft for a lean-expert design audit. Not locked. **STOPPED AT DESIGN**
after the audit (D1: within lines the lanes switch only between adjacent words, so X as defined is blind to the
hypothesis; the junction-only test has 7–20% power at lane strength). See `INDEX.md`. Nothing below was run on B.
- **Blindness.** No statistic relating line N's lane state to line N+1's start has been computed on Currier B by this
  phase. `scripts/count818.py` gives marginal and eligibility counts only (§8).

## 1. Question, origin and scope
- **Origin.** The user (2026-12-13) asked whether PHASE_811's line-start link (q → ch/sh) is the "lanes" found earlier:
  the qo / ch-sh alternation of adjacent words inside a line (C549, C2056).
- **The two measurements differ:**
  - the lanes are word to word inside a line and have no direction;
  - PHASE_811's link is line start to next line start and is directional (q → ch/sh exceeds its reverse). It holds
    with every q-start pair removed.
- **The question.** If the start link were the lanes working at line level, the lane state at the end of line N would
  carry across the break. Does the family of line N's last lane word predict that line N+1 starts in the other
  family, beyond what line N's start already predicts?
- **Not in scope.**
  - Any reading of the lanes or the start link as a process. The withdrawn "add heat, then check" reading (C089 →
    C2082; C171, C1401–C1403) is echo-class and is not tested here.
  - Whether the start link exists. That is PHASE_811's measurement; it is conditioned on here, not re-tested.

## 2. Data
- **Transcription.** ZL Currier B (PHASE_811's confirmatory transcription), paragraphs as PHASE_786 loads them. H is
  descriptive.
- **Paragraphs and pairs.** Paragraphs with at least 3 lines after the head. The head is dropped. Body pairs are the
  consecutive lines (N, N+1) inside lines 2..n: 1,515 pairs in ZL B before the paragraph filter (`count818.py`).
- **Lane word** (C549 / C2097's families): a word starting with `qo` (family q), or whose first EVA glyph unit is `ch`
  or `sh` (family c). Benched gallows (`cth`, `ckh`, `cph`, `cfh`) are their own units and so are not family c.
- **Per pair:**
  - S(N): the first glyph unit of line N's first word;
  - X(N): the family of the last lane word among words 2..L of line N. Word 1 is excluded, since S(N) is conditioned
    on;
  - Y(N+1): the family of line N+1's first word, if it is a lane word;
  - pos(N+1): its position class (line 3, interior, last line).
- **Eligible pairs:** X(N) and Y(N+1) both defined. That is about 375 in ZL B (marginal count, §8).

## 3. Statistic, null and call (`scripts/lane818.py`, `scripts/run818.py`)
- **SW:** the number of eligible pairs where Y(N+1) ≠ X(N), a family switch across the break. Lanes carrying across
  the break predict an excess.
- **Null (CPT).** X is permuted among the pairs with X(N) defined, inside strata folio × S(N) × pos(N+1). Start units
  with fewer than 15 body-line starts are pooled.
  - Every line keeps its start, so the start sequence and PHASE_811's link are untouched.
  - Only which lane state sits with which start moves, and only between lines sharing folio, start unit and the next
    line's position class.
- **Direction of the confounds.** Paragraph palettes and drift through the paragraph make X(N) and Y(N+1) agree (same
  family). They push SW below the null, so the one-sided test is conservative against them; they cannot produce a
  detection.
- **Test.** One-sided, p = (1 + #{SW_null ≥ SW}) / (R + 1), with R 10,000.
- **Call.** DETECTED iff p ≤ α 0.01; otherwise NOT DETECTED. This is the only confirmatory test.

## 4. Expected outcome (written before any run)
NOT DETECTED. PHASE_811's descriptives (§8) found no association between line N's last word and line N+1's start
(z −0.16), nor through the line-end glyph junction given line N's start (z −1.00). The link ran start to start.

## 5. Gates (`scripts/cal818.py`; controls and plants only, B's SW never computed)
- **G1, the CPT check.** 200 draws in which B's X is first replaced by a null draw. The rate of p ≤ 0.01 must be at
  most 3%, and the mean p 0.45–0.55.
- **G2, size controls.** 200 palette controls (B's bodies, words 2..L, shuffled among the lines of each paragraph,
  starts kept) and 200 drift controls (bodies moved only between neighbouring lines). In each, the rate of p ≤ 0.01
  must be at most 3%; they are expected conservative.
- **G3, power.**
  - Carry-over plants start from a null draw of X, so B's own association is not used. Metropolis swaps of X inside
    the null's strata, weighted exp(β · SW), keep every margin the null keeps.
  - The detection rate at α is measured against the realised excess in switch points.
  - The yardstick is the within-line lane excess in ZL B: adjacent lane words, words 2..L shuffled within the line.
    This is C549's measurement made on ZL.
- **On failure.** If G1 or G2 fails, there is a logged design revision before the lock (at most two). G3 sets the
  reading (§6) and has no pass mark.

## 6. Pre-written readings
- **DETECTED.**
  > "In ZL Currier B, the family of line N's last lane word predicts that line N+1 starts in the other lane family,
  > beyond line N's start, folio and the next line's position (switch excess +x points, z, p). The lanes' switching
  > carries across the line break."
  - This is a measurement. It does not say the start link *is* the lanes: the §7 cell split and direction show how much
    of the link it touches.
  - Never a process reading ("heat", "check", "monitor", "loop"). Any such reading is echo-class and needs the user's
    sign-off.
- **NOT DETECTED, powered** (G3: detection ≥ 80% at the yardstick excess).
  > "No lane switch excess across the line break beyond line N's start (z, p); at the within-line lane strength, the
  > test detects 80% or more of carry-over plants."
  - The lanes, at their within-line strength, do not carry across the break.
  - The start link is then not the lanes continuing across the break. It may still share their glyph families.
- **NOT DETECTED, not powered** (G3: detection < 80% at the yardstick excess).
  > "No lane switch excess across the line break beyond line N's start (z, p). The test detects 80% of carry-over
  > plants only at +y points; the within-line lane strength is +x points."
  - It is not evidence that the lanes stop at the line break.
- **In every case:** never "the start link is (or is not) the lanes", "the lanes are a loop", or "B has no cross-line
  structure".

## 7. Locked descriptives (same run; no call)
1. **Direction.** Switches split into q → c and c → q, each against its null mean.
2. **Omnibus.** G² of X(N) × S(N+1) (all start categories) under the same CPT. Palettes inflate it (two-sided), so it
   is descriptive only.
3. **PHASE_811's interior pairs** (lines 4 to the one before last, in paragraphs with at least 3 interior lines): SW
   against the CPT.
4. **The H transcription:** SW against the CPT.
5. **The q → ch/sh start cell split by X:** the cell's pairs by X(N) = q, c or none, and q-start lines by X.
6. **Within-line control.** In lines with at least two lane words after word 1, switches against the last lane word
   and against the first lane word. Carry-over through the break predicts more against the last; a palette predicts
   about the same.
7. **Strata with line-length bins** (≤ 7, 8–9, 10–11, ≥ 12 words): SW against that CPT.
8. **The within-line yardstick,** as in G3.

## 8. Exposure and blindness
- **Known before this phase:**
  - C549 and C2056: the lanes, within lines.
  - PHASE_811's link and its descriptives, including "last word of line N → start(N+1)" (z −0.16, interior pairs, first
    glyph of the last word) and "end(N) → start(N+1) given start(N)" (z −1.00). These are near relatives of X: when
    line N's last word is a lane word, X is its family. The primary differs in the variable (the last lane word, at
    family level), the conditioning (folio × S(N) × pos(N+1)), the pair set (all body pairs) and the sidedness.
  - PHASE_811's q → ch/sh cell counts.
- **Computed by this phase before the lock:**
  - `count818.py`: pair counts, the number of lines with a lane word after word 1, the number of lines starting with a
    lane word, and the number of pairs where both are defined. ZL B body: 1,515 pairs, 1,477, 378, 375. Interior: 568,
    560, 178, 177. H body 1,400 / 1,374 / 350 / 345; H interior 506 / 499 / 156 / 153.
  - No cross-tabulation of X against Y or S(N+1).
- **The calibration** computes the within-line yardstick on B (C549's known measurement) and nothing relating X to the
  next line on B.

## 9. Procedure
1. Design audit (lean-expert) of this draft and the scripts.
2. Calibration (`cal818.py`): G1–G3; any revision is logged.
3. Smoke (`PHASE818_SMOKE=1 run818.py`, a within-paragraph body shuffle of B).
4. Lock: `run818.py --write-checksums`, commit, tag `phase818-lock`.
5. One run on B (`run818.py`). Raw results are committed, then a lean results check, then the write-up.

Runs are single-process at Idle priority; each takes minutes.
