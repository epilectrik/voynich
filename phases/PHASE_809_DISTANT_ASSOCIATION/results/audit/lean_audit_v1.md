# PHASE_809 pre-registration (DRAFT v1): lean-expert lock audit v1

Date 2026-12-09. Auditor: lean-expert (constraints, statistics and discipline priors; no interpretive layer).

## 0. What was read and what was run
- **Read:** `PRE_REGISTRATION.md` (DRAFT v1); `scripts/core809.py` (V5 path: `feature_levels`, `Partitions`, `ipf_fit`,
  `IPFSVC`, `ipf_evaluate`, `common_bigrams`, `register_strength`); `scripts/gen809.py`; `scripts/pilot809d.py` and the
  headers of `pilot809.py`, `pilot809b.py`, `pilot809c.py`; pilot results v1 (`pilot809_log.txt`), v2
  (`pilot809b_stdout.txt`), v4 (`pilot809d_stdout.txt`); the INDEX records of PHASE_774, PHASE_801, PHASE_804 and
  PHASE_805. STATUS_BRIEF §4 is in my embedded context.
- **Ran, on controls only, at Idle priority, from scratch scripts outside the repo:**
  - diag_a: per-block degrees of freedom, IPF convergence and Pearson-residual tails, on one G0 corpus.
  - diag_b: the drafted statistic (V5) and four modifications on 11 H_I corpora (G0 ×2; G1 κ 0.25; G2 κ 0.25 ×4, one
    of them the pilot's seed; AR-T κ 0.25 ρ 0.9 bound order ×2; REG R 5 κ 0.25; REGX R 5 κ 0.25) and 3 H_C corpora
    (CB-S k = 4 on two works, k = 16 on one). M = 10 splits, R = 40 bootstrap draws, so each z carries roughly ±0.15
    from the null-sd estimate alone, on top of seed variation.
  - diag_c: the two modifications that worked, combined (V5hd), on the corpora where each mattered.
  - diag_works: token counts of the PHASE_800 works.
- **Blindness.** No statistic of this phase, and no page-level association, sharing, co-occurrence or composition
  statistic, was computed on Currier B. The generators read B's skeleton, global type counts and the PHASE_804 class
  tables, as the phase's own generators do. B's page × signature table (`b_page_profiles`, used by REG-B and CB-SR)
  was not called, so CB-SR was not run. B values quoted below (PHASE_801, PHASE_804, PHASE_805, C361) are already
  published and were not recomputed.

## 1. Verdict: NOT LOCKABLE AS DRAFTED

The idea is sound and the asymmetric reading is the right shape. The drafted statistic and null are not yet valid
for the size set the draft itself names, and the control diagnostics below locate why:
1. **The register fit mirrors page-level overdispersion across the two vocabulary halves.** Per-page MIDDLE-family
   weights with no recurrence (G2 κ 0.25) give V5 z +2.18, +2.41, +0.15, +4.32 over four seeds (mean 2.27). This is
   not an IPF-convergence effect: run to 400 iterations, mean 2.57. Fitting the register model separately within each
   half removes it (mean 0.28, max 1.52). Under the draft's size rule (no setting with mean z > 1) certification would
   fail on a setting the draft lists.
2. **Bound-order drift leaks through the three coarse distance bins** (AR-T κ 0.25 ρ 0.9: z +4.75, +3.21). One dummy
   per transcript-order distance removes most of it (+1.76, −1.01).
3. **IPF does not converge in 60 iterations** (largest page × level margin error 0.87–0.92 tokens; 0.16 after 400),
   so §4's "the fit reproduces every page's count in every level" is false as coded, and single-corpus z values move
   by up to 3.5 when the fit is run longer (REGX 9.65 → 6.13; CB-S 6.44 → 4.86).
4. **Calibration works shorter than the 21,610-token stretch are wrapped**, so their stretch repeats its own
   beginning verbatim. That builds exact distant recurrence into the power controls. The pilots happened to use only
   works of at least one stretch, but §5's panel ("PHASE_800 works of the four genres, three stretches each") would
   include 14 shorter works, and three stretches overlap for every work below 3 × 21,610.
5. **The DETECTED reading claims more than the statistic and the pilot support** (§3, Q8).

Each item is fixable before the lock. Items 1–3 change the statistic, so a re-pilot (v5) on controls must show size
on the G2 and AR-T settings and the power cost of the fixes before the full calibration starts.

## 2. Findings

### F1. Diagnostic results (controls only)
| Corpus | V5 (draft) | V5c (IPF 400 it) | V5h (per-half fit) | V5d (distance dummies) | V5n (cosine) | V5hd (h + d) |
|---|---|---|---|---|---|---|
| G0 s1 | +2.07 | +1.51 | +1.62 | +1.69 | +1.09 | |
| G0 s2 | −0.45 | −0.40 | −0.27 | −0.15 | −0.62 | |
| G1 κ 0.25 | −0.25 | −0.21 | −0.37 | −0.22 | −1.50 | |
| G2 κ 0.25 s0 (pilot seed) | +2.18 | +2.61 | −0.07 | +1.66 | +2.20 | |
| G2 κ 0.25 s1 | +2.41 | +2.67 | +0.53 | +2.54 | +2.46 | +0.61 |
| G2 κ 0.25 s2 | +0.15 | +0.76 | −0.85 | +0.10 | +0.93 | |
| G2 κ 0.25 s3 | +4.32 | +4.25 | +1.52 | +4.41 | +2.19 | +1.81 |
| AR-T bound s0 | +4.75 | +5.07 | +5.04 | +1.76 | +2.63 | +1.96 |
| AR-T bound s1 | +3.21 | +2.47 | +1.96 | −1.01 | +1.82 | −0.92 |
| REG R 5 κ 0.25 | −1.01 | −0.82 | −3.18 | −0.93 | −1.59 | |
| REGX R 5 κ 0.25 | +9.65 | +6.13 | +2.18 | +10.29 | +5.62 | +2.44 |
| CB-S k 4 treasure | +6.44 | +4.86 | +5.85 | +5.34 | +3.94 | +4.72 |
| CB-S k 4 hildegard | +4.16 | +4.38 | +3.44 | +3.66 | +2.30 | +3.31 |
| CB-S k 16 brunschwig 1512 | +1.85 | +2.50 | +1.65 | +2.14 | +0.67 | +1.94 |

Bootstrap null means: about 0 for G0/G1/G2/AR-T/CB-S; **+0.119 to +0.129 for REG R 5 κ 0.25 under every variant, with
the observed value below it (0.075–0.084)**; +0.122 to +0.128 for REGX. The pilot showed the same (REG R 5 null +0.126,
CB-RX k 16 null +0.04 to +0.26 with observed values below it).

Readings (controls only; one to four seeds each, R = 40):
- G2's excess is the cross-half mirror (F2), not non-convergence (V5c does not remove it) and not a scale effect
  (cosine normalisation V5n does not remove it). V5h removes it.
- Bound-order drift leaks through the coarse distance model. V5d removes most of it; the per-half fit does not.
- V5h also cuts the REGX leak (9.65 → 2.18) but not to zero: an unmodelled-feature register still leaks.
- Power cost: V5h −10 to −20% of z on CB-S (6.44 → 5.85, 4.16 → 3.44, 1.85 → 1.65); V5d about −10% at k 4 and none at
  k 16; V5n −40% or worse (not recommended).
- Combined (V5hd): G2 κ 0.25 +0.61 / +1.81, AR-T bound +1.96 / −0.92, REGX +2.44; CB-S k 4 +4.72 / +3.31 (−20 to −27%
  against V5), k 16 +1.94. The combination removes most of both leaks, but the worst seeds still sit near +2, so the
  re-pilot must show size over ≥ 5 seeds per setting, and the k ≥ 8 power left after the fixes is the open question for
  the phase's value. G2 κ 0.25 lies beyond B's published page-level band (Q1), so if it still fails after the fixes it
  can be moved to the boundary list with that reason, provided a B-matched setting (κ ≈ 0.5) certifies.
- Under strong in-model registers the bootstrap null mean is inflated (about +0.12) and sits above the observed
  value, with or without convergence. The null mean is therefore not pivotal in register strength: the null is
  conservative there, but power certified on controls with null mean ~0 does not transfer to a corpus with strong
  registers (§3, Q7).
- G0 s1 reads +1.5 to +2.1 under every variant. That is one seed; it sets the scale of single-seed noise and is why
  single-seed size checks cannot certify anything.

### F2. Why the register model mirrors overdispersion across halves (Q1, Q2)
IPF fits every page × level margin over **all** types, and the levels are glyph features shared by both halves. For
page p and level L, Σ_{t∈L}(N_pt − E_pt) = 0, so the residual mass of the half-1 types in L is exactly minus that of
the half-2 types in L. A page that over-uses some half-1 types of level L (by a burst, a per-page family weight or a
topic) is forced to under-use the half-2 types of L by the same amount. For a pair (p, q), these level-aligned parts
enter S1 and S2 with the same sign (minus times minus), so any extra-multinomial variation at the scale "family within
level within page" creates a shared S1/S2 component. The multinomial bootstrap regenerates that component only at
multinomial size. The bias grows when page-level excess is correlated within families (several types of one family
move together: G2), and stays small when bursts are independent per type (G1 κ 0.25: −0.25). Fitting the register
model within each half separately (each half has its own page × level margins and page totals) removes the coupling
by construction.

### F3. Degrees of freedom per page (Q6), from diag_a on a G0 corpus
| Block | Pages | Tokens/page (median) | Distinct types/page | Free page-level margin parameters | Ratio | Analysed types |
|---|---|---|---|---|---|---|
| B-2 | 19 | 325 | 222 | 80 | 0.35 | 670 |
| H-2 | 20 | 108 | 94 | 74 | 0.78 | 252 |
| S-3 | 23 | 449 | 293 | 80 | 0.28 | 1,091 |

"Free margin parameters" = 1 + Σ over the 22 partitions of (non-empty levels on the page − 1), an upper bound on the
independent page constraints. H-2 is near saturation, and the planned 20 bigram partitions would push it close to one
parameter per distinct type. The code has 22 partitions, not "~17": `has_ch` and `has_sh` are nested in `bench`, and
`has_e` is equivalent to e-class > 0, so three are redundant.

Pearson-residual tails on G0: 99.9th percentile |r| 5.6–6.3, maximum 7.5–9.0; cells with E < 0.05 carry 12% (B-2, S-3)
to 23% (H-2) of Σr² over the analysed types. The pair sums S are driven by a small number of rare-type coincidences.

### F4. Calibration works (diag_works)
Of the HERBAL, RECIPE, REGIMEN and TREATISE works, 17 are at least 21,610 tokens long. Only 4 are at least three
stretches long (turner_herbal_1568 10.9×, brunschwig_1500_herbal 3.7×, sevillana_medicina_1545 3.5×, brunschwig_1512_v
3.2×). treasure_pore_men_1526 is 1.00× (its three stretches are near-identical rotations). Fourteen works are shorter
than one stretch (e.g. puff_1501 0.18×, pseudo_apuleius 0.58×, antidotarium_nicolai 0.82×); `stretch()` pads them by
repeating the text from its beginning, which plants verbatim recurrence across distant pages. Genre balance among the
usable works is uneven (REGIMEN 8, HERBAL 4, RECIPE 3, TREATISE 2).

### F5. Provenance and code-text mismatches
- Pilot v3 has no surviving results: `pilot809c.json` does not exist, and `pilot809d.py` writes its log to
  `pilot809c_log.txt`, so v3's log was overwritten by v4's. §9's v3 row ("covariates... leak, z ≈ 5") has no record.
  `pilot809d.py` also carries v3's docstring (V2b/V4p/V4s) although it runs V5 only.
- Pilots used M = 20 splits (`M_SPLITS`); the draft says M = 50.
- §3 pins "today's library" for the MIDDLE family key; the key depends on the parser version (C932's verdict flipped
  between parsers, C2113).
- Distance in `IPFSVC` is the difference of block indices, not of transcript positions. H-2 spans quires D–G, so block
  distance and physical distance differ.

## 3. Rulings on the questions

**Q1. Null validity.** As drafted, the parametric multinomial bootstrap is not shown valid, and on G2 κ 0.25 it is
anti-conservative (mean z 2.27 over 4 seeds). The mechanism is F2, not burstiness as such: independent per-type
burstiness (G1 κ 0.25, one seed) gave no excess. Ruling:
- Keep the parametric bootstrap only together with the per-half register fit (V5h or V5hd), and certify it over a
  family-weight ladder that brackets B's published page-level values. PHASE_804 places B between G2 κ 1 and κ 0.25:
  B's band is rep 0.012–0.020 and loc2 2.03–3.22; G2 κ 1 gives 0.023 / 1.83, G2 κ 0.25 gives 0.057 / 4.13, G1 κ 1 gives
  0.030 / 2.27. Add G2 κ 0.5 (and G1 κ 0.5), report rep and loc2 for every size-set setting (computed on the
  generator), and require the size set to reach at least the top of B's band on both.
- Alternatives, ranked. (a) A parametric bootstrap with per-page family multipliers, Gamma(κ̂, 1/κ̂), with κ̂ estimated
  per block **within each half separately** (never from cross-half quantities). This is the principled null for "no
  co-variation across families beyond page-level burstiness", but topics also inflate family dispersion, so its power
  cost must be measured on CB controls. (b) Dirichlet-multinomial with type-independent overdispersion: fixes the
  variance of per-type bursts, not the family-correlated part, so it does not address the failure observed. (c) A block
  bootstrap of lines resamples the observed pages, keeps identity association and is not a null; it can only give a
  standard error. (d) An exact permutation conditional on the IPF margins exists (swap tokens of two types with
  identical full feature vectors between two pages; this keeps every page × level margin and every type total), but
  with 22 partitions most full-feature cells are singletons, so the null would be near-degenerate.
- Single-seed size checks cannot certify. Add a dispersion criterion (Q7).

**Q2. IPF artefacts and the residual construction.** The residual-consistency construction is not sound as drafted
(F2). Required: the per-half fit, a convergence criterion on the margins, and fewer redundant partitions. On
residuals: Pearson residuals are heavy-tailed here (F3). Anscombe or Freeman–Tukey residuals, or winsorising |r| at a
fixed cap (e.g. 4), are reasonable candidates, as are deviance residuals; for a single token in a cell with E = 0.01
the Pearson residual is 9.9 against about 2.2–3.1 for Freeman–Tukey, deviance and Anscombe. The choice must be made on
controls (size and power) before lock. The cosine-normalised
similarity (V5n) costs 40% or more of power and does not fix the mirror, so reject it. On the consistency measure: the
pooled Pearson correlation over the pairs of three blocks weights each block by its residual variance, so whichever
block has the heaviest tails dominates. Standardise each block's residualised S1 and S2 to unit variance before
pooling, and report the per-block contributions.

**Q3. Register strength set from B.** Computing `register_strength` on B before the lock is acceptable: it is a one-way
page × glyph-feature heterogeneity measure, not a sharing or co-occurrence statistic, and B's page × signature
composition is already exposed through REG-B and CB-SR. Conditions: compute it once with the committed function and
parser, log it before any calibration run, and compute it on every power control too. "≤ B's strength" points the right
way for size: B's value includes content and burstiness as well as register (pages that share topics also differ in
glyph shares), so B's true register is at most that strong, and admitting registers up to it is conservative. It can
only cost certification (UNRESOLVED), not validity. Two problems remain:
- The scalar (mean of log χ²/df over 22 partitions) hides concentrated registers. REGX R 5 κ 0.25 differs from the model
  on a single binary feature ('ol') and leaks z 9.65; such a register barely moves a 22-partition mean. Use a
  per-feature profile instead: compute the strength on each modelled partition and on each feature of a declared
  out-of-model list (the REGY features and the candidate bigram/trigram presences), on B and on each generator, and
  admit a setting if its strength is at most B's on every feature it acts on.
- Registers on unmodelled features cannot be bounded in general, because the feature space is open. Handle it in
  three ways: (i) the DETECTED reading lists "page registers on glyph features outside the model" among the remaining
  no-message productions (it currently omits them; Q8); (ii) a pre-registered model-expansion secondary: recompute SVC
  under the base model and an expanded model (adding, for example, the 50 commonest within-token unit bigrams and
  trigrams and MIDDLE length), with the expected shrinkage calibrated on CB controls; a register leak shrinks toward the
  null as its feature is added, while identity association should shrink only by the CB-calibrated amount; (iii) REGY
  at strengths up to B's per-feature strength on the REGY features goes into the size set, not only into a boundary
  report.

**Q4. Drift.** The planned bound (admit AR-T settings whose local excess stays below 3 null sd in the generator) bounds
the generator, not B, and the local excess cannot serve as a drift diagnostic on B: topical text has local continuity
too (B's adjacent folios share 1.30× the vocabulary of non-adjacent ones, C361; real texts likewise). Promoting the
local excess to co-primary would block detection of H_C by construction, so do not promote it. Instead:
- Make the primary insensitive to bound-order drift: one dummy per distance in transcript order (V5d; AR-T z 4.75 →
  1.76 and 3.21 → −1.01) or, if that is not enough in the re-pilot, exclude pairs with |Δ| below a fixed D. With per-type
  drift paths independent across types, the cross-half dependence runs only through the common dependence of E[S] on
  distance, which per-distance dummies remove; the three bins cannot, because the reference bin lumps distances 5 to
  22, over which an AR ρ 0.9 correlation falls from 0.59 to 0.10.
- Certify AR-T and AR-F in bound order at the strong settings (κ 0.25, ρ 0.9 and 0.95) as part of the size set.
- Keep disordered drift as a boundary production, but add drift in sheet order (pages written on the unfolded sheet,
  so conjugate leaves are production neighbours) as a named boundary production, and add same-bifolium and same-sheet
  pair indicators as secondaries. "Pages out of production order" is the ordinary case for a codex written on bifolia,
  not an exotic one.
- Keep the local excess as a descriptive secondary.

**Q5. Power and scope.** PHASE_801's "≥ 16 spellings" applies to the size-matched Currier A herbal pages (A-H
private repeat 0.53%; V16 herbals 0.68%). For B it is only indicative: B's units were not size-matched (B-H 1.0%, B-S
1.7%, B-B 1.3%; all B folios 0.8%; PHASE_804 half-sample band 1.2–2.0%), and PHASE_801 also found memoryless
productions in B's range. So which k matches B on page repeats must be measured on this phase's skeleton. An exclusion
capped at K* = 4 still has value as an independent second line, but it adds little: at k ≤ 4 coded topical text
already repeats page-private words far more often than B does. K* = 8 begins to be new; the informative region is k ≥
16, where the pilot's power is partial (CB-S 3/6, CB-SR 5/6, one stretch each). Required:
- Extend the grid to k ∈ {1, 2, 4, 8, 12, 16, 24, 32}.
- For each work, compute PHASE_801's rep (and loc2) on the coded control in B's skeleton, define the "B-matched k" as
  the smallest k at which the control's rep falls inside B's published band, and report power there. This is the
  headline scope number, whatever K* is.
- Define K* over works (each work counted once, by a majority of its stretches), not over runs.
- The scope sentence must name the spelling model (k random strings, unrelated in MIDDLE family, chosen uniformly or
  by B's signature register), the genres and languages, and what is not covered: stem codes whose spellings share a
  MIDDLE (all spellings fall in one half, so only cross-word topic co-occurrence remains), spelling choice steered by
  registers on unmodelled features (CB-RX k 16: 0/6, null means up to 0.26), homophone codes (CB-D), and k above K*.
- α 0.01 one-sided is right. Only positive association is predicted, and the asymmetry belongs to the reading, not to
  the error rate. Do not loosen α to buy exclusion power.

**Q6. Blocks.** Yes, H-2 is a problem (F3: ratio 0.78, close to 1.0 with the 20 bigram partitions added). Required: drop the three
redundant partitions; report per-block degrees of freedom after any partition change; measure per-block power on
CB-SR at k 4 and 8 in the re-pilot; and fix the combination rule before lock (per-block standardisation as in Q2, and
either a pre-declared rule that drops a block whose calibrated per-block power at k 4 is below a set level, or block
weights fixed from controls). Optional: replace exact IPF by a penalised log-linear fit (ridge on page × level terms),
which shrinks small pages' registers instead of saturating them.

**Q7. Certification criteria.** Sound in outline, insufficient as written. Add:
- IPF convergence: largest page × level margin error below 1e-3 tokens on every fit (obs and every bootstrap draw),
  with an iteration cap and a count of non-converged fits; warm-start bootstrap fits from the observed fit to keep the
  cost manageable.
- Dispersion of z: across the size set's runs, the sd of z must lie in a calibrated band (say 0.8–1.25), or the
  bootstrap sd is being misestimated. Rejection "> 0.10 over 10 seeds" alone lets a setting with true size 0.1 pass
  with probability 0.74.
- State that rejection in calibration uses the same empirical-p rule as on B (p from the bootstrap null, p < 0.01),
  not z > 2.33.
- Transfer must be judged against the power panel that defines K* (CB-SR at and below K*), not against the whole
  panel; the whole panel spans null means from about 0 to 0.26 and every B value would pass. If B's null sd exceeds the
  power runs' maximum, recompute power at B's null sd (share of power runs with (obs − null mean) / sd_B above the
  critical value), or call the primary UNRESOLVED.
- Split-seed sensitivity on B: compute the B statistic with three pre-declared split seeds; if the verdict differs,
  SEED-UNCERTAIN.
- Stretches: only works of at least 21,610 tokens; non-overlapping stretches; count works, not runs.
- The size set must include combinations (family weights + bound-order drift + in-model registers at B's strength),
  because a no-message scribe would have all of them at once.
- Pin the parser commit (scripts/voynich.py) and the library version used for family keys.

**Q8. Echo-class wording.** The DETECTED reading claims more than the statistic and the pilot support.
- "B's pages share word identities across unrelated forms": the statistic does not identify words. It measures that page
  pairs whose residual vocabularies are alike in one half of the MIDDLE families are also alike in the other half,
  beyond the fitted glyph-feature register model, hand block and bound-order distance. Say that.
- "Among the no-message productions only recurring word-group moods or word-level drift with disordered pages produce
  this" is contradicted by the draft's own pilot (REGX z 8.62) and by F1 (G2 under V5). After the fixes, the list must
  still include page registers on glyph features outside the model, family-level page weights above the certified
  strength, drift in production orders other than binding order (sheet order), and combinations.
- "As coded topical text does": report it as control behaviour ("the coded-text controls, MOOD and disordered drift
  show this property; the certified no-message productions do not"), without a mechanism verb.
- NOT DETECTED: "excluded" is acceptable under the locked thresholds with the scope of Q5, plus the §10 assumption
  that the manuscript's content would be topical like the controls; state that assumption in the reading itself.
- The DETECTED branch is echo-class (a structural feature read toward an external referent: content). It cannot be
  cleared by same-model review; the draft's "no tier above the measurement without the human's sign-off" is right.

## 4. Required edits
1. **Per-half register fit.** Fit the register model separately within each vocabulary half (page × level margins,
   page totals and type totals per half) for every split, or adopt the within-half family-gamma bootstrap of Q1(a).
   Re-pilot on G2 κ 0.25 / 0.5 / 1 (≥ 5 seeds) and CB-S/CB-SR k 4, 8, 16. Reason: F1, F2 (G2 mean z 2.27 → 0.28).
2. **Distance model.** Replace the three block-index bins by one dummy per transcript-order distance (or a fixed
   minimum distance), and certify on AR-T and AR-F in bound order at κ 0.25, ρ 0.9 and 0.95. Reason: F1 (AR-T z 4.75 →
   1.76, 3.21 → −1.01).
3. **IPF convergence.** A margin-error criterion on every fit, the iteration cap, and the count of failures in the
   results; remove the three redundant partitions; correct §4's partition count. Reason: diag_a (margin error 0.9
   tokens at 60 iterations), F1 (z shifts up to 3.5).
4. **Calibration texts.** Use only works of at least 21,610 tokens, non-overlapping stretches, and count works
   for K*. Reason: F4 (wrapped texts plant verbatim recurrence; treasure_pore_men's three stretches are one text).
5. **Size set matched to B's published page-level values.** Add G2 and G1 at κ 0.5; report rep and loc2 (PHASE_801/804
   statistics, computed on each generator) for every size-set setting and require the set to reach the top of B's
   band (rep 0.020, loc2 3.22); include combined productions. Reason: Q1, Q7.
6. **Register strength per feature.** Replace the scalar bar by a per-feature profile over modelled partitions and a
   declared out-of-model list; put REGY at B-matched strength in the size set; log B's values before calibration.
   Reason: Q3 (a one-feature register leaks z 9.65).
7. **Model-expansion secondary.** Pre-register SVC under the base and an expanded register model, with the expected
   ratio calibrated on CB controls, as the diagnostic for unmodelled registers in a DETECTED. Reason: Q3.
8. **Drift reading.** Keep the local excess as a descriptive secondary only; add sheet-order drift as a boundary
   production and same-bifolium / same-sheet indicators as secondaries. Reason: Q4 (C361 shows B has local continuity
   for any reason).
9. **Power and scope.** Extend the k grid; report the B-matched k per work and power there; define K* by works; write
   the scope sentence with the spelling model and the uncovered code classes. Reason: Q5.
10. **Certification additions.** z dispersion band; empirical-p rejection rule; transfer against the power panel,
    with power recomputed at B's null sd if needed; split-seed sensitivity; pinned parser commit. Reason: Q7.
11. **Blocks.** Per-block standardisation before pooling; per-block df and power reported; a rule for H-2 fixed on
    controls. Reason: Q2, Q6, F3.
12. **Residual choice.** Choose between Pearson, Anscombe/Freeman–Tukey or winsorised residuals on controls (size and
    power) before lock and pre-register it. Reason: F3 tails.
13. **Reading text.** Rewrite DETECTED and NOT DETECTED as in Q8. Reason: the current DETECTED text is contradicted by
    the pilot.
14. **Provenance.** Record that pilot v3's results do not survive (its §9 row is unsupported); fix `pilot809d.py`'s log
    name and docstring; state M (50) and R in the code that will run, matching the text. Reason: F5.

## 5. Optional suggestions
1. Penalised log-linear register fit (ridge on page × level effects) instead of exact IPF, if H-2 stays saturated.
2. A rank (Spearman) version of the cross-half consistency as a secondary, to show the result is not carried by a few
   pairs.
3. A stem-code control (spellings vary in prefix and suffix around one MIDDLE, as in C2092), so the scope sentence
   can say what such codes do here instead of only excluding them.
4. A frequency-matched CB variant (spelling choice Zipfian over the k spellings so that the type-frequency profile is
   closer to B's), since controls must match the test marginals (PHASE_774).
5. Report, per control, how much of SVC comes from pairs at |Δ| ≥ 5 only, as a descriptive "distant" figure matching
   the phase's title.
6. Physical rather than block-index distance for every distance-based term.

## 6. Limits of this audit
- The diagnostics are single runs at M = 10, R = 40, one to four seeds per setting. They locate mechanisms; they do
  not certify anything. The re-pilot must repeat them with ≥ 5 seeds.
- V5h and V5d were tested separately on 14 corpora and together (V5hd) on 8; the combination's size on G2 κ 0.5 and
  its power at k 8–16 with CB-SR are untested.
- The diagnostic scripts (diag_a, diag_b, diag_c, diag_works) live in the session scratchpad, not in the repo; their
  logic is described in §0 and §2 so the re-pilot can reproduce the variants (V5h: for every split, fit the register
  model on all block types whose MIDDLE family falls in the half, separately for each half, and take that half's
  residuals; V5d: one projection column per distinct transcript-order distance; bootstrap drawn from the full V5 fit).
- This audit can clear rigor, nulls, denominators and bookkeeping. It cannot clear the DETECTED reading's fit to
  content. If the expert-advisor's verdict on the reading diverges from this one, interpretation, not the statistics,
  is carrying it.

Note (2026-12-13): the session scratchpad was removed after a PC restart. The scripts cited above were copied unchanged into the repo: `scripts/audit/` (diag_a.py, diag_b.py, diag_c.py, diag_works.py, combo_check.py), with their logs in `results/audit/diag/`.
