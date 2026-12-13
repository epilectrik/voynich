# PHASE_811: lean-expert results check (after the locked run, before the write-up is committed)

**Scope.** This check covers the draft `INDEX.md` against `PRE_REGISTRATION.md` (v4, tag `phase811-lock`),
`results/run811.json` and `run811_log.txt`, `results/cal811.json` and `cal811_log.txt`, `results/posthoc/place811.json`
and `place811_log.txt`, `scripts/lsq811.py`, `run811.py`, `place811.py`, the design audit, and the registry rows C2101–C2105,
C2112, C549, C1830, C1233 and C1429.
- The reviewer had constraints, statistics and discipline priors only. No interpretive-layer document was read.

**Verdict in one line.** The calls are correct and every pre-registered number in `INDEX.md` reproduces. The problems
are in the reading.
- Two summary passages tilt toward idea 1 (R1).
- The exposure record is understated where the write-up names its "clearest" cells (R2).
- The registry text overstates A and H, and carries a post hoc letter-stream sentence (R3).
- Several derived statements are wrong or unmatched (R4–R8).

**Post hoc audit checks.** Items marked "post hoc audit check" were computed by this reviewer on the unblinded data.
- They are descriptive and not part of the locked run.
- Scripts (temporary, not in the repo): `C:\Users\EPILEC~1\AppData\Local\Temp\claude\157221c08219ed8f\07456414-9a20-4b3e-a016-e12d400193fc\scratchpad\a1.py` … `a8.py`.
- They import `lsq811` and use its null sampler N (`null_index`) and statistics unchanged.
- If any of these numbers is cited in `INDEX.md`, copy the script into `scripts/audit/` and label the numbers there as
  post hoc.

---

## Must-fix

### R1 (must-fix): "What this says" item 3 and the Calls reading tilt toward idea 1

**Reasons.**
- **"Idea 1 survived its kill test"** and the Calls line **"Its kill test did not kill it"** read as an upward update.
  - The pre-registration's vocabulary is "No outcome of this phase supports idea 1. The phase can only exclude it ... or
    leave it untested" (§1).
  - The DIRECTIONAL cell (§7) says only "consistent with a message and with other ordered processes".
  - The kill condition (T1 NOT DETECTED) did not arise, so the accurate statement is "not excluded".
- **"Full-plant messages would have been caught (power 0.96–1.00), and B fires."**
  - Power belongs to the NOT DETECTED branch: it bounds what a miss excludes.
  - Set beside a detection, it implies that B looks like a caught message.
  - Non-message processes fire T1 as well: C3 (time-symmetric, G2 power 0.91 at ε 0.75) and the post hoc first-order
    chain M1 (G2 z median +11.6).
- **"The dependence has a letter-stream-like strength and direction."**
  - Strength and direction are not specific to letter streams.
  - A first-order chain fitted to B and shrunk to B's lag-1 strength gives G2 z median +6.0 and ASYM z +3.2 (post hoc
    audit check, R4), the same as B.
  - C3 reaches B's G2.
  - The only feature that separates the families here is lag 2, which is post hoc.

**Edit.**
- In "Calls / Reading", replace "Per the pre-registration, no outcome of this phase supports idea 1. Its kill test did not
  kill it." with:
  > Per the pre-registration, no outcome of this phase supports idea 1. Its exclusion branch (T1 NOT DETECTED) did not
  > arise, so idea 1 is not excluded.
- Replace "What this says" item 3 with:
  > 3. **Idea 1 is not excluded and not supported.**
  >    - T1 fired, so the exclusion branch did not arise.
  >    - B's G2 and ASYM lie inside the full letter-stream families. They also lie inside a first-order chain fitted to
  >      B (post hoc), and C3 reaches B's G2. Strength and direction therefore do not distinguish a message from other
  >      ordered processes.
  >    - The one difference seen is post hoc: B has no lag-2 dependence. Letter-stream plants matched on lag-1
  >      strength are as quiet as B in 0–19% of replicates (8% pooled), a fitted first-order chain in about 39%.
  >    - Telling them apart needs a test with a pre-registered lag-2 or longer-range criterion, or an external channel.

### R2 (must-fix): the exposure record is understated, and pre-exposed cells are presented as findings

**Reasons.**
- **The interior pairs were all in a table printed before the lock.**
  - The Blindness line says "three rows of B's table and a lines-2..n table under another null were printed".
  - The lines-2..n table PHASE_786 printed contains every interior pair. Interior pairs are a subset of lines-2..n
    adjacent pairs in the same paragraphs.
  - Post hoc audit check: 1,371 readable lines-2..n pairs in ZL B (C2101 reports 1,382), of which the 564 interior pairs
    are 41%.
- **The cells the write-up leads with were already printed.**
  - PHASE_786's INDEX quoted B `q`→`sh` 2.7, A `q`→`ch` 2.2 and A `o`→`q` 1.9 (PRE_REGISTRATION §2).
  - Yet `INDEX.md` calls `q`→`ch`/`sh` "the clearest instance" ("What this says" 1), "the largest" (cell table), and
    "the leading direction in both languages" (A section).
  - These are partly pre-exposed cells, and the pre-registration fixed no per-cell reading.
- **The user's option to demote T1-B is not restated.** The pre-registration says the user may still demote T1-B to
  descriptive at bookkeeping (§2, Consequences). `INDEX.md` does not repeat this.
- **ALIKE in ZL B is effectively not blind** (H B's printed ALIKE; PRE_REGISTRATION §2, E2). The Blindness line omits
  this.

**Edits.**
- Replace the Blindness paragraph with:
  > **Blindness.** T1 in ZL B is "partly not blind" (PRE_REGISTRATION §2).
  > - PHASE_786 printed a lines-2..n observed/expected table, under unconditioned shuffles, that contains every interior
  >   pair; the interior pairs are 41% of its pairs. Its INDEX quoted B `q`→`sh` 2.7.
  > - PHASE_788 printed three rows (t, p, k) of interior-like transitions.
  > - The omnibus G2 under N had not been computed.
  > - The user may still demote T1-B to descriptive at bookkeeping.
  > - Look-alike counts, ZL B's ALIKE and Currier A are not blind and are descriptive.
- Under the cell table add:
  > `q`→`sh` (B), and `q`→`ch` and `o`→`q` (A), were among the cells PHASE_786 printed before the lock, in lines 2..n
  > under another null. Their prominence here is not a new observation.
- In "What this says" 1, replace "The clearest instance is a `q` start followed by a `ch`/`sh` start, not the reverse."
  with:
  > Descriptively, the largest single excess is a `q` start followed by a `ch`/`sh` start, not the reverse. That cell
  > was visible in PHASE_786's printed table.
- In the A section, replace "`q` → `ch` is the leading direction in both languages." with:
  > `q`→`ch` is among the largest positive cells in both languages. It was printed for A, and `q`→`sh` for B, by
  > PHASE_786.

### R3 (must-fix): the proposed registry entry

**Reasons.**
- **"A and H are the same" overstates.**
  - H B is a second reading of the same pages, not a replication.
  - A is largely not blind, and §7 says an A dependence "is not read for either idea".
  - A's direction is weaker once the end slots are removed: ASYM_TRIM z +2.28 (p 0.017); H A z +1.79 (p 0.047).
- **"Robust to blocks of ≤ 4 and to removal of alike first words"** cites uncalibrated companions as robustness.
  §7/E3: "Neither their silence nor their firing re-attributes T1 or T1-dir after the fact."
- **"Lag-2 silence is atypical of letter-stream plants (0–19%, post hoc)"** does not belong in a Tier-2 measurement
  row.
  - It is a post hoc placement bearing on a Tier-4 idea.
  - It is stated without the first-order-chain comparator (R4).
- **The scope is not stated.**
  - Interior definition: lines 4 to the one before last, in paragraphs of at least 7 lines.
  - Counts: 90 interiors, 564 pairs.
  - The null: what "beyond the same-glyph avoidance" means.
  - The data are pooled over sections and mostly hand 2 (71 of 90 interiors).
- **The DIRECTIONAL figures omit ASYM_TRIM.** ASYM's size fails under strong interior-end effects (C0c ^3: 0.055 at α
  0.01). ASYM_TRIM, which holds size there (0.005), is the companion that supports the direction.
- **"Leading cells" are partly pre-exposed** (R2).
- **Tier.** Tier 2 is justified for the measurement, with the label.
  - It matches precedent for partly not blind confirmatory tests (C2090, C2101 D1).
  - The test is a single pre-registered omnibus statistic at α 0.01, calibrated for size under five H0′ processes.
  - It sits at the p floor with z +6.38.
  - The exposure (R2) bears more on the cell description than on the choice of an omnibus G2.
  - The user's demotion option travels with the row.
  - No message or mechanism reading is registrable from this phase.

**Edit.** Replace "Proposed registry entry" with:
> New Tier-2 row (measurement):
> - **Statement.** "In Currier B paragraph interiors, the first glyph unit of a line depends on that of the line
>   above beyond a within-paragraph permutation that keeps each paragraph's count of same-start pairs (the C2101
>   avoidance). The dependence is directional.
>   - Data: ZL; lines 4 to the one before last, in paragraphs of at least 7 lines; 90 interiors, 564 adjacent pairs
>     with readable starts; pooled over sections, 71 of 90 interiors in hand 2.
>   - Status: PHASE_811; measurement; pre-registered, locked at phase811-lock.
>   - T1 partly not blind: PHASE_786 had printed a lines-2..n table, under another null, that contains every interior
>     pair, and quoted B `q`→`sh` 2.7."
> - **Figures.**
>   - G2 from quasi-independence (diagonal and OTHER→OTHER blanked): 196.8 against 109.8 (z +6.38, p 0.0002, the floor
>     at 5,000 draws).
>   - ASYM (Bowker) z +3.76 (p 0.0002).
>   - Without pairs touching the interior's first or last slot (ASYM_TRIM, calibrated): z +3.22 (p 0.003).
> - **Descriptive** (uncalibrated companions; they do not re-attribute the calls).
>   - Blocks of at most 4 lines (N_B4): G2 z +6.00, ASYM z +3.92.
>   - Without alike first words: +6.39 and +4.16.
>   - No lag-2 dependence: G2L2 z −0.26.
>   - H B (a second reading of the same pages): +6.06 and +3.29.
>   - Currier A (largely not blind): +4.20 and +3.86 (ASYM_TRIM +2.28).
>   - Largest cells (partly pre-exposed): `q`→`sh` 19 against 9.3 and `q`→`ch` 16 against 8.8; reverses 9 against 9.3
>     and 7 against 8.8.
> - **Not a message claim.** Any message or mechanism reading is echo-class; this phase cannot clear it.
>
> Notes on existing rows:
> - **C2101:** scope note (an extension; its measurements stand). "Beyond the same-start deficit, which first glyph
>   follows which is structured and directional in paragraph interiors (C21xx). Nothing is detected two lines back,
>   at the diagonal (D2) or off it (G2L2)."
> - **C1233 / C1429:** extend the existing line-start scope notes. "Nor did they test whether a line's first glyph
>   depends on the one above beyond the avoidance; in interiors it does (C21xx)."
> - **C2105** (cross-reference only): it found nothing specific to the overhead word in mid-line. C21xx is the
>   line-start analogue.

The lag-2 and letter-stream placement stays in the phase record (R4), labelled post hoc.

---

## Should-fix

### R4 (should-fix): the lag-2 placement compares unmatched quantities, and the M1 row switches definition

**Reasons.**
- **Letter-stream medians are unconditional.**
  - "A letter stream with B's lag-1 strength usually carries lag-2 structure (median z +1.2 to +3.7)" quotes the
    unconditional family medians.
  - Several of those families are far stronger than B at lag 1: German C1/C1b G2 z median +10.6 and +12.4.
  - Among replicates within 2 of B's G2 z, the G2L2 z medians are +1.0 to +2.6 (`place811.json`,
    `median_G2L2_z_among_G2_near`): Latin +1.58/+1.58, German +2.19/+2.60, Italian +1.03/+1.25, English +1.68/+1.55.
  - The matched n is 9 to 44 per family; pooled, 16 of 202 matched letter plants (8%) are as quiet as B.
- **The M1 row switches definition inside its column.**
  - The column is headed "among replicates with G2 z within 2 of B's", but M1's entry is "0.30 (all replicates)".
  - Only 3 M1 replicates fall within 2 of B's G2 z: 0 of 3 are as quiet as B, median G2L2 z +2.28.
  - M1's G2 z median (+11.6) is 1.8× B's, so "a first-order chain gives lag-2 values like B's" rests on a family
    unmatched on lag 1.
- **Post hoc audit check: M1 shrunk to B's lag-1 strength.**
  - M1 (B's fitted table) was shrunk toward the marginal, keeping the fitted diagonal: P = (1 − λ)·P_fit + λ·P_marg.
  - 100 replicates per λ, 500 N draws each.

    | λ | G2 z median [10–90%] | ASYM z median | G2L2 z median [10–90%] | share ≤ −0.26, matched on G2 |
    |---|---|---|---|---|
    | 0.28 | +6.0 [+4.0, +8.2] | +3.2 | −0.01 [−1.06, +1.38] | 0.39 (n 74) |
    | 0.20 | +7.5 | +3.9 | −0.17 | 0.54 (n 67) |

  - So the qualitative statement survives, and survives better than the M1 row shows.
- **"Leans against a natural-language letter stream in the planted form" is fair wording once the numbers are
  stated.** These 8% and 39% figures are themselves post hoc, after a post hoc choice of matching window. Mapped streams
  outside the planted form (§8: homophonic, syllabic or reduced alphabets) are not touched.

**Edits.**
- **M1 row.** Give the matched value: "0.00 (n 3); all replicates 0.30". Add a row:
  > M1 shrunk to B's lag-1 strength (λ 0.28; post hoc audit check) | +6.0 | +3.2 | −0.01 [−1.06, +1.38] | 0.39 (n 74)
  - Alternatively, re-run that family in `place811.py`, labelled post hoc.
- **Lag-2 bullet.** Replace "A letter stream with B's lag-1 strength usually carries lag-2 structure (median z +1.2 to
  +3.7); 0–19% of matched plants are as quiet as B." with:
  > Letter-stream plants matched to B's lag-1 strength (G2 z within 2) carry lag-2 structure: median G2L2 z +1.0 to
  > +2.6, n 9–44 per family. Between 0 and 19% of them (16 of 202 pooled, 8%) are as quiet as B. A first-order chain
  > fitted to B and matched on lag 1 is as quiet in about 39% (post hoc audit check).
- **"A first-order chain gives lag-2 values like B's."** Add: "(when matched to B's lag-1 strength; the unshrunk M1
  overshoots lag 1)".

### R5 (should-fix): "first-order succession" and "line types" go beyond what was measured

**Reasons.**
- **"First-order" is not tested.**
  - G2L2 is the marginal lag-2 dependence. It is not a test of Markov order, which would ask whether lag 2 adds
    anything given lag 1.
  - That it is at its null is consistent with a first-order process, not a demonstration of one.
- **"A first-order succession of line types, for example qo-lines followed by ch/sh-lines" implies the lines' content
  succeeds.** The data point to the line edge.
  - C2101 D1: words 3 to n−1 carry no trace of the line's own first glyph (bounded).
  - C2110: lines are not shown to fall into types.
  - Post hoc audit check, independence G2 under N, 2,000 draws (whole lines move, so a line's later words travel with
    it):

    | Table | z |
    |---|---|
    | start(N) → first glyph of word 2 of line N+1 | +1.15 (p 0.13) |
    | first glyph of word 2 of line N → start(N+1) | +0.35 |
    | first glyph of the last word of line N → start(N+1) | −0.16 |
    | start(N) → start(N+1), same G2 form, diagonal included (reference) | +7.47 |

  - The dependence runs edge to edge.

**Edits.**
- In "What this says" 1, replace "Interior line starts in Currier B follow a first-order, directional succession beyond
  the avoidance." with:
  > In Currier B paragraph interiors, a line's first glyph depends on the first glyph of the line above, beyond the
  > avoidance, and the dependence is directional. Nothing is detected two lines back.
- In item 3, replace "A first-order succession of line types, for example qo-lines followed by ch/sh-lines" with:
  > A succession of line starts with only adjacent-line memory, for example a `q` start tending to be followed by a
  > `ch`/`sh` start,
- Optionally add to item 2:
  > Post hoc, the dependence is start to start. Word 2 of the next line and the last word of the line above show
  > nothing (z +1.15, +0.35, −0.16), consistent with an edge property.

### R6 (should-fix): calibration and companion sentences over-attribute

**Reasons.**
- **"The calibration's non-message processes do not produce it" is inaccurate as worded.**
  - C3, a non-message time-symmetric dependence, produces G2 by design: power 0.467 and 0.908 at α 0.01 (ε 0.5 and
    0.75).
  - What holds is that the H0′ processes (no adjacency rule: C0b, C0c, C2) keep G2's size, and that C3 does not
    produce ASYM.
- **"They show that the obvious non-message routes do not account for it in their measured form"** attributes from
  uncalibrated companions, which §7/E3 forbids. The neutral form reports the values.

**Edits.**
- Replace the calibration bullet with:
  > **Calibration.** The H0′ processes without an adjacency rule keep G2's size at 0.010–0.020: glyph-specific
  > avoidance, position effects at the interior's ends, and drift up to 2.1× B's slopes. Only strong end effects
  > inflate ASYM (0.055), and ASYM_TRIM holds its size there (0.005) and stays at z +3.22 in B. A time-symmetric
  > dependence (C3) produces G2 but not ASYM.
- Replace "They show that the obvious non-message routes do not account for it in their measured form." with:
  > In their measured form they leave G2 and ASYM essentially unchanged (G2 z +6.00 to +6.39, ASYM z +3.92 to +4.16).
  > They are uncalibrated and do not re-attribute the calls.
- Replace "The dependence is not carried by neighbour likeness of first words:" with:
  > Neighbour likeness of first words is at its null mean:

### R7 (should-fix): non-message routes the write-up should name, with how each is covered

**Reason.** §7 asks the DIRECTIONAL reading to name drift, interior-end effects, C2102-type likeness and ordered
composition. The write-up covers these inside the robustness table. Four further routes, from Tier-2 rows, are not
named.
- **(a) The direction coincides with body drift.** C2112 has the qo share falling through bodies and C965 has the ch/sh
  share rising. That is the `q` → `ch`/`sh` direction.
  - Covered in-phase: C2 (size 0.015 at 2.1× B's slopes), N_B4 (G2 z +6.00, ASYM z +3.92), and the null G2L2. Drift
    would also produce lag-2 dependence.
  - Post hoc audit check: interior depth slopes are `q` −0.078 (shuffle SD 0.048, z −1.63) and `ch`+`sh` +0.034 (SD
    0.032, z +1.10). The signs match C2112/C965, but both are within shuffle range.
- **(b) Cross-line junction coupling.** C1212 reports cross-line terminal → initial chaining, flagged unresolved for
  plug-in bias; C1563 and C2106 cover junctions within lines. A start → end association inside line N plus end(N) →
  start(N+1) coupling would give start → start dependence that N cannot see.
  - Not covered in-phase. C2101 D3 tested only the diagonal.
  - Post hoc audit check, 2,000 N draws, line-final units y, m, l, n, r and other:
    - end(N) → start(N+1): G2 70.2 against 55.1, z +1.48 (p 0.083);
    - the same within strata of start(N): z −1.00;
    - start → start within strata of end(N): z +2.29, against a median +3.17 [+1.70, +4.74] over 20 random stratifiers
      with the same marginal, which is the sparsity reference.
  - The line end does not carry it.
- **(c) Line-length serial dependence.** C1830 and C1728 find a lag-1 line-length dependence. Not covered in-phase.
  - Post hoc audit check:
    - the start glyph is mildly associated with length class (above or below the paragraph's median word count): z
      +2.76, p 0.015;
    - lengths are serially correlated (paragraph-centred lag-1 r 0.237 against −0.126, drift included);
    - with N restricted to permutations within length class (1,000 draws), G2 z is +6.32 and ASYM z +3.78.
  - Length does not carry it.
- **(d) Section and hand.** Mixing cannot create the effect: N permutes within paragraphs, so composition is held. The
  effect may still be heterogeneous.
  - Post hoc audit check, N, 1,000 draws (p floor 0.001):

    | Subset | Interiors | Pairs | G2 z (p) | ASYM z (p) |
    |---|---|---|---|---|
    | Biological pages | 47 | 318 | +4.37 (0.001) | +1.58 (0.073) |
    | other sections pooled | 43 | 246 | +4.01 (0.001) | +4.67 (0.001) |
    | hand 2 | 71 | 437 | +6.17 | +3.06 |
    | hand 3 | 15 | 112 | +1.68 | +1.71 |

  - The dependence is present in both halves. The direction is not detected within the Biological pages alone.
- **(e) C2104 position classes inside the interior.** Covered by C0c, ASYM_TRIM and N_B4 (local positions held).
- **(f) Whole-line composition succession.** C1830 finds lag-1 PREFIX-JSD dependence; C1423 finds mode persistence.
  This route is bounded by C2101 D1 and by the word-2 check in R5.

**Edit.** Add a short "Other routes" paragraph after the robustness table:
> **Other routes (post hoc audit checks, descriptive; lean results check R7).**
> - **Drift.** Interior depth slopes of `q` (−0.078) and `ch`/`sh` (+0.034) have C2112's and C965's signs but lie
>   within shuffle range. C2, N_B4 and the null G2L2 argue against drift.
> - **Line end.** The last glyph of the line above carries nothing beyond its start (z −1.00 given start).
> - **Length.** Holding line-length class in the null leaves G2 z +6.32 and ASYM z +3.78.
> - **Sections.** The dependence is present in the Biological pages (G2 z +4.37) and in the other sections pooled
>   (+4.01). The direction is concentrated outside the Biological pages (ASYM z +1.58 against +4.67).

### R8 (should-fix): the cell-table statistics are wrong in the conservative direction and too diffuse

**Reasons.**
- **"About 5 would by chance" uses a normal approximation that does not hold here.**
  - Pearson residuals with small expected counts rarely reach |2| on the low side.
  - Post hoc audit check, 2,000 N draws: the null count of off-diagonal cells with |resid| ≥ 2 is 2.24 ± 1.37 (95th
    percentile 5). The observed 7 is reached in 0.4% of draws.
- **"The excess deviance is spread over many cells" is only half right.**
  - Post hoc audit check: per-cell deviance under the quasi-independence fit, observed minus its N mean.
  - The 7 cells carry 41.8 of the 87.0 excess, and 8 cells reach half the summed positive excess.
  - The `q` row alone carries 33.4 (38%). Its largest single contribution is a deficit not in the table: `q`→`t`, 1
    against 4.4 (Pearson residual −1.6). `q`→`p` is 1 against 3.5.
- **The effect is not only the `q` row.** Post hoc audit check: with every pair involving a `q` start removed (309
  pairs), G2 z is +2.87 (p 0.005) and ASYM z +3.02 (p 0.004).
- **The residual is not named correctly.** It is the Pearson residual (O − E)/√E against the mean of 1,000 N draws
  (`run811.describe`), not a "standardised" (adjusted) residual.

**Edit.** Replace the cell-table paragraph from "This is a description of cells, not a test." onward with:
> This is a description of cells, not a test. Residuals are Pearson residuals against the mean of 1,000 N draws.
> - 7 of 110 off-diagonal cells reach |resid| ≥ 2, against 2.2 ± 1.4 under N (post hoc audit check; reached in 0.4%
>   of draws).
> - The 7 cells carry about half the excess deviance (42 of 87). The `q` row carries 38%, including a deficit of `q`→`t`
>   (1 against 4.4) and `q`→`p` (1 against 3.5).
> - Without any pair involving a `q` start the dependence remains (G2 z +2.87, ASYM z +3.02, 309 pairs).

### R9 (should-fix): the C549 comparison misstates C549

**Reasons.**
- C549's statistic is the share of adjacent qo / ch-sh pairs that switch family. It pools both directions, so it is
  direction-blind. It does not show that within-line alternation is symmetric.
- Post hoc audit check, raw counts with no position control: in ZL B paragraph lines, a qo-word followed by a ch/sh-word
  occurs 1,106 times, against 1,354 the other way. That is the opposite direction to the line starts, but line-zone
  effects (C956) are not removed.
- No inference should be drawn either way.

**Edit.** Replace the bullet "Within lines, C549 measures a symmetric qo / ch-sh alternation between adjacent words. At
the line start the succession runs one way." with:
> Within lines, C549 measures how often adjacent words switch between the qo and ch/sh families, in either direction;
> it says nothing about direction. At the line start, `q` → `ch`/`sh` exceeds its reverse.

Alternatively, drop the bullet.

### R10 (should-fix): the idea 5 statements go past "neither result moves idea 5"

**Reasons.**
- §7 fixes the reading: LOOK is descriptive; "A LOOK at its null mean sits against the C4 cells it falls outside";
  "Neither result moves idea 5 in this phase."
- "What this says" item 4, "Idea 5 has no support in B: no look-alike avoidance", reads LOOK as evidence.
- LOOK also has low power. C4 at w 0.5 is detected in 19% of replicates at 0.05, and B's expected count is 5.9.
- B's own description says "B shows no look-alike avoidance". The supportable form is "none detected".

**Edits.**
- Replace item 4 with:
  > 4. **Idea 5 is not moved.**
  >    - B's LOOK is at or above its null mean (7 against 5.9), above the median of every C4 cell. LOOK has low power
  >      (C4 w 0.5 detected 19%).
  >    - A's LOOK is low (2 against 8.1), but A was not blind and its look-alike pairs are also word-family pairs.
- In the ZL B LOOK bullet, replace "B shows no look-alike avoidance." with "No look-alike avoidance is detected in B
  (low power)."

### R11 (should-fix): "What this says" 1 reads A and H as corroboration

**Reason.**
- "The same kind of succession is in A and in the H reading" sits inside the new-measurement summary.
- H is not independent: it is the same pages, read again.
- A is largely not blind. Its `q`→`ch` and `o`→`q` cells were printed (R2), and §7 says an A dependence "is not read
  for either idea".

**Edit.** Replace "The same kind of succession is in A and in the H reading." with:
> The H reading of the same pages gives the same result (G2 z +6.06). Currier A, largely not blind and descriptive,
> also shows a lag-1 dependence (G2 z +4.20).

---

## Minor

### R12 (minor): "It qualifies C2101's reading"

- The quoted phrases ("is a property of the line's edge", "no pattern longer than one line back") are PHASE_786's
  INDEX wording, not the C2101 row.
- The new result extends C2101 and contradicts none of its measurements.
- G2L2 blanks the lag-2 diagonal, so "the whole two-back table" overstates. The diagonal is D2's part, and lag 3 was not
  tested here.

**Edits.**
- Replace "It qualifies C2101's reading. C2101 said ..." with:
  > **It extends C2101.** PHASE_786 described the effect as "a property of the line's edge" with "no pattern longer
  > than one line back".
- Replace "This adds that the whole two-back table is at its null." with "This adds that the off-diagonal two-back table
  is at its null (lag 3 not tested)."

### R13 (minor): A's "largest cells"

- `y`→`q` is 4 against 13.1 (residual −2.51), larger in magnitude than `o`→`q` (+2.35).

**Edit.** Replace "Its largest cells are" with "Its largest positive cells are", and append ", and `y`→`q` is depleted
(4 against 13.1)".

### R14 (minor): small descriptive omissions

- **LOOK cells (B).** Also `p`→`k` 0 against 0.22 and `k`→`p` 0 against 0.20.
- **Calls table.** "diagonal blanked" should be "diagonal and OTHER→OTHER blanked".
- **"The stand-in's estimate holds".** Name the estimate: raw Latin letters avoid doubles at about A's ratio (0.40 against
  0.42, global Σp²).

### R15 (minor): disclosures

- **`place811.py` rebuilds the C1b map pools.** It keeps 100 maps with its own random generator, while the calibration
  kept 300. The C1b placement family is therefore not the calibration's C1b draw set; state this under Placement.
- **E1 statistics added after the calibration.** `cal811.json` stores no `lsq811` hash, so "G2/ASYM code paths were
  unchanged" cannot be checked from the stored artefacts. Either state that, or show the diff in the deviations
  section.

---

## Numbers verified (no change needed)

- **Calls.** G2 196.8 against 109.8, z +6.38, p 0.0002; ASYM 68.4 against 40.8, z +3.76, p 0.0002. 90 interiors, 564
  pairs, 55 same-start pairs. Provenance: git HEAD and lock tag both 31219b50.
- **Robustness table.** N_B4 +6.00 / +3.92; NA +6.39 / +4.16; NAQ +6.34 / +4.08; ASYM_TRIM +3.22 (p 0.003); G2L2 −0.26
  (p 0.58). ALIKE 15 against 15.68; ALIKE_QO 14 against 13.64.
- **Cell table.** All 14 observed/expected values (`run811.json` tables). 35 against 18.1 = 19 + 16 against 9.30 + 8.78
  = 18.08; reverse 16 against 9.29 + 8.76 = 18.05.
- **Placement table.** All medians and shares, after rounding (`place811_log.txt`).
- **LOOK.** B 7 against 5.86 (ratio 1.19, p_low 0.83); A 2 against 8.11 (ratio 0.25, p 0.0012). The A cells are correct.
- **A/H table.** All values.
- **C5 table.** All values. The 6–20% range = 300/4,666 to 300/1,504.
- **Calibration figures quoted.** G2 size 0.010–0.020; ASYM 0.055 under C0c ^3.
- **Runtimes.** 1,147 s, 29 s, and about 218 s (sum of the family times).

Note (2026-12-13): the session scratchpad was removed after a PC restart. The audit scripts cited above are in the repo at `scripts/audit/`: rc811_a1.py to rc811_a8.py (a1.py to a8.py; imports repointed from the scratchpad to their own folder) and acc811.py, acc811b.py, acc811c.py, h0prime811.py, mapfair811.py (copied unchanged).
