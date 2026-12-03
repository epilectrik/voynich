# PHASE_795 — Are the two suffix modes of B lines (C1229, C1231) and the mode "tracks" (C1258) beyond random lines?

**Status:** COMPLETE (bookkeeping done in v7.48, 2026-12-02). Registered as C2110 (Tier 2). Dispositions applied:
C1229 and C1231 to Tier 3; C1258 retracted; a scope note on the rows that use the Mode A/B label (the pre-registered
list plus C1236, C1267, C1379, C1382, C1384, C1385, which also use it); C670, C673, C681, C1031 notes; a note on
C1423 (its 50% baseline is not its own null). The results check found the same line sort in the Phase 450 and
Phase 460 scripts: C1256, C1257 and C1308-C1312 carry a line-order flag (not re-tested). A lean-expert check of
the wording against the locked results was run first; its 17 required corrections are in the rows.

**Question.** C1229 and C1231 registered that B paragraphs contain two kinds of line by word ending: "Mode A"
(terminal-heavy) and "Mode B" (bare-heavy). C1258 registered that the two kinds form two coupled tracks. About 20 more
rows use the label. None was tested against random lines. Two questions:
- Do lines cluster into two ending types beyond a within-paragraph shuffle of the same tokens?
- Do C1258's track results exceed what the labelling builds in?

**Lock.** Tag `phase795-lock` (a5b9c321). Pre-registration v2 after:
- a scratchpad diagnostic (Part 1 not blind, disclosed);
- a lean-expert design audit (ten required edits, all applied);
- a calibration (constants set; T6 certified against a nearness-only plant);
- a dry run.

The calibration was stopped once for a machine hold and rerun from the start with the same seeds. Part 2 was blind;
the locked run was not resumed.

## Found in the audit: C1258's loader orders lines wrongly
- `parallel_mode_tracks_test.py` sorts line numbers as text, so '10' comes before '2'. Under the registered parser,
  104 of 174 paragraphs are out of order. In f26r, for example, line 10 becomes the header.
- So C1258's "adjacent" pairs, its last-line exclusion and its paragraph splits are partly wrong.
- With numeric order the set is 187 paragraphs instead of 173.
- The same sort is in the scripts of C1259 (gradient_decomposition.py), C1260 (mode_b_state_tracking.py) and
  paragraph_termination_trigger.py. Those rows are not re-tested here.

## Replication
- The suffix parser changed after these rows were registered (C1957, 2026-04-05; 7,794 of 23,096 B tokens parse
  differently). The registered parser is therefore kept as an arm: git 90ddca37, stored verbatim with its hash.
- Under it, every registered value reproduces exactly:
  - C1229: 55/57 paragraphs, silhouette 0.4586.
  - C1231: 55 paragraphs, 635 lines, F 4.56, silhouettes 0.293 and 0.428, the registered centroids.
  - C1258: within-B Jaccard 0.197, within-A 0.174, kernel 0.874, FL 0.572, A→B 0.189, B→A 0.208, within 0.188 against
    cross 0.164; 315/509 within pairs and 425 cross pairs.

## Results, Part 1: do lines fall into two ending types?
Nulls: N0, tokens shuffled among a paragraph's body lines (line lengths kept); N0f, the same within PREFIX family.
1,000 replicates each. Registered arm (decides) and current arm.

| Statistic | Registered: real / N0 mean / p | Current: real / N0 mean / p |
|---|---|---|
| C1229 mean silhouette | 0.4586 / 0.4613 / 0.61 | 0.4661 / 0.4644 / 0.44 |
| C1229 share of paragraphs with "two modes" | 55/57 / 0.967 / 0.71 | 0.947 / 0.972 / 0.93 |
| C1231 global refit silhouette | 0.4281 / 0.4066 / **0.017** | 0.4317 / 0.4266 / 0.30 |
| C1231 silhouette, paragraph labels | 0.2925 / 0.2615 / 0.14 | 0.2766 / 0.2352 / 0.064 |
| C1231 F | 4.56 / 3.87 / 0.18 | 4.01 / 3.36 / 0.11 |
| C1231 cluster gap | 0.2749 / 0.2412 / **0.009** | 0.2972 / 0.2760 / 0.053 |
| D, line spread in terminal share | 1.221 / 1.013 / **0.001** | 1.146 / 1.011 / **0.018** |
| D, interior lines only | 1.173 / 1.016 / **0.015** | 1.113 / 1.017 / 0.10 |
| D against N0f (PREFIX family kept) | p **0.002** | p **0.005** |

- **C1229's own evidence is reproduced by random lines in both arms.** Random lines also "have two modes" in about 97%
  of long paragraphs, with the same silhouette.
- **C1231's own decision statistics (silhouette > 0.2 and F > 2) are reproduced by random lines in both arms.**
- **Locked clustering verdicts:**
  - registered: **MARGINAL** (refit p 0.017);
  - current: **TWO MODES NOT DISTINGUISHED FROM RANDOM LINES**.
- **Lines do differ in terminal share more than chance.**
  - Registered arm: D p 0.001. The rule's label is EDGE LINES ONLY, because the interior-only D has p 0.015, just
    above the 0.01 bar.
  - Current arm: MARGINAL.
  - The excess is not explained by PREFIX family in either arm.
- **Size.**
  - A two-type gap of g_reg (registered 0.155, current 0.134) is NOT EXCLUDED: 27% of plants (53% position-stratified)
    have D at or below the real value in the registered arm, 40% (58%) in the current arm.
  - The spread equals a true two-type gap of about 0.14 (registered) or 0.13 (current).
  - The registered gap of 0.275 is a k-means gap inflated by the split itself; random lines give 0.241.
- **Power (fixed before the lock).** At g_reg the clustering statistics catch real two-type lines only 20%
  (registered) or 7% (current) of the time. So they cannot detect two line types of the size the registered numbers
  imply, whatever the real values.
- **Shape.** A continuous spread matched in D cannot be told from two types: AUC 0.46–0.54 for every statistic. The
  real values sit inside both plant distributions.

## Results, Part 2: are there two tracks?
Nulls (1,000 replicates each):
- N0: whole-token shuffle within the paragraph;
- N1c: tokens shuffled only within the same C1258 suffix category, so the mode labels are unchanged;
- N1: tokens shuffled only among slots with the same exact suffix.

T6 is the primary. It compares same-mode and cross-mode adjacent pairs at the same distance; certified false rate ≤ 0.025.

| Statistic | Text-sorted (C1258's order) | Corrected order (decides) | Current parser |
|---|---|---|---|
| T1B, within-B vocabulary continuity (C1258's headline) | +0.018: EXCEEDS N0 (p 0.006), WITHIN N1c (0.37), N1 (0.35) | +0.014: WITHIN all (0.14 / 0.78 / 0.80) | WITHIN all |
| T2B, within-B kernel letters | EXCEEDS N0 (0.001), WITHIN N1c and N1 | MARGINAL N0, WITHIN N1c | WITHIN all |
| T5, within-mode against cross-mode (registered) | +0.024: MARGINAL N0, WITHIN N1c and N1 | +0.021: WITHIN all | WITHIN all |
| **T6**, same-mode against cross-mode, adjacent | +0.028: MARGINAL against all three | **+0.022: WITHIN all (0.19 / 0.08 / 0.17)** | WITHIN all |
| T4AB / T4BA, cross-mode kernel coupling | WITHIN N0 | WITHIN N0 | WITHIN / MARGINAL N0 |
| Verdict | MIXED | **TWO TRACKS NOT SUPPORTED** | **TWO TRACKS NOT SUPPORTED** |

- C1258's headline effect (Mode-B lines continue the previous Mode-B line's vocabulary) beats fully random lines only
  in the wrongly ordered data. Even there it is reproduced as soon as the lines keep their ending categories (N1c). The
  label is computed from the same tokens whose vocabulary is compared, so the effect is built in by the labelling.
- In the corrected order, no track statistic exceeds any null.
- The A→B and B→A coupling (T4) is what lines from the same paragraph show anyway: the original null shuffled
  partners across all paragraphs.
- **Descriptive:**
  - T6s (T6 within bins of profile distance) exceeds N1c in both registered arms (p 0.004, 0.006) and is MARGINAL
    against N1 (0.02, 0.04). Same-mode neighbours share slightly more vocabulary than cross-mode neighbours at matched
    profile distance, explained at most by the exact suffix strings.
  - The track prediction T7 (same-mode lines across an opposite-mode line) exceeds no null.

## Reading (pre-registered dispositions)
- **C1229.** Its two-clusters-per-paragraph claim is reproduced by random lines: withdraw as a null-driven demotion. Its
  other measurements stay (suffix gradient, piecewise test, FL-reset test). Add the line-spread result.
- **C1231.** Its decision statistics are reproduced by random lines: withdraw the universality claim as registered.
  Under the registered parser the global refit silhouette (p 0.017) and the cluster gap (p 0.009) show a small excess.
  That excess matches the line spread D: equivalent to a true two-type gap of about 0.14, or to an equal continuous
  spread. The lines are not shown to fall into two types.
- **C1258.**
  - Record the line-order flaw.
  - Tracks claim: TWO TRACKS NOT SUPPORTED in the corrected order. Under the original order its evidence is built in by
    the labelling (WITHIN N1c). Withdraw as a structural claim.
  - Cross-mode coupling: reflects paragraph make-up.
- **Rows that use the Mode A/B label** (C1230, C1246, C1256, C1259, C1260, C1279, C1290, C1309, C1339–C1341, C1345,
  C1410, C1422, C1423, C1451, C1515, C1544):
  - scope note: "Mode A/B is a split of the lines' terminal share; it is not shown to be a line type (PHASE_795)";
  - C1259 and C1260 also get the line-order flag.
  - Their numbers are not re-checked here. Most measure how ending share goes with other word features (C1338/C1341),
    and those correlations may stand as measurements without the "mode" name.

## What stands
- B lines in a paragraph are not all alike in word endings. The spread is a little larger than chance would give: about
  20% above the random-line value under the registered parser, less under the current one. It is not explained by
  PREFIX family.
- Whether that spread is two types of line or a continuum cannot be decided with 9-token lines. The test's own
  calibration shows this.

## Limits
- The nulls are paragraph-level; folio and between-paragraph structure are not tested.
- Part 2 has no positive control: WITHIN means the registered evidence is reproduced, not that no structure exists.
- The plants use type share 0.40 and independent lines.
- The heterogeneity label is EDGE LINES ONLY in the registered arm only because the interior D (p 0.015) missed the
  0.01 bar. The interior excess is real in size (1.17 against 1.02) but weaker.
- The current-arm size test is weakly powered (D power 0.42 at g_reg).

## Not done
- Bookkeeping: the dispositions above, a constraint row for PHASE_795, and the line-order flag on C1259/C1260.
- A re-test of C1259 and C1260 with corrected line order.

## Files
- `PRE_REGISTRATION.md`: design, calibration, dry run, revision record.
- `scripts/modes795.py`, `scripts/run795.py`, `scripts/voynich_registered_90ddca37.py` (the registered-era library).
- `results/phase795_results.json`, `phase795_log.txt`, `phase795_stdout.txt`.
- `results/calib/`, `results/dryrun/`, `results/dryrun_stdout.txt`; superseded `results/calib_v1/` and
  `results/calib_v2_stopped/`.
