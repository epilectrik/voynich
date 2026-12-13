# PHASE_818 — Does the lane state at the end of a line predict how the next line starts?

**Status:** STOPPED AT DESIGN (2026-12-13), after the lean-expert design audit (`results/audit/lean_design_audit_v1.md`,
D1–D12; verdict REVISE, four blocking items). Phase record only: no row, and no lock.
- **Bookkeeping: COMPLETE (v7.50, 2026-12-13).** Recorded as a stopped phase; no constraint row.
- **No B statistic.** No statistic relating line N's lane state to line N+1's start was computed on Currier B. The
  calibration, smoke and run were never executed.
- The audit's checks used three kinds of data, all of which leave that question unscored:
  - within-line structure, a C549-type measurement;
  - plants that start from null draws;
  - marginal counts.
- **Origin.** The user asked (2026-12-13) whether PHASE_811's line-start link (C2115: q → ch/sh between consecutive
  line starts) is the "lanes" found earlier: the qo / ch-sh alternation of adjacent words inside a line (C549, C2056).
  The user then said to look into it.

## The design (v1, `PRE_REGISTRATION.md`)
- **Question.** Does the family (qo or ch/sh) of line N's last lane word after word 1 predict that line N+1 starts in
  the other family, beyond line N's start?
- **Null.** A conditional permutation within folio × line N's start unit × line N+1's position class. It keeps every
  line's start, and so PHASE_811's start-to-start link.
- **Test.** One-sided, on switch excess.

## Why it stopped (audit D1, D2, D5; numbers from `results/audit/checks/`)
The lanes are strictly an adjacent-word effect. Within lines of ZL B (lines 2..n), against a within-line shuffle:

| Consecutive lane words | Pairs | Switch share | Null | Odds ratio |
|---|---|---|---|---|
| adjacent (no word between) | 2,957 | 0.599 | 0.486 | **1.58** (switch) |
| one word between | 1,056 | 0.447 | 0.480 | 0.88 (agree) |
| two words between | 471 | 0.444 | 0.478 | 0.87 |
| three or more between | 390 | 0.405 | 0.469 | 0.77 |

Lane words separated by any other word lean toward the *same* family, as line homogeneity would give (C1214).

**Consequences for the design:**
- **X was blind to the hypothesis.** The registered lane state X is followed by one or more words before the line end
  in 75% of lines: 0 words in 24.6%, 1 in 29.2%, 2 in 18.3%, 3 or more in 28.0%. Weighted by that mix, the lanes at
  their within-line strength predict essentially no net switching for X (log odds ratio about −0.02).
- **The only route is too thin.** The lanes could reach the next line only through the junction: line N's last word
  and line N+1's first word, when both are lane words. Only 87 such pairs are eligible. A test confined to them
  detects a carry at the lanes' within-line strength (log OR 0.46) 7% of the time with folio strata, 20% with section
  strata.
- **The yardstick was wrong** (D2). The registered yardstick had a code fault: it divided the null count by the
  observed pair count, giving +15.0 points where the correct figure is +11.3. It was also on the wrong scale for the
  plants. Corrected, the original design's "powered" reading would have been false: its real power against a carry
  at lane strength is about 5–10%.
- **Size controls leaked the answer** (D3). The size controls kept line N's own body with line N+1 too often (16% and
  30%), so their logged means would have exposed part of the answer before the lock.

**The audit's options:**
- (a) test the junction only, with 7–20% power, so it is pre-declared "not powered";
- (b) keep X, but change the question to a line-state question rather than the lanes;
- (c) a gap-split statistic, whose key cell has the same power problem.

None of these can answer the user's question at the lanes' strength. So the phase stops here, rather than spend a
pre-registered run whose only honest outcomes are DETECTED or "not powered".

## What can be said (descriptive; design-stage checks, same-model, not pre-registered)
- **Different phenomena.** The lanes are a word-to-word effect between adjacent words. The line-start link (C2115)
  connects line starts a whole line apart, and has a direction, which the lanes lack.
- **The lanes do not propagate along a line.** Lane words two or more apart agree slightly rather than alternate. So
  the lanes offer no route from one line's start to the next, except through the line junction.
- **The junction shows nothing so far.** PHASE_811's descriptives found no association from line N's last word to line
  N+1's start (z −0.16), nor through the line-end glyph junction given line N's start (z −1.00). At family level the
  junction is too thin (87 lane–lane pairs) to test at the lanes' strength.
- **So, on the evidence in hand,** the line-start link is not the lanes carrying across the line break. But a test at
  lane strength is not possible on this corpus, so it is "not shown", not "excluded".
- **Not a mechanism.** Nothing here bears on any process reading: the withdrawn "add heat, then check" loop (C089 →
  C2082; C171, C1401–C1403).

**Possible later note (not registered now).** The adjacency-only character of the lane alternation is a sharper
statement of C549. It comes from a design-stage check (`chk2_within_line.py`), not a pre-registered test. If wanted, it
would need its own locked test before it could annotate C549.

## Files
- `PRE_REGISTRATION.md`: v1 draft, not locked, stopped.
- `scripts/`:
  - `lane818.py`, `cal818.py`, `run818.py`: never run on B;
  - `count818.py`: marginal counts, run.
- `results/audit/`:
  - `lean_design_audit_v1.md`;
  - `checks/chk1_structure`, `chk2_within_line`, `chk3_alternatives`, `chk4_power_curve` (scripts and outputs).
