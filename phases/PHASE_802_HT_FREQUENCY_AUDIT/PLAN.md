# PHASE_802 — reading rules (exploratory)

**Status:** exploratory audit. Each rule below was written before the Voynich value it reads was computed. A0
(provenance), B1 (coverage) and B2 part 1 (partition quality) are descriptive and were run before this file.

## B4. Human-track row families (`scripts/b4_ht_rows.py`); written before any B4 value was computed
- **Population.** HT in B means P-text tokens outside the 480 grammar types. In each control text, the rarest share h
  of tokens, h = B's HT token share: tokens outside the smallest top-K set whose coverage reaches 1 − h.
- **Controls.**
  - Line-structured, real line breaks: Aberdeen Bestiary pages, Brunschwig 1500 paragraphs, Gaskell–Bowern
    gibberish blocks.
  - Entry-structured: the PHASE_800 works with at least B's token count, first N_B tokens. They have no lines.
- **Statistics.** S1, S1e, S2, S3, S4, S5, S6 (defined in the script header). Each is the measurable core of a
  registry row family: S1 C747/C840/C844/C851; S2 C803; S3 C453; S4 C170/C610/C612/C618; S5 C566/C870; S6 C746.
  - **Correction after the rigor review.** S3 does not test C453. C453 is about adjacent folios sharing HT types;
    S7 was added post hoc for it. S5 covers all HT types, while C870 is about first-line HT types; S5L was added post
    hoc for it. B's own rarest-h cut was added for S1, S2 and S4. All the additions use the same reading rule and are
    descriptive.

**Reading per statistic.** The controls are all line controls and, where the statistic exists without lines, also
the entry controls.
- **GENERIC:** B lies within the range of the controls. The row's HT effect is what the rarest h of tokens does in
  ordinary text. The measurement stands, but it is not evidence of a separate human-track layer.
- **B ABOVE ALL / B BELOW ALL:** B lies outside every control, in or against the direction the row claims. The
  measurement is a property of B's rare vocabulary beyond ordinary text, and the row survives restated as rare
  vocabulary.
  - With three line controls, a call that rests only on them (S1, S2) is descriptive. For S1, B's within-block
    permutation p is reported beside it.
- Rows with no statistic (interpretive rows such as C209, C221, C341, C404/C405, C459) are not tested. Their status
  follows from C566, C740 and A0.

## B2 part 2. Discreteness of context classes
Written after the real-work calibration (`results/log_b2_part2_real.txt`) and before the Voynich run.

**Calibration.**
- In all 25 real works the frequent words' context vectors cluster beyond a Gaussian of the same covariance: max_k z
  11.7–26.5, median 15.5, above the null's 99th percentile at 10–11 of 11 k values.
- The k at the maximum ranges from 2 to 12 across works. This test detects clustered (non-Gaussian) context
  structure. It does not estimate a class count.

**Reading for Currier B** (primary; Currier A reported):
- **Context structure at the level of real texts:** max_k z ≥ 11.7, the real minimum.
- **Less than every real text:** 3 ≤ max_k z < 11.7.
- **None beyond the Gaussian null:** max_k z < 3.
- No class count is read from this test, for B or for any text. In particular it bears on "49" only by searching
  k = 2..12.
