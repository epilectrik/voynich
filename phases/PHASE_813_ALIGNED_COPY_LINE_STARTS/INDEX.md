# PHASE_813 — Does copy-and-modify generation with aligned starts reproduce Currier B's line-start dependence (PHASE_811)?

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). Registered as C2117 (Tier 2). The verbatim scope note on C2115; the cross-reference on C2116 with its not-tested list updated; the note on C2077. The line-start dependence is no longer cited for the Tier-0 negative clause or against copy-and-modify generation. Tier 0 unchanged. The status lines below are as recorded at the run.

**Status:** RUN (2026-12-11). Written up after a lean-expert results check (`results/audit/lean_results_check.md`,
findings 1–14, all adopted). Bookkeeping awaits the user's word.
- **Lock.** Tag `phase813-lock` (afe9730a); lock amendment 1 at `phase813-lock2` (9fc91af1), with its correction
  (25dc3297). The amendment changed only how `run813.py` holds the members (PRE_REGISTRATION §11).
  - Two lean-expert audits came first: a design audit (D1–D15, 3 blocking) and a confirmation pass (E1–E12, 1
    blocking).
  - A rule check on three B-derived plants ran on the final code (cal813 v3; written expectations met, SUB_35's label
    partly, §6).
  - A scrambled smoke (Java determinism 12 of 12 per ensemble; measurement 60 of 60) and a timing smoke followed.
- **Run.** Attempt 1 was stopped by Claude Code for low system memory (§11). Attempt 2 ran once, on the user's word
  (6,548 s, 4 workers, Idle priority).
  - It ran at 25dc3297, one commit after `phase813-lock2`; that commit changed no input file. None of the 63 input
    checksums changed.
  - **It reproduces attempt 1 exactly:** the five generated-file hashes, the skeleton and layout hashes, B's reference
    blocks, and the 250 ts_page rows attempt 1 had measured (250 of 250 identical, timing fields excluded;
    `results/audit/compare_attempt1_813.txt`).
  - Raw results were committed before this write-up (02a71457).
  - **After the run,** the gitignored member files were overwritten by an accidental restart during the results check.
    They were regenerated from the locked seeds and are SHA-256 identical to the run's
    (`results/audit/lean813_restore_gen_log.txt`). The committed log, truncated by the same restart, was restored from
    git. No committed result was affected.
- **Origin.** Proposed after PHASE_812 left aligned copying and the authors' released code untested. The user agreed
  ("yeah keep going", 2026-12-11).
- **Blindness.** B's values were known (PRE_REGISTRATION §2). A disclosed pilot at a different p 1.00 dose (the v1
  wrapper) suggested the top dose's direction, so the REPRODUCED reading at the top dose is not blind in direction.
  The v3 top dose was not piloted. The released settings and the p 0.25/0.50 doses were measured blind on G2/ASYM.

## Question

PHASE_811 found that in Currier B paragraph interiors a line's first glyph depends on the line above's, beyond the
same-start avoidance (C2101), and that the dependence is directional. PHASE_812 found that none of seven rival
generator ensembles reproduces it. Two items were left open there: copying that takes a line's start from the start of
the line above, and Timm & Schinner's own released code.

PHASE_813 runs the authors' released generator (GitHub TorstenTimm/SelfCitationTextgenerator, commit a6ede220, MIT;
the authors' classes unmodified) on B's skeleton:
- in its released settings (the default `page` source chooser and the released `position` option);
- in a stress setting (not a published form): at each interior line start, the start of the line above is offered as
  the source with probability p (0.25, 0.50, 1.00), then morphed by the authors' rules.

- **Q1.** Does it reproduce B's G2 and ASYM (PHASE_812's label rule, z at the skeleton's size; per-pair rule E1)?
- **Q2.** Does it reproduce the rest of B's line-start profile: lag 2 (P1), confinement to start-to-start (P3), and,
  descriptively, same-start avoidance (P2)?

"Copying" here always means copy-and-modify (self-citation) generation, never copying the manuscript from an exemplar.

## Result

B's reference with the run's seed: G2 z +5.76, ASYM z +3.07; 448 off-diagonal FK start pairs; per-pair excess 0.174
(G2) and 0.052 (ASYM). Each ensemble has 1,000 members, all measured (0 generator errors, 0 bad members).

| Ensemble | Interior aligned share | Off-diagonal FK pairs, median (÷ 448) | G2 z: median [q05, q95], max, n ≥ B | ASYM z: median, max, n ≥ B (p2) | Label |
|---|---|---|---|---|---|
| ts_page (released default) | 0 | 383 (0.85) | −0.11 [−1.57, +1.72], +4.50, **0** | −0.17, +4.05, 3 (0.008) | NOT REPRODUCED (B above) |
| ts_position (released option) | 0 | 401 (0.90) | +0.06 [−1.45, +1.77], +3.44, **0** | −0.08, +3.51, 4 (0.00999) | NOT REPRODUCED (B above) |
| ts_align25 (stress, p 0.25) | 0.18 | 343 (0.77) | +0.50 [−1.27, +2.29], +4.30, **0** | +0.07, +4.00, 7 (0.016) | NOT REPRODUCED (B above) |
| ts_align50 (stress, p 0.50) | 0.36 | 306 (0.68) | +1.27 [−0.50, +3.24], +5.09, **0** | +0.33, +4.45, 10 (0.022) | NOT REPRODUCED (B above) |
| ts_align100 (stress, p 1.00) | 0.72 | 231 (0.52) | +4.10 [+1.84, +6.59], +9.32, 132 (0.27) | +1.69, +5.83, 154 (0.31) | **REPRODUCED** |

The R15 coding gives the same label in every ensemble, so the scale check did not fire. The excess guard did not fire:
B's G2 excess (77.8, FK) lies above every member's in the four B-above ensembles (member maxima 43.1–56.5). The
lean-expert re-derived every label, placement, per-pair reading and the implication independently, and all agree.

**Members at or above B** (outside needs at most 4 of 1,000; results check finding 4):

| Ensemble | G2 z | ASYM z | G2 per pair | ASYM per pair | Per-pair reading (§7, E1) |
|---|---|---|---|---|---|
| ts_page | 0 | 3 (outside) | 0 | 3 (outside) | separated on G2 and ASYM |
| ts_position | 0 | 4 (outside, at the bar) | 0 | 7 (tail, B high) | separated on G2 |
| ts_align25 | 0 | 7 (tail, B high) | 0 | 8 (tail, B high) | separated on G2 |
| ts_align50 | 0 | 10 (tail, B high) | **4 (outside, at the bar)** | 29 (tail, B high) | separated on G2 |
| ts_align100 | 132 | 154 | in band (p2 0.65) | in band (p2 0.87) | REPRODUCED; not applicable |

- G2 carries all four B-above labels. On ASYM (the amount of asymmetry), B is outside only ts_page, and ts_position on
  z only.
- **ts_align50 is separated per pair exactly at the bar.** 4 of 1,000 members lie at or above B's per-pair G2 excess
  (member maximum 0.185 against B's 0.174), so p2 = 10/1001 = 0.00999 against the bar of 0.01. Under the locked rule
  this stands as separated. One more member would have made it count as TAIL. It was not re-drawn.

### Q1 readings (pre-written, PRE_REGISTRATION §7)

- **ts_page and ts_position (released settings): NOT REPRODUCED (B above), separated.** "This setting does not produce
  B's start-to-start dependence at B's z on the skeleton, nor at B's dependence per off-diagonal pair on G2_FK and
  ASYM_FK (ts_page) / G2_FK (ts_position). B lies beyond all but at most 4 of its 1,000 members."
  - ts_position's ASYM per pair is in the tail (B high, 7 at or above).
  - Both ensembles are null-like on G2 and ASYM (medians −0.11/−0.17 and +0.06/−0.08).
  - The result describes the authors' released generator on B's layout. It does not describe Timm & Schinner's
    hypothesis in general, and it adds no ground to C2077.
- **ts_align25 and ts_align50 (stress): NOT REPRODUCED (B above), separated on G2_FK.** Same sentence, G2_FK only.
  ASYM per pair is in the tail (B high) in both. For ts_align50 the separation rests on 4 members at the bar (above).
- **ts_align100 (stress, realised aligned share 0.721 on interior lines, forced 0.00006): REPRODUCED.** "This setting
  produces start-to-start dependence, with a directional asymmetry, at B's z (G2 z +5.76, ASYM z +3.07) on the
  skeleton, by its own mechanism."
  - B sits in the members' upper band, not at their centre: about the 87th percentile on G2 (median +4.10 [+1.84,
    +6.59]) and the 85th on ASYM (median +1.69 [−0.23, +3.84]).
  - **Per pair, in band on both.** On G2 the members' median is above B's (0.212 [0.091, 0.340] against 0.174). On
    ASYM it is about equal (0.046 [−0.006, 0.107] against 0.052). The members have about half B's off-diagonal pairs
    (r 0.52).
  - ASYM measures how much asymmetry there is, not which way it runs. Which cells carry it is the descriptive cell
    table below, not part of the label.
  - No qualifier is outside. G2_B4 is in the tail (19 of 1,000 at or above B, p2 0.040); it is not a qualifier flag.
  - The top dose's direction was suggested by the disclosed pilot at a different dose (§2), so this reading is not
    blind in direction.

### Q2 readings (pre-written)

In all five ensembles, P1 (lag 2) and P3 (confinement) are in band, and P2 (same-start ratio) is outside with B below.

| Ensemble | P1 G2L2_FK, p2 | P3 X_ROW_S_FK, p2 | P2 SAME_RATIO: members' median; minimum (B 0.555) |
|---|---|---|---|
| ts_page | 0.87 | 0.40 | 1.017; 0.807 |
| ts_position | 0.89 | 0.70 | 1.096; 0.861 |
| ts_align25 | 0.92 | 0.36 | 1.253; 1.028 |
| ts_align50 | 0.96 | 0.35 | 1.421; 1.173 |
| ts_align100 | 0.37 | 0.32 | 1.551; 1.306 |

- For every ensemble: "not distinguished on lag 2 and confinement"; it "differs only in same-start avoidance, which
  C2101 already registers and which this generator lacks by construction; not a new separation."
- At ts_align100 the members carry a positive median lag-2 link (G2L2 median +1.05 [−0.62, +3.19]; 816 of 1,000 at or
  above B's +0.10). B is in band, so this is "not distinguished", not "differs on lag 2".
- P2 is measured on interior lines of the H skeleton; 0.555 is not C2101's ratio.
- Never "reproduces the profile".

### Implication (pre-written §7; fires)

`run813.json` `implication`: fires True; ensembles counting as TAIL: ts_align100; UNRESOLVED: none; the "every
ensemble" sentence is not allowed. The trigger is a stress setting with a label other than B above. Neither released
setting triggers.

- PHASE_811's dependence does not by itself separate B from copy-and-modify generation with aligned starts.
- **From now on, no text may say that the line-start link argues against copy-and-modify generation.** This binds the
  released-setting results too.
- PHASE_811's Tier-2 row carries the pre-written scope note (below). PHASE_812's row gets a cross-reference with the
  same facts.
- No profile reading weakens, conditions or reverses this. The profile results stand beside it as separate
  measurements, with P2 attributed to C2101.

## Descriptive (not calls)

- **Dose series** (§5.4 descriptive; members' medians). No copying rate for B is estimated or interpolated from it, and
  B is not placed between doses.

  | Ensemble | Interior aligned share | A keeping the first glyph above (interior) | G2 z | ASYM z | G2 per pair | Off-diagonal pairs |
  |---|---|---|---|---|---|---|
  | ts_page | 0 | — | −0.11 | −0.17 | −0.003 | 383 |
  | ts_align25 | 0.18 | 0.68 | +0.50 | +0.07 | 0.017 | 343 |
  | ts_align50 | 0.36 | 0.67 | +1.27 | +0.33 | 0.048 | 306 |
  | ts_align100 | 0.72 | 0.66 | +4.10 | +1.69 | 0.212 | 231 |

  - The run's keep-first-glyph shares (0.66–0.68) are slightly above the locked §8 figure (0.64–0.67, from the
    confirmation pass's seeds 1–8). §8 is left as locked.
  - The per-pair G2 excess rises about 4.4-fold from share 0.36 to 0.72. Its mechanism was not tested.
- **Cell pattern** (§5.4 descriptive; not part of the label, and it does not qualify REPRODUCED).
  - B's largest off-diagonal start-pair cells (excess over the null mean, FK labels): d→q +8.66, q→sh +7.93, y→d
    +6.70, q→ch +5.97, q→o +2.83, t→p +2.81.
  - ts_align100's largest ensemble-mean cells: o→y +8.62, y→o +3.18, o→q +2.83, OTHER→d +2.63, ch→o +2.53, y→q +2.29.
    At B's six cells its ensemble mean lies between −0.86 and +0.46. The other stress doses show the same pattern at
    lower amplitude.
  - Post hoc (results check, not pre-registered): the off-diagonal cell-table correlation with B is +0.015 for the
    ensemble mean, median +0.010 [q05 −0.105, q95 +0.126] over members.
  - Limits: the tables use B's FK labels, so the members' other glyphs pool into OTHER. No inference is drawn. Reading
    this as "REPRODUCED only in magnitude, so B is unlike copying" would be an asymmetric update, conceived after the
    label. A cell-pattern test would need its own pre-registration (a locked statistic, a calibration on B-derived
    plants, stated power), and it could not re-decide this phase's implication.
- **Pilot against run.** The v1 pilot at p 1.00 (six members, 89% aligned and 11% forced starts) gave G2 +4.75…+8.68
  and G2L2 +0.41…+4.46. The v3 run's top dose (72% aligned, no forced starts) gives G2 median +4.10 and G2L2 median
  +1.05, in band with B.
- **Not read.** The log lists N_B4 and ASYM_TRIM flags for the B-above ensembles. Qualifiers are read only for
  REPRODUCED or TAIL, so these are never reported as "differs in N_B4 / at the interior ends".

## Rule check (pre-lock; PRE_REGISTRATION §6)

Three B-derived plants, R = 200, expectations written in `cal813.py` before the first run:
- **SUB_35** (B with each paragraph of 7 or more lines kept with probability 0.35): z falls with the pair count while the per-pair excess stays
  put (B per pair in band). Label TAIL, scale-dependent (FK B above; R15 TAIL), so the expectation on the label was met
  only partly.
- **ALIGN_25** (B, each line after a paragraph's first takes the first word of the line above with p 0.25): TAIL (B high); G2 per pair in the tail.
- **ALIGN_50** (p 0.50): NOT REPRODUCED (B above); separated on G2 per pair.

So a B-above call can be a pair-count effect (SUB_35), which the per-pair rule guards against, and copying the start
above into B dilutes B's own per-pair dependence (ALIGN plants).

## What this does not show (PRE_REGISTRATION §8; results check findings 6, 8, 9)

- **No exclusion and no re-admission.** C2077 stands on its own kills (K2, K4), not re-tested here; C2080 and C2096 are
  untouched.
- **Not a production claim.** REPRODUCED at the top dose is not evidence that Currier B was produced by aligned
  copying, and B's dependence is not "explained by" copying.
- **Not a rate.** No copying rate for B is estimated, and B is not placed between doses. The doses are fixed, not
  fitted; the realised shares are 0.18, 0.36 and 0.72, not p.
- **The stress settings are not published forms.** They test the mechanism, not the authors' claim. The one-offer dose
  is selective: about 30% of offers fail the authors' checks, so realised copies are enriched for copyable starts.
- **Released settings.** The result describes the authors' released generator on B's layout: B's line lengths in
  words, page and paragraph breaks imposed; one seed line (the released default); the released `slim` morpher with
  default probabilities. Other configurations, and the authors' published description as such, are untested.
- **What G2 and ASYM see.** About two thirds of aligned copies keep the first glyph above and fall on the diagonal,
  which N holds fixed. G2 and ASYM see the remaining third and the other starts.
- **Not the profile.** Lag 2 and confinement are "not distinguished"; that is not "reproduces the profile".
- **Cells and direction.** The cell pattern is descriptive. Nothing here says the cells or the direction match or
  differ in a sense that qualifies a label.
- **Cause.** Nothing about what produces B's dependence. No mechanism, message or operational reading.

## Registry entry (decided 2026-12-11 under the user's 2026-12-10 delegation; entered at the next bookkeeping)

**New Tier-2 row** (measurement about generators). Not echo-class: it relates no feature to a referent. Entered with
the pending PHASE_811 and PHASE_812 rows. Wording from the results check:

> **Timm & Schinner's released self-citation generator, run on Currier B's skeleton, does not reproduce PHASE_811's
> line-start dependence in its released settings; with the start of the line above offered at every line start (a
> stress setting) it does, on G2 and ASYM z** (PHASE_813; measurement about generators; pre-registered, locked at
> `phase813-lock`, amendment 1 at `phase813-lock2` (member streaming only); rule checked on three B-derived plants;
> B's values known; the top dose's direction suggested by a disclosed pilot at a different dose).
>
> **Set-up.** The generator is GitHub TorstenTimm/SelfCitationTextgenerator, commit a6ede220, with the authors' classes
> unmodified. It is driven on the H-track P skeleton: B's line lengths in words, page and paragraph breaks imposed, one
> seed line, the released slim morpher. Each ensemble has 1,000 members. The run uses PHASE_811's statistics and null
> N (exact hybrid sampler) and PHASE_812's label rule. B's reference: G2 z +5.76, ASYM z +3.07, 448 off-diagonal start
> pairs.
>
> **Released default (page chooser) and the released position option.** NOT REPRODUCED (B above) in both codings.
> - z: 0 of 1,000 members at or above B on G2 in each; on ASYM 3 and 4.
> - Per off-diagonal pair: B above all members on G2. On ASYM, B is outside for the page chooser (3 at or above); for
>   the position option ASYM per pair is in the tail (7).
>
> **Stress setting** (one aligned offer per line start; not a published form).
> - p 0.25 and p 0.50 (realised aligned shares on interior lines 0.18 and 0.36): NOT REPRODUCED (B above), separated
>   per pair on G2 only. Per pair, 0 and 4 of 1,000 members lie at or above B; the latter is at the bar.
> - p 1.00 (realised share 0.72; 0.52 of B's off-diagonal pairs): REPRODUCED in both codings. B is at about the 87th
>   and 85th percentiles of the members on G2 and ASYM. Per pair, B is in band on both.
>
> **Profile.** Lag 2 and confinement are not distinguished in any ensemble. B's same-start ratio on these interiors
> (0.555) is below every member of every ensemble. That is C2101's avoidance, which this generator lacks by
> construction.
>
> **Scope.** The dependence is not evidence against copy-and-modify generation with aligned starts. This is not
> evidence that Currier B was produced this way. No generator is excluded or re-admitted; C2077 stands on its own
> kills, not re-tested here. No copying rate is estimated. Other morphers, seed lines and layouts are untested.

**Scope note on PHASE_811's row** (pre-written §7, stress trigger; slots filled; verbatim):

> "PHASE_813: copy-and-modify generation with the start of the line above offered as source (Timm & Schinner's
> released morph rules on B's layout; stress setting ts_align100, realised aligned share 0.72, 0.52 of B's
> off-diagonal pairs) gives REPRODUCED on this row's G2/ASYM z. The dependence is not evidence against copy-and-modify
> generation with aligned starts. This is not evidence that Currier B was produced this way; no generator is excluded
> or re-admitted."

**Cross-reference on PHASE_812's row:**

> [PHASE_813 (C2xxx): Timm & Schinner's released generator on B's layout, in its released settings (page and position
> choosers): NOT REPRODUCED (B above), separated per pair on G2 (the page chooser also on ASYM). With the start of the
> line above offered at every line start (stress setting ts_align100; realised aligned share 0.72 on interior lines;
> 0.52 of B's off-diagonal pairs): REPRODUCED on G2/ASYM z. The dependence is not evidence against copy-and-modify
> generation with aligned starts. No generator is excluded or re-admitted.]

In PHASE_812's scope sentence, "Not tested: vertical (aligned) copying, … Timm & Schinner's published description"
becomes "vertical (aligned) copying and the authors' released code: see PHASE_813; the published description as such
is not tested".

**Note on C2077** (cross-reference only; changes nothing):

> [PHASE_813 (C2xxx): the authors' released code, run on Currier B's skeleton, does not reproduce PHASE_811's
> line-start dependence in its released settings; a stress setting with the start above offered at every line start
> does. This bears on neither K2 nor K4 and changes nothing here.]

**No change** to the Tier-0 sentence or its basis, to C2077's status, C2080, C2096 or C2101. The Tier-0 negative clause
("not reproduced by copy-and-modify generation") rests on C2077, not on the line-start dependence. From now on the
line-start dependence may not be added to that basis or cited in support of that clause. The clause is not
contradicted: ts_align100 is tested on one statistic family and is not a published form. Any re-wording of the Tier-0
sentence is the user's decision; none is proposed.

**The registry must not say:**
- that the line-start dependence argues against copy-and-modify generation, or supports the Tier-0 negative clause;
- that copying, Timm & Schinner's method, or any setting is excluded or "effectively excluded";
- that ts_align100 reproduces B, or B's line-start profile;
- any copying rate for B, or any placement of B between doses;
- that B lies beyond every member on ASYM, or "beyond every member" for ts_align50 per pair;
- that the cell pattern differs or matches in any sense that qualifies the label;
- any mechanism, message or operational reading.

## Files

- `PRE_REGISTRATION.md`: the locked design (v3) and lock amendment 1 (§11).
- `java/`: `SkeletonDriver.java` (drives the authors' classes on B's skeleton) and `AlignStartChooser.java` (the stress
  chooser).
- `scripts/lsq813.py`: the library; `scripts/exact813.py`: the exact and hybrid samplers; `scripts/run813.py`: the
  run; `scripts/cal813.py`: the rule check.
  - Stale docstring: `run813.py`'s `index_members` still says attempt 1 was stopped "before any member was measured".
    §11's correction says 250 were measured. The file is checksum-locked and was not edited.
- `scripts/audit/`: `test_exact813.py` (T1–T4), the design audit's and confirmation pass's checks (`lean813_*.py`,
  `lean813c_*.py`), `compare_attempt1_813.py`, and the results check's `lean813_results_check.py` and
  `lean813_restore_gen.py`.
- `results/run813.json`, `run813_members.json`, `run813_log.txt`: the locked run (attempt 2).
- `results/cal813*`: the rule check v3. `results/input_checksums813.json`: the lock checksums.
- `results/audit/`:
  - `lean_design_audit.md`, `lean_confirmation_pass.md`, `lean_results_check.md` (with its logs);
  - `attempt1/`: attempt 1's record, log and its 250 measured ts_page rows;
  - `compare_attempt1_813.txt`, `run813_stdout.txt`;
  - the rule check v1, the smoke and timing outputs, and T1–T4's logs.
- `external/timm-selfcitation` (commit a6ede220), `external/jdk17`, `external/phase813_gen` (the generated members):
  gitignored.
