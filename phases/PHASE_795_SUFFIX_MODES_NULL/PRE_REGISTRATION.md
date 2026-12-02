# PHASE_795 — Are the two suffix modes of Currier B lines (C1229, C1231) and the mode "tracks" (C1258) beyond random lines?

**Version:** v2 (after the lean-expert design audit). **Date:** 2026-12-02. Revision record at the end.

## Why
- **The registered claims.**
  - C1229 (Phase 438): every long B paragraph (8+ lines) contains two suffix modes. A k=2 split of the body lines'
    suffix profiles "wins" (silhouette > 0.3) in 55 of 57 paragraphs, with mean silhouette 0.459.
  - C1231 (Phase 439): the modes are universal. Global centroids are A [terminal 0.430, bare 0.466] and
    B [0.155, 0.741]; F = 4.56; silhouette 0.293 (paragraph labels) and 0.428 (global refit). Its decision rule was
    silhouette > 0.2 and F > 2.
  - C1258 (Phase 450): the modes form two coupled tracks. Mode-B lines continue from the previous Mode-B line in
    vocabulary, kernel letters and FL stage; adjacent A→B and B→A lines are coupled; within-mode coupling exceeds
    cross-mode coupling.
  - About 20 further rows use the Mode A/B label.
- **The gap.** None of these were compared with random lines.
  - **C1229/C1231.** The 0.3 silhouette threshold was set without a null. A line holds about 9 tokens, so its suffix
    profile is noisy, and noisy profiles split into two clusters with a high silhouette.
  - **C1258.** Its null shuffled mode labels within the paragraph. That null cannot see that a line's mode is computed
    from the same tokens whose vocabulary is then compared: by C1341, mode is 80% predictable from token identity.
- **A named flaw in C1258, found in the audit.**
  - C1258's loader sorts line numbers as text ('10' before '2'). Under the registered parser 104 of 174 paragraphs
    are out of order, for example f26r ['10', '2', '3', …], where line 10 becomes the header.
  - Its "adjacent" pairs, its last-line exclusion and its paragraph splits are therefore partly wrong.
  - The same sort appears in the scripts of C1259 (gradient_decomposition.py), C1260 (mode_b_state_tracking.py) and
    paragraph_termination_trigger.py. Those rows are not re-tested here.
- **C1258's mode is not C1231's mode.** C1258 applies C1231's centroids to different suffix categories:
  - TERMINAL adds -ky/-ty/-py/-fy/-my/-sy/-iry/-oly and drops am/om/im;
  - CONNECTOR is {o, or, os, oe};
  - ITERATE adds al, am, an.

  The Part 1 result is therefore not attached to C1258's label as though it were the same quantity.

## What is already known (not blind)
- **Part 1 (C1229, C1231) is not blind.** Before this version, these comparisons had been seen:
  - the scratchpad diagnostic (current parser, C1229's definitions);
  - the v1 calibration's N0 distributions;
  - the registered values;
  - the smoke-test values under both parsers.

  Read against the v1 N0 distributions (1,000 replicates), these values imply the following.

| Arm | S1229_sil | S1229_win | S1231_refit | S1231_gsil | S1231_F | S1231_gap | D |
|---|---|---|---|---|---|---|---|
| Registered (real / N0 mean) | 0.4586 / 0.461 | 55/57 / 0.966 | 0.4281 / 0.406 | 0.2925 / 0.260 | 4.56 / 3.80 | 0.2749 / 0.241 | 1.221 / 1.011 |
| approx. p_emp | 0.58 | 0.70 | 0.03 | 0.12 | 0.16 | 0.01 | < 0.005 |
| Current (real / N0 mean) | 0.4661 / 0.464 | 0.947 / 0.972 | 0.4317 / 0.427 | 0.2766 / 0.237 | 4.01 / 3.35 | 0.2972 / 0.275 | 1.146 / 1.011 |

  - The registered arm will be MARGINAL on clustering (refit p ≈ 0.03).
  - The current arm will be NOT DISTINGUISHED.
  - D exceeds N0 in the registered arm and probably in the current arm.

  The Part 1 rules below were written knowing this, and the MARGINAL disposition is written here in advance.

  Not yet seen for Part 1:
  - the size test at g_reg;
  - the position-stratified plant;
  - the continuous plant and the shape test;
  - the PREFIX-family null N0f;
  - the interior-line statistics.
- **Part 2 (C1258) is blind except for the replication.** Seen: the registered values reproduced on the original
  (text-sorted) order (table below). Not computed on real data: any null comparison, T6 and its variants, and any
  statistic in the corrected order.

## Data and arms
- H track, Currier B. Each original script's own loader is imported, not copied: `fractional_line_test.py` (C1229),
  `extraction_cycling_test.py` (C1231), `parallel_mode_tracks_test.py` (C1258).
- **For N0f, C1229's loader is replicated** to keep each token's PREFIX. The suffix lists it produces are asserted to
  equal the original loader's output.
- **Parsers.** The suffix parser changed after these rows were registered (C1957, 2026-04-05: e/h-initial suffixes no
  longer take MIDDLE atoms). 7,794 of 23,096 B tokens now parse differently; for example *chedy* was MIDDLE *edy* with
  no suffix and is now MIDDLE *e* with suffix *dy*.

| Arm | Parser | Line order (C1258) | Role |
|---|---|---|---|
| registered | git 90ddca37 (2026-02-24), `scripts/voynich_registered_90ddca37.py`, SHA-256 485deee7…079f0 | numeric (corrected) | decides |
| current | today's `scripts/voynich.py` | numeric | secondary; a "stands" for C1229/C1231 needs it to agree |
| registered_textsort | registered | text-sorted, as in C1258 | Part 2 replication only |

- The transcript file is unchanged since 2025-12-31 (SHA-256 13c9441d…71915).
- `check_lock` verifies both hashes.
- **C1258 centroids:**
  - in the registered arms, the registered C1231 centroids;
  - in the current arm, the centroids that C1231's own procedure gives under the current parser: A [0.611, 0.020,
    0.073, 0.296], B [0.314, 0.030, 0.073, 0.583]. The registered centroids would put 76% of lines in Mode A.
- **Replication (registered parser).** Passed, and asserted by the runner before any log is opened.

| Row | Registered | Reproduced |
|---|---|---|
| C1229 | 55/57 k=2 wins, mean silhouette 0.459 | 55/57, 0.4586 |
| C1231 | 55 paragraphs, 635 lines, F 4.56, silhouette 0.293 / 0.428, centroids as registered | identical |
| C1258 (text-sorted) | within-B Jaccard 0.197, within-A 0.174; kernel 0.874; FL 0.572; A→B 0.189, B→A 0.208; within 0.188 vs cross 0.164; 315/509 within pairs, 425 cross pairs | identical |

- C1258's label-shuffle expectation uses 100 shuffles instead of 1,000. That count applies to the real data and to
  every null replicate alike.

## Nulls and plants
All work within one paragraph's body, keep every line's length, and use only the lines the original test uses.
- **Part 1:**
  - **N0:** tokens shuffled among the lines.
  - **N0f:** tokens shuffled only among slots of the same PREFIX family (qo / ch,sh / o-initial / none / other).
    Under the registered parser, terminal share partly tracks PREFIX family: *chedy* is bare, *qokedy* terminal. So
    an excess over N0 that is within N0f is read as a parse and PREFIX effect.
  - **N0int, N0f-int:** the same nulls on interior body lines, with the first and last body line removed. The second
    line and the paragraph's last line have their own composition (C2104, C1237).
- **Part 1 plants.** Lines are refilled from the paragraph's own tokens. A line has a log-odds shift u for drawing a
  terminal-suffix token.
  - **Two-type plant:** u = +log w for type A (share 0.40; C1341: 777 of 1,927 lines) or −log w for type B. Weights
    are calibrated for true gaps of 0.05, 0.10, 0.125, 0.15, 0.175, 0.20 and 0.275.
  - **g_reg:** the planted gap whose mean C1231 cluster gap equals the arm's real cluster gap (registered 0.2749,
    current 0.2972; both public before the lock). Interpolated over the plants, with gap 0 being the N0 mean.
    - The registered 0.275 is a k-means gap, inflated by the split itself: random lines give 0.241. Taking 0.275 as a
      true gap would be a straw man.
    - 0.275 is reported as descriptive only.
  - **Position-stratified two-type plant at g_reg:** first, last and inner slots are filled from their own pools.
  - **Continuous plant at g_reg:** u ~ Normal(μ, σ). μ is the two-type plant's mean shift, (2·0.40 − 1)·log w_reg.
    σ is calibrated so that the mean D equals the two-type plant's mean D at g_reg.
- **Part 2:**
  - **N0:** whole-token shuffle (mode labels re-derived).
  - **N1c:** tokens shuffled only among slots of the same C1258 suffix category. Labels are unchanged; this is the
    smallest null that keeps what the labelling builds in.
  - **N1:** tokens shuffled only among slots with the same suffix string. Labels are unchanged; the null keeps the
    exact endings and so the MIDDLE–suffix link (C1338).
- **Nearness plant (certification only).** N0-shuffled paragraphs in which each token of line i is replaced, with
  probability c, by a copy of a random token of line i−1. It has no modes, only nearness. c is set so that the
  adjacent-pair Jaccard excess over N0 is 0.014 (C670's value) or 0.03.

## Statistics
**Part 1.**
- Primary: `S1229_sil`, C1229's mean k=2 silhouette; `S1231_refit`, C1231's global k=2 refit silhouette.
- Row-own statistics: `S1229_win` for C1229; `S1231_gsil` and `S1231_F` (C1231's own decision rule).
- Descriptive: `S1231_gap`.
- **D:** on C1229's set, the mean over paragraphs of X²/(L−1) for the table of lines against {terminal, other} tokens.
  It measures whether lines differ more than chance, without assuming two types.
- `V`: the mean variance of the lines' terminal share.
- `KURT`: the excess kurtosis of the pooled standardised line residuals, a shape statistic.
- Interior versions: `D_int`, `refit_int`, `gap_int`, `sil_int`.

**Part 2,** on each arm's C1258 set.
- **T1A … T3B:** the within-mode statistic (vocabulary Jaccard, kernel-letter cosine, FL cosine) for next-same-mode
  pairs, minus its label-shuffle expectation. This is C1258's effect.
- **T4AB, T4BA:** the kernel-letter correlation of adjacent cross-mode pairs. `T4SAME`, the same for same-mode
  adjacent pairs, is descriptive.
- **T5:** within-mode Jaccard minus adjacent cross-mode Jaccard, as registered.
- **T6:** adjacent same-mode Jaccard minus adjacent cross-mode Jaccard.
- **T6s:** T6 within fixed bins of the two lines' suffix-category profile distance (edges 0, 0.1, 0.2, 0.3). Bins
  need at least 5 same and 5 cross pairs; they are weighted by n_s·n_c/(n_s+n_c).
- **T6h:** split-half T6. Mode is taken from one half of each line's slots (odd or even) and vocabulary from the
  other half; the two halves are averaged.
- **Descriptive:**
  - `T6A`, `T6B`;
  - `T7`, the track prediction: distance-2 same-mode pairs across an opposite-mode line, minus distance-2 cross-mode
    pairs;
  - `ADJ`, the all-adjacent Jaccard.

## Certification (pre-lock, no real Part 2 value)
- For each corrected arm, T6, T6s and T6h are run on 200 nearness plants at each c. Each plant is tested against 200
  N1 replicates.
- A candidate is certified if its false MODE-SPECIFIC rate (p_emp ≤ 0.01 against N1) is at most 0.05 at both c.
- The primary is the first certified candidate in the order T6, T6s, T6h.
- If none is certified, MODE-SPECIFIC is unavailable in that arm.

## Rules (fixed before the run)
- **p_emp.** (1 + #{null ≥ real}) / (1 + R), one-sided upward. NaN values are dropped.
- **Labels.** WITHIN (p_emp > 0.05), MARGINAL, EXCEEDS (p_emp ≤ 0.01).
- **Part 1 rules (per arm):**
  - **Clustering:**
    - **TWO MODES NOT DISTINGUISHED FROM RANDOM LINES** if both primary statistics have p_emp > 0.05 against N0.
    - **CLUSTERING EXCEEDS RANDOM LINES** if either has p_emp ≤ 0.005.
    - **MARGINAL** otherwise.
  - **Row-own statistics.**
    - C1229: REPRODUCED BY RANDOM LINES if S1229_sil and S1229_win both have p_emp > 0.05 against N0.
    - C1231: REPRODUCED if S1231_gsil and S1231_F both have p_emp > 0.05.
  - **Heterogeneity:**
    - LINES DIFFER MORE THAN CHANCE if D and D_int both have p_emp ≤ 0.01 against N0.
    - EDGE LINES ONLY if D does and D_int does not.
    - NO EXCESS if D's p_emp > 0.05.
    - MARGINAL otherwise.
  - **PREFIX reading,** for D, D_int, S1231_refit and S1231_gap:
    - an excess over N0 (not WITHIN) that is WITHIN N0f is EXPLAINED BY PREFIX-FAMILY MAKE-UP;
    - EXCEEDS N0f is NOT EXPLAINED BY PREFIX FAMILY.
  - **Size.** TWO-TYPE GAP g_reg EXCLUDED if fewer than 5% of plant replicates have D ≤ the real D, in both the
    plain and the position-stratified two-type plant at g_reg. Otherwise NOT EXCLUDED.
  - **Power.** The clustering power at g_reg (either primary at p_emp ≤ 0.005) is reported. If it is below 0.5, the
    record states that the clustering statistics cannot detect two line types of the size the registered numbers
    imply.
  - **Shape.** The AUC between the two-type and the continuous plant at g_reg is reported for S1229_sil, S1231_refit,
    S1231_gap, KURT and D.
    - If every |AUC − 0.5| < 0.3: DISCRETE AND CONTINUOUS NOT DISTINGUISHABLE.
    - Otherwise the separating statistics are named, and the real value's position in both plant distributions is
      reported (descriptive).
  - **g_equiv:** the planted gap whose mean D equals the real D. It is interpolated only if the D curve rises with
    the gap.
- **Part 2 rules (per arm).** PRIMARY is the certified statistic; the text-sorted arm uses the registered arm's.
  - **MODE-SPECIFIC COUPLING BEYOND LINE ENDINGS** if PRIMARY EXCEEDS N1.
  - **TWO TRACKS NOT SUPPORTED** if PRIMARY (or T6, when none is certified) and T5 are both WITHIN N1c.
  - **MIXED (carried by exact suffix strings)** if PRIMARY EXCEEDS N1c and is WITHIN N1.
  - **MIXED** otherwise.
  - **Cross-mode coupling (T4AB, T4BA):**
    - WITHIN N0: REFLECTS PARAGRAPH MAKE-UP. The original null shuffled partners across all paragraphs.
    - EXCEEDS N0 is still not mode-specific.
- **Reading of the other labels:**
  - WITHIN N0: reproduced by random lines with the paragraph's make-up.
  - EXCEEDS N0 and WITHIN N1c: built in by the labelling.
  - EXCEEDS N1c and WITHIN N1: carried by the exact suffix strings.
  - EXCEEDS N1 (T1–T3): vocabulary similarity beyond the endings, which may be nearness of lines rather than mode.
- **Which arm decides.**
  - Withdrawals: the registered arm (corrected order for C1258).
  - "Stands" for C1229 or C1231: both arms must agree.
  - The text-sorted arm shows what the registered evidence was, not what holds.

## Dispositions (registry changes only at bookkeeping, on the user's word)
- **C1229.**
  - If its own statistics are REPRODUCED BY RANDOM LINES (registered arm): the two-clusters-per-paragraph claim is
    withdrawn (null-driven demotion).
  - The row keeps its other measurements: the suffix gradient, the piecewise test and the FL-reset test.
  - The line-heterogeneity result is added.
- **C1231.**
  - If its own statistics (gsil, F) are REPRODUCED (registered arm): the universality claim is withdrawn as registered.
  - **Pre-written for the expected MARGINAL:** "C1231's decision statistics are reproduced by random lines. The global
    refit silhouette and the cluster gap show a small excess, reported with D, the PREFIX reading, the interior
    statistics and the shape test. The lines are not shown to fall into two types."
  - The row stands only if clustering EXCEEDS in both arms and the shape test separates discrete from continuous.
- **C1258.**
  - The line-order flaw is recorded whatever the outcome.
  - Tracks claim (T6 family, T5, T1–T3), on the corrected registered arm:
    - TWO TRACKS NOT SUPPORTED: withdrawn as a structural claim.
    - MIXED: scope note.
    - MODE-SPECIFIC: stays, with the line-order correction and a note that its label is a split of a continuous
      quantity unless Part 1's shape test says otherwise.
  - Cross-mode coupling (T4): per its own label.
- **Rows that use the Mode A/B label** (C1230, C1246, C1256, C1259, C1260, C1279, C1290, C1309, C1339–C1341, C1345,
  C1410, C1422, C1423, C1451, C1515, C1544). Not tested here.
  - Unless Part 1 clustering EXCEEDS in both arms, each gets a scope note: "Mode A/B is a split of the lines' terminal
    share; it is not shown to be a line type (PHASE_795)".
  - C1259 and C1260 also get the line-order flag.

## Calibration, dry run, lock
- **Calibration** (`--calib`; seeds separate from the locked run). It produces:
  - weights per arm and gap (bisection, 16 steps of 20 replicates);
  - N0 (1,000) and plants (200 per gap);
  - g_reg and w_reg;
  - the two-type plant at g_reg (200) and the continuous plant's σ (bisection, 12 steps of 30 replicates);
  - the T6 certification.

  It uses no real-data value except the two public cluster gaps. The constants are then written into `run795.py`,
  with `CALIB_SET`.
- **Dry run** (`--dry`). The locked pipeline on data replaced by one N0 replicate, with 200 null replicates and 50
  plants. It is a plumbing check: a single MARGINAL there is expected about 10% of the time.
- **Locked run** (`--locked`):
  - Part 1, per arm: N0 and N0f (1,000 each, full and interior), and the plants (200 each).
  - Part 2, per arm: N0, N1c and N1 (1,000 each).
  - 4 workers at Idle priority; at least 6 GB must be free.
  - `check_lock` refuses if a locked result or log exists, if any constant is missing, or if a hash differs.
- **Crash rule.**
  - A crash before any replicate is logged: delete the empty log and rerun.
  - A later crash: `--locked --resume` reuses the logged replicates with the same seeds and runs the rest. The resume
    is recorded in the results and disclosed.

## Calibration results (before the lock): constants set
`results/calib/` (`calib_results.json`, `calib_stages.json`, `calib_stdout.txt`). No real-data value was used except
the two public cluster gaps.

| | Registered | Current |
|---|---|---|
| Weights w for gaps 0.05 / 0.10 / 0.125 / 0.15 / 0.175 / 0.20 / 0.275 | 1.144 / 1.317 / 1.407 / 1.512 / 1.608 / 1.717 / 2.160 | 1.130 / 1.250 / 1.321 / 1.397 / 1.491 / 1.562 / 1.885 |
| Cluster-gap curve (gap 0 → 0.275) | 0.241 → 0.340, rising | 0.276 → 0.356, rising |
| **g_reg** (w_reg) | **0.155** (1.531) | **0.134** (1.348) |
| Continuous plant (μ, σ) | (−0.085, 0.446) | (−0.060, 0.298) |
| Two-type plant at g_reg: clustering power (either primary, p ≤ 0.005) | **0.235** | **0.085** |
| Two-type plant at g_reg: D power (p ≤ 0.01) | 0.935 | 0.42 |
| Plant D power at gaps 0.10 / 0.15 / 0.20 | 0.29 / 0.89 / 1.00 | 0.12 / 0.67 / 0.98 |
| Plant clustering power at gaps 0.10 / 0.15 / 0.20 / 0.275 | 0.05 / 0.13 / 0.55 / 1.00 | 0.04 / 0.11 / 0.41 / 0.94 |

- **Pre-lock fact.** Both arms' clustering power at g_reg is below 0.5. By the power rule, the record will state that
  C1229's and C1231's clustering statistics cannot detect two line types of the size the registered numbers imply,
  whatever the real values.
- **D at g_reg.** It is well powered in the registered arm and weakly powered in the current arm (0.42).
- **T6 certification** (200 nearness plants × 200 N1 replicates each). T6 is the primary in both corrected arms.

| Arm | c (excess 0.014 / 0.03) | False rate T6 | T6s | T6h |
|---|---|---|---|---|
| registered | 0.0317 / 0.0704 | 0.010 / 0.005 | 0.005 / 0.005 | 0.010 / 0.000 |
| current | 0.0313 / 0.0676 | 0.025 / 0.020 | 0.020 / 0.015 | 0.010 / 0.010 |

## Dry run (before the lock, final code): passed
`results/dryrun/`, `results/dryrun_stdout.txt`. The data were replaced by one N0 replicate; 200 null replicates and
50 plants were used.
- **Part 1, both arms:**
  - TWO MODES NOT DISTINGUISHED;
  - C1229 and C1231 own statistics REPRODUCED;
  - heterogeneity NO EXCESS;
  - size EXCLUDED, as expected for data with no line types;
  - shape NOT DISTINGUISHABLE.
- **Part 2, all three arms:** TWO TRACKS NOT SUPPORTED; T4 REFLECTS PARAGRAPH MAKE-UP.
- Of the classified labels, one was MARGINAL (current T3B against N0, p 0.035) and none EXCEEDS.
- **T4SAME (descriptive), corrected registered arm.** It fell below all 200 nulls: 0.189 against a mean of 0.265.
  - The value was checked. The dry "real" is a legitimate N0 draw, reproduced exactly with the same procedure as the
    nulls.
  - 600 fresh N0 draws of the real data give a mean of 0.264, SD 0.023 and a minimum of 0.203. The dry value is a
    rare draw (about −3.3 SD), not a code fault.
  - T4SAME stays descriptive and enters no rule.

## Limits
- Paragraph-level nulls only; between-paragraph and folio structure is not tested.
- No positive control for Part 2: a WITHIN says the registered evidence is reproduced, not that no tracks exist.
- The plant's type share is fixed at 0.40 with independent lines. Persistent types (C1423) are not planted; D and the
  shape statistics do not depend on order.
- Discrete and continuous may not be separable at this line length. The shape test reports whether they are.
- Kernel letters (k, h, e) are measured as letters; the kernel reading is withdrawn (C2082).
- The line-order flaw in C1259, C1260 and paragraph_termination_trigger is flagged, not tested.

## Revision record
- **v1 → v2.** The lean-expert design audit gave ten required edits, all applied:
  1. A corrected-order arm (C1258's text sort of line numbers).
  2. The size test at g_reg instead of 0.275.
  3. Disclosure that both Part 1 clustering verdicts were known, and a MARGINAL disposition written in advance; each
     row judged on its own statistics.
  4. N0f, the PREFIX-family null; a "stands" needs both arms.
  5. Interior-line statistics.
  6. Certification of T6 against a nearness plant, with the fallbacks T6s and T6h.
  7. N1c, the category null, and revised Part 2 rules.
  8. The C1258/C1231 category mismatch stated.
  9. Lock robustness: hashes, constants, replication asserts, the crash rule.
  10. Disposition wording: "not shown to be a line type"; C1258 decided by component.

  Optional suggestions taken: T6A/T6B, T7, ADJ, T4SAME, the position-stratified plant, arm-specific seeds and the
  monotonicity check. Not taken: type shares 0.25 and 0.50; a positive control for Part 2.
- A shape test was added: a continuous plant matched in D, and KURT. It asks whether discrete types and a continuous
  spread can be told apart.
- **v1 calibration** (`results/calib_v1/`): plant weights for gaps 0.05–0.275, N0 distributions and plant power under
  the v1 design. It is superseded and kept for provenance.
- **v2 calibration, first attempt, stopped** (`results/calib_v2_stopped/`). It was stopped at 01:25 on 2026-12-02 for
  a machine hold requested by another session. Finished by then:
  - registered: g_reg 0.1552, w_reg 1.531, continuous σ 0.446;
  - current: g_reg 0.1342, w_reg 1.348, σ 0.298;
  - registered certification at c for excess 0.014: false MODE-SPECIFIC rates T6 0.01, T6s 0.005, T6h 0.01.

  A stage cache was then added (`results/calib/calib_stages.json`; valid only for identical code and settings), and
  the calibration was rerun from the start with the same seeds.
