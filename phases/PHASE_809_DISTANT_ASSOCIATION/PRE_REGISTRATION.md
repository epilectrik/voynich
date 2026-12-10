# PHASE_809 — Recurring vocabulary across pages beyond glyph habit: content under a multi-spelling code, or habit?

**Status: DRAFT v2 (not locked)**, after the lean-expert design audit v1 (`results/audit/lean_audit_v1.md`, NOT
LOCKABLE AS DRAFTED, 14 required edits; responses in §11). Calibration numbers marked [CAL] are filled from the
controls-only panels in `results/calib/` before the confirmation audit.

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
| Coded topical text, k spellings per word (CB-S, CB-SR) | positive; power falls with k [CAL §6] |
| Class grammar, per-page word or family weights, local respelling, coinage, bound-order drift, B-matched registers | certified size set [CAL §6] |
| Recurring moods over word families; drift with pages out of production order (quire shuffle, sheet order) | strongly positive (boundary) |
| Registers on glyph features outside the model, stronger than B's | positive (boundary) |

A **NOT DETECTED** with certified power excludes topical text under codes up to K* spellings (scope §8). A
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
3. Residuals [CAL: Pearson / Freeman–Tukey / winsorised Pearson chosen in §6]; S_h[p, q] = Σ over the half's
   analysed types of r_pt r_qt.
4. Pair values residualised on an intercept, page main effects and **one dummy per transcript-order distance**
   (audit required edit 2).
5. [CAL: raw, or page-scaled: each half's pair matrix divided by the outer product of its pages' RMS pair values.]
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
loc2 of PHASE_801/804 are reported for every setting; the set must reach the top of B's published band (rep 0.020,
loc2 3.22) [CAL].

**Boundary productions** (3 seeds; reported, not certifying): MOOD R 3 κ 1; AR-T κ 0.25 ρ 0.9 with pages shuffled
within quires; the same in sheet order (conjugate leaves written consecutively, nested-quire assumption).

**Power panel:** every HERBAL, RECIPE, REGIMEN and TREATISE work of the PHASE_800 corpus of at least 21,610 tokens
(17 works), non-overlapping stretches (up to 3 per work), codes CB-S (k random distinct B-like spellings per word) and
CB-SR (spelling choice following B's page signature profile), k ∈ {1, 2, 4, 8, 12, 16, 24, 32}. For every coded
control, rep and loc2 (median over PHASE_804's 100 half-samples); the **B-matched k** of a work is the smallest k at
which its CB-S median rep ≤ 0.020.

## 6. Certification and choices fixed before the lock [CAL]
- **Variant and residual:** [CAL] chosen by: z dispersion of the size set nearest 1 and the lower critical z, then
  power at the B-matched k.
- **Critical z (Z_CRIT):** [CAL] the larger of (a) the size set's pooled 99th percentile and (b) the largest
  per-setting mean + 2.054 × per-setting sd (normal tail 0.02 in the worst setting).
- **Size criteria at Z_CRIT:** pooled rejection ≤ 0.01; normal-approximated rejection ≤ 0.02 in every setting.
- **Power:** a work is detected at k when the majority of its stretches have z > Z_CRIT. K*(code) = the largest k
  with ≥ 80% of works detected. Power at each work's B-matched k is reported as the headline scope number.
- **Transfer:** B's Mantel null sd must lie within the range of the power panel's null sds at k ≤ K*; if it is
  larger, power is recomputed at B's null sd (share of runs with (obs − null mean)/sd_B > Z_CRIT) and K* is re-read.
  If K* < 2 after that, the primary is UNRESOLVED.
- **Split seeds:** the primary is recomputed at split seeds 8091 and 8092; if the call differs, SEED-UNCERTAIN.

## 7. Decision rule on B
- **DETECTED** (z > Z_CRIT, split seeds agree): "Page pairs alike in one half of B's MIDDLE families are alike in the
  other half beyond the fitted glyph-register model, hand block and distance (W = …, z = …). The coded-text controls,
  recurring moods, disordered or sheet-order drift and registers on unmodelled features stronger than B's show this
  property; the certified no-message productions do not." No mechanism verb; echo-class: no tier above the
  measurement without the human's sign-off. The model-expansion secondary is reported beside it.
- **NOT DETECTED** (z ≤ Z_CRIT, transfer passed, K* ≥ 2): "Topical text written as a word code with up to K* random
  B-like spellings per word (uniform or steered by B's page signature profile), in the tested genres and languages,
  is excluded, on the assumption that the manuscript's content would be topical like the controls." Not covered:
  codes with more spellings, stem codes whose spellings share a MIDDLE, spelling steered by registers on unmodelled
  features (CB-RX k 16: 0/6 in pilot v4), homophone codes (CB-D), letter- or syllable-level ciphers, non-topical
  content (lists, tables, labels), meaningless text.
- **UNRESOLVED:** transfer fails (K* < 2 at B's null sd), or certification fails.

## 8. Secondaries (no verdict)
- Per-block W and z (B-2, S-3).
- **Model expansion** (audit required edit 7): W under the EXPANDED model (LEAN + second and second-last unit, minim
  run, presence of r, s, k, t, and the 20 commonest within-token unit bigrams of B's type list). A register leak
  shrinks toward the null as its feature is added; content-like association shrinks only by the CB-calibrated ratio
  [CAL: expected ratio from CB-SR at the B-matched k].
- H-2 block alone.
- Distant pairs only (|d| ≥ 5), descriptive.
- Same-bifolium pairs (nested-quire assumption) against other pairs, and the local excess (|d| = 1 against ≥ 5),
  descriptive only (C361: B's adjacent folios share 1.30× the vocabulary of non-adjacent ones).
- The other residual kinds and the other variant.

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
| 5 | size set matched to B's page values | G1/G2 κ 0.25–1 added; rep/loc2 reported [CAL] |
| 6 | per-feature register strength; REGY in size set | done (§5, prelock files) |
| 7 | model-expansion secondary | §8 |
| 8 | drift reading; sheet order; bifolium indicators | §5 boundary, §8 |
| 9 | k grid; B-matched k; K* by works; scope sentence | §5, §6, §7 |
| 10 | dispersion, empirical rule, transfer, split seeds, pinned parser | §4 null, §6 |
| 11 | per-block standardisation; H-2 rule | per-block correlations pooled by pair count (each block's correlation is scale-free); H-2 secondary by the token-per-page rule (§3) |
| 12 | residual choice on controls | §6 [CAL] |
| 13 | reading text | §2, §7 |
| 14 | provenance | pilot v3 recorded as a smoke test; pilot809d log and docstring corrected; M = 20 stated and coded |
