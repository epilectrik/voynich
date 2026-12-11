# PHASE_813 — lean-expert design audit (pre-lock)

Reviewer: lean-expert. I work from constraints, statistics and discipline priors only, and carry no interpretive
layer.

My agent definition forbids file reads. This audit cannot be done without reading the code, so I read only what the
request named:
- the draft `PRE_REGISTRATION.md`;
- `java/` (`SkeletonDriver`, `AlignStartChooser`);
- `exact813.py`, `lsq813.py`, `run813.py`, `scripts/audit/test_exact813.py` and the two audit logs;
- the authors' `SelfCitationTextGenerator`, the `sourcechooser/` and `morph/` packages, `Config`, `StatisticHelper`,
  `Constants`, `PseudoRandomNumberGenerator`, and the released `conf.properties`;
- `lsq812.py`, PHASE_812 `PRE_REGISTRATION.md` §5–7 and its confirmation pass E5;
- `lsq811.py`, and `ctl786.skeleton` / `grille778.skeleton` for the data path.

## Blindness record for this audit

**Not computed.** No G2, ASYM, ASYM_TRIM, G2L2, X_* or member SAME_RATIO was computed on any generated member.

**What was computed on unscrambled members.** Seeds 1–8 (outside the run's range; seeds 1–6 are the pilot's) of
ts_page, ts_align25, ts_align50 and ts_align100. Composition and null-scale facts only:
- where each line's first word came from;
- the share of aligned starts that keep the first glyph above;
- unreadable interior starts;
- off-diagonal start-pair counts;
- start-glyph diversity of long interiors, with the same-start ratio of the four most diverse ones;
- exact-branch usage, DP size and time.

**New exposures (add to §2):**
- the realised source shares (D4);
- the off-diagonal pair counts (D5);
- the diagonal share of aligned copies (D12).

**Checks** (each can be repeated after the lock):

| Script | Checks | Log |
|---|---|---|
| `scripts/audit/lean813_sampler_checks.py` | A–D | `results/audit/lean813_sampler_checks_log.txt` |
| `scripts/audit/lean813_generator_checks.py WORK_DIR`, then `lean813_glyph_diversity.py WORK_DIR` | E–H | `results/audit/lean813_generator_checks_log.txt` |
| `scripts/audit/lean813_dp_worstcase.py` | DP cost | `results/audit/lean813_dp_worstcase_log.txt` |

`lean813_generator_checks.py` writes an audit copy of the driver (`lean813_java_src.py`) to the work folder and
compiles it there.

**Machine load.** Everything ran at Idle priority with one worker. Nothing was written under `external/`.

---

## Findings

### D1 — NOTE: the hybrid sampler draws exactly from N / N_B4, and the certification is adequate

**The mixture is exact.**
- In the rejection branch, every proposal is a uniform within-block permutation of the readable lines. Whether it is
  accepted depends only on its same-start count.
  - Given acceptance, the proposal is uniform on the constraint set and independent of all other proposals.
  - The budget decision and the adaptive batch sizes depend only on the accept indicators.
  - So "rejection succeeded within budget" leaves the accepted draws i.i.d. uniform.
- The exact branch is i.i.d. uniform by construction:
  - every glyph sequence comes from the same number (∏ n_bg!) of line permutations;
  - the sequence is drawn in proportion to its exact count;
  - lines are assigned uniformly within each glyph and block.
- A per-paragraph choice between the two branches that depends only on the indicators (or on the paragraph's
  composition) is therefore exact.

**The DP is correct.**
- **Blocks.** `rem` is reset at each block's first slot. The incoming `rem` there is always the previous block's
  all-zero tuple, so the memo key is safe.
- **Block boundaries.** `prev` is carried across block boundaries, so a same-start pair across a boundary counts, as
  in lsq811's N_B4 rejection.
- **Unreadable slots** set `prev` to NONE and consume nothing.
- **The pairs_from bound.** `pairs_from[t]` counts the readable pairs (u−1, u) with u ≥ t, so it is a valid upper bound
  on the pairs still to be made. It prunes only infeasible states.
- **Float conversion.** `acc/tot` is correctly rounded integer division. The per-step probability error is about
  1e-16, and an option with a share below about 1e-16 gets no mass. This is negligible at 500 draws.

**My independent checks** (log lines C and D):
- **C (DP counts).** 60 random cases: 6–11 slots, 2–4 glyphs, planted runs, unreadable slots, N and N_B4. The DP count
  equals brute-force enumeration in every case, and equals the DP with the bound switched off: 0 mismatches.
- **D (hybrid mixture).** Budgets were set so that 51%, 73% and 100% of calls fell back to the exact count. The pooled
  hybrid draws are uniform over the enumerated permutations: χ² p 0.063, 0.877 and 0.742, none outside the set.

**T1–T4.** Together with C and D they are adequate certification. T4 covers only G2/ASYM FK under N on four members,
but T2 and D test the index draws themselves, and every statistic is a function of the index arrays.

**Fix.** Cite C and D in §5.1 alongside T1–T4.

### D2 — NOTE: `lsq813.measure` is `lsq812.measure` with the sampler swapped, and the cell tables are correct

- **Identical output on B.** On Currier B, with the same seed and 200 draws, `lsq812.measure` and `lsq813.measure`
  return identical values for every statistic (z, null mean, sd, p, excess) and every meta field: 0 differences (log
  B).
  - B never reaches the rejection budget (0/0 exact paragraphs).
  - When the budget is not reached, `_rejection` makes the same RNG calls as `lsq811.null_orders`.
  - So B's reference is PHASE_812's instrument exactly.
- **The same in code:**
  - RNG order: N draws, then N_B4.
  - The N_B4 step.
  - The `excess` loop.
- **Correct placement of the cell table.** `cells` is added after the excess loop. That is necessary, because the loop
  would fail on the cell lists.
- **The cell table is right.**
  - The mapping goes glyph name → corpus code.
  - B's 10 FK labels + OTHER are in a fixed order, with the diagonal included.
  - The null mean is taken over the N draws.
- **The only differences:**
  - no SlowSampler path;
  - meta gains `exact_paragraphs` / `exact_paragraphs_B4`;
  - the `cells` field.

### D3 — NOTE: driver fidelity. No listed difference creates or suppresses a start-to-start link by itself (the one that does is D4)

| # | Difference from `generateText` / `generateLine` | Effect on interior line starts |
|---|---|---|
| 1 | Page breaks from the layout. B's folios have 28.7 lines on average (median 32); the released page length is 29. | Intended. The page chooser's reach ("last L − 2 lines") is comparable to the authors' own layout. |
| 2 | Paragraph breaks from the layout, not random (released: after 4+ lines, p = 10·L %). | Intended. It sets the paragraph-initial lines, which are never interior. |
| 3 | Counters start at 0, and layout line 0 is paragraph-initial. The original starts at 1, with the seed line as line 1 of page 1. | Line 0 only. |
| 4 | The seed line is remembered in `statistics`, not written out. | None. The original never puts it in `lineArrays` either. |
| 5 | Counter order: `newLine`, then `newPage`/`newParagraph` on a final line, then `generateLine`. | Replicated exactly, including the quirk that a page-final line sees `linesInPage = 0`. Page-final lines are paragraph-final, so never interior. |
| 6 | Empty `lineArrays` at the start. | `PageSourceGroupChooser` and `PositionSourceGroupChooser` go to RANDOM mode (`size < initialLineCount`). `AlignStartChooser` needs a non-empty line above and a non-paragraph-initial line. Line 0 only. |
| 7 | Word target in place of the 55-character budget. | None on starts: a line's first group always fits. Lines average about 9 words in both cases. |
| 8 | Groups beyond the target are dropped and not remembered. | Line-final word only (for example the second group of a reuse-last morph). |
| 9 | No `tryToTrim`: no `ol → om`, shorter substitutions or leading-token removal at the line's end. | Line-final word only. It affects the X_L_S qualifier, not starts. |
| 10 | No paragraph-final shortening; one fewer RNG draw. | Paragraph-final lines are never interior. The RNG stream differs, with no structural effect. |
| 11 | The original can leave `isLineInitial` true if the first group does not fit. | Never happens in the driver (target ≥ 1). |
| 12 | `lineArrays` persists across pages, so a page's first line can source from the previous folio's last line. | As in the original. The first line is paragraph-initial. |

Also checked:
- **No zero-word lines.** No skeleton line has 0 readable words (minimum 1), so the authors' choosers can never pick an
  empty source line (that would throw).
- **Unreadable starts.** Every audit member has exactly B's 2 unreadable interior starts.
- **JVM reuse.** The audit copy of the driver reproduces `SkeletonDriver`'s output for 32 of 32 seeds. With F2, this
  shows no state carried between seeds in one JVM.
- **AlignStartChooser against §4.**
  - It does what §4 says per source choice: the first and second word of the line above, with a single-word line
    giving [w0, w0], and initial gallows stripped from both.
  - Its probability p applies **per chooser call**, and a line start can take many calls (D4).
  - Its comment "(a copied word is always modified)" is wrong. `splitGlyphgroup` returns the word unchanged when no
    split is possible (§2 states this correctly). Fix the comment.

### D4 — BLOCKING: at p 1.00, 11% of interior starts are forced suggestions, not copies; "every interior start copied" is false

**Evidence** (log F; seeds 1–8; 4,632 interior starts per ensemble; source of the accepted first word):

| Ensemble | aligned (A) | page chooser (I) | forced suggestion (F) | mean chooser calls per start | starts needing > 100 calls |
|---|---|---|---|---|---|
| ts_page | 0 | 1.000 | 0.000 | 1.59 | 0.000 |
| ts_align25 | 0.259 | 0.741 | 0.000 | 1.61 | 0.000 |
| ts_align50 | 0.478 | 0.522 | 0.000 | 1.73 | 0.000 |
| ts_align100 | 0.890 | 0 | **0.110** | 12.62 | **0.110** |

**Mechanism.**
- About 31% of line starts need more than one chooser call in every ensemble: the morph fails, or the result is
  rejected by the length, COMBINE or can-follow checks.
- At p < 1 each retry draws again, so the realised aligned share stays close to p.
- At p = 1.00 every retry offers the same source. If that source cannot be used (for example more than 5 tokens and
  at least 7 characters, or two COMBINE groups), the driver's loop reaches count > 100. It then takes
  `suggestGroupsForce`, a frequent i-, dy- or ol-type word.
- This is a start-to-start rule ("long or combined start above → frequent-type start below"). It is not copying, and
  it arises from AlignStart interacting with the retry loop. It is absent from the released generator.

**Why it blocks.**
- §4's table ("every interior start sourced from the start above"), `lsq813.LABEL` and §7 ("even when every interior
  start is copied") would lock a false description of the maximal dose.
- A REPRODUCED at p 1.00 could be carried in part by the 11% of non-copy starts.

**Fix** (any one, decided before the lock):
- **(a)** Keep the setting.
  - Have the driver record each line's source category, as `lean813_java_src.LeanAuditDriver` does: one character
    per line, plus the number of chooser calls.
  - Report the realised shares per member.
  - Pre-register a descriptive G2/ASYM (FK) with the pairs whose lower line is F masked (`Q.tables(..., masks=...)`).
- **(b)** Make AlignStart offer the aligned source on the first chooser call of a line start only, so later calls go
  to the page chooser. The dose is then "one aligned offer per line start", with a realised share below p.

In either case:
- state the dose as the per-call probability and give the realised shares;
- reword §4, §7, §8 and `LABEL`. p 0.50 has F ≈ 0, so it is the clean aligned-copy dose.

### D5 — BLOCKING: z depends on the number of off-diagonal start pairs; aligned members have 35–90% of B's, and §7 reads z as "strength"

**Evidence** (log GD). Readable adjacent interior pairs off the diagonal, which is what G2 and ASYM tabulate:

| Corpus | Off-diagonal pairs | Share of B's |
|---|---|---|
| B | 448 (of 494) | 1.00 |
| ts_page | 375–402 | 0.84–0.90 |
| ts_align25 | 313–341 | 0.70–0.76 |
| ts_align50 | 257–294 | 0.57–0.66 |
| ts_align100 | 145–181 | 0.32–0.40 |

**Why the pair count matters.**
- The diagonal is a structural zero, and N holds the same-start count fixed. So a copier's repeats shrink the sample
  that G2 and ASYM see.
- For a fixed per-pair dependence, the excess deviance grows roughly with the number of pairs, while the null sd
  barely moves: G2 null sd 10.8–13.2 for aligned members (T4) against B's 12.7–12.9 (T3). So z scales roughly in proportion
  to the pair count.
- **At p 1.00.** The pilot's G2 z (+4.75 … +8.68) on about 145–181 pairs means an excess per off-diagonal pair of about
  0.3–0.65. B's is 77.9 / 448 = 0.17. So the copier reaches B's z with roughly 2–4 times B's per-pair dependence.
- **At p 0.25 and the released settings.** B-above calls are partly a pair-count effect (70–90% of B's pairs).

**Consequences for §7.**
- "Reproduces the strength", "produces a link as strong as B's" and "does not produce a link as strong as B's" are
  not what z measures.
- The B-above direction is the non-conservative one. It feeds a claim that copying falls short of B.

**Fix:**
- **(a)** Report off-diagonal pairs per member (`pairs − same_start`, already in `meta`). Replace `pairs_range` in
  `run813.py`, which counts diagonal pairs too and is uninformative (493–497).
- **(b)** Pre-register a descriptive per-pair excess (G2_FK and ASYM_FK excess ÷ off-diagonal pairs), placed with
  `lsq812.place`.
- **(c)** Reword §7: the labels compare z at the skeleton's size.
- **(d)** Pre-write: when the label is NOT REPRODUCED (B above) but B's per-pair excess lies inside the members' 5th–95th
  percentiles:
  - the sentence "does not produce a link as strong as B's" is not written;
  - the reading is "B's z is above; per pair the members' dependence is not distinguished from B's";
  - it counts as TAIL for the §7 implication.
  - The label itself is unchanged. Like PHASE_812's excess guard, this can only move away from a separation claim.

### D6 — BLOCKING: §7's per-label readings depart from PHASE_812's, and the implication trigger misses overshoot

The label rule is PHASE_812's, unchanged. Its readings should be too, unless a change is argued.

- **(a) TAIL.** §7 reads "REPRODUCED, or TAIL" as "reproduces the strength and direction … within its members'
  spread".
  - PHASE_812 §7 reads TAIL (B high or mixed) as "neither reproduced nor outside", and TAIL (B low) together with
    REPRODUCED and overshoot.
  - TAIL (B high) at p 0.25 or 0.50 is a realistic outcome (D11), and calling it "reproduces" is wrong.
- **(b) Overshoot is missing from the trigger.** PHASE_812 reads overshoot as "the mechanism can produce the
  dependence; B's dependence is no evidence against it in kind".
  - Under the draft, "p 1.00 overshoots, p 0.25 below" triggers no scope note.
  - That leaves "the line-start link argues against copying" sayable after a result that shows the opposite.
  - This is the one non-conservative gap.
- **(c) Cases not covered:** NOT REPRODUCED (mixed); UNRESOLVED; profile readings of an UNRESOLVED ensemble (they are
  printed regardless).
- **(d) "Direction."** ASYM measures how much asymmetry there is, not B's direction. Write "a directional asymmetry of
  B's z". Which cells carry it is the descriptive cell table (§5.4), not a label.
- **(e) "Copying"** can be read as copying the manuscript from an exemplar. Write "copy-and-modify (self-citation)
  generation with aligned starts".

**Fix:**
- Per-label readings as PHASE_812 §7:
  - REPRODUCED;
  - TAIL (B low) read with REPRODUCED;
  - TAIL (B high/mixed): "neither reproduced nor outside";
  - overshoot;
  - mixed;
  - UNRESOLVED (no reading; profiles not read).
- Implication trigger: **any label other than NOT REPRODUCED (B above) and UNRESOLVED**, at any dose. TAIL (B high)
  is included: separation needs "outside", so a TAIL (B high) does not separate.
- Each reading for an aligned dose states:
  - the realised aligned share and F share (D4);
  - the off-diagonal pair ratio (D5).

### D7 — SHOULD-FIX: P2 (SAME_RATIO) is foreseen, and §7's Q2 readings are incomplete

**The outcome is already known.**
- B's same-start avoidance against generators is C2101's: B is below every member of seven ensembles, including the
  Timm port (descriptive).
- Against the authors' code, the pilot already gives every setting 0.91–1.49, against B's 0.555.
- P2 will read "differs (B below)" in all five ensembles.
- It extends C2101's descriptive comparison to the authors' code. It is not a test of this phase.

**What it bears on.** P2 bears on this generator's lack of an avoidance rule. A copier with a "do not repeat the start
above" rule would match it trivially. So it says nothing about copying as a class.

**Fix:**
- Label P2 descriptive and foreseen.
- The decision-bearing Q2 readings are P1 and P3, which were PHASE_812 qualifiers before the pilot.
- If "profile differs" rests on P2 alone, the reading is: "differs only in same-start avoidance, which C2101 already
  registers and which this generator lacks by construction; not a new separation."
- **Wording.** Replace "matches" with "not distinguished". A non-firing placement is not evidence of a B-like profile
  (PHASE_812's COPY lesson). "Aligned copying reproduces the line-start profile measured here" overreaches.
- **Missing readings:**
  - P3 differs (likely, if combining the line above's first two words moves word-2 material into the start);
  - B in the 1–5% tail (neither "differs" nor "not distinguished").

### D8 — NOTE: adding the profile readings after the pilot is acceptable as disclosed, with one guard

- P1 and P3 were pre-specified PHASE_812 qualifiers. P2 is selected knowing its outcome, so it is descriptive only
  (D7).
- The draft keeps Q2 out of the primary label and out of the Q1 implication. That separation must stay.
- The risk is an exit prepared in advance: P1/P2, chosen after the pilot, used after the run to restate that PHASE_811
  separates B from copying.
- **Fix.** Add to §7: "No profile reading (P1–P3) weakens, conditions or reverses the Q1 implication."

### D9 — SHOULD-FIX: doses — realised shares, the "C2077 weight" anchor, and the post-pilot midpoint

**Realised shares** (D4): 0.26, 0.48, 0.89 (+0.11 forced). Report the realised shares beside the nominal p.

**"0.25 is C2077's fitted line-above weight."** It is a different parameter.
- In the port (and `lsq812.TimmAligned`), `w_above` is a per-word probability of copying from the line above, a
  uniformly chosen word in the port.
- Here p is a per-call probability that a line's first word is sourced from the first word above.
- Write "numerically anchored on", not "is".

**The 0.50 midpoint was added after the pilot bracketed B.**
- The series is descriptive.
- Add: "No rate matching B is estimated or interpolated, and no dose is described as B's copying rate."
- Doses also differ in pair count (D5), so z across doses mixes the dose with the sample size. The per-pair excess
  (D5 b) separates the two.

### D10 — SHOULD-FIX: rule check — nothing in cal812 must be re-run, but one new plant is warranted

**What carries over unchanged:**
- **The sampler.** cal812's plants are B-derived. Where no paragraph reaches the budget, the hybrid is bit-identical
  to lsq811 rejection (D2); elsewhere it draws from the same null (D1). cal812's numbers stand as computed.
- **Profile placements** need no rule calibration. The p2 ≤ 0.01 rank rule false-flags at about 1% for an
  exchangeable B by construction.

**Not covered by cal812.** Members whose same-start count, and so off-diagonal pair count, differs strongly from B's
(D5). No cal812 plant varies it.

**Recommended before the lock:**
- **The plant.** A B-derived ALIGN ladder: each interior line's first word replaced by the first word of the line
  above with p 0.25 and 0.50, as PHASE_812's `lean812_align_cost.py` ALIGN_p.
- **How it is run.** Through `lsq813.measure` and `lsq812.ensemble_label`, R = 200–300 per rung, with the expected
  outcome written first.
- **What it measures.** How far B's own z falls when only its repeats rise and pairs move onto the diagonal: the
  pair-count effect, calibrated.
- **What else it exercises.** The exact branch in the pool, at Idle priority with at most 4 workers (D13).

If it is not run, §6 must say that the pair-count effect is uncalibrated.

### D11 — NOTE: power and the realistic labels (from the pilot; the readings depend on D4–D7)

General points:
- R = 1,000, so "outside" needs at most 4 members at or beyond B.
- REPRODUCED is demanding: an exchangeable B gets it about 80–85% of the time (PHASE_812 §5).

| Ensemble | Pilot (6 members) | Realistic label | Reading needed |
|---|---|---|---|
| ts_page, ts_position | G2 z ≤ +2.6 | NOT REPRODUCED (B above), near certain | B above on z; members have 84–90% of B's off-diagonal pairs (D5). |
| ts_align25 | G2 −0.54 … +3.02 | NOT REPRODUCED (B above) likely; TAIL (B high) if ≥ 5 of 1,000 reach +5.95 | The draft's TAIL reading is wrong (D6 a). |
| ts_align50 | not piloted | TAIL (B high), NOT REPRODUCED (B above) or REPRODUCED | Unmeasured, but chosen after the pilot to lie between the doses that bracket B (D9). It is the clean aligned dose (F ≈ 0, D4). |
| ts_align100 | G2 +4.75 … +8.68, ASYM +1.75 … +7.54 | **REPRODUCED most likely**; TAIL (B low) possible; overshoot on z very unlikely | "Reaches B's z with about a third of B's off-diagonal pairs (per pair 2–4× B), with 89% aligned and 11% forced starts" (D4, D5). |

At ts_align100, B sits inside both pilot ranges: from the pilot spread (sd about 1.6 on G2, 2.3 on ASYM), B is near
the middle on both.

At ts_align100, the profiles:
- **P1 (G2L2).** Five of six pilot members are above B's +0.07, so expect B inside the band or in its lower tail.
  "Differs" (≤ 4 of 1,000 below B) is unlikely.
- **P2.** Differs (B below), foreseen.
- **P3.** Unknown.

The most likely overall outcome therefore triggers the §7 implication, and its Q2 rests on P2 alone. §2 already says
the p 1.00 readings are not blind. The run mainly fixes the numbers. The pre-written readings must carry the D4–D7
qualifications to be correct.

### D12 — SHOULD-FIX: §8 limits and the scope note text

**Add to §8:**
- the realised doses and the forced share (D4);
- what the test can see:
  - 66–70% of aligned starts keep the first glyph unit above (log F), so they fall on the diagonal, which N holds
    fixed;
  - G2/ASYM see only the remaining ~30% of aligned copies, plus the other starts;
  - give the number beside the principle already stated;
- the pair-count scale (D5);
- P2's scope (D7);
- that B's page lengths match the released page length (28.7 against 29), so the page chooser's reach is comparable
  (a fact in the design's favour; currently unstated).

**The scope note.**
- PHASE_811's row is not yet registered (it enters at bookkeeping). Pre-write the note's wording now, so it is not
  composed after the result. Proposed:

  > "PHASE_813: copy-and-modify generation with the start of the line above offered as source (Timm & Schinner's
  > released morph rules, B's layout; stress setting, realised aligned share X%) reaches this row's G2/ASYM z
  > [label]. The dependence is not evidence against copy-and-modify generation with aligned starts."

- The PHASE_812 cross-reference: likewise.
- The sentence "From then on, no text may say that the line-start link argues against copying" is right as a class
  statement once (e) of D6 is applied.

**The all-NOT REPRODUCED (B above) implication** must drop "even when every interior start is copied" (D4) and "as
strong as" (D5).

### D13 — SHOULD-FIX: the exact branch can cost minutes and gigabytes on long, glyph-rich interiors

**Synthetic 26-line interiors** (B's longest; log `lean813_dp_worstcase_log.txt`):

| Distinct glyphs | DP states | Time | Peak memory |
|---|---|---|---|
| 7 | 0.14 M | 1 s | 69 MB |
| 8 | 0.8 M | 6 s | 0.24 GB |
| 9 | 3.2 M | 33 s | 0.8 GB |
| 10 | 6.9 M | 80 s | 1.8 GB |
| 11 | 7.1 M | 83 s | 1.8 GB |
| 12 | not done in 90 s | — | — |

**Generated members** (log H and GD):
- Long interiors reach 9 distinct raw start glyphs in every ensemble, some with same-start ratios of 1.6–3.1. These
  are candidates for the exact branch.
- In 8 members per ensemble, the worst exact paragraph was 7 glyphs: 0.8 M states, 6.6 s; 31 s of exact work per 8
  members at p 1.00.
- Over 5,000 members the tail will be reached. With 6 workers, several 2 GB paragraphs at once could exceed the
  machine's held-back budget. Python raises MemoryError, which counts the member as bad, or the machine thrashes.

**Fix:**
- **(a) An adaptive rejection budget.** Raise the budget (for example to PHASE_812's 20 M) before the DP when the
  paragraph's predicted DP size is large (∏(n_g + 1) · m · (k + 1) above a threshold).
  - This stays exact, because the budget depends only on the paragraph's composition, never on the draw values
    (D1).
  - Rejection at 20 M is cheap compared with a 7 M-state DP.
- **(b)** At most 4 workers, or a per-worker memory check.
- **(c)** Record per member the largest number of DP states and the exact-branch seconds.
- **(d)** A timing-only smoke on unscrambled members, at pool scale, reporting no statistic. The current smoke
  scrambles members, so the exact branch never ran in it (exact paragraphs median 0).

### D14 — SHOULD-FIX: `run813.py` — provenance and robustness (no mislabel path found in the label code)

**Checked, sound:**
- **Label code.** Generator errors and measurement exceptions (including MemoryError, an `Exception`) become rows
  without `z`. `ensemble_label` counts them as bad and applies PHASE_812's skip rule and ±10⁹ bound.
- **Excess guard keys.** The `{stat}_EX` keys match what the guard reads.
- **Seeds and order.** The seed-order assert and per-ensemble error counts are right.
- **Error rate so far.** 0 generator errors in 60 smoke and 32 audit members.

**To fix:**
- **(a) The skeleton is not checksum-locked.** It comes from PHASE_778's `grille778.skeleton()`, via
  `ctl786.skeleton`, and `grille778.py` is not in `input_files()`. Add it, and record a SHA-256 of the skeleton
  (`lines`, `folio`, `par_initial`, `keys`) and of `layout.txt` in the results.
- **(b)** Record `ALLOW_UNLOCKED` in the results when it is set.
- **(c)** `SkeletonDriver` catches `RuntimeException` only. A `StackOverflowError` or `OutOfMemoryError` in one seed
  would end the JVM and abort the run. Catch `Throwable` per seed and write an error row.
- **(d)** Do not print or read profile readings for an UNRESOLVED ensemble (D6 c).
- **(e)** Implement D4 (a), D5 (a)–(b) and D13 (c).

### D15 — NOTE: small text items

- **`lsq813.LABEL['ts_align100']`.** "Every interior line starts from the start above" is false (D4).
- **`AlignStartChooser` comment.** "Always modified" is false (D3).
- **§5.2.** "The sampler cannot stall" holds, but it can be slow and memory-heavy (D13). Say so.
- **§2.** The authors' mechanics as described check out against the code:
  - page chooser: 15/100 same position, last L − 2 lines, RANDOM on empty `lineArrays`;
  - position chooser: about 4% from the line directly above;
  - `tryToDeletePrefix`: `kedy → chedy` with 1/2;
  - `addLineInitalGlyph`: 30/100.
- **§3 and §5.1.** B's values are confirmed: 82 interiors, 494 pairs, 2 unreadable starts. In my check at 200 draws, B
  gave G2 z +6.00 and ASYM z +3.32 (Monte Carlo spread around +5.95 and +3.15).

---

## Blocking items

1. **D4.** At p 1.00, 11% of interior starts are forced frequent-type suggestions, not copies. Record each line's
   source category, report realised shares, and either mask F pairs descriptively or offer the aligned source once
   per line start. Reword §4, §7, §8 and `LABEL`.
2. **D5.** z scales with off-diagonal pairs, and aligned members have 35–90% of B's (p 1.00: about a third). Report
   off-diagonal pairs and a per-pair excess. Read labels as z at the skeleton's size, not "strength". Pre-write that a
   B-above label with a per-pair excess inside the members' band is not read as "not as strong as B".
3. **D6.** Align §7's per-label readings with PHASE_812:
   - TAIL (B high) is "neither reproduced nor outside";
   - the implication fires on any label other than NOT REPRODUCED (B above) and UNRESOLVED, including overshoot;
   - add the mixed and UNRESOLVED readings;
   - "direction" means ASYM size;
   - "copying" means copy-and-modify generation.
