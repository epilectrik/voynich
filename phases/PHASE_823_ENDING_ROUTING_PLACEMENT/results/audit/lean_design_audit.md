# PHASE_823 lean-expert design audit (2026-12-14) — on PRE_REGISTRATION DRAFT v0

Reviewer: lean-expert (constraints + statistics + methodology priors; no interpretive layer). Read the draft and the
design files of PHASE_757/763/764/778/779/822 and agenda items 2 and 5; nothing computed.

**Recommendation: PROCEED WITH EDITS** (five BLOCKING; re-pilot under them before freezing). The question is worth
asking and the frame (certify on natural texts, then score rivals) is right. As drafted, R has three non-routing
association paths, and Q1's most likely outcome would re-measure D5 and be read as an exclusion.

## Edits (as returned; disposition in PRE_REGISTRATION v0.1 section 11)
1. **BLOCKING — condition on F1(t).** C2082 conditions on t's first glyph; the decomposition is on top of that. B
   has start→start alternation (C549; P8 0.585 vs 0.515 in the sampler, C2097), and the start covaries with the
   penultimate unit within words, so I(L2; F1(t+1) | L1) can carry start-to-start alternation through word
   structure. Add F1(t) (coarsened per text, e.g. top-5 + OTHER) to the re-pairing strata.
2. **BLOCKING — C1 will likely fail as written; hold zone, line type, page.** G-EDGE draws t+1 given (L1(t), zone);
   L2(t) is position-dependent (C956; line-final -m C1486; header vocabulary C1788), so an L1-only re-pairing sees
   zone-mediated association in G-EDGE; folio composition is the standard shadow (C1721). Strata L1 × F1(t) × pair
   zone × line type × page (NL pseudo-pages ≈ 270 tokens). Add size controls PHASE_779 R2aL (the exact size control)
   and a new G-EDGE2 (t+1 given (L1(t), F1(t), zone)); C1 must pass on G-EDGE, R2aL and G-EDGE2. Fix an ordered
   coarse→fine strata menu now; the pilot takes the coarsest passing size on all three; fallback order declared.
3. **BLOCKING — word-pair memory makes Q1 two-sided and uninformative.** The survivors have D2 0.004/0.011 but D5
   0.49; consecutive words come from neighbouring rows of one 500 × 20 table (≈ 43 visits per row), so specific
   suffix-cell → prefix-cell pairings recur; given L1, L2 narrows the row and F1(t+1) becomes predictable. The
   survivors' R is plausibly far above B's; "B OUTSIDE (below)" would re-measure D5 and be labelled an exclusion.
   Add **R_xv**: fit the (L2, L1) → F1 departure table on predecessor types from one frequency-balanced half of the
   vocabulary, score held-out gain on predecessors from the other half, 20 splits (as C2107's H). Pair memory does not
   transfer across disjoint predecessor vocabularies; an ending-unit rule does. Q1 OUTSIDE counts only if outside on
   both R and R_xv in the same direction; always report direction.
4. **BLOCKING — Q1 labels and readings overstated; would re-decide PHASE_778.** One discriminator here; PHASE_757/778
   required n_out ≥ 2; PHASE_778 INDEX:117 forbids adding discriminators to re-decide it. Labels: "OUTSIDE ON
   R/R_xv (independently certified; one discriminator; rival above/below)" and "NOT OUTSIDE". Strike "the last
   tested algorithmic meaningless generator" (PHASE_815 cipher, MIN-D, the UNSTABLE-TO-FIT d2/reset/keep alternates
   stand). Restate INSIDE as "B's value lies within the survivor's ensemble". Any exclusion wording goes to human
   sign-off. Do not manufacture a second discriminator from R_F2/R_len3 (dependent on R).
5. **BLOCKING — certification rule too lenient and asymmetric.** EDGE admits B's median above every NL median.
   Replace with the analogue of "B not outside a control ensemble": certified only if B's median lies inside the
   [2.5%, 97.5%] window interval of ≥ 2 NL texts from ≥ 2 languages and ≥ 2 classes, under every required scale,
   separately for R and R_xv. Verse may certify but not alone.
6. **IMPORTANT — add the B-null outcome.** S2's 0.0086 was against a within-segment shuffle that also destroys L1→F1;
   under the exact conditional null B's R may be much smaller. If B's full-skeleton R or R_xv has p > 0.01, R is not a
   discriminator: Q1 placements only, Q2 descriptive. Pre-state in 1.1.
7. **IMPORTANT — Q2 label coherence.** B's contiguous 4,000-pair windows (≈ 16 folios ≈ one section) measure section
   heterogeneity, not sampling uncertainty, and NL texts' own spread is ignored. Give B's median a folio-block
   bootstrap CI; ABOVE = CI lower bound > every NL text's 97.5% window quantile; BELOW mirror. Class labels only for
   classes with ≥ 8 texts meeting N_min (N has 5). Pre-state that INSIDE is the likely default and reads "not unusual
   among tested texts". Strike "the first sequential property where B sits with written texts"; strike or define
   "every tested meaningless generator misses".
8. **IMPORTANT — scales, units, conventions.** Add a coarse scale (top-11 + OTHER for L2 and F1 per text, C2108
   precedent); label must agree across R, Rn and coarse, else SCALE-DEPENDENT. Keep glyph units vs letters as primary;
   no NL digraph merging. B in EVA characters is reported, not required (n inside minim groups 98.7%, C1209; h inside
   bench 98.9%, C1440). NL orthographic normalisation (u/v, i/j, long s, marked abbreviations) as a required-agreement
   variant.
9. **IMPORTANT — short and frequent words.** L2 = `#` makes R partly a length/function-word signal. Require Q2
   agreement under R_len3 and R_x30 (or let R_xv carry the "ending" reading); report the top-20 pair share of R.
10. **IMPORTANT — say what R is.** R targets F1, C2082 targets the next class (≈ its first two letters, PHASE_802):
    a re-operationalisation. Naibbe/Timm failing C2082's triad E says nothing yet about R. Section 1's "the one
    sequential property neither reproduces" is false (C2115/C2116, C2101, D2, D6 are not reproduced either).
11. **IMPORTANT — pilot gaps.** Sparsity (≈ 20 × 15 × 20 cells at 2–4k pairs): add N = 8,000 and the coarse scale;
    report how many decisive texts reach each N; fix N_min before selecting pilot texts. Resolution anchor
    B-independent (window SD ≤ 0.25 × pilot between-text SD of medians); keep 0.0086 descriptive. C3 is tautological:
    fix a target equivalent R in advance, Q2 descriptive if power < 0.80 there; add a B-side window-power plant on
    R2aL. Plant: substitute a real same-length word with the mapped start, report realised equivalent R. Code checks:
    two independent implementations; assert every null draw preserves margins exactly. Family pilot: R and R_xv on
    PUBLISHED-tier variants from other walk groups (never the survivors or the d2 alternates); disclose as partial
    exposure of the method family.
12. **IMPORTANT — rival generation.** Regenerate the survivors from PHASE_778 seeds (778,000,000 + 10,000·vi + m +
    offset; first-pass and rerun blocks, N = 2,000) and verify D2–D6 reproduce the stored arrays first. Q1 uses B's
    full-skeleton R and R_xv, not the window median.
13. **MINOR — blindness additions.** C2108/PHASE_793 (B's J at/above the NL top; J/T2/H on Gaskell–Bowern meaningful);
    C2107 (B's T1/T2/H); PHASE_775 dS_K1; C1721/C1724–C1726 TERM→HEAD routing; PHASE_821/822 decisive NL exposed on
    line-edge statistics; PHASE_779 R2aL vs R2L D5. Computing B before rivals is fine if every rule is frozen first.
14. **MINOR — thresholds.** Declare a family over the two survivors; K = 1,000 for B and the size checks.
15. **MINOR — line-end fragments** (PHASE_820) in N and S: variant dropping each line's first and last pair.
