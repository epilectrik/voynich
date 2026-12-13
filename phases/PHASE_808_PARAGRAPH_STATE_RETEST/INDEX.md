# PHASE_808 — Locked re-test of C1400: does a paragraph's terminal state carry information about the next paragraph?

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). No constraint row. C1400 stays at Tier 3 with its note restated (state clause UNRESOLVED; the −0.161 alternation within its null and withdrawn; the numeric-order T6 positive does not survive; no 17-feature coupling above about 0.06 on today's parser); C1785 flagged (the same folio-mean construction; re-test or demote). The user's 2026-12-09 sign-off that the six v7.49 demotions stay at Tier 3, and the v7.50 library line-order fix (611bf55a), are recorded in the changelog. The status lines below are as recorded at the run.

**Status:** RUN COMPLETE (2026-12-09); results recorded. **Bookkeeping not done**: no registry change, no version
bump, not pushed. Locked at `phase808-lock` (1877aff7).

**Question.** C1400 (Tier 3 since v7.49) registers that paragraph N's terminal state does not predict paragraph N+1.
The registered support:
- "0/8";
- the raw thermal continuity "entirely explained by folio-level shared environment";
- a folio-residualised −0.161 read as within-folio alternation.

PHASE_797 and PHASE_798 found its paragraphs built from lines sorted as text, together with further flaws, and owed
a locked re-test with a proper null. This is that re-test.

**Design** (`PRE_REGISTRATION.md` v2).
- **Audit and diagnostics.** A lean-expert design audit returned 11 required edits, all applied. Two further changes
  came from surrogate-only diagnostics before the lock; they are disclosed in §9 of the pre-registration.
- **Construction:**
  - `scripts/voynich.py` with the v7.50 line-order fix;
  - paragraphs from `par_initial` lines in transcript order;
  - only paragraph text (P blocks);
  - eligibility as P510: ≥ 3 body lines and ≥ 5 parsed tokens;
  - 270 paragraphs; 109 pairs that are truly adjacent and in the same block.
- **Windows and features** (C1400's): terminal = the last 2 body lines, initial = the first 2 body lines; 17 state
  features; zones by P510's procedure with k = 4.
- **Primaries (the state clause).** All are two-sided at 0.05/3, under a position-stratified null (EXCH-S): the
  folio's first paragraph is fixed, and the others are permuted within the early and late halves.
  - **P1:** mean Spearman over the 17 position-adjusted features, terminal(N) against initial(N+1). The adjustment
    covers relative position, its square, the first paragraph and window size; the null is Freedman–Lane.
  - **P2:** the terminal state's nearest zone equals N+1's zone.
  - **P3:** P1 on k, e, h.
- **Clause tests:**
  - **P0 (shared environment):** raw features under plain within-folio exchange.
  - **Alternation:** the −0.161 statistic against its own null.
- **Reading.** The registered parser (git 639a025f) decides; today's parser is reported.
- **Power and certification** were run before the lock: routing plants with β from −6 to 6, and trend plants. The
  reference effects follow an order-free rule.

## Checks
- **The registered construction is reproduced exactly:**
  - P510: 264 of 264 zone labels, centroids to 0.0;
  - C1400: 184 pairs, e ρ 0.2303, baseline 0.6848, residualised ρ −0.1610.
- **The corrected paragraphs differ from the registered ones.** Only 237 of 588 are identical.
- **Provenance.** The locked run asserted that `power808.json` was made by the same script (sha 685dd0db…). No p
  value fell in the seed band.
- **Power and certification before the lock** (§6.1 of the pre-registration):
  - Registered arm: no primary powered; P1 not certified (trend rejection 0.045 > 0.033).
  - Current arm: P1 powered (MDE80 0.062 / 0.063) and all three certified.
  - P2 and P3 cannot reach 0.80 power within the reachable effects in either arm.

## Results (R = 20,000)
| Test | Registered: obs / null mean / excess / p | Label | Current: excess / p | Label |
|---|---|---|---|---|
| P1 (17 features, adjusted) | 0.174 / 0.177 / −0.002 / 0.90 | UNRESOLVED (below power) | +0.007 / 0.76 | NOT DETECTED (MDE80 ±0.06) |
| P2 (next zone, k = 4) | 43 / 44.2 hits of 109 / −0.011 / 0.74 | UNRESOLVED (below power) | +0.012 / 0.76 | UNRESOLVED (below power) |
| P3 (k/e/h, adjusted) | 0.246 / 0.224 / +0.021 / 0.52 | UNRESOLVED (below power) | +0.003 / 0.94 | UNRESOLVED (below power) |
| P0 (raw, plain exchange) | 0.196 / 0.183 / +0.013 / 0.58 | EXCHANGEABILITY NOT REJECTED | +0.020 / 0.43 | same |
| Folio-residualised e (the −0.161 statistic) | −0.138 / −0.152 / — / 0.88 | WITHIN ITS NULL | −0.082 vs −0.139, p 0.52 | same |

S1 (direction) shows nothing in any test: forward minus crossed has p_upper 0.28–0.81 (registered) and 0.10–0.64
(current).

**Decision: C1400 UNRESOLVED.**
- The rule labels it parser-dependent because P1's label differs between the arms (below power in one, NOT DETECTED in
  the other). Both estimates are null.

## Descriptives (no verdict)
- **The numeric-order positives of PHASE_798 do not survive a proper null.**
  - A relative of C1400's T6 (tail type of N × zone of N+1) gives χ² 12.6 against a null mean of 11.2 under EXCH-S,
    p 0.32 (current: 16.0 vs 11.5, p 0.10).
  - PHASE_798's p 0.0006 came from a contingency χ² that ignores folio composition, on the uncorrected paragraphs.
  - Adjacent zone agreement: 59 against 57.1 (p 0.56).
- **The in-sample folio-mode baseline** (0.685) is 0.61 out of sample (leave-one-out). The terminal-state zone hits
  0.39.
- **e alone, raw, plain exchange, uncorrected and not position-adjusted:**
  - lag 1: ρ 0.48 against a null of 0.36, p 0.064 (current: 0.53 against 0.39, p 0.034);
  - lags 2 and 3: null.
  - After position adjustment the kernel test P3 is null.
- **Sensitivities are all null:** P2 at k = 2 and 3; every primary under EXCH-F; every primary without the
  two-paragraph folios (90 pairs).
- **S4.** Inside long paragraphs, two-line windows one line apart correlate at 0.31 (mean over 17 features, 128
  paragraphs; kernel 0.35). Across the paragraph boundary the raw value is 0.20. This is not a test: windows within a
  paragraph share that paragraph's identity.
- **Position coefficients** (a measurement in the manner of C2112): the terminal-window k share falls with relative
  position (−0.099 per unit), and so does qo (−0.056).

## Reading
- **C1400 stays at Tier 3.**
  - The locked re-test detects no state coupling beyond position in either parser arm.
  - It cannot bound the coupling for the deciding arm: 109 truly adjacent pairs, and a null that keeps position
    classes, leave too little room for power.
  - In today's parser arm, the 17-feature coupling beyond position is below about 0.06 mean Spearman (MDE80). P2 and
    P3 stay unbounded.
- **What the re-test settles:**
  1. **The −0.161 alternation is a construction artefact.** Removing each folio's mean from a few paragraphs gives
     −0.15 with no dependence at all. PHASE_797's reasoning is now computed.
  2. **The numeric-order T6 positive** (PHASE_798) does not survive a null that keeps folio composition. T3's
     relative here (P2, the next zone beyond position classes) is null. T3 itself was not re-run.
  3. **Raw adjacent windows are no more alike** than other paragraphs of the same folio on the 17-feature mean, so the
     shared-environment clause is not rejected. The e share alone is marginal.
- **C1785** (Tier 2; it extends C1400) residualises by folio mean in the same way (−0.093). It is likely the same
  artefact. It was not tested here.
- **Not separable:** state carry-over and page-level drift. This matters only if a coupling is found, and none was.

## Registry proposals (bookkeeping only on the user's word)
- **C1400:** stays at Tier 3. Restate its note:
  - state clause UNRESOLVED in a locked re-test (PHASE_808);
  - the −0.161 alternation is within its null and is withdrawn;
  - the numeric-order T6 positive does not survive a null that keeps folio composition, and the next-zone test is
    null;
  - with today's parser, no 17-feature coupling larger than about 0.06 beyond position.
- **C1785:** flag the −0.093 as the same folio-mean construction; re-test or demote.
- **Also owed at the next bookkeeping:**
  - the six v7.49 demotions signed off by the user on 2026-12-09 (C209, C221, C963, C1139, C1148, C1400 stay at
    Tier 3);
  - the v7.50 library line-order fix (611bf55a).

## Files
- `PRE_REGISTRATION.md`: v2 with the audit response, the disclosures and the power results (§6.1).
- **Scripts:**
  - `scripts/state808.py` (`--check`, `--dry`, `--power`, `--locked`);
  - `scripts/voynich_registered_639a025f.py`, the registered library;
  - `scripts/diag808_size.py` and `scripts/diag808_nulls.py`, the pre-lock diagnostics on surrogates.
- **Results:**
  - `results/check808.json`, `results/dry808.json`, `results/power808.json` (plus `power808_stdout.txt`);
  - `results/diag808_prelock.txt`;
  - `results/locked808.json` (plus `locked808_stdout.txt`);
  - v1 outputs kept as `*_v1.*`; v1's power output was read before the audit.
- **Runtimes:** power 62 min (both arms); locked 93 s.
