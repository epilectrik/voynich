# PHASE_809 — Recurring vocabulary across pages beyond glyph habit: content under a multi-spelling code, or habit?

**Status: v2.1, for lock**, after the lean-expert design audit v1 (`results/audit/lean_audit_v1.md`, NOT LOCKABLE AS
DRAFTED, 14 required edits; responses in §11) and the confirmation audit (`results/audit/lean_audit_v2.md`, LOCKABLE
WITH EDITS, 11 required edits, all applied; §12). Calibration values come from the controls-only panels in
`results/calib/` (size809, power809, zrule809) and `results/prelock/` (expansion809).

**Blindness.** The locked run spends B's blindness for this statistic family (cross-half page-pair association beyond
a glyph-register model). Any later variant, for example one with a better null, would be partly unblinded and must
say so.

**What B has supplied so far:** the P-text skeleton (80 pages, line lengths, uncertain-token blockers); page blocks
(section, Davis hand, quire); global marginals (token and glyph-unit counts; the PHASE_804 class-Markov tables); its
page × signature-cell composition (for the REG-B and CB-SR controls); and its per-feature page register strength
(`results/prelock/b_register_profile*.json`, a composition measure logged before any calibration run; audit Q3). No
sharing, co-occurrence or association statistic of this phase has been computed on B.

## 1. Question
The two strongest rivals still standing for Currier B (STATUS_BRIEF §4 "untested"; RESEARCH_AGENDA Tier A2):
- **H_C, content under a code:** real text whose words are each written with one of several spellings. Repeat
  statistics go blind to this at two or more spellings per word (C2092, PHASE_768, PHASE_774).
- **H_I, practised improvisation:** forms produced by writing habits (glyph-level rules, page and line settings,
  drift, priming, coinage) with no message.

**Discriminator.** Real text is about something, and its subject matter recurs: a word (any of its spellings) comes
back with the other words of its topic on pages far apart. Spelling variation thins this per pair of forms but does
not remove it. Habit acts on glyph features, on time and on recently written forms. The test asks whether page pairs
that are alike in one half of B's vocabulary (split by MIDDLE family) are also alike in the other half, beyond a
glyph-feature register model fitted to every page, scribal-hand blocks and page distance.

## 2. What the statistic measures, and the asymmetric reading
W measures **cross-half consistency of page-pair residual similarity**: page pairs whose residual vocabularies are
alike in one half of the MIDDLE families are also alike in the other half, beyond the fitted glyph-feature register
model, the hand block and transcript-order distance. It does not identify words.

| Production (controls) | W |
|---|---|
| Coded topical text, k spellings per word (CB-S, CB-SR) | positive; detected in ≥ 94% of works up to k = 4, in 41–65% at k = 8–16 (§6) |
| Class grammar, per-page word or family weights, local respelling, coinage, bound-order drift, B-matched registers | size set: pooled z mean +0.32, sd 1.49; 0 of 168 runs above Z_CRIT 4.41 (maximum 3.52); per-setting normal rate ≤ 0.02, about 0.026 under a common-sd model |
| Recurring moods over word families; drift with pages out of production order (quire shuffle, sheet order) | strongly positive (boundary) |
| Registers on glyph features outside the model, stronger than B's | positive (boundary) |
| Combinations of certified components (audit v2 F4) | within the size set's page-statistic coverage: below Z_CRIT (rule values 3.14, 4.33); a four-way combination far beyond it: 5.76 (§9, §11) |

A **NOT DETECTED** with certified power excludes topical text under codes up to K* spellings (scope §7). A
**DETECTED** leaves content-like recurrence and the boundary productions, which are no-message productions; it is
not evidence of meaning on its own.

## 3. Data and units
- Currier B, H track, P placements, uncertain tokens left out (PHASE_757 skeleton: 80 pages, 21,610 tokens). Page
  order = transcript order. Library `scripts/voynich.py` at commit 611bf55a (sha256 9d807cb4…), pinned.
- **Blocks (primary):** B-2 (biological, hand 2, quire M, 19 pages) and S-3 (stars, hand 3, quire T, 23 pages): the
  (section, Davis hand) blocks with ≥ 10 pages and a median of ≥ 200 tokens per page. H-2 (herbal, 20 pages of ~108
  tokens) is a secondary: per half it has ~55 tokens per page against ~46 page-level register parameters (audit F3).
  All pairs of pages within a block: 171 + 253 = 424 pairs.
- **Family key** (vocabulary split): the library MIDDLE with e-runs collapsed; the e-collapsed word if none. All types
  of a family fall in one half.
- **Analysed types:** block count ≥ 2 and outside the corpus's 50 commonest types. The register model is fitted on all
  of the half's types.

## 4. Statistic W (core809b)
For each of M = 20 random family splits (split seed 809) and each primary block:
1. Per half h, counts N_h (pages × the block's types whose family falls in h).
2. **Register model, fitted within the half** (audit F2, required edit 1): log E = a_p + b_t + Σ_f g_{p, f(t)} by
   iterative proportional fitting on N_h + 0.05 × (page total × type total / N), so the fit is interior. Partitions f
   (LEAN, 11): first and last glyph unit (13 commonest levels + other), e-run class (0/1/2+), gallows class
   (k/t/pf/none), bench (ch/sh/both/none), length in units (2..7+), presence of o, a, d, l, y. Convergence: largest
   page × level margin error < 0.01 tokens, cap 3,000 iterations; non-converged fits are counted and reported (audit
   required edit 3; at 60 iterations the draft's fit was 0.9 tokens off).
3. Residuals: **Pearson residuals winsorised at ±4** (chosen in §6); S_h[p, q] = Σ over the half's analysed types of
   r_pt r_qt.
4. Pair values residualised on an intercept, page main effects and **one dummy per transcript-order distance**
   (audit required edit 2).
5. Raw pair residuals (the page-scaled variant did not narrow the null: pooled z sd 1.47 against 1.49; it is a
   secondary).
6. Per block, the correlation of the two halves' pair residuals; W = pair-count-weighted mean over the two blocks,
   averaged over the 20 splits.

**Null:** Mantel relabelling: in each draw one random permutation of each block's pages is applied to the half-2
matrices of every split; R = 10,000 on B. The relabelling null is too narrow on controls (size panel v1: pooled z sd
1.50; the PHASE_770 lesson that relabelling nulls are anti-conservative under drift), so **the decision uses a
critical z calibrated on the size set (§6)**, not the nominal p.

## 5. Calibration panels (controls only; all in B's skeleton, the same blocks and statistic)
**Size set** (8 seeds each): G0; G1 κ 0.25 / 0.5 / 1; G2 κ 0.25 / 0.5 / 1; G3 λ 0.15; COIN (PHASE_805's closest
setting); REG-B (M1 reweighted by B's page × signature profile); AR-T and AR-F (per-type and per-family AR(1) drift)
in bound order, κ 0.25, ρ 0.9 and 0.95; registers at B-matched strength (the strongest setting per family whose
token register strength is ≤ B's on every feature it acts on, `results/prelock/regmatch809_v2`): REG R 3 κ 16, REG
R 5 κ 32, REGX R 3 κ 16, REGX R 5 κ 64, REGY R 3 κ 32, REGY R 5 κ 32, and REGY R 3 κ 64. The page statistics rep and
loc2 of PHASE_801/804 are reported for every setting; the set reaches beyond the top of B's published band (rep 0.020,
loc2 3.22): G1 κ 0.25 rep 0.058, loc2 4.19; G2 κ 0.25 rep 0.059, loc2 4.16 (`results/calib/size809_summary.txt`).

**Boundary productions** (3 seeds; reported, not certifying): MOOD R 3 κ 1; AR-T κ 0.25 ρ 0.9 with pages shuffled
within quires; the same in sheet order (conjugate leaves written consecutively, nested-quire assumption).

**Power panel:** every HERBAL, RECIPE, REGIMEN and TREATISE work of the PHASE_800 corpus of at least 21,610 tokens
(17 works), non-overlapping stretches (up to 3 per work), codes CB-S (k random distinct B-like spellings per word) and
CB-SR (spelling choice following B's page signature profile), k ∈ {1, 2, 4, 8, 12, 16, 24, 32}. For every coded
control, rep and loc2 (median over PHASE_804's 100 half-samples); the **B-matched k** of a work is the smallest k at
which its CB-S median rep ≤ 0.020.

## 6. Certification and choices fixed before the lock (controls only; `results/calib/zrule809.*`)
- **Rule for the critical z** (written before the power panel was read): Z_CRIT = the larger of (a) the size set's
  pooled 99th percentile and (b) the largest per-setting mean + 2.054 × per-setting sd (normal tail 0.02 in the worst
  setting), over the 21 size settings × 8 seeds.
- **Variant and residual.** Rule: z dispersion of the size set nearest 1 and the lower critical z, then power at the
  B-matched k. Results (pooled z sd; Z_CRIT; works detected at the B-matched k, CB-S / CB-SR):

  | Variant | sd | Z_CRIT (binding setting) | at B-matched k |
  |---|---|---|---|
  | Pearson | 1.51 | 4.52 (AR-F κ 0.25 ρ 0.95) | 7/17, 7/17 |
  | Freeman–Tukey | 1.62 | 4.55 (G2 κ 0.5) | 7/17, 8/17 |
  | **winsorised Pearson** | **1.49** | **4.41 (G2 κ 1)** | **8/17, 8/17** |
  | Pearson, page-scaled | 1.48 | 4.48 | 5/17, 7/17 |
  | Freeman–Tukey, page-scaled | 1.59 | 4.59 | 5/17, 5/17 |
  | winsorised, page-scaled | 1.47 | 4.52 | 5/17, 5/17 |

  **Locked: winsorised Pearson, raw (not page-scaled), Z_CRIT = 4.41.** Its dispersion is within 0.02 of the
  smallest, its critical z is the lowest and its power the highest. Disclosures (audit v2 F6): read literally,
  "dispersion nearest 1" picks the page-scaled winsorised variant (1.47 against 1.49); the 0.02 tolerance (the sampling
  SE of a pooled sd from 168 runs is about 0.08) was applied after the values were seen; and the chosen variant has the
  lowest of the six critical-z estimates (4.41 against 4.48–4.59), a small selection toward a low threshold.
- **Size at Z_CRIT:** pooled rejection 0/168; worst-setting normal-approximated rejection 0.020 (by construction).
  No size run has an observed z above 3.52; the pooled upper tail is lighter than normal (q99 2.98). The per-setting
  sds (7 df each, 0.75–2.18) are what one common sd of about 1.5 would give; under that common-sd model the binding
  setting is G2 κ 0.5 and its normal rate at 4.41 is about 0.026 rather than 0.020 (audit v2 F5; disclosed, Z_CRIT
  not changed). The boundary productions lie at 10.4–14.4. Only this primary configuration is size-calibrated.
- **Power at Z_CRIT (works detected; CB-S / CB-SR):** k 1: 1.00 / –; k 2: 1.00 / 1.00; k 4: 1.00 / 0.94; k 8: 0.65 /
  0.65; k 12: 0.53 / 0.65; k 16: 0.47 / 0.41; k 24: 0.29 / 0.24; k 32: 0.29 / 0.18. **K* = 4 for both codes.**
- **B-matched k** (smallest k whose CB-S median rep ≤ 0.020) by work: 8 (2 works), 12 (5), 16 (6), 24 (2), 32 (2);
  median 16. **Power at the B-matched k: 8 of 17 works (0.47) for both codes.** So a NOT DETECTED excludes codes up to
  four spellings per word, which already repeat page-private words far more often than B (audit Q5); for codes
  matched to B's page repeat rate it is a coin flip and excludes nothing.
- **Transfer (not-detected branch only).** B's Mantel null sd is compared with the power panel's null-sd range at
  k ≤ 4, 0.0275–0.0376 (`results/prelock/expansion809_log.txt`). If z ≤ 4.41 and B's null sd is larger, power is
  recomputed at B's null sd (share of works whose runs have (obs − null mean)/sd_B > 4.41) and K* re-read; if K* < 2,
  the primary is UNRESOLVED. A smaller null sd only raises power. A z above 4.41 is a detection whatever the power.
- **Where B's null sd lies** (audit v2 F1, required edit 1): reported against the size set (0.0222–0.0292), the
  boundary productions (0.0331–0.0384) and the coded k ≤ 4 runs (0.0275–0.0376). Among coded controls the null sd
  tracks z (correlation 0.91), so a detection on B will probably come with a null sd above the size set's range; there
  the size calibration is extrapolated, and a DETECTED must say so.
- **Register fits:** if any primary register fit ends with a margin error ≥ 0.05 tokens, the call is UNRESOLVED (on
  controls 1 of 48,960 lean fits did not reach 0.01; worst error 0.015).
- **Split seeds:** the primary is recomputed at split seeds 8091 and 8092; if either call differs, SEED-UNCERTAIN.

## 7. Decision rule on B
Call order: UNRESOLVED > SEED-UNCERTAIN > DETECTED / NOT DETECTED. The Mantel p is not a significance level (the null
is too narrow); the decision is z against Z_CRIT = 4.41.
- **UNRESOLVED:** a primary register fit with margin error ≥ 0.05 tokens; or, with z ≤ 4.41, K* < 2 after the
  transfer recomputation.
- **SEED-UNCERTAIN:** the call at split seed 8091 or 8092 differs from the primary's.
- **DETECTED** (z > 4.41): "Page pairs alike in one half of B's MIDDLE families are alike in the other half beyond the
  fitted glyph-register model, the hand block and transcript-order distance (W = …, z = …). No size-set run reached
  4.41 (0 of 168; per-setting normal rate ≤ 0.02, about 0.026 under a common-sd model). The coded-text controls show
  this property; so do no-message productions outside the certified set: recurring moods over word families, drift
  with pages out of production order (quire shuffle, sheet order), registers on glyph features outside both the LEAN
  and the EXPANDED models, family weights or drift stronger than the certified settings, and combinations of
  certified components far beyond B's page statistics." If B's null sd is above 0.0292: "the size calibration is
  extrapolated at this null sd." No mechanism verb. Echo-class: no tier above the measurement without the human's
  sign-off. The expansion ratio (§8) is reported beside it.
- **NOT DETECTED** (z ≤ 4.41): label "NOT DETECTED (bounded: k ≤ K*; unpowered at the B-matched k, 8 of 17 works)",
  with K* = 4 unless re-read by the transfer recomputation. Reading: "Topical text written as a word code with up to
  K* random B-like spellings per word (uniform or steered by B's page signature profile), in the tested genres and
  languages, is excluded, on the assumption that the manuscript's content would be topical like the controls. Codes
  whose spelling count matches B's page repeat rate (8–32 per word in these texts) are not excluded: the test detects
  them in about half of the works." Not covered: codes with more spellings, stem codes whose spellings share a
  MIDDLE, spelling steered by registers on unmodelled features (CB-RX k 16: 0/6 in pilot v4), homophone codes (CB-D),
  letter- or syllable-level ciphers, non-topical content (lists, tables, labels), meaningless text.

## 8. Secondaries (descriptive; R = 2,000; their z values are not read against Z_CRIT)
- Per-block W (B-2, S-3) for the primary.
- **Model expansion** (audit v1 edit 7, v2 edit 7): W under the EXPANDED model (LEAN + second and second-last unit,
  minim run, presence of r, s, k, t, and the 20 commonest within-token unit bigrams of B's type list); the ratio of
  the excess (obs − null mean) under EXPANDED to that under LEAN. Calibration (`results/prelock/expansion809.*`,
  controls): coded text at each work's B-matched k keeps 0.66–1.09 of its excess (14 works with LEAN z > 2; 0.70–0.91
  for the 7 with LEAN z > 4.41). Two leaking registers kept 0.38 (REGX R 5 κ 0.25; 78 of 80 expanded fits did not
  converge) and 0.09 (REGY R 3 κ 4); these two points do not calibrate a lower band. **Reading, only if DETECTED:**
  "the ratio is inside / outside the coded controls' range (0.66–1.09; 0.70–0.91 at LEAN z > 4.41)". A ratio inside
  that range does not exclude registers on features outside the expanded model. If more than 8 of the 80 expanded
  fits end with a margin error ≥ 0.05 tokens, the ratio is reported as not evaluable.
- The H-2 block alone.
- Distant pairs only (|d| ≥ 5).
- Pair products (standardised half-1 × half-2 pair residuals): adjacent (|d| = 1) against distant (|d| ≥ 5); pairs on
  the same leaf or on conjugate leaves (leaves paired outer-to-inner within the block, a nested-quire assumption)
  against the others (C361: B's adjacent folios share 1.30× the vocabulary of non-adjacent ones).
- B's null sd against the three ranges of §6.

## 9. Design history (controls only)
| Pilot | Change | Finding |
|---|---|---|
| v1 | plain statistic, type split, permutation null | real texts z 9–19 plain, 2–13 at 16 spellings; per-page family weights and drift fire |
| v2 | family split, signature-preserving null, distance bins | registers on unmodelled features z 14–16; disordered drift 7–12; MOOD 6–12 |
| v3 | pair covariates for glyph-profile similarity | console smoke test only (two corpora, R = 20; REGX z ≈ 5); no saved results |
| v4 | register model over both halves (IPF, 60 iterations), parametric bootstrap | see draft v1 table; audit: the fit mirrors overdispersion across halves, does not converge, three distance bins leak drift |
| audit diagnostics | per-half fit, per-distance dummies (V5hd) | G2 κ 0.25 2.27 → 0.6–1.8; AR-T 4.75/3.21 → 1.96/−0.92; REGX 9.65 → 2.44 |
| timing | exact IPF per bootstrap draw | 8–13 s per fit at 2,000 iterations without convergence: a refitted bootstrap is infeasible; hence the smoothed lean model, tolerance 0.01 tokens and the Mantel null with a calibrated critical z |
| register matching v1/v2 | per-feature strength against B | every register setting of the pilots was 3.6–55× B's strength; B-matched settings κ 16–64 |
| size panel v1 | 152 runs, raw Mantel | pooled z mean +0.24, sd 1.50, q99 3.05; G2 κ 0.5 mean 1.51 |
| size panel v2 | + G1/G2 κ 0.25, page-scaled variant, sheet-order drift; 168 size + 9 boundary runs | page scaling does not narrow the null (sd 1.47–1.59 across variants); the set brackets B's rep/loc2 band |
| power panel | 17 works, 29 stretches, CB-S/CB-SR, k 1–32 (435 runs = 29 × 15) | §6 |
| combination check (audit v2 F4, scratch script, an audit diagnostic, not certification) | G2 κ 1 × REG-B; + AR-T κ 0.25 ρ 0.9; + G2 κ 0.5 × REGY R 3 κ 32 (4-way); 8 seeds each | biases do not add (means +0.77 to +1.30); no run above 3.48; rule values 3.14 and 4.33 for the two combinations within or near the size set's page-statistic coverage; 5.76 for the four-way combination (rep 0.10, 5× B's), through one low outlier |
| expansion calibration | CB-SR at each work's B-matched k and two leaking registers, LEAN vs EXPANDED | §8 |

## 10. Scope and limits
- The no-message panel is computational: no book-length human improvisation exists in usable form (the Gaskell–Bowern
  samples are short; the Codex Seraphinianus transliteration has ~18% character error, which destroys word identity).
- Real-text controls are works in Latin, German, English, French and Spanish of the four genres; the manuscript's
  content, if any, is assumed topical like them.
- The test is blind to letter-level ciphers.

## 11. Response to the audit (required edits)
| # | Edit | Response |
|---|---|---|
| 1 | per-half register fit | done (§4.2) |
| 2 | per-distance dummies; certify bound-order AR-T/AR-F ρ 0.9, 0.95 | done (§4.4, §5) |
| 3 | IPF convergence; redundant partitions | tolerance 0.01 tokens with smoothing 0.05 (0.001 was not reachable in 3,000 iterations on sparse pages); has_ch/has_sh/has_e removed, has_q removed (nested in the first unit); failures counted |
| 4 | calibration texts | works ≥ 21,610 tokens only; non-overlapping stretches; K* over works |
| 5 | size set matched to B's page values; combined productions | G1/G2 κ 0.25–1 added; rep/loc2 reported (§5). Combined productions: answered by the confirmation audit's combination check (§9 row; audit v2 F4), recorded as an audit diagnostic, not certification. The four-way combination (rule value 5.76) was judged outside the certified population (its page statistics are far beyond every admitted setting) after its result was seen; it is listed among the remaining productions of a DETECTED (§7) |
| 6 | per-feature register strength; REGY in size set | done (§5, prelock files) |
| 7 | model-expansion secondary | §8 |
| 8 | drift reading; sheet order; bifolium indicators | §5 boundary, §8 |
| 9 | k grid; B-matched k; K* by works; scope sentence | §5, §6, §7 |
| 10 | dispersion, empirical rule, transfer, split seeds, pinned parser | §4 null, §6 |
| 11 | per-block standardisation; H-2 rule | per-block correlations pooled by pair count (each block's correlation is scale-free); H-2 secondary by the token-per-page rule (§3) |
| 12 | residual choice on controls | §6: winsorised Pearson, raw |
| 13 | reading text | §2, §7 |
| 14 | provenance | pilot v3 recorded as a smoke test; pilot809d log and docstring corrected; M = 20 stated and coded |

## 12. Response to the confirmation audit (`results/audit/lean_audit_v2.md`, LOCKABLE WITH EDITS)
| # | Edit | Response |
|---|---|---|
| 1 | report B's null sd against three ranges; extrapolation in a DETECTED | §6, §7; run809 logs the position and appends it to a DETECTED call |
| 2 | transfer only on the not-detected branch; K* carried into the wording; drop "certification fails" | §6, §7; run809 |
| 3 | bounded NOT DETECTED label | §7; run809 |
| 4 | re-run the dry run on the final script; exercise the transfer branch | `results/dry/` (G0 control), including the recomputation at 1.6 × the panel's largest null sd |
| 5 | guard enforces the library pin and the skeleton | run809 `check_inputs` (sha256 prefix 9d807cb42cab5ffa; 80 pages, 21,610 tokens) |
| 6 | non-converged primary fits | UNRESOLVED if any primary fit has margin error ≥ 0.05 tokens (§6, §7) |
| 7 | expansion: evaluability, labels by the coded range only | §8; run809 |
| 8 | blindness | status block |
| 9 | only the primary is size-calibrated; secondaries descriptive, R = 2,000; DETECTED wording | §6, §7, §8 |
| 10 | disclose the common-sd figure and the variant-rule tolerance | §6 |
| 11 | 29 stretches; combinations in §11 | §9, §11 |

