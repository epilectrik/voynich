# PHASE_813 — Does copy-and-modify generation with aligned starts reproduce Currier B's line-start dependence (PHASE_811)?

**Status:** PRE-REGISTRATION v3, LOCKED at the tag `phase813-lock` (2026-12-11). Revised after the lean-expert design audit
(`results/audit/lean_design_audit.md`, D1–D15) and confirmation pass (`results/audit/lean_confirmation_pass.md`,
E1–E12); every blocking item is addressed (section 10). Nothing in section 5 has been run on the run's
seeds, except the scrambled smoke: the run's members 0–11, shuffled inside each paragraph before measurement.

---

## 1. Question and origin

- **PHASE_811** found that the first glyphs of consecutive interior lines in Currier B are dependent and directional.
  - On the ZL transcription: G2 z +6.38, ASYM z +3.76.
  - On the H skeleton used here (PHASE_812): G2 z +5.95, ASYM z +3.15.
- **PHASE_812** ran seven rival generators through the same test. None reproduced the link: B is above all 6,995
  members on G2. It left two items open:
  - **Copy-and-modify generation with aligned starts** (a line's first word sourced from the first word of the line
    above, then modified) was dropped. Its same-start excess stalled the null sampler (confirmation pass E5).
  - **Timm & Schinner's released code** was not run. PHASE_812's Timm ensemble is the project's own port (uniform
    glyph substitution, C2077's fit).
- **PHASE_813 runs the authors' own released generator**, not a port, on B's layout:
  - in its released settings;
  - in a stress setting that offers the start of the line above as the source of each interior line start, at fixed
    rates.
- **Q1.** Does it reproduce B's G2 and ASYM, under PHASE_812's label rule, read as z at the skeleton's size?
- **Q2.** Does it reproduce the rest of B's line-start profile?
  - silence at lag 2 (P1, G2L2);
  - confinement to start-to-start (P3, X_ROW_S: no link from the other words of line N to the start of line N+1);
  - same-start avoidance (P2, SAME_RATIO, C2101). P2 is descriptive and foreseen (§5.3).

"Copying" in this phase always means copy-and-modify (self-citation) generation. It never means copying the
manuscript from an exemplar.

## 2. What is already known, and what is not blind

- **B's values are known** from PHASE_811 and PHASE_812. On the H skeleton, 500-draw placement reference:

  | Statistic | B | Statistic | B |
  |---|---|---|---|
  | G2_FK z | +5.95 | X_ROW_S_FK z | +0.74 |
  | ASYM_FK z | +3.15 | ASYM_TRIM_FK z | +3.26 |
  | G2L2_FK z | +0.07 | G2_B4 / ASYM_B4 z | +5.60 / +2.92 |
  | SAME_RATIO | 0.555 | G2 excess deviance | 77.9 |
  | off-diagonal FK pairs | 448 of 494 | G2 excess per off-diagonal pair | 0.174 |

  The run's B reference is PHASE_812's instrument: with no paragraph reaching the budget, the hybrid sampler makes the
  same RNG calls as lsq811, and the output is identical (audit D2).

  With the run's own seed (`default_rng([813, 99, 0])`, computed in the rule check, §6), B's reference is G2 z +5.76
  and ASYM z +3.07 (Monte Carlo spread around +5.95/+3.15). It has 448 off-diagonal FK pairs, and its per-pair excess
  is 0.174 (G2) and 0.052 (ASYM). These are the values the run places members against.

  Largest B cells (start-pair excess over the null mean, FK labels, printed by the smoke run): d→q +8.7, q→sh +7.9,
  y→d +6.7, q→ch +6.0.
- **The authors' code was read before this design.** Its line-start mechanics, as released
  (`external/timm-selfcitation`, commit a6ede220), are below; audit D15 checked them against the code.
  - **Default `page` chooser.** The source line is drawn uniformly from the last L − 2 lines, where L is the line's
    number on the page; for L ≤ 3 it is the line above. For a line's first word, with probability 15/100
    (`rand(100) <= 14`) the source is that line's first word ("same position"); otherwise it is a random word of that
    line. Suggestions mode (frequent types) overrides with probability 40/100 when the text is short of i-, ol- or
    dy-type words.
  - **Released option `position`.** For a line's first word, the source line is the line above with probability 2/10,
    lines 2–4 above with 1/10 each, and a random page line otherwise. The first word of the source line is taken with
    probability 29/100. Overall about 4% of line starts are the first word of the line directly above.
  - **Morphing.** A copied word is modified, except when a split fails; the word is then kept as it is. The
    operations:
    - replace one to three glyph groups with similar ones (Glyph tables; for example `qo` → `o` 80/100, `y` 20/100);
    - add or remove a prefix (prefixes l, o, y, ch, sh, q, d, x; `q` only before `o`/`y`, giving `qo`);
    - combine two words, or split one.

    Words are parsed into glyph groups, with `qo`, `ch`, `sh`, `ol`, `dy`, `ee` and others as single units.
  - **Removing a prefix can change the first glyph group, with direction.** Example: `qokedy` (`qo k e dy`) loses
    `qo` to give `kedy`, which becomes `chedy` with probability 1/2 (`tryToDeletePrefix`). The reverse needs two steps.
  - **Line-initial words.** An initial gallows is stripped from the source. With probability 30/100, `o`, `y`, `d` or
    `s` is added in front of a line-initial word that does not already start with one, if the can-follow check
    passes (`addLineInitalGlyph`).
  - **Page length.** B's folios average 28.7 lines; the released page length is 29. The page chooser's reach on B's
    layout is therefore comparable to its reach in the authors' own layout (audit D3, D12).
- **Pilot (disclosed; seen before v1).** Six members per setting, seeds 1–6, outside the run's seed range. They were
  measured with PHASE_812's `measure` (rejection, 200 draws) and, for the aligned settings, with the exact sampler
  (500 draws). The aligned settings then used the **v1 wrapper**, which offered the aligned source on every chooser
  call (see D4 below). The p 1.00 pilot therefore had about 89% aligned and 11% forced starts.

  | Setting (v1 wrapper) | SAME_RATIO | G2_FK z | ASYM_FK z | G2L2_FK z |
  |---|---|---|---|---|
  | page (released) | 0.91–1.06 | −0.40 … +2.27 | −1.06 … +2.35 | −1.23 … +1.57 |
  | position (released) | 1.02–1.27 | −1.45 … +2.61 | −1.88 … +2.15 | −0.42 … +0.88 |
  | align p 0.25 | 1.27–1.49 | −0.54 … +3.02 | −1.20 … +3.60 | −1.73 … +0.73 |
  | align p 1.00 | 1.32–1.42 | +4.75 … +8.68 | +1.75 … +7.54 | +0.41 … +4.46 |

  The pilot was used for three things:
  - to show that rejection sampling stalls on the aligned settings;
  - to estimate runtime;
  - to add p 0.50 as a midpoint after seeing p 0.25 and p 1.00.

  It suggests that the released settings read NOT REPRODUCED (B above) and that, at the v1 p 1.00 dose, B lies inside
  the members' G2 and ASYM range. The readings at the highest dose are therefore **not blind** in direction.

  **The v3 p 1.00 dose was not piloted.** It differs from the piloted one (confirmation pass E8 d):

  | p 1.00 | Aligned A | Forced F | Off-diagonal pairs, share of B's |
  |---|---|---|---|
  | v1 (piloted) | 0.89 | 0.11 | 0.32–0.40 |
  | v3 (this run) | 0.70 | ≈ 0 | 0.51–0.56 |
- **Exposed by the design audit** (composition only, seeds 1–8; no statistic computed):
  - realised source shares under the v1 wrapper (D4);
  - off-diagonal pair counts, which fall with the dose: B 448; v1 wrapper page 375–402, p 0.25 313–341,
    p 0.50 257–294, p 1.00 145–181 (D5);
  - the share of aligned copies that keep the first glyph above (D12).
- **Exposed by the confirmation pass** (seeds 1–8, composition only):
  - interior-line A shares 0.174 / 0.345 / 0.710;
  - interior keep-first-glyph shares 0.649 / 0.665 / 0.642;
  - off-diagonal FK pairs: ts_page 375–402, ts_align25 319–379, ts_align50 294–332, ts_align100 228–251 (B 448).

  Also exposed, by the design audit's log GD (v1 wrapper): the same-start ratios of the four most glyph-diverse long
  interiors per ensemble (a P2-type quantity) and per-paragraph DP sizes.
- **Exposed by the timing smoke** (`results/audit/timing_run813*`; 40 unscrambled members per ensemble, member indices
  5000–5039, outside the run's range). The full measurement ran in the workers and was discarded. Only seconds,
  exact-branch use, DP sizes, memory and source shares were written. Per-member exact-branch counts and DP sizes
  indicate a same-start excess. Realised sources over the lines that are not paragraph-initial (the v3 re-run adds the
  interior-line figures):

  | Ensemble | A, all non-initial lines | A, interior lines | F, interior | A keeping the first glyph above, interior (all) |
  |---|---|---|---|---|
  | ts_page | 0 | 0 | 0 | — |
  | ts_position | 0 | 0 | 0 | — |
  | ts_align25 | 0.176 | 0.186 | 0 | 0.67 (0.53) |
  | ts_align50 | 0.349 | 0.356 | 0 | 0.67 (0.53) |
  | ts_align100 | 0.698 | 0.721 | 0.0001 | 0.66 (0.53) |

  "Keeps the first glyph" compares the first EVA unit of the copy with that of the line above. Interior lines are
  lines 4 to n−1 of the kept paragraphs, the lines G2 and ASYM see; they match lsq811's 579 interior lines exactly.

## 3. Data

The same as PHASE_812 (`lsq812.skeleton`, `paragraphs`):
- Currier B, H track, P placement, uncertain words as blockers;
- 2,299 skeleton lines on 80 folios;
- 82 interiors, 494 interior start pairs, 2 unreadable starts in B;
- the 7 paragraphs that contain merged lines are dropped.

The skeleton comes from PHASE_778's `grille778.skeleton()` through `ctl786.skeleton`. `grille778.py` is
checksum-locked, and the run records SHA-256 hashes of the skeleton and of the layout file (audit D14 a).

## 4. Generator (`java/`, `scripts/lsq813.py`)

- **Source.** GitHub `TorstenTimm/SelfCitationTextgenerator`, commit a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7
  (2019-11-29), MIT licence.
  - Cloned to `external/timm-selfcitation` (gitignored; the commit is asserted at build time and recorded).
  - Compiled from source with Temurin JDK 17.0.21.1 (`external/jdk17`, gitignored).
- **Fidelity check F1 (done).** Two runs with the released `conf.properties` (seed 19) reproduce the released
  `executable/generate/generated_text.txt` exactly (text body md5 d55d3ec0…):
  - the released jar;
  - the authors' sources compiled here.
- **Driver** (`java/de/voynich/text/SkeletonDriver.java`, not the authors' code). It uses the authors' classes
  unmodified and calls them as in `SelfCitationTextGenerator.generateLine`. Its differences:
  1. **Page and paragraph breaks** come from B's skeleton. Folios are pages. A paragraph starts at `par_initial` or a
     new folio. The counters advance in the authors' order: `newLine`, then `newPage`/`newParagraph` on a final line,
     then `generateLine`. The driver throws if its counters disagree with the layout.
  2. **A line ends when it holds B's number of readable words.** It does not end at a 55-character budget. If one
     morph call returns more groups than the line has room for, the first ones are kept. There is no trimming, and
     paragraph-final lines are not shortened.
  3. **The released seed line (f103v.P.9)** is remembered as in `initStatistics` but not written out. Counters are
     reset before skeleton line 0.
  4. **Stress settings only:** `AlignStartChooser` wraps the page chooser and makes **one aligned offer per line
     start**.
     - On the first chooser call for the first word of a line that is not paragraph-initial, with probability p the
       source is the first and second word of the line above, with an initial gallows stripped (as the authors'
       choosers do).
     - If that source is not used (the driver's length, COMBINE, morph, can-follow or repeat checks reject it), later
       calls for the same line start go to the page chooser, as do all other words.
     - The authors' morphing then applies as usual.
     - Why once: the v1 wrapper repeated the aligned offer on every retry. At p 1.00 that made 11% of starts fall
       through to the driver's forced suggestions after 100 calls (audit D4), which is not copying.
  5. **Bookkeeping only:** each line records the source of its first word (A aligned, I configured chooser, F forced
     suggestion) and the number of chooser calls it took. A `Throwable` in one seed becomes that seed's error row
     (D14 c).

  Audit D3 lists the 12 behavioural differences from the authors' loop and finds that none creates or suppresses a
  start-to-start link. Blockers are put back at B's positions afterwards, so every member passes
  `lsq812.check_alignment`.
- **Ensembles** (R = 1,000 each). p is the probability of the one aligned offer; the realised share A is from the
  timing smoke (§2).

  | # | Ensemble | Setting | Realised A | Status |
  |---|---|---|---|---|
  | 0 | ts_page | released defaults (`sourceChooser=page`) | 0 | the authors' generator as released |
  | 1 | ts_position | released option `sourceChooser=position` | 0 | released option |
  | 2 | ts_align25 | page chooser + one aligned offer, p 0.25 | about 0.19 (interior) | stress |
  | 3 | ts_align50 | p 0.50 (added after the pilot) | about 0.36 | stress |
  | 4 | ts_align100 | p 1.00 (an aligned offer at every line start) | about 0.72 | stress; maximal under one offer |

  - The stress settings are **not a published form**. They answer PHASE_812's open item with the authors' morph rules
    in place of uniform substitution.
  - p 0.25 is numerically anchored on C2077's fitted line-above weight. That is a different parameter: in the port,
    a per-word probability of copying a uniformly chosen word of the line above (audit D9).
  - PHASE_812's TimmAligned (uniform substitution, every word aligned) is not run. Its links aimed mostly at rare
    glyphs (OTHER), so it is a weaker test of the same idea.
- **Seeds.** Generator seed 813_000_000 + 10,000·e + m (`java.util.Random`, as the authors' pseudo mode). Null
  generator `default_rng([813, e, m])`.
- **Determinism (F2, smoke v2).** Twelve seeds per ensemble were generated in forward and in reverse order in separate
  JVMs: identical, 12 of 12 for every ensemble. The measurement repeated identically in different workers: 60 of 60.
  The audit's driver copy reproduces `SkeletonDriver`'s v1 output on 32 of 32 seeds, so no state is carried between
  seeds in one JVM (D3).
- **Members are not committed** (about 1 GB). `external/phase813_gen/*.jsonl` is gitignored. The run records each
  file's SHA-256 and each member's line hash.

## 5. Statistics, null, placement and labels (`scripts/lsq813.py`, `exact813.py`, `run813.py`)

### 5.1 Statistics and null

- **Statistics: PHASE_812's set, unchanged** (`lsq812._stats`, `build`, `recode`).
  - Codings: FK (each corpus's top 10 interior start glyphs + OTHER, primary) and R15 (record).
  - G2 and ASYM primary; ASYM_TRIM; G2L2; X_S_S, X_S_W2, X_W2_S, X_L_S, X_ROW_S; G2_B4 and ASYM_B4 under N_B4;
    SAME_RATIO.
- **Null: PHASE_811's N and N_B4**, 500 draws per member.
- **The only change in measurement is the sampler.** `exact813.null_index_hybrid` works per paragraph:
  - rejection (as `lsq811.null_orders`) with a budget of 400 proposals per draw;
  - 40,000 per draw instead when the paragraph's predicted DP size (from its composition alone) exceeds 2 million
    states (audit D13 a);
  - if the budget runs out, the exact sampler. It counts by dynamic programming the glyph sequences that keep the
    paragraph's same-start count, draws one with probability proportional to its count, then assigns each glyph's
    lines in random order inside their block.

  Both branches draw uniformly from the same constraint set, and the budget depends only on the paragraph's
  composition and the accept indicators. The mixture is therefore exact (audit D1). Certification:
  - **T1–T4** (`scripts/audit/test_exact813.py`, log `results/audit/test_exact813_log.txt`):
    - exact counts against enumeration;
    - uniform draws;
    - agreement with lsq811 on B;
    - agreement of the hybrid with the pure exact sampler on aligned members.
  - **C and D** (the audit's `lean813_sampler_checks.py`): DP counts against brute force on 60 random cases with
    0 mismatches, and hybrid-mixture uniformity at 51–100% fallback.
- **Cost.** In the timing smoke the median was 1.2–8 s per member and the maximum 88 s. The largest DP had 2.6 million
  states, and peak worker memory was 775 MB. The run uses 4 workers at Idle priority. Each member records its
  exact-branch use, largest DP and exact-branch seconds. The sampler cannot stall, but a rare paragraph can be slow
  and memory-heavy.
- **B reference.** B on the skeleton, 500 draws (`default_rng([813, 99, 0])`), plus a 5,000-draw record.

### 5.2 Placement and labels: PHASE_812's rule, unchanged (`lsq812.place`, `core_label`, `ensemble_label`)

- **Placement.** p2 = min(1, 2·(min(n≥B, n≤B) + 1)/(R + 1)). Outside if p2 ≤ 0.01; in band if B lies inside the
  members' 5th–95th percentiles.
- **Primary label from G2_FK and ASYM_FK:**
  - NOT REPRODUCED (B above / overshoot / mixed) if outside on either;
  - REPRODUCED if in band on both;
  - TAIL (B high / B low / mixed) otherwise.
- **Guards, as PHASE_812:**
  - the scale check (R15 gives another category, so TAIL "scale-dependent");
  - the excess guard (both codings);
  - the skip rule: UNRESOLVED if more than 5% of members are bad, or if the label changes with every bad member
    counted at ±10⁹.

  Bad members are generator errors (the driver's 130-try abort, a layout mismatch, a Java `Throwable`), measurement
  exceptions (including MemoryError) and non-finite z.
- **Qualifiers** (read for REPRODUCED or TAIL only; computed for all):
  - confinement (X_S_W2, X_W2_S, X_L_S, X_ROW_S);
  - lag 2 (G2L2);
  - N_B4 (G2_B4, ASYM_B4);
  - interior ends (ASYM_TRIM).
- **Labels compare z at the skeleton's size** (audit D5). z grows roughly with the number of off-diagonal pairs that
  G2 and ASYM see, and a copier's repeats move pairs onto the diagonal. A label is therefore not a comparison of
  dependence per pair; §5.4 and §7 handle that.

### 5.3 Profile readings (Q2; computed for every ensemble, read only for an ensemble that is not UNRESOLVED)

- **P1 lag 2:** G2L2_FK z (B +0.07). Decision-bearing for Q2; a PHASE_812 qualifier before the pilot.
- **P3 confinement:** X_ROW_S_FK z (B +0.74). Decision-bearing for Q2; a PHASE_812 qualifier before the pilot.
- **P2 avoidance:** SAME_RATIO (B 0.555). **Descriptive and foreseen** (audit D7).
  - B's avoidance against generators is C2101's, and the pilot gives every setting 0.91–1.49.
  - P2 bears on this generator's lack of a no-repeat rule, not on copy-and-modify generation as a class: a copier
    with a "do not repeat the start above" rule would match it trivially.
- **Placement and wording.** B is placed with the same rule.
  - **Differs:** outside (p2 ≤ 0.01), with the side named.
  - **Not distinguished:** in band. This is not evidence of a B-like profile.
  - **In the tail:** neither of the above.
- **Q2 never changes the primary label or the Q1 implication** (§7).

### 5.4 Descriptive (no label)

- **Off-diagonal FK pairs** per member: the FK table's total minus its diagonal, which are the pairs G2_FK and
  ASYM_FK see.
- **Per-pair excess** (audit D5 b): G2_FK and ASYM_FK excess divided by the off-diagonal FK pairs. B is placed with
  `lsq812.place`. Used in the §7 per-pair reading.
- **Realised sources** per member: shares of A, I and F; mean chooser calls per line start; the share of A starts that
  keep the first glyph above.
- **Start-pair cell excess** in B's FK labels, observed minus null mean: the ensemble mean, and B's top six
  off-diagonal cells.
- **Dose series.** Medians and bands of G2, ASYM, G2L2, SAME_RATIO and per-pair excess over the three stress doses.
  - No rate matching B is estimated or interpolated, and no dose is described as B's copying rate (audit D9).
  - z across doses mixes the dose with the pair count; the per-pair excess separates them.

### 5.5 Pipeline check and error rates

- **No ensemble is null-like by mechanics.** Every setting copies some line starts. The pipeline check is therefore
  the scrambled smoke: members shuffled inside each paragraph must give median |z| ≤ 2.
  - Done with v2: |z| ≤ 0.55 in all five ensembles (`results/audit/smoke_run813_log.txt`).
- **Error rates as PHASE_812:**
  - at most 0.02 per ensemble for a false NOT REPRODUCED if B were a typical member;
  - about 1% per qualifier or profile statistic for a false flag.

## 6. Rule check (`scripts/cal813.py`; `results/cal813.json`, `cal813_log.txt`)

- **The label rule is PHASE_812's**, checked there (cal812 v3: 7 of 9 expectations met; the OVER and INFL misses are
  recorded in PHASE_812 §6). No cal812 number needs re-running (audit D10):
  - cal812's plants are B-derived;
  - where no paragraph reaches the budget, the hybrid is bit-identical to lsq811 rejection;
  - elsewhere it draws from the same null.
- **New here: the pair-count effect** (audit D10). B-derived plants, R = 200 each, through `lsq813.measure` and
  `lsq812.ensemble_label`. The expected outcomes were written in `cal813.py` before it was first run:
  - **SUB_35** (B with each paragraph of 7+ lines kept with probability 0.35): a pure pair-count effect. Expected:
    - z falls roughly in proportion to the off-diagonal pairs;
    - NOT REPRODUCED (B above) on z;
    - B's per-pair excess inside the members' band, so the per-pair reading is "per pair not distinguished".
  - **ALIGN_25, ALIGN_50** (B, each line after a paragraph's first takes the first word of the line above with
    p 0.25 / 0.50): pairs move onto the diagonal, and the replaced starts carry B's lag-2 relation (dilution).
    Expected:
    - members' z below B's;
    - NOT REPRODUCED (B above) or TAIL (B high);
    - B's per-pair excess above the members' median; whether outside is not predicted;
    - the exact branch runs at pool scale.
- **At R = 200, "outside" means B beyond every member** (p2 = 2/201). At the run's R = 1,000 it allows up to 4
  members at or beyond B.
- **Outcome** (`results/cal813_log.txt`; R = 200, 0 errors; B reference G2 z +5.76, ASYM z +3.07):

  | Plant | Off-diag pairs | Members' median z G2 / ASYM | Label | B per pair vs members (G2; ASYM) | Expectation |
  |---|---|---|---|---|---|
  | SUB_35 | 89–234 | +2.36 / +0.91 | TAIL, scale-dependent (FK: NOT REPRODUCED B above; R15: TAIL B high) | 0.174 in band [0.050, 0.252]; 0.052 in band | z ∝ pairs: met. Per pair in band: met. Label: partly. FK met, but the existing R15 scale check turned it to TAIL, so the per-pair reading was not needed (the conservative guard fired first). |
  | ALIGN_25 | 300–349 | +2.31 / +1.20 | TAIL (B high) | 0.174 above band, p2 0.04; 0.052 in band | met; exact branch in 138 of 200 members |
  | ALIGN_50 | 176–241 | +0.67 / +0.49 | NOT REPRODUCED (B above) | 0.174 outside, B above; 0.052 in band; reading "per pair partly distinguished" | met; exact branch in 200 of 200, largest DP 1.17 M states, at most 66 s per member |

  - **Reading.** With fewer pairs, z falls roughly in proportion to them while the per-pair excess stays put (SUB_35).
    A B-above call can therefore be a pair-count effect, which is what the per-pair reading guards against. Copying
    the start above into B itself dilutes B's dependence per pair (ALIGN plants), so the per-pair reading does not
    excuse every B-above.
  - **Version note** (confirmation pass E7).
    - Three runs gave identical placements; only the per-pair reading's *logic* changed between them:
      - v1 (`results/audit/cal813_v1*`) read ALIGN_50 as "B above per pair too", although ASYM per pair was in band;
      - v2 used three cases (in band / outside / partly);
      - v3 (`results/cal813*`) uses the E1 rule. ALIGN_50: separation stands (G2 outside B above on z and per pair;
        ASYM per pair in band).
    - The docstring's expectations were written before the first run and were not edited afterwards; only the reading
      lines of `cal813.py` changed. The phase was not committed before the lock, so git cannot show this order. The v1
      and v2 outputs are kept and committed with the lock.
  - **T1–T4 re-run** after the adaptive budget and the one-offer wrapper: all pass (`results/audit/test_exact813_log.txt`).

## 7. Reading (pre-written)

B's position is always stated with the run's reference values. Every reading states the per-pair placements of
G2_FK and ASYM_FK (§5.4). Each reading for a stress dose also states:
- the realised A and F shares, on interior lines;
- the members' off-diagonal FK pairs against B's 448.

**The per-pair rule** (`lsq813.per_pair_reading`, used by `run813.py` and `cal813.py`; design audit D5 d, confirmation
pass E1). For a NOT REPRODUCED (B above) label, B is **separated** from the setting only if both hold:
- at least one of G2_FK and ASYM_FK is outside (B above) on z **and** its per-pair excess is outside (B above);
- neither statistic's per-pair excess is outside (B below), whether or not it is outside on z.

Otherwise the ensemble **counts as TAIL** for the implication below. The label itself is never changed.

**Per ensemble, Q1 (PHASE_812 §7's readings, with "copy-and-modify generation" for "generator"):**
- **NOT REPRODUCED (B above), separated.** "This setting does not produce B's start-to-start dependence at B's z on the
  skeleton, nor at B's dependence per off-diagonal pair on [the separated statistics]. B lies beyond all but at most 4
  of its 1,000 members." The other statistic's per-pair placement is stated.
- **NOT REPRODUCED (B above), not separated per pair** (per pair in band, in the tail, or outside B below on either
  statistic):
  - the reading is "B's z is above; per pair B is not separated from the setting (G2 [placement], ASYM
    [placement])";
  - when a per-pair excess is outside or in the tail with B below, add: "per pair, the setting's dependence is at or
    above B's on [statistic], so B's lead in z reflects the pair count";
  - "does not produce a link as strong as B's" is not written;
  - the ensemble counts as TAIL for the implication, and its qualifiers are read as for TAIL.
- **NOT REPRODUCED (overshoot).** "This setting produces start-to-start dependence beyond B's z." The mechanism can
  produce the dependence, so B's dependence is no evidence against it in kind.
- **NOT REPRODUCED (mixed).** "It differs from B on both statistics, in opposite directions." Each side is reported.
- **REPRODUCED.** "This setting produces start-to-start dependence, with a directional asymmetry, at B's z (G2 z, ASYM
  z) on the skeleton, by its own mechanism."
  - ASYM measures how much asymmetry there is, not which way it runs. Which cells carry it is the descriptive cell
    table (§5.4), not part of the label.
  - The qualifiers say where B and the members still differ.
  - A REPRODUCED at about half B's off-diagonal pairs means a higher dependence per pair than B's; the per-pair
    placement says so.
- **TAIL (B low).** Read together with REPRODUCED and overshoot (PHASE_812 E2).
- **TAIL (B high or mixed).** "Neither reproduced nor outside." Reported with ranks, side, qualifiers and the
  per-pair placement. It does not separate B from the setting: separation needs "outside".
- **UNRESOLVED.** Reported with its counts. No reading; the profile and per-pair placements are not read, although the
  JSON stores them.

**Q2 (for every ensemble that is not UNRESOLVED):**
- **P1 or P3 differs:** "the setting's line-start profile differs from B's in lag 2 / confinement", with the side.
- **P1 and P3 not distinguished, P2 differs:** "differs only in same-start avoidance, which C2101 already registers
  and which this generator lacks by construction; not a new separation."
- **P1 and P3 not distinguished:** never written as "reproduces the profile"; written as "not distinguished on lag 2
  and confinement".
- **Any P in the tail:** reported as in the tail.

**Implication (pre-written; computed by `run813.py` and stored as `implication` in `run813.json`).**
- **Trigger.** Any ensemble, released or stress, that counts as TAIL: every label other than NOT REPRODUCED (B above)
  and UNRESOLVED, and a NOT REPRODUCED (B above) that is not separated per pair. This includes REPRODUCED, overshoot,
  mixed and every TAIL.
- **When it fires:**
  - PHASE_811's dependence does not by itself separate B from copy-and-modify generation with aligned starts (stress
    trigger), or from the authors' released generator (released trigger).
  - From then on, no text may say that the line-start link argues against copy-and-modify generation.
  - PHASE_811's Tier-2 row (not yet registered) carries a scope note. Its wording is fixed now. Every ensemble that
    triggers is named, with its label, its realised aligned share on interior lines, and its off-diagonal pair ratio
    (members' median ÷ 448).
    - **Stress trigger, label other than B above:**
      > "PHASE_813: copy-and-modify generation with the start of the line above offered as source (Timm & Schinner's
      > released morph rules on B's layout; stress setting [ensemble], realised aligned share [A], [r] of B's
      > off-diagonal pairs) gives [label] on this row's G2/ASYM z. The dependence is not evidence against
      > copy-and-modify generation with aligned starts. This is not evidence that Currier B was produced this way;
      > no generator is excluded or re-admitted."
    - **Stress trigger, B above on z but not separated per pair:**
      > "PHASE_813: … gives NOT REPRODUCED (B above) on z at [r] of B's off-diagonal pairs, with B's dependence per
      > pair not separated from the setting's (G2 [placement], ASYM [placement]). The dependence is not evidence
      > against copy-and-modify generation with aligned starts. This is not evidence that Currier B was produced this
      > way; no generator is excluded or re-admitted."
    - **Released trigger:**
      > "PHASE_813: Timm & Schinner's released generator ([setting]) on B's layout gives [label] on this row's G2/ASYM
      > z at [r] of B's off-diagonal pairs. The dependence does not by itself separate B from that generator. This is
      > not evidence that Currier B was produced this way; no generator is excluded or re-admitted."
    - **Several triggers:** one sentence per ensemble, in ensemble order, then the closing sentences once.
  - PHASE_812's Tier-2 row (not yet registered) gets a cross-reference with the same facts.
- **No profile reading (P1–P3) weakens, conditions or reverses the Q1 implication** (audit D8). If the profile
  differs, that is stated beside it as a separate measurement, with P2 attributed to C2101.
- **If every ensemble is separated** (all NOT REPRODUCED (B above), all separated per pair, none UNRESOLVED;
  `all_b_above_sentence_allowed`):
  - "Copy-and-modify generation with the authors' rules, with the start above offered as source at every line start
    (realised share about 0.72 on interior lines), does not reach B's start-to-start z on the skeleton, nor B's
    dependence per pair on [the statistics separated in every ensemble, `per_pair_clause_statistics`]."
  - This is a measurement about these settings. It is not an exclusion of copying.
- **If any ensemble is UNRESOLVED,** the "every ensemble" sentence is not written, and the others are read one by one.
- **Released settings:** the result describes the authors' released generator on B's layout, not Timm & Schinner's
  hypothesis in general.

## 8. Not excluded, and limits (whatever the result)

- **No generator is excluded or re-admitted.** C2077 stands on its own kills (K2, K4), which this phase does not
  re-test, and so do C2080 and C2096.
- **The stress settings are not published forms.** They test the mechanism, not the authors' claim.
- **Realised doses.** The realised aligned shares are about 0.18, 0.35 and 0.70, not p. A share near 1.0 is not
  reachable under one offer per line start: the authors' checks reject about 30% of first sources. Forced starts are
  about 0.0001 (§2).
- **What G2 and ASYM can see.** On interior lines, about two thirds of aligned copies (0.64–0.67) keep the first
  glyph above. They fall on the diagonal, which N holds fixed. G2 and ASYM see only the remaining third of the copies
  and the other starts. P2 sees the repeats. Over all non-initial lines the share is lower (about 0.53), because a
  paragraph's second line copies a gallows-initial first line whose gallows is stripped (confirmation pass E2).
- **The one-offer dose is selective** (E10). About 30% of aligned offers are rejected by the authors' checks: a long
  (more than 5 tokens) or COMBINE start above, or a morph that fails the can-follow or repeat checks. Realised copies
  are enriched for copyable starts. "I" also contains the page chooser's own same-position copies of the line above,
  so A slightly understates "sourced from the start above".
- **Per-pair excess is FK only.** The excess guard uses either coding; the per-pair rule uses FK (E11 c).
- **Pair-count scale.** z is compared at the skeleton's size. Aligned members have fewer off-diagonal pairs than B,
  so the per-pair excess (§5.4) is needed to read magnitude (audit D5; rule check §6).
- **P2's scope.** It bears on this generator's lack of a no-repeat rule, not on copy-and-modify generation as a class
  (§5.3).
- **B's layout is imposed:** line lengths in words, page and paragraph breaks.
  - The released generator in its own layout makes paragraphs of about 4–10 lines, which rarely have interiors (7 or
    more lines are needed).
  - Its 55-character line budget is replaced by B's word counts.
  - B's page length (28.7 lines on average) matches the released page length (29), so the page chooser's reach is
    comparable.
- **Fixed inputs:** one seed line (the released default) and one morph rule set (the released `slim` morpher, with
  default probabilities). Other configurations are untested.
- **No fitting to line starts.** The p values are fixed doses, not fitted. No rate matching B is estimated from the
  dose series.

## 9. Files

| File | Role |
|---|---|
| `java/de/voynich/text/SkeletonDriver.java`, `java/de/voynich/text/sourcechooser/AlignStartChooser.java` | driver and stress chooser (this phase) |
| `scripts/lsq813.py` | generation, member placement, measurement with the hybrid sampler, per-pair excess, source shares, cell tables |
| `scripts/exact813.py` | exact and hybrid samplers for N and N_B4 |
| `scripts/run813.py` | the locked run (`PHASE813_SMOKE=1`: scrambled smoke; `PHASE813_SMOKE=timing`: timing smoke) |
| `scripts/cal813.py` | the pair-count rule check (§6) |
| `scripts/audit/test_exact813.py` | T1–T4 |
| `scripts/audit/lean813_*.py` | the design audit's checks (C, D, E–H, DP worst case) |
| `results/audit/` | certification, smoke, timing smoke, audit report and logs |
| `external/timm-selfcitation` (commit a6ede220), `external/jdk17` | gitignored; checksums of every source and conf file go into `results/input_checksums813.json` at the lock |
| lock step | `python scripts/run813.py --write-checksums` writes `results/input_checksums813.json`; commit; tag `phase813-lock` |

## 10. Audit record

**Design audit (lean-expert, `results/audit/lean_design_audit.md`).** D1–D3 are notes: the sampler is exact, the
measurement is identical to PHASE_812's, and the driver is faithful except for D4. The other items and how v2
answers them:

| Item | Severity | Fix in v2 |
|---|---|---|
| D4 | blocking | aligned offer once per line start (option b); sources recorded (A/I/F, calls); realised shares in §2, §4, §8; wording |
| D5 | blocking | off-diagonal FK pairs and per-pair excess (§5.4); labels read as z at the skeleton's size (§5.2); per-pair reading in §7; rule check §6 |
| D6 | blocking | §7 per-label readings as PHASE_812; trigger on any label other than B above and UNRESOLVED; mixed and UNRESOLVED readings; "directional asymmetry"; "copy-and-modify generation" |
| D7 | should-fix | P2 descriptive and foreseen; P1/P3 decision-bearing; "not distinguished"; tail and P3 readings |
| D8 | note | "No profile reading weakens the Q1 implication" in §7 |
| D9 | should-fix | realised shares; "numerically anchored on"; no rate estimated |
| D10 | should-fix | cal813: SUB_35, ALIGN_25, ALIGN_50 (§6) |
| D11 | note | readings in §7 carry the D4–D7 qualifications |
| D12 | should-fix | §8 additions; scope note wording fixed in §7 |
| D13 | should-fix | adaptive budget; 4 workers; DP size and exact-branch seconds recorded; timing smoke |
| D14 | should-fix | `grille778.py` checksum-locked; skeleton and layout hashes; ALLOW_UNLOCKED recorded; `Throwable` caught; no profile reading for UNRESOLVED |
| D15 | note | LABEL and comment wording; §5.2 sampler cost |

**Confirmation pass (lean-expert, `results/audit/lean_confirmation_pass.md`).** v2 fixed D4 and D6 and most of D5.
One blocking item remained:

| Item | Severity | Fix in v3 |
|---|---|---|
| E1 | blocking | per-pair rule: separated only if a statistic is outside (B above) on z and per pair, and neither is outside (B below) per pair; otherwise counts as TAIL; structured result (§7) |
| E2 | should-fix | keep-first-glyph measured on interior lines (0.64–0.67); `source_shares` reports both populations (§8) |
| E3 | should-fix | scope-note variants (stress, B-above not separated, released, several) and the "not evidence of production" sentence (§7) |
| E4 | should-fix | `run813.py` computes and stores the implication (`implication` in `run813.json`) |
| E5 | should-fix | source shares in their own `try` (`shares_error`), so descriptive code never makes a member bad |
| E6 | should-fix | re-run on the final code: scrambled smoke (F2 12/12 per ensemble, measurement 60/60, medians \|z\| ≤ 0.55), timing smoke (interior shares), cal813 v3 (placements identical), and the reporting-path check. That check's exec namespace lacked the new helper `share_summary`, so the phase author ran a copy, `lean813c_reading_path_v3.py`, identical except for that one name. R1: B reference identical, 20 of 20. R2: the reporting block runs to the end, with all rows ok and with one error row per ensemble (UNRESOLVED branch, implication computed). |
| E7, E8 | note | disclosures in §2, §6 and the status line |
| E9 | note | confirmed correct: one offer per line start, per-seed reset, A/I/F recording, adaptive budget, B reference, per-pair denominator |
| E10 | note | §8: the one-offer dose is selective; I contains the page chooser's own aligned copies |
| E11 | note | checksum write step (§9); `maxtasksperchild=50`; per-pair FK only stated in §8 |
| E12 | note | §7: named per-pair statistics, UNRESOLVED handling, qualifiers for B above counted as TAIL, per-pair placement in every reading |

## 11. Lock amendment 1 (2026-12-11, after the first locked attempt; tag `phase813-lock2`)

- **What happened.** Attempt 1 ran from `phase813-lock` (afe9730a).
  - It generated all 5,000 members (0 generator errors). The file SHA-256 hashes are recorded in
    `results/audit/attempt1/run813_attempt1.json`.
  - It measured B's reference: G2 z +5.76, ASYM z +3.07, G2L2 z +0.10, SAME_RATIO 0.555. These are B's values,
    already known (§2).
  - Claude Code then stopped it because the machine was critically low on memory. The cause was in `run813.py`: the
    main process held all 5,000 members (about 1 GB of JSON; 8.7 GB resident).
  - **Correction (made the same day).** The first version of this section said that no member was measured. That was
    wrong. It was based on a check made before the orphaned main process had finished its first save.
    - That process kept running for a short while after Claude Code's stop notice. Before the phase author terminated
      it, its workers had measured 250 members of **ts_page** (the released default; member indices 0–251, all status
      ok).
    - The run's periodic save wrote them to `results/run813_members.json`, and the log reached "250 of 5000 members
      (641 s)". These files were committed in the amendment commit by mistake. They are now kept only as
      `results/audit/attempt1/run813_attempt1_members.json` and `run813_attempt1_log.txt`.
    - **The phase author has not read these statistics.** Only the first 300 characters of the file were displayed,
      which hold one member's source shares and no statistic, plus row counts by ensemble and status.
    - **No choice depends on them.** The run is deterministic by seed, so the rerun recomputes the same 250 members.
      Their statistics must equal attempt 1's, and this is checked and reported after the run. Attempt 1's partial
      result can be neither selected nor discarded.
- **The change** (`run813.py` only):
  - members are streamed: the main process keeps each member's seed, byte offset, error flag and line hash, and each
    worker reads its own member from the file;
  - `LOCK_TAG` = `phase813-lock2`.

  Nothing else changed: generator, seeds, statistics, sampler, labels, readings, R and NNULL.
- **Checks:**
  - the scrambled smoke gives identical statistics before and after the change (120 of 120 rows, `results/audit/
    attempt1/smoke_run813_members_before_amendment.json` against `results/audit/smoke_run813_members.json`);
  - Java determinism 12 of 12 per ensemble; measurement determinism 60 of 60;
  - indexing attempt 1's 5,000 members takes 38 MB in the main process.
- **The rerun regenerates the members from the same seeds.** Their file hashes must equal attempt 1's. This is a
  further determinism check, reported in the write-up.
