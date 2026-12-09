# PHASE_808 — Pre-registration: locked re-test of C1400 (does a paragraph's terminal state carry information about the next paragraph?)

**Version:** v2 (2026-12-09).
- v1 was a draft. A lean-expert design audit returned 11 required edits (§10); v2 applies them.
- Two further changes were made after the audit, on surrogate diagnostics (§9).
- The lock follows the power run. The locked run follows the lock tag.

**Script:** `scripts/state808.py` (`--check`, `--dry`, `--power`, `--locked`). **Results:** `results/`.

The locked run refuses to start unless `power808.json` was made by the same `state808.py` (SHA-256).

## 1. Why
C1400 (Tier 3 since v7.49) registers that the terminal physical state of paragraph N (kernel balance, category
profile, tail product type) does not predict the zone of paragraph N+1. The registered support:
- 0 of 8 tests positive after disambiguation;
- the raw thermal continuity between consecutive paragraphs (ρ +0.230) "is entirely explained by folio-level shared
  environment";
- the folio-residualised ρ −0.161, read as a within-folio thermal anti-correlation.

Named flaws in the registered test:
1. **Lines sorted as text** (PHASE_797). The paragraphs themselves were built from scrambled lines. Of the 588
   paragraphs, only 237 are identical to a paragraph of the corrected construction.
2. **Non-adjacent pairs.** Pairs were consecutive among zone-labelled paragraphs, so they skipped paragraphs in between.
3. **Mixed text.** Ring, circle and margin text and cross-block pairs were included; their order is the transcriber's
   (the C434 retraction class).
4. **In-sample baseline.** The folio-mode baseline (0.685) predicts each next zone from a mode that includes it.
5. **The −0.161 was not tested against its own null.** PHASE_797 reasoned that removing each folio's mean from about
   three paragraphs makes the correlation negative under no dependence. The surrogate dry runs agree: the null mean
   is about −0.15.
6. **Library fault.** Blocks that reuse line numbers were merged (fixed in `scripts/voynich.py`, v7.50).

PHASE_798's unchanged re-run in numeric order gave 3 of 8 tests positive, and the thermal disambiguation became MIXED.
Its verdict was "not established; a locked re-test with a proper null is owed".

**Known non-exchangeability.** Paragraphs are not exchangeable within their folio:
- C2112: qo share and line length fall with paragraph position (−0.314, −0.222);
- C2113 / C933: te/pch/tch/lch stand early in the folio;
- C747 / C844: first lines differ;
- C1257: consecutive-paragraph vocabulary coupling beyond a within-folio null.

Beating a plain within-folio permutation therefore re-detects known facts. The state clause is tested beyond position.

**Dependent row:** C1785 (Tier 2, extends C1400) uses the same folio-mean removal (−0.093).

## 2. Clauses tested
- **(a) State clause (primary).** Paragraph N's terminal state carries no information about paragraph N+1 beyond the
  folio's composition and the paragraphs' positions. Tested by P1, P2, P3.
- **(b) Shared-environment clause.** Whatever continuity exists is folio-level, i.e. paragraphs are exchangeable
  within their folio. Tested by P0. A rejection restates known facts.
- **(c) Alternation clause.** The −0.161 within-folio anti-correlation. Compared with its own null (descriptive).

## 3. Data and construction (fixed)
- **Tokens:** `scripts/voynich.py` with the v7.50 line-order fix; H track, Currier B, labels excluded. Uncertain words
  are kept for structure and dropped from features, as P510/P512 drop them. (The registered iterator dropped them
  before the paragraph split, which loses 3 `par_initial` marks.)
- **Lines:** (placement, line) units in transcript order.
- **Paragraphs:** a paragraph begins at a line whose first token carries `par_initial`. All 586 `par_initial` tokens
  are line-initial.
- **Eligible paragraphs** (270 of 588). All of the following must hold:
  - every line is in one P* block (paragraph text). 126 paragraphs contain non-P lines (ring, circle, margin,
    column text) and are excluded;
  - at least 3 body lines (192 excluded as short);
  - at least 5 parsed tokens;
  - both windows non-empty.
- **Windows** (C1400's): terminal = the last 2 body lines; initial = the first 2 body lines.
- **Features:** C1400's 17 state features (`compute_features_for_tokens` from the registered script). The kernel
  subset is k/e/h. The category fractions come from a keyword-imposed taxonomy (PHASE 745); they are used as
  registered.
- **Zones:** P510's procedure on the eligible paragraphs, with k fixed at the registered 4. This is now also the
  registered arm's silhouette choice; the current arm's choice is 2. Silhouettes are 0.10–0.14 at every k.
  - The k = 4 partition is stable across KMeans seeds: ARI mean 0.97 in both arms (minimum 0.91 and 0.96).
  - **ẑ(N)** is the nearest k = 4 centroid to the terminal window's 23-feature vector, with body line count excluded.
    Its self-agreement ẑ(p) = zone(p) is 0.61 (registered) and 0.62 (current).
- **Pairs:** (N, N+1) adjacent in the folio's paragraph sequence, both eligible, **in the same block**.
  - 109 pairs; 85 and 54 at lags 2 and 3.
  - 6 adjacent pairs that cross P blocks are excluded.
  - 19 pairs come from folios with exactly two eligible paragraphs. In 39 pairs, N is the folio's first paragraph.
- **Parser arms:**
  - *registered* (decides): `scripts/voynich.py` at 639a025f, which is identical to `git show 639a025f`;
  - *current*: reported. A disagreement is labelled parser-dependent.

## 4. Position, nulls and adjustment
- **Slot classes:**
  - the folio's first paragraph (class 0, always fixed);
  - early: relative position ≤ 0.5 (class 1);
  - late: relative position > 0.5 (class 2).
  - Relative position = position / (number of paragraphs in the folio − 1), counting all the folio's paragraphs.
  - Slot counts: 62 / 88 / 120.
- **EXCH-S (the null for all primaries).** The eligible paragraphs are permuted within class 1 and within class 2 of
  each folio. 30 of the 109 pairs have both slots fixed.
- **EXCH-F (cross-check).** The first paragraph is fixed and the others are permuted. 18 pairs are fixed.
- **EXCH (P0).** All eligible paragraphs of the folio are permuted.
- **REV (direction qualifier).** Each folio's order is reversed with probability ½.
- **Position adjustment (P1, P3).**
  - The window-size component is removed at paragraph level: the within-folio slope on the log of the window's token
    count. This does not depend on order.
  - The position component is removed in slot space: relative position, its square and a first-paragraph indicator,
    with within-folio slopes; folio means are kept.
  - Null: **Freedman–Lane**. Residual records are permuted within the EXCH-S groups and re-residualised on the fixed
    slot design.
- R = 20,000 permutations for P0–P3 and S1.

## 5. Tests
**Primaries (the state clause).** All are two-sided under EXCH-S at α = 0.05/3 = 0.0167 each.
- **P1:** the mean, over the 17 position-adjusted features, of Spearman ρ between terminal(N) and initial(N+1),
  across the 109 pairs.
- **P2:** the number of pairs with ẑ(N) = zone(N+1). It is two-sided because anti-prediction would also contradict
  "does not predict".
- **P3:** P1 restricted to the kernel features k, e, h (the claim's thermal core).

**P0 (the shared-environment clause).** P1's statistic on raw features, under EXCH. Two-sided, α 0.05.

**S1 (direction qualifier of a significant primary).**
- The statistic is forward minus crossed. P1/P3: on the residuals, terminal(N)·initial(N+1) minus initial(N)·terminal(N+1).
  P2: #[ẑ(N) = zone(N+1)] − #[ẑ(N+1) = zone(N)].
- Null REV. The tail follows the sign of the primary's excess. α 0.05.

**Seed band.** If a p value lies within ±0.0025 of its α:
- that test is re-run at R = 100,000 with a new seed;
- if the new p is within ±0.001 of α, the test is SEED-UNCERTAIN.

**S3 (descriptive; no verdict):**
- P0's statistic and the e ρ at lags 1–3 under EXCH;
- the folio-residualised e ρ against its own EXCH null (clause c);
- adjacent zone agreement under EXCH-S;
- C1400's T6 tail-type χ² under EXCH-S;
- P2 at k = 2 and 3;
- all primaries under EXCH-F;
- all primaries without the two-paragraph folios;
- leave-one-out folio-mode accuracy beside the ẑ hit rate;
- the nuisance coefficients (a position measurement in the manner of C2112);
- **S4:** two-line windows one line apart inside long paragraphs (≥ 5 body lines; 128 paragraphs), beside the
  across-boundary raw statistic. The paragraph boundary has the same one-line gap. This bears on C1834.

## 6. Power and certification (before the lock; no statistic of the manuscript's paragraph adjacency)
**Reference effects.** These follow a fixed, order-free rule: half the same-paragraph excess.
- P1: ½ × (mean Spearman between each paragraph's own terminal and initial position-adjusted windows − the EXCH-S
  Freedman–Lane null mean of P1).
- P3: the same on k, e, h.
- P2: ½ × (ẑ self-agreement rate − the EXCH-S null hit share).

**Routing plants.** These produce surrogate orders that keep each folio's first paragraph and each class's
membership, i.e. orders inside the EXCH-S orbit.
- A slot adjacent to the previous one in the same block takes candidate c with probability ∝ exp(β·s(previous, c)):
  - P1 plant: s is the 17-feature standardised similarity of terminal(previous) and initial(c);
  - P3 plant: the same on k, e, h;
  - P2 plant: s = 1[ẑ(previous) = zone(c)].
- β runs over −6 … 6 (11 values), with 200 surrogates each and R = 500 per surrogate.
- **Outputs:** power, mean planted effect, MDE80 on each side (the effect detected with power 0.80, interpolated), and
  the rejection rates of all three primaries under each plant.
- **Powered(t):** MDE80 ≤ the reference on both sides.

**Trend plants (certification of the position adjustment).**
- Each folio's first paragraph is kept. The others are placed in descending order of (standardised whole-paragraph qo
  share + σ·noise), as in C2112, with no routing.
- σ = 0.5, 1 and 2, with 200 surrogates each. Rejection rates of P0–P3 are reported.
- **Certified(t):** at every σ the trend rejection is ≤ 2 α_state = 0.033, and the size (β = 0) is ≤ 0.033.
- β = 0 gives the size by construction (the routing plant at β = 0 is a draw from EXCH-S). It checks the machinery,
  not exchangeability.

### 6.1 Power results (`results/power808.json`, made by state808.py sha 685dd0db…; read before the lock)
| Arm | Reference P1 / P3 / P2 | MDE80 P1 (+/−) | MDE80 P2 (+/−) | MDE80 P3 (+/−) | Powered | Trend max P1 / P2 / P3 | Size P1 / P2 / P3 | Certified |
|---|---|---|---|---|---|---|---|---|
| registered | 0.102 / 0.085 / 0.103 | 0.055 / not reached (0.78 at −0.055) | not reached (0.68) / 0.085 | not reached (0.70) / not reached (0.55) | none | 0.045 / 0.010 / 0.025 | 0.030 / 0.025 / 0.025 | P2, P3 (not P1) |
| current | 0.092 / 0.074 / 0.111 | 0.062 / 0.063 | not reached / not reached | not reached / 0.111 | P1 | 0.015 / 0.015 / 0.030 | 0.020 / 0.015 / 0.015 | P1, P2, P3 |

- **The planted effects saturate near 0.06–0.09.** Under EXCH-S with 79 movable pairs, routing within classes cannot
  produce larger excesses, so P2 and P3 do not reach 0.80 power inside the reachable range.
- **Consequence for the deciding arm:**
  - UPHELD (BOUNDED) cannot be reached;
  - a significant P1 cannot contradict, because P1 is not certified (9 of 200 trend surrogates rejected at σ = 1, above
    the 0.033 ceiling);
  - CONTRADICTED needs a significant P2 or P3; otherwise the verdict is UNRESOLVED.
- These are the test's capacities. The rule is unchanged.

## 7. Reading rule
- **P1 and P3.** If p < α_state, label CONTINUITY (excess > 0) or ALTERNATION (excess < 0), "BEYOND POSITION AND
  WINDOW SIZE", with S1 as FORWARD > CROSSED, FORWARD < CROSSED or FORWARD NOT DIFFERENT FROM CROSSED.
  - If the test is not certified, the label reads "…; NOT SHOWN BEYOND POSITION (adjustment not certified)".
  - If p ≥ α_state: NOT DETECTED if powered, otherwise UNRESOLVED (below power).
  - SEED-UNCERTAIN as in §5.
- **P2.** NEXT ZONE PREDICTED or NEXT ZONE ANTI-PREDICTED, with the same qualifiers.
- **State clause = C1400's verdict:**
  - **CONTRADICTED** if any primary is significant and certified;
  - **UPHELD (BOUNDED)** if all three are NOT DETECTED, i.e. powered. The bound is stated as the MDE80s;
  - **UNRESOLVED** otherwise.
- **Shared-environment clause (P0):** NOT EXCHANGEABLE (p < 0.05) or EXCHANGEABILITY NOT REJECTED.
- **Alternation clause:** WITHIN ITS NULL (p ≥ 0.05 against its EXCH null); otherwise the value and the null mean.
- **Arms:** the registered parser decides. The current arm is reported, and a disagreement is labelled
  parser-dependent.
- **Registry consequence** (bookkeeping only on the user's word):
  - **UPHELD (BOUNDED):** a return to Tier 2 is a promotion and needs human sign-off. It can restore only "no coupling
    larger than the MDE80s beyond position". It cannot restore "0/8", "entirely explained by folio-level shared
    environment" (see P0 and C2112) or the −0.161 alternation.
  - **CONTRADICTED:** C1400 stays at Tier 3, restated or retracted, and a new row records the finding with its
    qualifiers.
  - **UNRESOLVED:** C1400 stays at Tier 3.
  - C1785 is reviewed with the outcome.

## 8. Limits; not tested
- **A positive state result cannot separate state carry-over from page-level scribal drift** that weakens with line
  distance (C2086/C2087 describe such drift for the e-run choice). Such drift would produce CONTINUITY and FORWARD >
  CROSSED, and it would survive the position adjustment. Separating the two needs an external test or the human.
  Interpretation of any outcome belongs to the expert-advisor and INTERPRETATION_SUMMARY, not to this phase.
- **EXCH-S leaves 30 of the 109 pairs fixed,** so the primaries draw on the other 79.
- **Zones are a k-means cut of a continuum.**
- **Not tested:** operational interchangeability; layout order as an external sequence (C1400's scope note); C1400's
  eight original tests one by one.

## 9. Disclosures (partial unblinding and changes after the audit)
- **Earlier phases looked at numeric-order values.** PHASE_798 computed them for C1400's own scripts on the
  uncorrected paragraphs (merged blocks, mixed text, non-adjacent pairs): T3, T6 (χ² 23.8, p 0.0006), and the lag e ρ
  0.31 / 0.26 / 0.15. PHASE_797 computed C1257's coupling in true order (p 0.011). P2 and the S3 tail χ² are relatives
  of T3 and T6.
- **k = 4** was fixed after check808 v1 showed the silhouettes. Silhouettes do not depend on order.
- **v1's power output was read before the audit** (`results/power808_v1.json`: power 0.98 and 0.82 at references of
  0.10, on v1's design). The v2 references follow the auditor's rule as written, and the MDE80s are reported whatever
  the outcome.
- **After the audit, surrogate-only diagnostics changed the design twice** (`scripts/diag808_*.py`,
  `results/diag808_prelock.txt`):
  1. The window-size covariate moved from the slot design to paragraph level. It belongs to the paragraph; in the
     slot design the Freedman–Lane re-projection mixed paragraphs.
  2. P1 and P3 use EXCH-S, not EXCH-F. Class-preserving surrogates (the manuscript's own order keeps its class
     composition) biased the EXCH-F Freedman–Lane null for P3 by +0.032; EXCH-S was unbiased (+0.001).
  - Final size on 150 β = 0 surrogates: rejection at α of 0.020, 0.027 and 0.007 (P1, P2, P3).
  - No statistic of the manuscript's paragraph adjacency was computed.
- **The dry runs** (`dry808.json`, `dry808_v1.json`) use surrogate orders.

## 10. Audit response (lean-expert design audit, 2026-12-09)
| # | Required edit | Done |
|---|---|---|
| 1 | Non-P "paragraphs" and cross-block pairs | P-only eligibility; same-block pairs; the 6 cross-block pairs are excluded and counted |
| 2 | EXCH is already rejected; first paragraph special | First paragraph fixed in every primary null; state clause tested beyond position (EXCH-S and Freedman–Lane); P0 reports the shared-environment clause separately; C2112, C2113, C747, C844 and C1257 cited |
| 3 | P2 had no qualifiers | P2 under EXCH-S (position-stratified), two-sided, with a REV direction qualifier |
| 4 | Disclose partial unblinding | §9 |
| 5 | Reference effects unjustified | Order-free rule (half the same-paragraph excess); MDE80 always reported; v1 power disclosed |
| 6 | Alternation not powered | Negative β in every plant; powered requires both sides |
| 7 | Thermal-only coupling | P3 (k/e/h) is a third primary at α 0.05/3, with its own plant |
| 8 | S1 tail and labels | Tail follows the primary's sign; labels FORWARD > / < / NOT DIFFERENT FROM CROSSED and NOT SHOWN BEYOND POSITION; drift limit in §8 |
| 9 | S2 not certified | Trend plants certify the adjusted primaries; size checked at β = 0 |
| 10 | Registry consequence | §7: what UPHELD can and cannot restore; qualifiers carried; C1785 |
| 11 | Provenance | check, dry and power re-run on the final script; the locked run asserts the power file's script hash |

**Suggested edits adopted:**
- folio fixed effects (within-folio slopes), a quadratic position term and nuisance coefficients reported;
- the "beyond position and window size" label;
- the two-paragraph-folio count and a sensitivity without those folios;
- the seed band;
- P2 two-sided;
- ẑ reliability and k = 4 stability reported before the lock;
- S4;
- alternation reported as its own clause;
- the note on the β = 0 size row;
- the registered library's equality with `git show` recorded.

## 11. Checks before the lock (`results/check808.json`)
- **The registered construction is reproduced exactly:**
  - P510: 264 of 264 zone labels, best k 4, centroid difference 0.0;
  - C1400: 184 pairs, e ρ 0.2303, folio-mode baseline 0.6848, folio-residualised e ρ −0.1610, 57 folios.
- **Corrected construction:** figures as in §3 and §4. The vectorised ranks equal `scipy.stats.rankdata`.

## 12. Deviations
None before the lock. Any later deviation will be recorded here with its reason.
