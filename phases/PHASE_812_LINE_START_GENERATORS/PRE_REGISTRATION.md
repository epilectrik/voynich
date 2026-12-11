# PHASE_812 — Do the rival generators reproduce Currier B's line-start dependence (PHASE_811)?

**Status:** PRE-REGISTRATION v3, LOCKED at the tag `phase812-lock`.
- Audits: the lean-expert design audit (D1–D14, 3 blocking) and the confirmation pass (E1–E10, 1 blocking); see
  section 10.
- Rule check v3 run on the final code (section 6).
- No unscrambled generated member has been measured.

## 1. Question and origin

PHASE_811 (locked run, 2026-12-10) found the following in Currier B paragraph interiors:
- **Dependence.** The first glyph unit of a line depends on that of the line above, beyond a null that keeps each
  paragraph's count of same-start pairs (the C2101 avoidance).
- **Direction.** The dependence is directional.
- **Confinement.** It runs start to start only. Word 2 of the next line and the last word of the line above show
  nothing.
- **Lag 2.** Nothing two lines back.
- **Robustness.** It holds within blocks of at most 4 lines (N_B4).

On ZL: G2 z +6.38, ASYM z +3.76. On this phase's skeleton (H track, section 3): G2 z +5.95, ASYM z +3.15.

**Question.** Does any of the project's rival-generator ensembles produce this dependence and direction at B's
magnitude?
- **Ensembles.** The seven ensembles of PHASE_786's controls (C2101). An aligned-copying stress variant of the Timm
  port was considered and dropped before the lock (section 8; confirmation pass E5).
- **Origin.** Proposed to the user after PHASE_811. The user agreed on 2026-12-10.
- **If a generator produces it,** that generator's mechanism is enough for B's magnitude, and the dependence is no
  evidence against it. The mechanisms differ (section 2):
  - **Naibbe** enciphers a real Latin plaintext.
  - **The Timm port** copies a line's words, its first included, from uniformly chosen words of the line above or the
    folio's stream. It has no start-specific rule.
  - **The minimal device** has nothing linking a line's start to the line above.
  - **The continue grilles** carry the grille walk across the line break, from the end of one line to the start of
    the next.
  - **The reset grilles** place each line's start cell 1–3 rows below the previous line's start cell. This is a
    start-to-start rule on table positions, not on glyphs.
- **If none does,** B is outside these generators on two line-start measures (with C2101's avoidance). Whether the two
  measures are independent is not tested.

This is a measurement about generators. No message, meaning or mechanism claim about Currier B can come out of it.

## 2. What is already known, and what is not blind

- **Currier B's values are known.**
  - PHASE_811: ZL G2 z +6.38, ASYM z +3.76. H via `load_h`: +6.06 and +3.29.
  - On this skeleton, computed before the lock (rule check v1 and the design audit), using the run's reference
    seed and 500 draws:

    | Statistic | z |
    |---|---|
    | G2 | +5.95 |
    | ASYM | +3.15 |
    | ASYM_TRIM | +3.26 |
    | G2L2 | +0.07 |
    | X_S_S | +6.80 |
    | X_S_W2 | +1.06 |
    | X_W2_S | −0.59 |
    | X_L_S | +0.91 |
    | X_ROW_S | +0.74 (+0.89 with 300 draws, confirmation pass) |
    | G2_B4 | +5.60 |
    | ASYM_B4 | +2.92 |

  - B's FK coding is identical to its R15 coding (the same 10 glyphs), so these are B's values in both codings.
- **Generators.**
  - **PHASE_786** measured the same-start RATIO (the diagonal) on 10 members of each of the seven PHASE_786
    ensembles. B lay below all members of every ensemble (member ratios 0.81–1.24, B 0.64). That the reset grilles
    have a same-start EXCESS (1.08–1.24) was therefore known.
  - **PHASE_786's D1 negative control** placed B against minimal-device members on another statistic.
  - **No off-diagonal, directional, lag-2 or cross-position statistic** has been computed on any unscrambled member.
- **Composition and null-scale facts exposed before the lock** (none is an order statistic):
  - from the design audit and the smoke runs on scrambled members:
    - table size K under PHASE_811's pooling (Timm 12–19, the grilles 10–14, the minimal device 10–11, Naibbe 10–13);
    - interior start inventories (Timm led by `o`, `p`, `q`, `k`; grilles and Naibbe by `o`, `q`);
    - pair counts (493–497);
    - null means and null sds;
  - scrambled z:
    - smoke812 v1 and v2 printed one scrambled member per ensemble;
    - the pool smoke printed medians of 12;
    - one scrambled EXTENDED-reset member gave z +3.27 / +4.25;
    - a check on 60 scrambled members each (`scripts/audit/scramble_null812.py`) found sd 0.80–1.04 and no |z| > 3
      for EXTENDED reset or PUBLISHED reset, and 0.8% for Timm.
  - B's longest interiors (17, 21, 21, 22, 26 lines; confirmation pass).
- **The generators' line-start mechanics, read from code before any measurement.** These are expectations, not
  calls:
  - **Naibbe (stream layout).** Cipher tokens are poured into the skeleton. A line start is whatever token lands in
    slot 0, about 9 tokens after the previous start. Expected: null-like.
  - **Minimal device.**
    - Nothing couples slot 0 to the line above. Body lines are exchangeable within page × line type, which is close
      to N itself.
    - Expected: null-like. Residual drift from the sequential initialisation is possible.
  - **Timm port.**
    - A word is copied from a uniformly chosen word of the line above (p 0.25), uniformly from the folio's stream so
      far (p 0.7), or by a long geometric look-back (q 0.995). It is then mutated (p_exact 0.55; edits favour the
      word's edges, p_edge 0.39).
    - The original generator (`SELF_CITATION_HEAD_TO_HEAD/scripts/p2_battery.py`) also chooses the line-above
      source uniformly.
    - Whether Timm & Schinner's published description prefers aligned positions was not verified against the paper
      (audit D11). See section 8.
    - Expected: some dependence on the composition of the line above, with links from every position of the line
      above (X_ROW_S above zero). Copy chains may raise G2L2. Direction: open.
    - The COPY plant (section 6) suggests that copying from uniformly chosen positions builds diffuse links rather
      than start → start dependence.
  - **Grille, continue** (EXTENDED and STEELMAN, the two C2096 did not exclude).
    - The walk continues across the line break. Starts are about 10 columns apart, and the chain links only
      consecutive cells.
    - Expected: null-like on start → start. At most an X_L_S link.
  - **Grille, line reset.**
    - Each line starts in the first column set, 1–3 rows below the previous line's start row, so the walk only moves
      down.
    - In PUBLISHED reset, consecutive starts can share a root cell (audit D10). This fits the exposed same-start
      excess.
    - Expected: some start → start dependence is plausible for PUBLISHED reset. Because the walk only moves down,
      direction is possible. EXTENDED reset (a per-folio table, few revisits) is expected to be null-like.

## 3. Data

- **Skeleton.** `grille778.skeleton()`, as PHASE_786's controls: Currier B, H track, P placement, labels excluded,
  uncertain words as blockers. It has 2,299 lines and 457 paragraph-first flags.
  - Raw generator output is checked before use (`lsq812.check_alignment`): the skeleton's line count, every line's
    length and every blocker position.
- **Paragraphs.** A paragraph starts at a paragraph-first flag or a new folio (`ctl786.on_skeleton`'s rule).
  - **Merged lines.** 11 skeleton lines merge two transcript lines (line ids reused across placements). The 7
    paragraphs that contain one are dropped from every corpus.
  - **Result.** 455 paragraphs, 82 interiors, 579 interior lines, 494 B pairs, 2 unreadable interior starts (all
    blockers).
  - **Blanking.** A member's first word is blanked wherever B's line starts with a blocker. This is redundant: every
    generator keeps blockers in place.
- **Interior definition and glyph units** are PHASE_811's: lines 4 to n−1 in paragraphs of at least 7 lines; units
  `c[tkpf]h|ch|sh|@|.`; the first glyph of the first word.
- **The skeleton rule against `load_h`.** The two differ only in the 7 paragraphs with merged lines. On `load_h`'s
  paragraphs B gives G2 z 6.39 and ASYM z 3.42 (audit D12). The skeleton's values are the reference (like for like).

## 4. Statistics (`scripts/lsq812.py`)

Every corpus (B, each member and each plant) is measured under PHASE_811's null N. Inside each paragraph, readable
interior lines are permuted, keeping the paragraph's count of adjacent same-start pairs. There are 500 draws, with the
observed order as row 0.
- Each corpus is conditioned on its OWN same-start counts, so a corpus's avoidance status does not enter the
  off-diagonal statistics.
- N_B4 uses blocks of at most 4 lines, 500 separate draws.

**Codings** (audit D1):
- **FK (primary):** each corpus's 10 most frequent interior start glyphs, the rest pooled into OTHER. K = 11 for every
  corpus. This puts every corpus on B's scale: B's coding is unchanged, and scrambled Timm members have a G2 null sd of
  12.8–12.9 against B's 13.3.
- **R15 (record):** PHASE_811's rule (fewer than 15 interior starts pooled). K varies by corpus and by member.
  `lsq812.measure`'s R15 G2, ASYM and ASYM_TRIM equal `lsq811.evaluate`'s exactly (asserted on ZL B).

| Statistic | Role | Definition |
|---|---|---|
| G2_FK z | primary | deviance from quasi-independence of the start × start table (diagonal and OTHER→OTHER blanked) |
| ASYM_FK z | primary | Bowker asymmetry of the same table |
| G2_R15 z, ASYM_R15 z | scale check | the same in the R15 coding |
| X_S_W2, X_W2_S, X_L_S (FK) z | qualifier: confinement | independence G2 (diagonal included) between the first glyph of one position of line N and one of line N+1, same N draws: start→word 2, word 2→start, last word→start. Glyphs outside the table go to OTHER |
| X_ROW_S (FK) z | qualifier: confinement | the same between the first glyph of EVERY word 2..n of line N (each word once) and the start of line N+1 (confirmation pass E4) |
| G2L2_FK z | qualifier: lag 2 | G2 at lag 2 |
| G2_B4, ASYM_B4 z | qualifier: N_B4 | G2 and ASYM (FK) under N_B4 |
| ASYM_TRIM_FK z | qualifier: interior ends | ASYM without pairs touching the interior's first or last slot |
| X_S_S, excess (obs − null mean), SAME_RATIO | descriptive | start→start with diagonal; excess deviance; same-start pairs over their exact shuffle expectation |

## 5. Ensembles, placement and labels (`scripts/run812.py`)

| # | Ensemble | Status elsewhere | Class |
|---|---|---|---|
| 0 | Timm & Schinner self-citation, the SELF_CITATION_HEAD_TO_HEAD locked fit (`naibbe_harness.Timm` port on the P skeleton) | published form excluded (C2077) | informative |
| 1 | Naibbe GV1, P-REC plaintext, stream layout, no space removal, noise-free | excluded as published (C2080) | null-like by mechanics |
| 2 | Minimal device R2L (κ 0.5, 10 sweeps) | C2097 | null-like by mechanics |
| 3 | Grille EXTENDED/random/d2/continue/keep/noredraw/full/V0 | NOT EXCLUDED under PHASE_778's rule (C2096) | null-like by mechanics |
| 4 | Grille STEELMAN/chain/d2/continue/keep/noredraw/full/V0 | NOT EXCLUDED under PHASE_778's rule (C2096) | null-like by mechanics |
| 5 | Grille PUBLISHED/random/d2/reset/keep/noredraw/restricted/V0 | published configuration excluded (C2096) | informative |
| 6 | Grille EXTENDED/random/d2/reset/keep/noredraw/full/V0 | not fitted separately | null-like by mechanics |

- **Size and seeds.**
  - R = 1,000 members per ensemble.
  - Generator seed 812_000_000 + 10,000·e + m. The calls are PHASE_786's (`ctl786`), taken before its
    `on_skeleton` step.
  - Null generator `default_rng([812, e, m])`. A retry (below) uses `[812, e, m, 1]`.
  - Same seed, same member, across workers: checked in the pool smoke.
    - The first pool smoke ran with the dropped variant still in: 96 of 96 (`results/audit/smoke_run812_8ens*`).
    - The final smoke ran on the final seven ensembles: 84 of 84, with 78 pairs run in two different workers
      (`results/audit/smoke_run812*`). All 84 members gave status ok, and the scrambled medians were |z| ≤ 0.52.
    - The ensemble indices above are the final ones.
- **B reference.** B on the skeleton, N and N_B4 with 500 draws, `default_rng([812, 99, 0])`: the same instrument as
  each member. A measurement with 5,000 draws is kept for the record.
- **Placement of B on a statistic.**
  - n≥B and n≤B count the members on each side.
  - p2 = min(1, 2·(min(n≥B, n≤B) + 1)/(R + 1)).
  - "Outside" means p2 ≤ 0.01: at R = 1,000, at most 4 members at or beyond B on one side.
  - The side is "B above" or "B below" (overshoot).
  - "In band" means B lies inside the members' 5th–95th percentiles.
- **Primary label per ensemble**, from G2_FK and ASYM_FK (`lsq812.core_label`):
  - **NOT REPRODUCED (B above / overshoot / mixed):** outside on either statistic, with the side(s) named.
  - **REPRODUCED:** in band on both.
  - **TAIL (B high / B low / mixed):** anything else.
- **Scale check (D1).** If the R15 coding gives another category (NOT REPRODUCED, REPRODUCED or TAIL), the label is
  TAIL, marked "scale-dependent". It is never NOT REPRODUCED.
- **Excess guard.** Added after the rule check showed that neither coding is bias-free for a wider inventory
  (section 6, INFL), and extended to both codings by the confirmation pass (E1).
  - The excess deviance is obs − null mean.
  - A NOT REPRODUCED (B above) becomes TAIL "scale-dependent (excess)" if B's excess lies inside the members' 5th–95th
    percentiles of excess, in EITHER coding (FK or R15), on every statistic on which B was outside on z. Members are
    those with a finite z on that statistic.
  - The R15 excess barely moves when noise categories are added, because they raise the null mean rather than the
    excess.
  - This can only move a label away from NOT REPRODUCED.
  - It was unit-tested on synthetic members and is exercised by the rule check v3.
- **Skips (D6, D7).**
  - A member whose null sampler fails (SlowSampler) is retried once with a cap of 20 million proposals and fresh
    draws.
  - Members still failing, members with a generator error and members with non-finite z are counted as bad.
  - **UNRESOLVED** if more than 5% of an ensemble is bad.
  - **UNRESOLVED** also if counting every bad member at +10⁹, or every bad member at −10⁹, changes the category. At
    a band edge this can follow from a single skip (E7). It errs on the conservative side and is not by itself a sign
    of a sampler problem.
  - An N_B4 failure removes only that member's N_B4 qualifier values.
- **Qualifiers** (read for REPRODUCED or TAIL only; computed and reported for all). Each fires when B is outside the
  members (p2 ≤ 0.01) on one of its statistics, with the side named:
  - confinement (X_S_W2, X_W2_S, X_L_S, X_ROW_S);
  - lag 2 (G2L2);
  - N_B4 (G2_B4, ASYM_B4);
  - interior ends (ASYM_TRIM).

  A label with a qualifier reads, for example, "REPRODUCED in magnitude; differs in confinement (X_L_S, B below)".
- **Pipeline check (D10).** For the five ensembles marked null-like by mechanics: if the member median |G2_FK z| or
  |ASYM_FK z| exceeds 2, the ensemble is reported first as NOT NULL-LIKE, contrary to its mechanics. Its label is
  read only after the cause is documented, and that documentation is labelled post hoc.
- **What a label covers.**
  - Labels compare magnitude on two omnibus statistics.
  - The pattern of cells is not compared: the inventories differ, and B's leading `q` row was pre-exposed.
- **Error rates.**
  - If B were a typical member, the chance of NOT REPRODUCED for one ensemble is at most 0.02.
  - Across seven ensembles, the expected number of such false labels is at most 0.14.
  - Each qualifier statistic false-flags about 1% of the time; across the eight qualifier statistics, about 8%.
  - The overshoot label needs clear separation. In the rule check, a chain-like ensemble at about 1.65× B's G2 z read
    TAIL (B low), not overshoot (E2).
  - REPRODUCED is a demanding label: a B exchangeable with the members gets it with probability of only about 0.8–0.85.
    When the members' spread is narrow, B can be a near-member and still read TAIL (the dilution ladder in section 6
    shows how much of B's signature that takes).

## 6. Rule check, done before the lock (`scripts/cal812.py`; `results/cal812.json`, `cal812_log.txt`)

Ensembles were built from B's own text on the skeleton, 1,000 members each, and labelled by the same code against
the same B reference.
- Each plant's expected outcome was written in `cal812.py` (EXPECTED) before this version first ran.
- Its hash is in the log.
- No generator is run.

| Plant | Construction | Expected (written first) | Result (G2_FK, ASYM_FK member medians; B's rank) | Match |
|---|---|---|---|---|
| NEG | every interior permuted | NOT REPRODUCED (B above) | NOT REPRODUCED (B above): −0.02, −0.02; B above all 1,000 on G2, above 999 on ASYM | yes |
| POS | first words kept, words 2..n permuted among the paragraph's lines | REPRODUCED | REPRODUCED: +6.00, +3.21 (B at the 40th and 31st percentiles) | yes |
| DIL_0.25 | each interior keeps B's order with probability f, else permuted | NOT REPRODUCED (B above) | NOT REPRODUCED (B above): +0.68, +0.15; 0 members ≥ B on G2 | yes |
| DIL_0.5 | as above | NOT REPRODUCED (B above) | NOT REPRODUCED (B above): +1.94, +0.88; 0 members ≥ B on G2 | yes |
| DIL_0.75 | as above | NOT REPRODUCED (B above) or TAIL (B high) | TAIL (B high): +3.82, +2.00; 30 members ≥ B on G2 | yes |
| DIL_0.9 | as above | TAIL (B high) or REPRODUCED; members ≥ B rise with f | REPRODUCED: +5.14, +2.74; 148 members ≥ B. Members ≥ B on G2 across the ladder: 0, 0, 30, 148 (monotone) | yes |
| COPY | with probability 0.5 a line's first word is replaced by a word of the (already planted) line above | primary open; the confinement qualifier fires (X_W2_S and/or X_L_S, B below) | NOT REPRODUCED (B above): +0.45, +0.42. Confinement did NOT fire: X_W2_S median +1.19 (38 members ≤ B, p2 0.078), X_L_S +1.70 (p2 0.44) | NO (qualifier) |
| OVER | PHASE_811's M1 chain fitted to B, start words redrawn | NOT REPRODUCED (overshoot) | TAIL (B low): +9.80, +5.31; B below 991 of 1,000 on G2 (p2 0.020) | NO (TAIL, not outside) |
| INFL | 15% of interior starts get a rare first glyph | FK: REPRODUCED or TAIL (B high); FK member median G2 z above R15's | TAIL (B high) in both codings, as expected; but the FK median (+2.96) is BELOW the R15 median (+3.22) | label yes; coding direction NO |

Runtime 1,791 s (9,000 members, 6 workers). One COPY member was skipped by the sampler (retried, then counted).

The table above is the rule check v2, archived as `results/audit/cal812_v2*`. The rule check v3 is the same plants on
the final code (X_ROW_S; the guard on both codings, exercised because members now carry their excess). A first v3 run
was stopped at 2,000 of 9,000 members by a machine-wide hold on heavy work, with no results read (log:
`results/audit/cal812_v3_interrupted_log.txt`). It was then re-run in full.

**Rule check v3 (the final code; the version the lock certifies).**
- Files: `results/cal812.json`, `cal812_log.txt`, `cal812_members.json`.
- Hashes in the log: `cal812.py` 902665cd…, `lsq812.py` 9e3bb4b6….
- Runtime: 1,813 s.
- Expectations: written in EXPECTED before this run, and printed beside each result.

The v3 results:
- **Labels.** All nine labels are the same as in v2. Same seeds: every one of the 161,980 member values that v2 also
  measured is identical in v3. The final code adds statistics and the guard, and changes no v2 value. The v2 member
  file is therefore not kept; `cal812_v2.json` and the v2 log are.
- **COPY: matches its v3 expectation.**
  - The confinement qualifier fires on X_ROW_S_FK with B below. B is below all 999 measured members (median +7.01,
    q05 +4.90, against B's +0.74; p2 0.002).
  - X_W2_S_FK and X_L_S_FK do not fire (as in v2).
  - So, through X_ROW_S, the qualifier now has power against copying from uniformly chosen positions of the line
    above. The v2 caveat (a confinement qualifier that does not fire is not evidence of B-like confinement) still
    holds for other copy rules.
  - One member was skipped by the sampler; the skip bound does not change the label.
- **Excess guard.** It was exercised on the four NOT REPRODUCED (B above) plants: NEG, DIL_0.25, DIL_0.5 and COPY.
  - It fired on none. B's G2 excess (77.9) lies above every member in each (member maxima 50.9–69.7; NEG's ASYM
    excess: B 23.2, 2 members at or above, member q95 11.4).
  - So the guard did not turn a true negative into TAIL.
  - No plant makes it fire. The case it exists for is a corpus with a wider start inventory whose z is low but whose
    excess is B-like. That case is argued (D1, E1), not demonstrated.
- **OVER and INFL.** The v2 misses stand unchanged: OVER is TAIL (B low), and INFL's FK median (+2.96) is below R15's
  (+3.22).
- **Tally.** 7 of 9 v3 expectations match: NEG, POS, the four DIL plants and COPY. OVER and INFL (the coding
  direction) miss as in v2, with the meanings below.

**What the three misses mean** (recorded before the lock; the rule is not changed because of them):
- **COPY.** Copying a uniformly chosen word of the line above into a line's start does not build a start → start
  dependence. It overwrites half the starts and so mostly removes B's own: G2 falls from +5.95 to a median of +0.45.
  The links it does build are diffuse (one position in eight). On about 500 pairs, the confinement statistics see
  them only weakly (X_W2_S at the 4th percentile of B's side; X_L_S median +1.70 against B's +0.91). So the
  confinement qualifier has low power against copying from uniformly chosen positions. A qualifier that does not fire
  is not evidence of B-like confinement.
- **OVER.** A first-order chain fitted to B's own counts (and so carrying their sampling noise) overshoots B by about
  4 z on G2, but its spread is wide (q05 +7.27). B lies below 99.1% of members, which is not "outside" at
  p2 ≤ 0.01 (that would need at most 4 of 1,000). TAIL (B low) is the rule working as written. Overshoot is called
  only when the ensemble lies clear of B, and a near-overshoot reads TAIL (B low).
- **INFL.** The rare starts dilute B's dependence: about 28% of pairs touch a replaced start, and the medians are
  about +3 in both codings. Fixing K = 10 + OTHER can push one of B's structured low-frequency start glyphs into
  OTHER when a rare glyph outnumbers it, so FK is not always closer to B's scale than R15. Neither coding is
  bias-free for a corpus with a wider inventory than B's. That is why the label needs both codings to agree
  (otherwise TAIL, "scale-dependent"), and why the excess deviance (FK, K = 11) is reported beside z.

**Timing.** The pool smoke ran 6 workers at Idle priority.
- Generation plus measurement takes about 1.3–1.9 s per member, and the minimal device about 9.5 s (final smoke).
- The final smoke took 92 s.
- The run is estimated at about 55–70 minutes.

## 7. Reading (pre-written)

B's position is always stated with the skeleton's values (G2 z +5.95, ASYM z +3.15).

**Per ensemble:**
- **NOT REPRODUCED (B above).** "This generator, as configured, does not produce Currier B's directional
  start-to-start dependence at B's magnitude. B lies beyond all but at most 4 of its 1,000 members on G2 z or ASYM z."
  - With C2101's avoidance, B is outside this generator on two line-start measures. Their independence is not
    tested. This adds no exclusion.
  - It changes no label:
    - C2077 and C2080 excluded the published forms on other grounds.
    - C2096's EXTENDED and STEELMAN fits stay NOT EXCLUDED under PHASE_778's locked rule. This result is reported
      beside C2096 as a descriptive fact, not a re-decision, and NOT EXCLUDED remains no evidence of generation.
    - C2097 measures a device.
  - It does not show that no setting of the method could produce the dependence. No generator here was fitted to
    line starts.
- **NOT REPRODUCED (overshoot).** "This generator produces start-to-start dependence stronger than B's." The
  mechanism can produce the dependence, so B's dependence is no evidence against it in kind. The magnitude differs.
- **NOT REPRODUCED (mixed).** "It differs from B on both statistics, in opposite directions." Each side is reported.
- **REPRODUCED.** "This generator produces start-to-start dependence and direction at B's magnitude (G2 z, ASYM z),
  by its own mechanism (section 1)." For the reset grilles that mechanism is a start-to-start rule on table
  positions.
  - PHASE_811's row gets a note that the dependence is reached by that mechanism and is no evidence against it.
  - The qualifiers say where the two still differ, for example "differs in confinement".
  - The cell pattern is not compared.
- **TAIL (B low).** "This generator produces start-to-start dependence at or above B's magnitude; B lies in its lower
  tail." It is read with REPRODUCED and overshoot (E2).
- **TAIL (B high or mixed).** Neither reproduced nor outside. Reported with ranks, side and qualifiers.
- **UNRESOLVED.** Reported with its counts. No reading.

**Across ensembles:**
- **The informative ensembles are Timm and PUBLISHED reset.** For the five null-like ensembles, NOT
  REPRODUCED restates PHASE_811 against N, and they serve as pipeline checks. They are not counted as independent
  results.
- **"The dependence lies outside every rival generator tested"** is written only if every ensemble is NOT REPRODUCED
  (B above). It is a measurement about these generators. It is not support for any reading of the dependence as a
  message, a plan or an operational structure; any such reading is echo-class and outside this phase.
- **Any REPRODUCED, overshoot or TAIL (B low)** is reported first, whichever ensemble it is.

## 8. Not excluded (whatever the result)

- **Settings not tested:**
  - Naibbe's WRAP layout, where each line starts at a plaintext word start. Its lines are not 1:1 with the
    skeleton.
  - The other 63 Naibbe variants.
  - Timm's original generator on its own non-P skeleton.
  - Timm & Schinner's published description, which was not checked against the paper for position-aware copying.
  - **Vertical (aligned) copying.**
    - The TimmAligned stress variant (`lsq812.TimmAligned`, kept in the file and unused) was dropped before the lock
      (confirmation pass E5).
    - Copying the start above builds a large same-start excess. The exact null sampler then stalls: a B-derived plant
      copying the start above 25% of the time lost 3 of 18 members even at 20 M proposals. The variant would have
      ended UNRESOLVED.
    - Its exact copies fall on the diagonal, which this design blanks and conditions away. What it could test is
      only the off-diagonal links made by mutated first glyphs (for example a deleted leading `q`).
    - Its same-start excess alone is the opposite of B's avoidance (C2101).
    - A test of vertical copying needs a sampler that handles a strong same-start excess. None was built here.
  - Other grille fits and alternates.
  - Any generator refitted to line starts. A generator built with line-start memory could produce the dependence.
- **What produces B's dependence.** This phase does not say.
- **Hands and sections.** B's interiors are mostly hand 2. Generators are not stratified.

## 9. Files

- `scripts/lsq812.py`: library.
- `scripts/run812.py`: the locked run. It refuses to run without the tag `phase812-lock`, or if any input file
  differs from `results/input_checksums812.json`. With `PHASE812_SMOKE=1` it runs the scrambled pool smoke.
- `results/input_checksums812.json` is written immediately before the lock commit by `scripts/audit/write_checksums812.py`
  (which calls `run812.checksums()`), and committed in the lock commit. The Naibbe clone under `external/` is
  ignored by git; for its three files, these checksums are the record.
- `scripts/cal812.py`: the rule check (section 6).
- `scripts/audit/smoke812.py`, `scripts/audit/scramble_null812.py`: scrambled smoke runs.
- `scripts/audit/lean812_*.py`: the design audit's checks.
- `results/run812.json`, `run812_members.json`, `run812_log.txt`: run outputs.
- `results/cal812*`: rule check.
- `results/audit/`: smoke outputs, the lean-expert design audit, the confirmation pass and the results check.

## 10. Audit record (lean-expert design audit, `results/audit/lean_design_audit.md`)

| # | Severity | Finding | Disposition |
|---|---|---|---|
| D1 | BLOCKING | z not on a common scale (per-corpus OTHER pooling; Timm K 12–16) | FK coding primary (top 10 + OTHER, K = 11 for every corpus); R15 kept; a category change between the codings gives TAIL "scale-dependent"; the INFL plant tests it |
| D2 | BLOCKING | overshoot not separated | labels carry the side per statistic (B above / overshoot / mixed; TAIL B high / B low / mixed); the "outside every rival" sentence only if all are B above |
| D3 | SHOULD-FIX | readings overreach (composed content; "second discriminator"; "outside its 1,000"; magnitude vs pattern; C2096 wording; skeleton values) | all adopted (sections 1, 5 and 7) |
| D4 | BLOCKING | the rule check does not exercise the rule | plant family at R = 1,000 with expected labels written first: dilution ladder, copy plant, overshoot chain, inventory inflation, plus NEG and POS (section 6) |
| D5 | SHOULD-FIX | qualifiers miss lag 2, drift and the interior ends | qualifiers added: lag 2, N_B4, interior ends; false-flag rates stated |
| D6 | SHOULD-FIX | rules missing from the code; non-finite z dropped silently; empty ensemble crashes | all rules in `lsq812.ensemble_label`; non-finite z counted as bad; empty guarded |
| D7 | SHOULD-FIX | skips not missing at random | retry at 20 M proposals; the ±∞ bound gives UNRESOLVED if the category depends on the skips |
| D8 | SHOULD-FIX | provenance misses the generators and parameter files | every code and parameter file hashed (`run812.input_files`); the run refuses if any differs from `input_checksums812.json`, committed with the lock; resolved root recorded |
| D9 | SHOULD-FIX | the pool path never run; one exception aborts; truncation hides over-long output | pool smoke run (scrambled; 96 of 96 deterministic across workers, 85 and then 90 pairs in two workers over the two runs); per-member errors recorded and counted; raw-output alignment asserted |
| D10 | NOTE | five ensembles null-like by mechanics; reset walks move downward only | classes in section 5; pipeline check; section 2 expectations corrected |
| D11 | SHOULD-FIX | the Timm port may lack position-aware copying | original p2 also chooses uniformly (checked); the paper not checked; an aligned stress variant was added, then dropped (E5); gap stated in section 8 |
| D12 | NOTE | B's data handling passes | recorded (section 3) |
| D13 | NOTE | cal NEG and POS shared a seed | cal812 v2 seeds `[8120, plant, member]` |
| D14 | NOTE | error-rate statement; REPRODUCED weak | stated in section 5 |

**Changes after the audit, before the lock:**
- The excess guard (section 5).
- A fix to the skip bound. It filled skipped members with ±∞, which `place()` drops as non-finite, so the bound never
  acted. It now uses ±10⁹. The rule check ran with the faulty bound; re-labelling its stored members with the fixed
  code (`scripts/audit/cal812_relabel.py`, `results/audit/cal812_relabel.txt`) gives the same nine labels. Only COPY
  had a skipped member.
- A unit test of every branch of `ensemble_label` on synthetic members: B above, overshoot, REPRODUCED, the excess
  guard, 3 skips (kept), 4% skips (UNRESOLVED by the bound), 6% skips (UNRESOLVED by share).

**Confirmation pass** (`results/audit/lean_confirmation_pass.md`):

| # | Severity | Finding | Disposition |
|---|---|---|---|
| E1 | SHOULD-FIX | the FK excess guard shares FK's failure mode | the guard fires on the FK or the R15 excess |
| E2 | SHOULD-FIX | TAIL (B low) is under-reported; OVER shows overshoot needs clear separation | TAIL (B low) reported first with REPRODUCED and overshoot; its reading added; separation stated |
| E3 | NOTE | D4 resolved in substance | recorded |
| E4 | SHOULD-FIX | the confinement qualifier cannot see copying from uniformly chosen positions | X_ROW_S added (B +0.74; the auditor's check put B below all 98 COPY members); COPY re-run in the rule check v3; false-flag count updated |
| E5 | BLOCKING | TimmAligned will stall the exact sampler and end UNRESOLVED; it tests only mutated off-diagonal links | dropped; section 8 |
| E6 | SHOULD-FIX | "no rule tying line starts" false for TimmAligned (and, read strictly, for the reset grilles) | mechanism named per ensemble (sections 1 and 7) |
| E7 | NOTE | one skip can give UNRESOLVED at a band edge | stated in section 5 |
| E8 | NOTE | the excess guard used rows with non-finite z | same member set as the z placement |
| E9 | NOTE | bookkeeping (85/90 pairs; B's N_B4 and X_ROW_S values; how the checksums are written) | corrected (sections 2, 9 and 10) |
| E10 | NOTE | checked and correct | recorded |
