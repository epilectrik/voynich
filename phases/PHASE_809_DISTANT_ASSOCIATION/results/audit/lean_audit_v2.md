# PHASE_809 pre-registration (DRAFT v2): lean-expert confirmation audit before lock

Date 2026-12-09. Auditor: lean-expert (constraints, statistics and discipline priors; no interpretive layer).
Previous audit: `lean_audit_v1.md` (NOT LOCKABLE AS DRAFTED, 14 required edits).

## 0. What was read and what was run
- **Read (phase files only):** `PRE_REGISTRATION.md` (v2, filled); `scripts/core809b.py`, `run809.py`,
  `calib809.py`, `zrule809.py`, `gen809.py`, `prelock_expansion809.py`, `prelock_regmatch809.py` (header and
  criterion); `results/dry/run809_log.txt` and `run809.json`; `results/calib/size809_summary.txt`,
  `size809_v1_summary.txt`, `zrule809.txt`; `results/prelock/b_register_profile_log.txt`, `_type_log.txt`,
  `regmatch809_v2_log.txt`, `expansion809_log.txt`; the git history of the phase directory and of
  `scripts/voynich.py`; the v2 draft of the pre-registration as committed in abd31edc (before the power panel).
- **Computed from committed control files (no new runs):** per-setting Mantel null sds and the dispersion of
  (obs − null mean) in W units from `size809.json`; the power panel's null sds by k and at each work's B-matched k from
  `power809.json`; IPF non-convergence counts in both panels.
- **Ran (controls only, Idle priority, 4 workers, ~10 min, scratch script outside the repo):** a combined-production
  diagnostic (§2 F4): three combinations of certified size-set components × 8 seeds, the locked statistic (winsorised,
  raw, M 20, Mantel R 1,000, split seed 809), with PHASE_801/804 rep and loc2 per corpus. The script and its log stay in
  the session scratchpad (`combo_check.py`, `combo_check_log.txt`); the method is stated in F4 so it can be reproduced.
- **Blindness.** No statistic of this phase, and no page-level sharing, co-occurrence, association or composition
  statistic, was computed on Currier B. `run809.py` was not run. The only B-derived numbers used are those the
  pre-registration already lists (skeleton, marginals, the logged per-feature register profile); the combination
  diagnostic reads B's page × signature profile through REG-B exactly as the size panel does.

## 1. Verdict: LOCKABLE WITH EDITS

The v1 failures are fixed where they were located: the per-half fit removes most of the cross-half mirror (G2 means
now +1.0 to +1.5 against a 4.41 bar, where v1's draft gave a mean of 2.27 against a nominal p 0.01), per-distance
dummies remove bound-order drift (AR-T/AR-F means −0.11 to +1.07), the fits converge (1 failure in 48,960 lean fits, worst margin error 0.015 tokens), the calibration
texts are whole and non-overlapping, and the scope sentence now says what the test cannot exclude. Replacing the
refitted bootstrap by a Mantel null with a size-calibrated critical z is sound as an empirical calibration, provided the
transfer of that calibration to B is checked on the size side as well as the power side (F1). That check and the other
required edits below are text or small code changes; none needs new calibration, given the combination diagnostic
(F4).

Statistically the phase can run. Whether it is worth spending B's blindness on a test whose power at the B-matched
spelling count is 0.47 is a research-strategy choice for the human (§3 Q3); the pre-registration must say that the run
consumes B for this statistic family.

## 2. Findings

### F1. The Mantel null sd tracks the structure the test is looking for; size calibration does not cover that region
From the committed control files (winsorised, raw):

| Corpora | Mantel null sd | Notes |
|---|---|---|
| Size set (168 runs, 21 settings) | 0.0222–0.0292, median 0.0255 | per setting, sd(obs − mean) / median null sd = 0.82–2.11 |
| Boundary (MOOD, quire-shuffled, sheet-order drift; 9 runs) | 0.0331–0.0384 | z 10.4–14.4 |
| Coded controls, k ≤ 4 (145 runs) | 0.0275–0.0376 | the transfer reference of §6 |
| Coded controls at the B-matched k (58 runs) | 0.0254–0.0329, median 0.0288 | corr(null sd, z) = **0.91**; the 26 runs above 4.41 all have null sd ≥ 0.0285 |

The null sd is not a nuisance scale here: it rises with cross-page structure (coded text and boundary productions both
widen it), and among coded controls it predicts z almost perfectly. Consequences:
- A DETECTED on B will very probably come with a null sd at or above the top of the size set's range (0.0292). There
  the z calibration is extrapolated: no certified no-message production lives in that region, and the only
  no-message productions that do (the boundary set) all fire. The decision can stay as it is (z is scale-free; whether
  the size set's ratio of sampling sd to relabelling-null sd, 0.82–2.11, holds in that region is untested), but the
  reading must report where B's null sd lies. Required edit 1.
- The §6 transfer check looks only at the power side (B's sd against the k ≤ 4 range, 0.0275–0.0376). The dry run
  on G0 gave 0.0262, below that range, which §6 rightly treats as passing (a smaller sd only raises power for a given
  excess). Nothing needs to change there.

### F2. The dry run predates the final script; the transfer-recompute branch has never executed
`results/dry/run809_log.txt` was produced at commit c8ef5c5f. `run809.py` changed by 34 lines afterwards (4e9a6adc): the
transfer recomputation, the UNRESOLVED and SEED-UNCERTAIN logic and the CALL line. The dry log shows z_crit 4.0, no
CALL line, and a transfer range 0.0252–0.0368 read from a partial `power809.json` (the final file gives 0.0275–0.0376).
The branch `sd_b > max(sds)` that can turn the primary UNRESOLVED has never run on anything. Required edit 4.

### F3. Run-script logic that differs from, or goes beyond, the text
1. **Transfer failure overrides a detection.** `run809.py` sets UNRESOLVED whenever K* < 2 at B's null sd, whatever
   the primary z. Transfer is a power argument and bears only on the NOT DETECTED branch; a z above the calibrated
   critical value is a detection whatever the power. §7 is ambiguous on this ("UNRESOLVED: transfer fails"). Required
   edit 2.
2. **K* re-read is not carried into the wording.** If the transfer recomputation re-reads K* (e.g. to 2), §7's fixed
   "up to four spellings" would be wrong. Required edit 2.
3. **"Certification fails" in §7 has no run-time meaning:** certification was completed before the lock. Delete it or
   define it. Required edit 2.
4. **The library pin is recorded, not enforced.** `guard()` writes the last commit of `scripts/voynich.py` but does not
   check it. It matches today (611bf55a, sha256 9d807cb42cab5ffa), but the MIDDLE family key depends on the parser
   (C932's verdict flipped between parsers, C2113). Required edit 5.
5. **No rule for non-converged primary fits on B.** Lean fits in the panels: 1 of 48,960 non-converged, worst error
   0.015 tokens; the expanded model on G0 (dry): 9 of 80 non-converged, worst 0.020; on the REGX calibration point 78 of
   80. B could behave differently. Required edits 6 and 7.
6. **Secondary R is in the code only** (min(2,000, R)). Required edit 9.
7. Everything else matches: winsorised Pearson at ±4, raw variant, Z_CRIT 4.41, split seeds 809/8091/8092, M = 20,
   R = 10,000, blocks B-2 and S-3 (H-2 secondary), analysed types (block count ≥ 2, outside the corpus top 50), LEAN
   partitions (11), smoothing 0.05, tolerance 0.01 tokens, cap 3,000, per-distance dummies on transcript-order
   positions, pair-count-weighted pooling of per-block correlations, the K* and B-matched-k definitions (same code
   as `zrule809.py`), the call order UNRESOLVED > SEED-UNCERTAIN > DETECTED / NOT DETECTED.

### F4. Combined productions (v1 required edit 5, not answered in §11)
The v1 audit required combinations (family weights + bound-order drift + registers) in the size set, because a
no-message scribe would have them all at once, and several certified components have positive mean z (G2 κ 0.5 +1.51,
AR-T ρ 0.9 +1.07, REG-B +1.05, G2 κ 1 +1.01). If those biases added, a combination would sit near +3 and exceed 4.41
often. The size set contains no combination and §11's response to edit 5 is silent on it. Diagnostic (8 seeds each,
emission weights multiplied):

| Combination (weights multiplied) | z by seed 0–7 | mean | sd | max | mean + 2.054 sd | null sd | rep | loc2 |
|---|---|---|---|---|---|---|---|---|
| C: G2 κ 1 × REG-B | +1.66 +0.02 +1.44 −1.27 +0.89 +1.08 +2.05 +1.56 | +0.93 | 1.08 | +2.05 | 3.14 | 0.0227–0.0260 | 0.044–0.050 | 3.17–3.49 |
| A: G2 κ 1 × REG-B × AR-T κ 0.25 ρ 0.9 (bound) | +0.40 +0.28 −0.23 +0.77 +0.04 −1.70 +3.48 +3.15 | +0.77 | 1.73 | +3.48 | 4.33 | 0.0228–0.0270 | 0.072–0.085 | 4.26–5.52 |
| B: G2 κ 0.5 × REG-B × AR-T κ 0.25 ρ 0.9 × REGY R 3 κ 32 | −0.54 +3.33 +1.63 +2.18 +2.20 −3.14 +3.33 +1.40 | +1.30 | 2.17 | +3.33 | 5.76 | 0.0222–0.0255 | 0.097–0.110 | 5.98–6.89 |

Seeds: `default_rng(crc32('combo|<label>|<seed>'))`; AR-T paths per type in transcript (bound) order; REGY registers
per page from R = 3 with Gamma(κ, 1/κ) factors per (register, feature); statistic exactly as `calib809.task` (winsorised
column). B's band and the size set's extremes for comparison: B rep 0.012–0.020, loc2 2.03–3.22; most extreme admitted
single settings rep 0.059, loc2 4.19.

Readings (controls only, 8 seeds each):
- **The positive biases do not add.** Components with means near +1 combine to means of +0.77 to +1.30, not +2 to +3.
- **No combination run exceeds 3.48** (24 runs); with the size set, 0 of 192 no-message runs exceed 3.52.
- **The combination inside the size set's coverage (C; rep and loc2 within the admitted single settings' extremes)
  gives a rule value of 3.14**, below 4.41. A, beyond that coverage on both page statistics, gives 4.33, below 4.41.
- **B, the four-way combination, gives a rule value of 5.76**, above 4.41, through one low outlier (seed 5, −3.14; the
  symmetric sd penalises downside spread that cannot cause a false detection). Its upper half alone (an upper
  semi-sd of ≈ 1.69) would give ≈ 4.77. It lies far outside the size set's coverage (rep 1.7× and loc2 1.5× the most
  extreme admitted setting; 5× B's rep). I judge it outside the certified population; that judgment was made after its
  result was seen, and the pre-registration must say so (required edit 11).
- **Combinations do not widen the relabelling null** (0.0222–0.0270, inside the size set's range), which supports F1:
  the null sd rises with cross-page structure, not with page-level heterogeneity.

Ruling: new calibration is not unavoidable. The diagnostic answers v1 edit 5 for combinations within the size set's
coverage; it must be recorded (edit 11), and over-strong combinations go into the DETECTED reading's list of
remaining productions (edit 9).

### F5. Size rule: point estimates from 8 seeds
- The rule (committed in abd31edc before the power panel; confirmed from git) binds at G2 κ 1: mean +1.01, sd 1.65,
  Z_CRIT = 1.01 + 2.054 × 1.65 = 4.41. The pooled 99th percentile (2.98) does not bind.
- Each per-setting sd has 7 df (relative SE ≈ 0.27). The 21 per-setting sds (0.75–2.18) are what one common sd of
  ≈ 1.5 would give at 7 df, so the "worst setting" is partly a selection on noise. Under a common-sd model the binding
  setting is G2 κ 0.5 (mean +1.51): 1.51 + 2.054 × 1.49 = 4.57, and the normal rate at 4.41 there is ≈ 0.026, not 0.020.
- The pooled distribution's upper tail is lighter than normal (observed q99 2.98 against 3.79 for a normal with the
  pooled mean and sd; maximum 3.52 over 168 runs; none within 0.85 of 4.41).
- Ruling: adequate for the lock as a pre-stated rule; changing Z_CRIT now, after power has been read, would be a
  post-hoc threshold change in either direction. The text must disclose the ≈ 0.026 figure. Required edit 10.

### F6. Variant choice
The rule as committed in abd31edc reads "z dispersion of the size set nearest 1 and the lower critical z, then power at
the B-matched k". Read literally, "dispersion nearest 1" picks the page-scaled winsorised variant (1.47) over the raw
winsorised one (1.49). The v2 text treats a 0.02 difference as negligible, which is right (the sampling SE of a pooled
sd from 168 runs is ≈ 0.08), but that tolerance was applied after the values were seen and should be stated. The
choice of the variant with the lowest of six critical-z estimates (4.41 against 4.48–4.59) selects slightly toward a
low threshold; the bias is small next to F5's margin. Required edit 10 (disclosure only; the choice stands).

### F7. Expansion secondary calibration
- Coded controls at the B-matched k with LEAN z > 2: ratio 0.66–1.09 (n 14). At LEAN z > 4.41, the only region where
  the reading applies: 0.70–0.91 (7 works). Two coded controls with weak LEAN signal shrank to 0.35 and 0.36.
- The two register points: REGX R 5 κ 0.25, 0.38, with **78 of 80 expanded fits not converged**; REGY R 3 κ 4, 0.09,
  with 15 of 80 not converged. The registers are 54× and 5.4× B's token-level strength on the features they act on
(`regmatch809_log.txt`, `regmatch809_v2_log.txt`), and their features were put into
  the EXPANDED model by design (REGX acts on 'ol', REGY on trigrams covered by the added bigrams).
- So the ≥ 0.66 band is calibrated on 14 works; the ≤ 0.40 band rests on one usable point and one point whose fit did
  not converge. As a descriptive reading of a single B value this is acceptable only if the labels name the coded
  controls' range and nothing else, and if a ratio ≥ 0.66 is not read as excluding registers on features outside the
  expanded model (which by construction it cannot do). Required edit 7.

### F8. Bookkeeping
- §9 "17 works, 25 stretches … (435 runs)": the panel has 29 stretches (435 = 29 × 15 code-k cells); `power809.json`
  has 29 runs per (code, k). Required edit 11.
- §11's response to edit 5 omits combined productions (F4). Required edit 11.

## 3. Rulings on the questions

**Q1. Null replacement and the threshold rule.** Sound as an empirical calibration:
- The smoothed per-half IPF is the same on B and on every control, converges on all but one of 48,960 lean fits, and
  B's page lengths are the controls' page lengths (same skeleton), so the length-driven heteroscedasticity that makes
  the relabelling null narrow is shared.
- Part of the narrowness is mechanical and could be removed later: after relabelling, the permuted half-2 vector is no
  longer orthogonal to the distance dummies, so about #distances/#pairs ≈ 9–10% of its variance cannot correlate with
  half 1 and the null sd shrinks by ≈ 5%. Re-projecting each permuted vector (Freedman–Lane style, as in PHASE_808) would
  remove that part. It is absorbed by the calibration here; changing it now would need recalibration, so leave it.
- The threshold rule is adequate as a pre-stated point-estimate rule (F5): disclose the common-sd figure (≈ 0.026 in
  the worst setting), do not change Z_CRIT.
- 8 seeds is enough for a point estimate and not for a guarantee: the 90% interval of any one setting's sd spans about
  0.6–1.6× its estimate. The pooled tail (max 3.52 in 168) is the stronger support. Report both, as the draft does.
- The transfer of the size calibration to B must be reported (F1, edit 1).

**Q2. Variant choice and Z_CRIT 4.41.** Accepted, with the disclosure of F6. The rule was committed before the power
panel (abd31edc precedes d40db0c8), and winsorised raw wins on critical z regardless of the power tiebreak.

**Q3. Scope and whether to run.**
- A NOT DETECTED excludes codes up to four random spellings per word. That is new as a registered exclusion
  (C2091 covers one spelling per word only; PHASE_801/804's page statistics that already disfavour k ≤ 4 are
  exploratory, without rows), but it is a modest addition, as v1 Q5 said.
- At the B-matched k the test is a coin flip (8/17 works for both codes). So the informative branch is DETECTED, and
  a DETECTED is itself not decisive: it leaves the boundary productions (F1).
- UNRESOLVED for K* < 2 after transfer is right as a power floor for the NOT DETECTED branch only (F3.1).
- The project's labels already distinguish certified from uncertified non-detections ("NOT DETECTED (bounded)" /
  "(unpowered)", C2098, C2099). Here both hold at once, so the call label itself must carry both qualifiers; otherwise a
  registry row will compress "NOT DETECTED" into "codes excluded" (registry-compression prior). Required edit 3.
- Running consumes B's blindness for the cross-half page-pair family: a later version with a better null (the main
  power loss is the calibrated 4.41 against a nominal ~2.3) would be partly unblinded. State this before the lock and let
  the human decide whether to spend B now. Required edit 8.

**Q4. Size set.** Adequate, with F4's result recorded:
- Register settings: admitted at token-level strength ≤ B's on every feature they act on, and above B's at type level
  (REGY up to 2.16×). That brackets B in two directions; accepted. The ratio compares total heterogeneity (generator
  base + register) with B's total (register + content + burstiness), which is conservative for size, as v1 Q3 said.
- G1/G2 κ 0.25 reach beyond the top of B's rep/loc2 band (rep 0.058–0.059, loc2 4.16–4.19 against 0.020 / 3.22).
- Boundary: MOOD, quire-shuffled and sheet-order drift (z 10.4–14.4) are reported, not certifying; correct. Sheet-order
  production is the ordinary case for a codex on bifolia, so a DETECTED cannot be separated from it by the primary.
  None of the pre-registered secondaries separates it either (the distant-pair subset keeps conjugate leaves, which are
  far apart in transcript order); see optional note 2.
- Combinations: F4. Within the set's page-statistic coverage they certify under the locked rule (3.14, 4.33); a
  four-way combination far beyond it does not (5.76, through one low outlier). Record, do not recalibrate.

**Q5. Blocks and pooling.** Accepted. Each block's correlation is scale-free, so pair-count weighting (0.40 / 0.60)
answers v1's concern about variance-weighted pooling of raw pairs. H-2 as a secondary by the tokens-per-page rule is
right (F3 of v1: about one page parameter per two tokens per half).

**Q6. Expansion reading thresholds.** Acceptable as descriptive only after edit 7 (F7): label by the coded controls'
range, no "register-like" label from two points (one non-converged), a non-convergence rule, and the explicit limit
that a ratio ≥ 0.66 says nothing about features outside the expanded model.

**Q7. Wording (§7).**
- DETECTED is within the statistic as measured, with four changes (edit 1 and edit 9 carry them): say
  "transcript-order distance"; give z with its critical value and say the Mantel p is not a significance level; add to
  the remaining productions "registers on glyph features outside the LEAN and EXPANDED models (only the REGX and REGY
  feature sets were tested; they show the property only above B's token-level strength)" and "family weights or drift
  stronger than the certified settings"; replace "the certified no-message productions do not" by "none of the 168
  certified no-message corpora exceeded the critical value (normal-approximated rate ≤ 0.02 per setting, ≈ 0.026 under a
  common-sd model)". The echo-class gate (no tier above the measurement without the human's sign-off) is correct and
  must stay.
- NOT DETECTED is within what the statistic carries: it names the spelling model, genres, languages, the topical
  assumption and the uncovered code classes. It needs the K* variable (edit 2) and the label qualifiers (edit 3).

**Q8. Run script against the text.** F2, F3.

## 4. Required edits (all text or small code changes; no new calibration)
1. **Size-side transfer report (§6, §7, run809.py).** Record B's Mantel null sd against the size set's range
   (0.0222–0.0292, median 0.0255), the boundary range (0.0331–0.0384) and the coded k ≤ 4 range (0.0275–0.0376), and
   state in §6 that null sd and z are coupled in the controls (corr 0.91 at the B-matched k). If DETECTED and B's null sd
   exceeds 0.0292, the reading adds: "B's relabelling-null sd lies above that of every certified no-message corpus,
   in the region occupied only by coded-text and boundary controls; the size calibration is extrapolated there." The call
   is unchanged. Reason: F1.
2. **Transfer logic and wording (§6, §7, run809.py).** Apply the transfer recomputation and its UNRESOLVED only when
   z ≤ Z_CRIT; write the NOT DETECTED sentence with "up to K* spellings (K* = 4 unless re-read by the transfer rule)";
   delete "or certification fails" from UNRESOLVED (or define a run-time condition). Reason: F3.1–F3.3.
3. **Call label (§7, run809.py).** NOT DETECTED is written and logged as "NOT DETECTED (bounded: k ≤ K*; unpowered at
   the B-matched k, 8 of 17 works)"; the registry row, if any, must use the same label. Reason: Q3, registry
   compression.
4. **Dry run on the final script.** After all edits and before the tag, re-run `run809.py --dry`, commit its log, and
   check that it shows Z_CRIT 4.41, the CALL line and the transfer range 0.0275–0.0376. Exercise the transfer
   recomputation branch once on the control (e.g. a dry-only option that forces sd_B above the panel maximum) and commit
   that log too, since this branch decides UNRESOLVED and has never executed. Reason: F2.
5. **Enforce the library pin.** In `guard()`, refuse to run unless the sha256 of `scripts/voynich.py` starts with
   9d807cb42cab5ffa and the skeleton has 80 pages and 21,610 tokens. Reason: F3.4.
6. **Non-convergence rule for the primary.** State and code: if any primary fit (split seed 809, either block, either
   half, any split) ends with margin error ≥ 0.05 tokens, the call is UNRESOLVED; smaller failures are counted and
   reported. (Controls: 1 failure in 48,960 lean fits, worst 0.015.) Reason: F3.5.
7. **Expansion secondary reading (§8).** (a) If more than 8 of the 80 expanded fits end with margin error ≥ 0.05
   tokens, report the ratio as not evaluable (the G0 dry run had 9 non-converged expanded fits, all with error ≤ 0.020,
   so the bar is on the error, not on the count of fits above 0.01). (b) Replace the two labels by: "≥ 0.66: within the coded controls' range (0.66–1.09; 0.70–0.91 for
   controls with LEAN z > 4.41)"; "< 0.66: below every coded control with LEAN z > 2; the two register leaks tested gave
   0.09 and 0.38 (the latter with 78 of 80 expanded fits not converged)". (c) Add: "A ratio in the coded range does not
   exclude registers on features outside the expanded model." Reason: F7.
8. **Disclosure of what the run consumes (§10).** One sentence: the run spends B's blindness for the cross-half
   page-pair statistic family; any later variant (e.g. with a re-projected or bootstrap null) would be partly
   unblinded on B. The human decides whether to run now. Reason: Q3.
9. **Secondaries are uncalibrated (§8).** State that only the primary configuration (pooled W over B-2 and S-3, split
   seed 809) is size-calibrated; per-block, H-2, distant-pair, expanded and split-seed z values are on the
   relabelling-null scale, are descriptive, and are not to be read against Z_CRIT or any nominal threshold; secondary
   R = 2,000. Add the DETECTED wording changes of Q7, including "combinations of certified components far beyond B's
   page statistics" among the remaining productions (F4). Reason: F3.6, Q7, F4.
10. **Size and variant disclosures (§6).** Add the common-sd figure (worst-setting normal rate ≈ 0.026 at 4.41) and the
    tolerance used in the variant rule (1.47 against 1.49 treated as tied; pooled-sd SE ≈ 0.08), stated as applied
    after the dispersion values were seen. Reason: F5, F6.
11. **Bookkeeping (§9, §11).** 29 stretches, not 25. Answer v1 edit 5's combination requirement in §11 with the F4
    diagnostic (per-seed values in this audit), recorded as an audit diagnostic, not part of the certifying size set:
    combinations within the size set's page-statistic coverage stay below Z_CRIT (rule values 3.14, 4.33); the four-way
    combination far beyond it gives 5.76 through one low outlier, with no run above 3.33, and was judged outside the
    certified population after its result was seen. Reason: F4, F8.

## 5. Optional notes
1. Re-projecting each permuted half-2 vector onto the residual space (Q applied after relabelling) removes the
   mechanical ≈ 5% narrowing of the null; worth doing in any future version, with recalibration.
2. A sheet-order secondary: W excluding pairs whose production distance under the sheet model is ≤ 2 (and same-
   bifolium pairs), calibrated on the three sheet-order boundary corpora, would show whether a DETECTED is carried by
   production-adjacent pairs. It needs a small new calibration, so it can only be added before the lock with that run.
3. A Spearman version of the per-block correlation as a descriptive secondary (v1 optional 2), to show the value is not
   carried by a few pairs.
4. The same-bifolium indicator in `run809.py` pairs leaves within the block, while `gen809.py`'s sheet order pairs
   leaves within the quire; the two coincide only if the block holds every leaf of its quire. Descriptive only; state
   the definition used.
5. More seeds for the three binding settings (G2 κ 0.5, κ 1, AR-F ρ 0.95) would tighten F5 cheaply (24 runs ≈ 7 min),
   but may not be used to move Z_CRIT after the power panel has been read.
6. Combinations C and A of F4 can be re-run through `calib809.py` so that they sit in the phase's own record; under the
   locked rule they can only raise Z_CRIT, and on the audit's seeds they would not.

## 6. Limits of this audit
- F4 is one diagnostic of three combinations, 8 seeds each, run from a scratch script; it is not part of the phase's
  certification. All three overshoot B's page statistics (rep 0.044–0.110 against B's ≤ 0.020). The judgment that
  combination B lies outside the certified population was made after its result was seen.
- F1's coupling (corr 0.91) is measured on coded controls at the B-matched k; its form on a real manuscript is unknown.
- This audit can clear rigor, nulls, denominators and bookkeeping. It cannot clear the DETECTED reading's fit to
  content; if the expert-advisor's verdict on the reading diverges from this one, interpretation, not the statistics,
  is carrying it.

Note (2026-12-13): the session scratchpad was removed after a PC restart. The scripts cited above were copied unchanged into the repo: `scripts/audit/` (diag_a.py, diag_b.py, diag_c.py, diag_works.py, combo_check.py), with their logs in `results/audit/diag/`.
