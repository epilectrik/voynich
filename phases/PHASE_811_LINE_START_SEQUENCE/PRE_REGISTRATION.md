# PHASE_811 — Do consecutive line starts carry anything beyond the same-glyph avoidance?

**Status:** PRE-REGISTRATION v4, final (calibration filled; confirmation pass applied; after the lean-expert design audit, `results/audit/lean_design_audit.md`, items
D1–D18, all adopted; see §10). No statistic of the real start order has been computed in this phase (exposures in
§2). Lock: tag `phase811-lock` after the final calibration (§6).
**Type:** a kill test of two Tier-4 speculations, with a pre-declared reading. A detection would be a measurement
(Tier 2 at most, through bookkeeping with the user's word). Any reading of it as a message is echo-class: this phase
cannot clear it.

## 1. Question and origin

On 2026-12-10 a stand-in for the crazy-expert agent (a general-purpose agent given `context/CRAZY_EXPERT_STANCE.md`;
same-model speculation, not evidence) proposed, among six ideas:

- **Idea 1 (acrostic).** The first glyphs of successive lines spell a hidden message, one letter per line. C2101's
  avoidance would then be the doubled-letter rarity of a letter stream. C2095 tested one hidden letter per *word*,
  never per *line*.
- **Idea 5 (visual margin rule).** A trained scribe varies line openings for the look of the left margin. Then lines
  should also avoid opening with *look-alike* glyphs.

**Questions.**
- **Q1 (idea 1).** Within a paragraph, does the first glyph of a line depend on the first glyph of the line above
  *beyond* the same-glyph avoidance (C2101)? A letter stream predicts strong dependence of this kind (letter bigram
  structure); C2101 alone predicts none.
- **Q5 (idea 5).** Do adjacent lines start with look-alike glyphs less often than chance, given the avoidance?
  **Descriptive in this phase:** its cells were printed before the lock in both languages (§2), it has low power
  (about 6 expected pairs in B), and letter streams lower it too (§6, C1).

**No outcome of this phase supports idea 1.** The phase can only exclude it, in the form and fraction planted, or
leave it untested.

## 2. What is already known, and what is not blind

**Known constraints.**
- **C2101** (Tier 2): adjacent lines of a paragraph share their first glyph unit less often than under shuffles
  (B 0.65, A 0.39). Nothing two or three lines back (D2); nothing in the rest of the line (D1).
- **C2103** (Tier 2): the avoidance survives with line position fixed. S (interior lines only, interior order
  shuffled): B 55 same-start pairs of 568 (ratio 0.60, about 90% interval 0.46–0.73), A 25 of 458 (0.42).
- **C2104** (Tier 2): line 2 has its own start distribution (descriptively also line 3 and the last line). Hence
  interior lines only (§3), and the interior-end check C0c (§6).
- **C2112** (Tier 2): line composition drifts through B paragraph bodies (the qo share falls). Checked for the
  starts in C2 (§6).
- **C2102 / C2105.** Neighbouring first words are slightly alike beneath their first glyph in B (K z +2.61,
  fragile). Adjacent lines are a little more alike in first glyph than shuffled, at displacements −3..+3
  (descriptive). This is a direct non-message route to off-diagonal dependence between starts, through substitution
  pairs such as `chedy`/`shedy` or `daiin`/`saiin`. Hence ALIKE and the statistics without ALIKE pairs (§4).

**Not blind.**
- **PHASE_786.** It printed its line-above → line-below observed/expected tables in full to
  `PHASE_786/results/phase786_log.txt` and `phase786_stdout.txt`, and stored them in `phase786_results.json` (key
  `transitions`).
  - The tables cover lines 2..n under unconditioned shuffles: A labels o d y q sh s t ch; B labels d y q s o t sh l.
  - Its INDEX quotes A `ch`→`sh` 0.40, `sh`→`ch` 0.21, `q`→`t` 0.20, `t`→`q` 0.39, `q`→`ch` 2.2, `t`→`ch` 2.3,
    `o`→`q` 1.9, and B `q`→`sh` 2.7.
  - The drafting session has not read the tables. The user may have seen them when PHASE_786 ran.
- **PHASE_788.** It printed the full start distributions of interior lines that follow a line (line 3 or later)
  starting with `t`, `k`, `p` or `f`:
  - in `phase788_log.txt` (ZL A lines 14–27, ZL B lines 41–52, H likewise) and in `phase788_results.json` (key
    `after_gallows`);
  - for B that is the `t`, `p` and `k` rows (up to 79 transitions, about 14% of the table); for A the `t`, `k`, `p`
    and `f` rows;
  - its pair set adds line 3 → line 4 pairs and short interiors to this phase's;
  - C2104 publishes B `t`→`o` (3 of 56);
  - the B rows contain the `t`↔`p` look-alike cells, which carry 3.2 of the 5.9 look-alike pairs expected in B.
- **The lean-expert design audit** read those PHASE_788 rows, not PHASE_786's tables.
- **A smoke test** (`scripts/audit/smoke_run811.py`, first version) reordered the starts but not the first-word
  tails. It therefore printed real-order ALIKE counts:
  - ZL A, N_B4 6 against 3.31;
  - H B 12 against 15.16 (N_B4 14.39);
  - H A 8 against 7.28 (N_B4 4.58).
  - ZL B's line was not displayed and the output was deleted unread. The harness was fixed.
  - ALIKE is descriptive. The G2/ASYM figures of that smoke run mixed scrambled starts with real tails and mean
    nothing.
  - H B is a second reading of ZL B's pages, so its printed ALIKE makes **ZL B's ALIKE effectively not blind**
    (confirmation pass E2).
  - `scripts/audit/inv811.py` printed per-paragraph acceptance rates of the block-4 sampler on the real interiors
    (min 0.023, median 0.47 in B). These depend on the real order through the same-start count only.
- **Computed in design** (no off-diagonal statistic of the real order):
  - interior sizes, marginal start counts and same-start counts (already published);
  - start-glyph slopes with depth, a position-marginal quantity: RMS 0.033, against 0.027 mean and 0.044 95th
    percentile under within-paragraph shuffles;
  - every calibration statistic, on null-resampled data and plants.
- **Consequences.**
  - **Q5 is not blind in either language**, so LOOK is descriptive.
  - **Q1 in B is partly not blind.** T1-B stays confirmatory, labelled "partly not blind". The drafting session
    decided this under the user's standing deferral on test methodology:
    - the omnibus G2 on the interior table under N has never been computed;
    - the exposure is three rows of about 14% of its transitions, plus a lines-2..n table under another null.
    - The label travels with the result. The user may still demote T1-B to descriptive at bookkeeping.
  - **Q1 in A is largely not blind**, so A is descriptive.

## 3. Data

- **Transcription.** ZL (`data/transcriptions/reference/ZL_official.txt`), paragraph text (P* loci), loaded by
  PHASE_786's `load_zl()`, as in PHASE_786–789. The H track (`load_h()`) is descriptive only (same pages, a second
  reading, not independent).
- **Language.** Currier B is primary. Currier A is descriptive (§2).
- **Units.** Glyph units `c[tkpf]h|ch|sh|.`. Rare-glyph codes and ligature groups are one unreadable unit (`@`), as
  in PHASE_786.
  - The start of a line is the first unit of its first word. An `@` start is unreadable: it never equals anything
    and is never tabulated.
  - The **tail** of a line is its first word without the first unit. It is empty, and never alike, if the word has
    one unit or contains `@`.
- **Interior.** PHASE_788's definition:
  - paragraphs with at least 3 lines after the head;
  - the interior is lines 4 to the one before last;
  - interiors of at least 3 lines are kept.
- **Sizes.** B: 90 interiors, 658 lines, 564 readable adjacent pairs. A: 87 interiors, 545 lines, 453 pairs.
- **Table alphabet.** Glyphs with at least 15 interior starts; the rest are pooled into OTHER.
  - B: q, s, d, y, o, t, sh, ch, p, l, OTHER (a, r, cth, e, k: 9 starts).
  - A: o, y, q, d, sh, s, t, ch, OTHER.

## 4. Statistics and null

Adjacent interior pairs with both starts readable (`scripts/lsq811.py`).

| Code | Statistic | Role |
|---|---|---|
| **G2** | deviance of the line-above × line-below table from quasi-independence; diagonal and OTHER→OTHER blanked (structural zeros); iterative proportional fitting | **T1** |
| **ASYM** | Bowker asymmetry over off-diagonal cell pairs: Σ (n_ab − n_ba)² / (n_ab + n_ba) | **T1-dir** |
| LOOK | adjacent pairs whose starts are a look-alike pair (unordered, raw glyphs) | descriptive |
| G2L2 | G2 at lag 2 | descriptive |
| ASYM_TRIM | ASYM over pairs touching neither the first nor the last interior slot | descriptive; read if T1-dir fires |
| ALIKE | adjacent pairs whose first words have the same non-empty tail; split into ALIKE_SAME (same start: the same word) and ALIKE_DIFF (different starts) | descriptive |
| ALIKE_QO | pairs with different starts whose tails agree once a leading `o` is dropped from a `q` start's tail (`qokeedy`/`okeedy`, which ALIKE cannot see because `q` is its own unit) | descriptive |
| G2_NA, ASYM_NA | G2 and ASYM with the ALIKE pairs removed (observed and null alike); the diagonal is blanked, so only ALIKE_DIFF pairs matter | descriptive; read if T1 fires |
| G2_NAQ, ASYM_NAQ | the same with ALIKE and ALIKE_QO pairs removed | descriptive; read if T1 fires |

- **Look-alike pairs**, fixed by shape: `ch`/`sh`; any two different gallows among `t k p f`; any two different
  benched gallows among `cth ckh cph cfh`.
- **Null N.** Inside each paragraph, the readable interior lines are permuted among the readable slots, uniformly
  among the arrangements that keep the paragraph's count of adjacent same-start pairs. Unreadable lines keep their
  slots.
  - The avoidance is in the null, so N asks what the order carries *beyond* it.
  - Paragraph composition and the interior position class are kept.
  - Draws are exact: rejection sampling per paragraph. The observed order is always in the set.
- **N_B4** (descriptive; computed always, read only if T1 fires). The same, with lines moving only inside near-equal
  consecutive blocks of at most 4 lines. It keeps slow drift out of the null. It also keeps local co-occurrence, so
  it has less power.
- **p-values.** 5,000 null draws per statistic. One-sided p = (1 + #{null ≥ observed}) / 5,001 (≤ for LOOK).
  The observed order is scored together with the null draws. Seed 811 (`SeedSequence(811).spawn`).

## 5. Tests and calls

| Test | Data | Statistic | α | Role |
|---|---|---|---|---|
| **T1** | **ZL B** | G2 | **0.01** | **confirmatory (Q1); partly not blind (§2)** |
| T1-dir | ZL B | ASYM | 0.01 | characterisation, read only if T1 fires |
| — | ZL B | LOOK, G2L2, ASYM_TRIM, ALIKE, G2_NA, ASYM_NA, N_B4, observed/expected table | — | descriptive, no call |
| — | ZL A | all of the above | — | descriptive (largely not blind), no call |
| — | H B, H A | all of the above | — | descriptive (same pages), no call |

**Calls (ZL B only).**
- **T1.** p ≤ 0.01 gives **SEQUENTIAL DEPENDENCE DETECTED** between consecutive interior line starts, beyond the
  avoidance. Otherwise **NOT DETECTED**.
- **T1-dir** (only if T1 fires). p ≤ 0.01 gives **DIRECTIONAL**. Otherwise **NO DIRECTION DETECTED**.

LOOK is reported as observed / null mean and one-sided p_low, beside the C4 family. It carries no call.

## 6. Calibration (`scripts/cal811.py`, `results/cal811.json`, `results/cal811_log.txt`)

**Method.**
- Base data for every cell: the language's own interior starts in one draw of N, so the real order never enters.
- 500 null draws per replicate.
- Replicates whose sampler exceeds 2·10⁶ proposals are skipped and counted.

**Cells.**
- **C0 size.** The data are one draw of N. This certifies only the sampler and the p-values.
- **C0b H0′: glyph-specific avoidance.**
  - Arrangements ∝ Π_g λ_g^(same-start pairs of g), with no off-diagonal rule.
  - λ1 = B's published by-glyph ratios: q .30, ch .05, o .50, d .67, y .73, t .74, s .98, rest .65.
  - λ2 = an exaggerated set.
- **C0c H0′: position effects at the interior's ends.** The first interior line is drawn with PHASE_788's line-3
  ratios, the last with its last-line ratios, and the rest in random order. Ratios at power 1 and 3.
- **C1 power.** Letter-stream plants.
  - On a fraction (1, 0.75, 0.5, 0.25) of paragraphs, the interior is replaced by consecutive letters of a text,
    spaces removed, from a random offset.
  - The letters are mapped many-to-one onto the start glyphs: a greedy marginal match, letter order jittered
    (0.3), a new map each replicate. A many-to-one map is forced: B has about 10 usable start glyphs, against 20–26
    letters.
  - Texts (PHASE_810 corpora): Latin (Ebendorfer), German (Brunschwig 1500), Italian (Dante), English (PHASE_691).
- **C1b power, idea-1-faithful maps.** As C1, with maps restricted to those whose mapped stream reproduces B's
  interior same-start ratio in B's metric (0.465–0.732). B's metric: chunks of B's interior lengths, observed
  over the exact within-chunk shuffle expectation. Fractions 1, 0.75 and 0.5.
- **C2 drift.**
  - Arrangements inside N's constraint set (avoidance kept), tilted by exp(γ Σ slope_g · depth) along B's own
    slopes.
  - γ 10 and 15 give a realised RMS slope of 0.052 and 0.070: 1.6× and 2.1× B's 0.033, which is itself inside the
    shuffle range.
- **C3 reversible dependence.** A time-symmetric chain over the pooled marginal (paragraph composition not kept), ε
  0.5 and 0.75. G2 should see it; ASYM should keep its size.
- **C4 LOOK.** Inside N's constraint set, arrangements are tilted by w^(look-alike pairs), with w 0.5, 0.25, 0.1 and
  ≈0. This is descriptive.
- **C5 descriptive.**
  - Same-letter neighbours in the four letter streams: raw, against global Σp²; raw in B's metric; mapped (greedy)
    in B's metric.
  - Letter entropies against the start entropies (B 3.06, A 3.00 bits).
- **Currier A:** C0, C1 (1, 0.75, 0.5), C4. A is descriptive, so these only qualify an A non-detection.

### Calibration results (`results/cal811_log.txt`, 1,147 s; final run of the final script)

Rejection rates at α 0.01 / 0.05 (LOOK: one-sided low at 0.05, with the median observed/null ratio). Skips are
replicates where the sampler exceeded 2·10⁶ proposals.

**Size (B).**

| Cell | n (skips) | G2 | ASYM | ASYM_TRIM | LOOK |
|---|---|---|---|---|---|
| C0 (draw of N) | 400 | 0.010 / 0.060 | 0.013 / 0.065 | 0.013 / 0.050 | 0.02 |
| C0b λ1 (B's by-glyph avoidance) | 200 | 0.010 / 0.075 | 0.010 / 0.030 | 0.005 / 0.045 | 0.03 |
| C0b λ2 (exaggerated) | 200 | 0.020 / 0.075 | 0.020 / 0.060 | 0.005 / 0.045 | 0.015 |
| C0c ^1 (interior ends) | 200 | 0.015 / 0.040 | 0.015 / 0.080 | 0.015 / 0.075 | 0.04 |
| C0c ^3 | 199 (1) | 0.010 / 0.030 | **0.055 / 0.176** | 0.005 / 0.040 | 0.03 |
| C2 drift γ 10 (RMS 0.052, 1.6×) | 200 | 0.010 / 0.060 | 0.010 / 0.040 | 0.030 / 0.065 | 0.01 |
| C2 drift γ 15 (RMS 0.070, 2.1×) | 200 | 0.015 / 0.060 | 0.005 / 0.075 | 0.005 / 0.060 | 0.03 |
| C3 reversible ε 0.5 | 199 (1) | (0.467 / 0.739) | 0.005 / 0.065 | 0.000 / 0.060 | 0.02 |
| C3 reversible ε 0.75 | 196 (4) | (0.908 / 0.980) | 0.000 / 0.015 | 0.005 / 0.015 | 0.06 |

- **G2** holds its size under every H0′ process: 0.010–0.020 at α 0.01, with Monte Carlo SE about 0.007 at n 200.
- **ASYM** holds its size except under strong position effects at the interior's ends (C0c ^3: 0.055). ASYM_TRIM
  holds there (0.005).
- **C3**'s G2 column is power, not size: time-symmetric dependence is dependence. ASYM stays at or below its size.
- **C2** keeps the avoidance (same-start 55 in every plant). ASYM_TRIM is 0.030 at γ 10 but 0.005 at γ 15, not
  monotone: probably Monte Carlo noise (n 200).

**Power (B), letter-stream plants: G2 / ASYM rejection at α 0.01.**

| Fraction of paragraphs | Latin | German | Italian | English |
|---|---|---|---|---|
| C1 1.0 | 0.96 / 0.57 | 1.00 / 0.97 | 0.99 / 0.64 | 0.96 / 0.81 |
| C1 0.75 | 0.62 / 0.23 | 0.93 / 0.80 | 0.78 / 0.37 | 0.75 / 0.49 |
| C1 0.5 | 0.20 / 0.08 | 0.51 / 0.35 | 0.31 / 0.16 | 0.28 / 0.30 |
| C1 0.25 | 0.04 / 0.01 | 0.06 / 0.02 | 0.02 / 0.02 | 0.04 / 0.03 |
| C1b 1.0 | 0.99 / 0.71 | 1.00 / 1.00 | 1.00 / 0.85 | 0.99 / 0.73 |
| C1b 0.75 | 0.79 / 0.30 | 0.98 / 0.88 | 0.95 / 0.49 | 0.82 / 0.53 |
| C1b 0.5 | 0.25 / 0.03 | 0.63 / 0.49 | 0.44 / 0.13 | 0.45 / 0.30 |

- Planted same-start ratio in B's metric: C1 0.81–0.91; C1b 0.67–0.70, in the upper part of B's interval
  (0.465–0.732, point 0.60).
- ASYM_TRIM power at full plants: C1 0.28–0.84, C1b 0.47–0.97 (`cal811_log.txt`).
- **f\* (B) = 1.0.** At fraction 1.0 the smallest G2 power is 0.96 (C1) and 0.99 (C1b). At 0.75 it is 0.62 (C1 Latin)
  and 0.79 (C1b Latin). So T1 NOT DETECTED would exclude only a message running through (essentially) every
  paragraph interior.
- **ASYM's power at full plants** is 0.57–1.00. Under a full Latin message, the joint outcome "T1 fires, no
  direction" happens in about 40% of replicates (C1 Latin: G2 0.96, ASYM 0.57).

**LOOK (descriptive).**
- C4 (B): w 0.5, 0.25, 0.1 and ≈0 give median ratios of 0.69, 0.35, 0.17 and 0.00, with rejection at 0.05 of 0.19,
  0.57, 0.91 and 1.00.
- Letter plants also lower LOOK: C1 Italian, full plants, median ratio 0.56, rejection 0.21.

**Currier A (descriptive).**
- C0 size: G2 0.005 / 0.025, ASYM 0.010 / 0.035.
- C1 G2 power: fraction 1.0, 0.92–0.98; 0.75, 0.48–0.88; 0.5, 0.17–0.28. So A's bound, if A shows no
  dependence, is also fraction 1.0.
- C4: w 0.25 gives ratio 0.38 and rejection 0.77; w ≈0 gives 0.12 and 1.00.

**C5 (descriptive): same-letter neighbours.**
- Raw letters, global Σp² (spaces removed): Latin 0.40, German 0.54, Italian 0.54, English 0.50.
- Raw letters in B's metric: 0.49, 0.67, 0.63, 0.63.
- Mapped onto B's start glyphs (greedy maps, B's metric): medians 0.82, 0.88, 0.88, 0.89 (5–95% from 0.65 to
  1.06).
- B's interior ratio is 0.60; A's is 0.42.
- Letter entropies: 4.05, 4.18, 4.01, 4.18 bits. Interior start entropy: B 3.06, A 3.00.

## 7. Reading (pre-written)

### Idea 1 (acrostic)

**T1 NOT DETECTED.**
- Let **f\*** be the smallest planted fraction whose T1 power (α 0.01) is at least 0.80 in all four languages, in
  both C1 and C1b (the smaller power governs).
- From the calibration (§6), **f\* = 1.0**.
- If f\* exists: a one-letter-per-line message in the interior line starts, of the kind planted, is **EXCLUDED** in
  B for any message present in at least a fraction f\* of the paragraph interiors. "Of the kind planted" means a
  continuous letter stream mapped many-to-one onto the start glyphs. A message in fewer paragraphs is not excluded.
- If no fraction reaches 0.80: **NOT DETECTED (unpowered)**.

**T1 DETECTED, T1-dir NOT DETECTED.**
- Sequential dependence beyond the avoidance, with no detected direction.
- This does not separate idea 1 from time-symmetric processes (C3) or from C2102-type neighbour likeness (ALIKE).
  Under full letter-stream plants, ASYM misses in a share of replicates given by C1/C1b; under C3 it misses by
  design.
- Idea 1 is **neither supported nor excluded**.
- G2_NA and N_B4 are reported to show how much of the dependence survives removing the ALIKE pairs and holding
  drift.

**T1 DETECTED and DIRECTIONAL.**
- A **measurement**: the start of a line depends on the start of the line above, beyond the avoidance, and the
  dependence has a direction.
- It is consistent with a message and with other ordered processes:
  - drift stronger than C2 (ASYM's size under C2 is in §6);
  - position effects at the interior's ends (C0c; ASYM_TRIM is reported);
  - C2102-type likeness (ASYM_NA is reported);
  - ordered composition within paragraphs.
- The observed (G2, ASYM, G2L2) z-scores are placed against the C1/C1b, C2, C3 and C0c families, descriptively.
- **No message claim.** That reading is echo-class and needs an external test or the user's sign-off.

**Companion statistics** (both DETECTED branches; confirmation pass E3).
- ASYM_TRIM's power at full plants is only 0.28–0.84 (C1) and 0.47–0.97 (C1b).
- G2_NA, G2_NAQ, ASYM_NA, ASYM_NAQ and N_B4 are not calibrated.
- They are reported for description. Neither their silence nor their firing re-attributes T1 or T1-dir after the
  fact.

### Idea 5 (visual margin rule)

- **LOOK is descriptive.** The look-alike cells were printed before the lock in both languages (§2). The observed
  ratio and p_low are reported beside the C4 family.
- **A low LOOK** fits a visual rule. It equally fits avoidance of a word family (ch/sh and the gallows are family
  pairs in the morphology), and a letter stream mapped onto the starts (C1 lowers LOOK).
- **A LOOK at its null mean** sits against the C4 cells it falls outside.
- Neither result moves idea 5 in this phase.

### Currier A (descriptive)

A's table was printed before the lock (§2). An A dependence is foreseeable and is not read for either idea. Only an
A result without dependence, at A's C1 power, is noted, as a bound of the same form as B's.

### Descriptive (C5 and the run)

- The interior start entropy (B 3.06 bits) against the letter entropies of the four texts.
- The same-start ratio of letter streams, raw and mapped, in B's metric, against B's 0.60 and A's 0.42.

## 8. Not excluded (whatever the result)

- A message present in fewer than f\* of the paragraphs, for example in one section only.
- A message carried by the first word, the first two glyphs, or any unit other than the first glyph.
- A message in the head lines, line 2, line 3 or the last lines, which are left out here.
- A message whose letters map onto start glyphs in a way the C1/C1b maps do not cover:
  - homophonic or syllabic schemes;
  - a reduced message alphabet;
  - a message running across paragraph boundaries in an order other than the transcription's.
- A visual rule of any strength. LOOK is descriptive here.

## 9. Files

- `scripts/lsq811.py`: library (statistics, null, plants).
- `scripts/cal811.py`: calibration.
- `scripts/run811.py`: locked run. It writes `results/run811.json` and `run811_log.txt`, with provenance (source
  hashes, git HEAD, the lock tag).
- `scripts/audit/`: inventory, design checks and smoke tests (no real-order statistic apart from the ALIKE exposure
  in §2).
- `results/audit/lean_design_audit.md`: the design audit.

## 10. Audit record (lean-expert design audit, D1–D18)

| Item | What changed |
|---|---|
| D1 (blocking) | §2 rewritten with the full exposure record |
| D2 (blocking) | LOOK/T5 made descriptive in both languages; §7 idea 5 rewritten |
| D3 | T1-B labelled partly not blind; role decided by the drafting session (§2) |
| D4 | the "T1 detected, no direction" reading made neutral; "no outcome supports idea 1" stated |
| D5 | fraction 0.75 added; one threshold (0.80); EXCLUDED stated with the fraction f\* |
| D6 | C1b added (maps reproducing B's ratio in B's own metric, not the global one the audit's check used) |
| D7 | C0b and C0c added; ASYM_TRIM added; interior-end effects named in the DIRECTIONAL reading |
| D8 | ALIKE, G2_NA and ASYM_NA added; C2102 named in the readings |
| D9 | C2 redrawn inside N's constraint set (avoidance kept); slopes restated |
| D10 | A made descriptive; calls for ZL B only |
| D11 | the numeric prior on idea 5 removed |
| D12 | unreadable lines keep their slots in N |
| D13 | provenance in run811; N_B4 "computed always, read only if T1 fires" |
| D14 | `plant_reversible` docstring corrected |
| D15 | look-alike set: all benched-gallows pairs |
| D16 | planted ratio computed on planted paragraphs only, in B's metric |
| D18 | sampler guard (skip and count); C3 ε 1.0 replaced by 0.75 |

**Confirmation pass (E1–E7, same file).** Nothing blocking. Adopted:
- E1: ALIKE split into ALIKE_SAME and ALIKE_DIFF; ALIKE_QO, G2_NAQ and ASYM_NAQ added.
- E2: the ZL B ALIKE exposure (through H B) and `inv811.py`'s acceptance printout declared.
- E3: companion statistics stated as uncalibrated and non-attributing.
- E4: `run811` saves N before N_B4, catches a slow N_B4 sampler, and refuses to run without the lock tag.
- E5 and E6: wording and rounding.
- Sampler headroom for 5,000 draws was checked by the auditor on null-resampled bases: lowest per-paragraph
  acceptance 0.009 (B) and 0.0076 (A).
