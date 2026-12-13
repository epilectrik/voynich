# PHASE_811 — Do consecutive line starts carry anything beyond the same-glyph avoidance?

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). Registered as C2115 (Tier 2; T1 partly not blind), with the PHASE_812–814 cross-references and PHASE_813's verbatim scope note. Scope note on C2101; the line-start scope notes on C1233 and C1429 extended; cross-reference on C2105. The status lines below are as recorded at the run.

**Status:** RUN (2026-12-10). Written up after a lean-expert results check (`results/audit/lean_results_check.md`,
R1–R15, all adopted). Bookkeeping awaits the user's word.
- **Lock.** Tag `phase811-lock` (31219b50), after a lean-expert design audit (D1–D18, 2 blocking) and a confirmation
  pass (E1–E7), each with a full calibration. The locked scripts were run once; provenance hashes are in
  `results/run811.json`.
- **Raw results** were committed before this write-up (0d57f52e).

**Origin.** A kill test of two Tier-4 speculations from a stand-in crazy-expert on 2026-12-10 (same-model
speculation):
- **idea 1:** the line starts spell a message, one letter per line;
- **idea 5:** a visual margin rule.

**Blindness.** T1 in ZL B is "partly not blind" (PRE_REGISTRATION §2).
- PHASE_786 printed a lines-2..n observed/expected table, under unconditioned shuffles, that contains every interior
  pair. The interior pairs are 41% of its pairs. Its INDEX quoted B `q`→`sh` 2.7.
- PHASE_788 printed three rows (t, p, k) of interior-like transitions.
- The omnibus G2 under N had never been computed.
- **Decision (2026-12-10, delegated by the user):** T1-B stays confirmatory, and the row below enters at Tier 2 with
  the "partly not blind" label at the next bookkeeping. The exposure bears on the cells, not on the omnibus G2, and
  the calls hold with every pair involving a `q` start removed (309 pairs, which takes out the pre-exposed
  `q`→`sh` and `q`→`ch` cells): G2 p 0.005, ASYM p 0.004 (post hoc; "Other routes" table).
- Not blind, and therefore descriptive: the look-alike counts, ZL B's ALIKE, and Currier A.

## Calls (pre-registered, ZL B)

| Test | Statistic | Observed | Null mean | z | p | Call |
|---|---|---|---|---|---|---|
| **T1** | G2, quasi-independence; diagonal and OTHER→OTHER blanked | 196.8 | 109.8 | **+6.38** | 0.0002 | **SEQUENTIAL DEPENDENCE DETECTED** |
| **T1-dir** | ASYM (Bowker) | 68.4 | 40.8 | **+3.76** | 0.0002 | **DIRECTIONAL** |

- **Data.** 90 interiors (lines 4 to the one before last, in paragraphs of at least 7 lines), 564 adjacent pairs, 55
  same-start pairs.
- **Null.** Interior lines are permuted inside each paragraph, keeping each paragraph's same-start count, so the
  avoidance is in the null.
- p = 0.0002 is the floor at 5,000 draws.

**Reading (the pre-registered cell, §7 "T1 DETECTED and DIRECTIONAL").**
- This is a **measurement**. In Currier B paragraph interiors, the first glyph of a line depends on the first glyph
  of the line above, beyond the same-glyph avoidance (C2101), and the dependence has a direction.
- It is consistent with a message, and with other ordered processes.
- **No message claim** is made: that reading is echo-class.
- Per the pre-registration, no outcome of this phase supports idea 1. Its exclusion branch (T1 NOT DETECTED) did not
  arise, so idea 1 is not excluded.

## Descriptive results

### Companion statistics (ZL B)

These are uncalibrated, except ASYM_TRIM. They do not re-attribute the calls.

| Variant | G2 z | ASYM z |
|---|---|---|
| N (as above) | +6.38 | +3.76 |
| N_B4: lines move only inside blocks of ≤ 4, holding slower drift | +6.00 | +3.92 |
| Without pairs whose first words share their tail (ALIKE, C2102-type) | +6.39 | +4.16 |
| Also without q/o tail pairs (ALIKE_QO) | +6.34 | +4.08 |
| ASYM_TRIM: without pairs touching the interior's first or last slot (calibrated) | — | +3.22 (p 0.003) |
| Lag 2 (G2L2; diagonal blanked) | −0.26 (p 0.58) | — |

- **Companions.** In their measured form they leave G2 and ASYM essentially unchanged (G2 z +6.00 to +6.39, ASYM z
  +3.92 to +4.16).
- **Neighbour likeness** of first words is at its null mean: ALIKE 15 against 15.7, ALIKE_QO 14 against 13.6.
- **Calibration.**
  - The H0′ processes without an adjacency rule keep G2's size at 0.010–0.020. These are glyph-specific avoidance,
    position effects at the interior's ends, and drift up to 2.1× B's slopes.
  - Only strong end effects inflate ASYM (0.055). ASYM_TRIM holds its size there (0.005) and stays at z +3.22 in B.
  - A time-symmetric dependence (C3) produces G2, but not ASYM.

### Other routes

These are post hoc audit checks from the lean results check (R5, R7, R8): descriptive, under N. Scripts:
`scripts/audit/rc811_a1.py` to `rc811_a8.py`, copied from the reviewer's scratch directory.

| Route | Check | Result |
|---|---|---|
| Rest of the line | start(N) → word 2 of line N+1; word 2 of line N → start(N+1); last word of line N → start(N+1) | z +1.15, +0.35, −0.16. The dependence runs start to start (start → start in the same form: +7.47). |
| Line end (C1212-type junction) | end(N) → start(N+1), given start(N) | z −1.00 |
| Line length (C1830/C1728) | N restricted to permutations within length class | G2 z +6.32, ASYM z +3.78 |
| Drift (C2112, C965) | interior depth slopes | `q` −0.078 (z −1.63), `ch`+`sh` +0.034 (z +1.10). Signs as C2112/C965, both inside the shuffle range. C2, N_B4 and the null G2L2 argue against drift. |
| Sections | Biological pages: 47 interiors, 318 pairs; other sections: 43 interiors, 246 pairs | G2 z +4.37 and +4.01. ASYM z +1.58 (p 0.073) and +4.67: the direction is concentrated outside the Biological pages. |
| Hands | hand 2: 71 interiors, 437 pairs; hand 3: 15 interiors, 112 pairs | G2 z +6.17 and +1.68; ASYM z +3.06 and +1.71 |
| The `q` row | every pair involving a `q` start removed (309 pairs) | G2 z +2.87 (p 0.005), ASYM z +3.02 (p 0.004) |

### Where it lies (ZL B, observed / expected under N)

| Line above → below | Observed | Expected | Reverse (observed / expected) |
|---|---|---|---|
| `q` → `sh` | 19 | 9.3 | 9 / 9.3 |
| `q` → `ch` | 16 | 8.8 | 7 / 8.8 |
| `y` → `d` | 22 | 13.2 | 6 / 13.2 |
| `d` → `q` | 40 | 28.6 | 26 / 28.9 |
| `t` → `p` | 5 | 1.7 | 1 / 1.7 |
| `p` → `y` | 4 | 1.4 | 0 / 1.5 |
| `s` → `sh` | 0 | 5.7 | 5 / 5.9 |

This is a description of cells, not a test. Residuals are Pearson residuals against the mean of 1,000 N draws.
- 7 of 110 off-diagonal cells reach |resid| ≥ 2, against 2.2 ± 1.4 under N (post hoc audit check; reached in 0.4%
  of draws).
- The 7 cells carry about half the excess deviance (42 of 87). The `q` row carries 38%, including deficits of `q`→`t`
  (1 against 4.4) and `q`→`p` (1 against 3.5).
- Without any pair involving a `q` start, the dependence remains (above).
- **Pre-exposed cells.** `q`→`sh` (B), and `q`→`ch` and `o`→`q` (A), were among the cells PHASE_786 printed before
  the lock, in lines 2..n under another null. Their prominence here is not a new observation.
- **C549.** Within lines, C549 measures how often adjacent words switch between the qo and ch/sh families, in either
  direction; it says nothing about direction. At the line start, `q` → `ch`/`sh` exceeds its reverse.

### Placement against the calibration families (`scripts/place811.py`; post hoc)

The placement was pre-registered as descriptive. The family values were computed after the run, because the
calibration did not store G2L2.
- Family M1 was not pre-registered.
- The C1b family here uses 100 maps rebuilt by `place811.py`, not the calibration's 300.
- 60 replicates per family, 500 null draws.
- "Matched" means G2 z within 2 of B's.

| Family | G2 z median | ASYM z median | G2L2 z median, all | G2L2 z median, matched | Matched replicates as quiet as B (G2L2 z ≤ −0.26) |
|---|---|---|---|---|---|
| **B observed** | **+6.38** | **+3.76** | **−0.26** | — | — |
| C1 letter streams, full plants: Latin / German / Italian / English | +6.0 / +10.6 / +7.1 / +7.0 | +3.0 / +8.0 / +3.1 / +5.1 | +1.68 / +3.07 / +1.21 / +1.49 | +1.58 / +2.19 / +1.03 / +1.68 | 0.05 / 0.00 / 0.12 / 0.03 |
| C1b letter streams reproducing B's avoidance | +8.4 / +12.4 / +10.0 / +9.9 | +3.7 / +10.4 / +4.1 / +6.1 | +2.12 / +3.74 / +1.48 / +1.45 | +1.58 / +2.60 / +1.25 / +1.55 | 0.07 / 0.11 / 0.19 / 0.10 |
| C3 time-symmetric chain (ε 0.75) | +5.5 | −0.3 | +0.05 | — | 0.375 (n 32) |
| M1: first-order chain with B's own fitted table | +11.6 | +5.7 | +0.36 | +2.28 (n 3) | 0.00 (n 3); all replicates 0.30 |
| M1 shrunk to B's lag-1 strength (λ 0.28; post hoc audit check, `rc811_a5.py`) | +6.0 | +3.2 | −0.01 | — | 0.39 (n 74) |
| C2 drift γ 15; C0c ends ^3 | −0.2; −0.0 | +0.0; +0.8 | −0.04; −0.14 | — | (no dependence) |

- **G2 and ASYM.** B's G2 and ASYM lie inside the full letter-stream families. They also lie inside a first-order
  chain fitted to B and matched to its lag-1 strength, and C3 reaches B's G2. Strength and direction therefore do
  not distinguish a message from other ordered processes.
- **Lag 2.**
  - Letter-stream plants matched to B's lag-1 strength carry lag-2 structure: median G2L2 z +1.0 to +2.6, n 9–44 per
    family. Between 0 and 19% of them (16 of 202 pooled, 8%) are as quiet as B.
  - A first-order chain fitted to B and matched on lag 1 is as quiet in about 39% (post hoc audit check; the unshrunk
    M1 overshoots lag 1).
  - This leans against a natural-language letter stream in the planted form. It does not exclude one: the placement
    and the matching window are post hoc, and mapped streams outside the planted form (§8: homophonic, syllabic,
    reduced alphabets) are not touched.
- **Lag 2 and C2101.** C2101's D2 had already found no same-start repeat two or three lines back. This adds that the
  off-diagonal two-back table is at its null (lag 3 not tested). G2L2 at its null is consistent with a process that
  has only adjacent-line memory; it is not a test of Markov order.

### Idea 5: look-alike starts (descriptive; not blind)

- **ZL B.** LOOK 7 against 5.9 (ratio 1.19, p_low 0.83). The cells:

  | Pair | Observed | Expected |
  |---|---|---|
  | `t`→`p` | 5 | 1.7 |
  | `p`→`t` | 1 | 1.7 |
  | `ch`→`sh` | 0 | 1.0 |
  | `sh`→`ch` | 1 | 1.0 |
  | `p`→`k` | 0 | 0.22 |
  | `k`→`p` | 0 | 0.20 |

  - No look-alike avoidance is detected in B, but power is low: C4 at w 0.5 was detected in 19% of replicates.
  - B's ratio is above the median of every C4 cell.
- **ZL A.** LOOK 2 against 8.1 (ratio 0.25, p_low 0.0012). `sh`→`ch` is 0 against 2.9; `t`→`k` and `k`→`t` are 0
  against 1.1 each.
  - This was foreseeable from PHASE_786's printed `ch`/`sh` cells.
  - In A the look-alike pairs are also word-family pairs, and A avoids the non-look-alike pair `q`/`t` as well
    (PHASE_786).
- Per the pre-registration, neither result moves idea 5.

### Currier A and H track (descriptive)

| | G2 z | ASYM z | G2L2 z | ASYM_TRIM z |
|---|---|---|---|---|
| ZL A (largely not blind) | +4.20 | +3.86 | +0.01 | +2.28 (p 0.017) |
| H B (same pages as ZL B) | +6.06 | +3.29 | +0.02 | +3.37 |
| H A | +3.30 | +3.31 | −0.06 | +1.79 (p 0.047) |

- A also shows a lag-1 dependence, which is not read for either idea (§7).
- A's largest positive cells are `q`→`ch` (13 against 6.4; reverse 3 against 6.4) and `o`→`q` (33 against 22.0;
  reverse 19 against 21.7). `y`→`q` is depleted (4 against 13.1).
- `q`→`ch` is among the largest positive cells in both languages. PHASE_786 printed it for A, and `q`→`sh` for B.

### C5: same-letter neighbours (descriptive)

| | Latin | German | Italian | English |
|---|---|---|---|---|
| Raw letters, global Σp² | 0.40 | 0.54 | 0.54 | 0.50 |
| Raw letters, B's metric | 0.49 | 0.67 | 0.63 | 0.63 |
| Mapped onto B's start glyphs (greedy), B's metric, median | 0.82 | 0.88 | 0.88 | 0.89 |

- B's interior ratio is 0.60; A's is 0.42.
- The stand-in's estimate was that raw Latin letters avoid doubles at about A's ratio. It holds: 0.40 against 0.42,
  global Σp².
- Once a stream is mapped onto B's ~10 start glyphs, its ratio rises to about 0.82–0.89. B's 0.60 is reached only by
  the 6–20% of maps selected for it (C1b pool: 300 kept of 1,504 to 4,666 tried per language).

## What this says

1. **New measurement.**
   - In Currier B paragraph interiors, a line's first glyph depends on the first glyph of the line above, beyond the
     avoidance, and the dependence is directional. Nothing is detected two lines back.
   - Descriptively, the largest single excess is a `q` start followed by a `ch`/`sh` start, not the reverse. That
     cell was visible in PHASE_786's printed table.
   - The H reading of the same pages gives the same result (G2 z +6.06). Currier A, largely not blind and
     descriptive, also shows a lag-1 dependence (G2 z +4.20).
2. **It extends C2101.**
   - PHASE_786 described the effect as "a property of the line's edge" with "no pattern longer than one line back".
   - The edge still carries it. Post hoc, the dependence is start to start: word 2 of the next line and the last word
     of the line above show nothing (z +1.15, +0.35, −0.16). Lag 2 is at its null.
   - But the edge carries more than "not the same": which glyph follows which is structured.
3. **Idea 1 is not excluded and not supported.**
   - T1 fired, so the exclusion branch did not arise.
   - B's G2 and ASYM lie inside the full letter-stream families. They also lie inside a first-order chain fitted to B
     (post hoc), and C3 reaches B's G2. Strength and direction therefore do not distinguish a message from other
     ordered processes.
   - The one difference seen is post hoc: B has no lag-2 dependence. Letter-stream plants matched on lag-1 strength
     are as quiet as B in 0–19% of replicates (8% pooled), a fitted first-order chain in about 39%.
   - A succession of line starts with only adjacent-line memory fits B's profile with no message: for example, a `q`
     start tending to be followed by a `ch`/`sh` start.
   - Telling these apart needs a test with a pre-registered lag-2 or longer-range criterion, or an external channel.
4. **Idea 5 is not moved.**
   - B's LOOK is at or above its null mean (7 against 5.9), above the median of every C4 cell. LOOK has low power
     (C4 w 0.5 detected in 19%).
   - A's LOOK is low (2 against 8.1), but A was not blind and its look-alike pairs are also word-family pairs.

## Registry entry (decided 2026-12-10 under the user's delegation; entered at the next bookkeeping)

New Tier-2 row (measurement):

- **Statement.** "In Currier B paragraph interiors, the first glyph unit of a line depends on that of the line
  above, beyond a within-paragraph permutation that keeps each paragraph's count of same-start pairs (the C2101
  avoidance). The dependence is directional."
  - **Data.** ZL; lines 4 to the one before last, in paragraphs of at least 7 lines; 90 interiors, 564 adjacent
    pairs with readable starts; pooled over sections, 71 of 90 interiors in hand 2.
  - **Status.** PHASE_811; measurement; pre-registered, locked at phase811-lock.
  - **T1 partly not blind.** PHASE_786 had printed a lines-2..n table, under another null, that contains every
    interior pair, and quoted B `q`→`sh` 2.7.
- **Figures.**
  - G2 from quasi-independence (diagonal and OTHER→OTHER blanked): 196.8 against 109.8 (z +6.38, p 0.0002, the floor
    at 5,000 draws).
  - ASYM (Bowker): z +3.76 (p 0.0002).
  - Without pairs touching the interior's first or last slot (ASYM_TRIM, calibrated): z +3.22 (p 0.003).
- **Descriptive** (uncalibrated companions; they do not re-attribute the calls).
  - Blocks of at most 4 lines (N_B4): G2 z +6.00, ASYM z +3.92.
  - Without alike first words: G2 z +6.39, ASYM z +4.16.
  - No lag-2 dependence: G2L2 z −0.26.
  - H B (a second reading of the same pages): G2 z +6.06, ASYM z +3.29.
  - Currier A (largely not blind): G2 z +4.20, ASYM z +3.86 (ASYM_TRIM +2.28).
  - Largest cells (partly pre-exposed): `q`→`sh` 19 against 9.3 and `q`→`ch` 16 against 8.8; reverses 9 against 9.3
    and 7 against 8.8.
- **Not a message claim.** Any message or mechanism reading is echo-class; this phase cannot clear it.

**Notes on existing rows.**
- **C2101:** scope note (an extension; its measurements stand). "Beyond the same-start deficit, which first glyph
  follows which is structured and directional in paragraph interiors (C21xx). Nothing is detected two lines back, at
  the diagonal (D2) or off it (G2L2)."
- **C1233 / C1429:** extend the existing line-start scope notes. "Nor did they test whether a line's first glyph
  depends on the one above beyond the avoidance; in interiors it does (C21xx)."
- **C2105** (cross-reference only): it found nothing specific to the overhead word in mid-line. C21xx is the
  line-start analogue.

The lag-2 and letter-stream placement stays in this phase record, labelled post hoc.

## Deviations and notes

- **Statistics added after the calibration** (confirmation pass E1): ALIKE_SAME, ALIKE_DIFF, ALIKE_QO, G2_NAQ and
  ASYM_NAQ.
  - The edits were four asserted string replacements in `lsq811.py`: the docstring, the tails block of
    `interior_corpus` (adding `tails_qo`), the `evaluate` signature, and its tails branch.
  - The G2, ASYM, LOOK, G2L2 and ASYM_TRIM code was not touched. The calibration never passed tails.
  - `cal811.json` stores no `lsq811` hash, so this rests on the edit record, not on a stored artefact.
- **Post hoc:**
  - the placement values (G2L2 for the families) and family M1;
  - the results check's audit checks (`rc811_a*.py`; the copies may still point at the reviewer's scratch paths
    internally).
- **The pre-registration did not fix per-cell readings.** The cell table is descriptive.

## Files

- `PRE_REGISTRATION.md` (v4, locked): design, exposures, calibration tables, audit record.
- **Scripts.**
  - `scripts/lsq811.py`, `cal811.py`, `run811.py`;
  - `place811.py` (post hoc);
  - `scripts/audit/`: inventory, design checks, smoke tests, and the results check's `rc811_a1.py` to
    `rc811_a8.py`.
- **Results.**
  - `results/cal811.json`, `cal811_log.txt`;
  - `run811.json`, `run811_log.txt`;
  - `posthoc/place811.json`, `posthoc/place811_log.txt`;
  - `audit/lean_design_audit.md`, `audit/lean_results_check.md`.
- **Runtimes.** Calibration 1,147 s (6 workers at Idle priority); locked run 29 s; placement about 220 s.
