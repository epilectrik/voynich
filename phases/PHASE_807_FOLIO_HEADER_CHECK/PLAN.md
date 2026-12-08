# PHASE_807 — Are C932's and C933's folio effects carried by paragraph first lines? (reading rule)

**Status:** written before any S1, S2, S3 or SN statistic was computed.
- **Already seen.**
  - PHASE_796's folio-level values (S0 below), which this phase reproduces exactly (`results/log_check807.txt`).
  - PHASE_802/803: rare vocabulary is about 1.7× as frequent on folio and paragraph first lines (a different rarity
    definition: type frequency, not folio spread).
  - Structural counts (`log_check807.txt`).
    - 79 F8 folios, 2,401 lines, 22,772 tokens.
    - 533 paragraph first lines (79 of them folio first lines), holding 5,475 tokens.
    - Paragraph first lines by folio quintile: 0.31, 0.20, 0.23, 0.21, 0.15 of lines. Without folio first lines:
      0.16, 0.20, 0.23, 0.21, 0.15.
  - **The power run (`log_power807.txt`) printed token counts per configuration.** That shows how the RARE and prep
    tokens divide between line classes. No positional statistic and no SN null mean was computed.
    - Paragraph first lines hold 376 of 827 RARE tokens, 139 of 302 prep-MIDDLE tokens and 369 of 1,006
      prep-PREFIX tokens, with 24% of the tokens.
    - Folio first lines hold 72 RARE tokens and 18 prep-MIDDLE tokens, with 845 tokens.
- **Not seen:** every positional statistic with lines removed (S1–S3), and every SN statistic, including its null
  mean.

## Question
- **C932 and C933 in PHASE_796.** As folio-position measurements, both replicate against a within-folio permutation
  of whole lines (registered parser, numeric order):
  - C932: RARE-token position minus all-MIDDLE position −0.041, p 0.001;
  - C933: mean folio position of te/pch/tch/lch tokens, by MIDDLE 0.419 (p 0.0005) and by PREFIX 0.476 (p 0.006).
  - Inside paragraph bodies, neither shows a gradient.
- **The open question.** Is the folio effect carried by paragraph first lines, or by the folio's first line? Or is
  it a gradient through the folio?
- **What depends on it.** The wording of the C932/C933 rows at bookkeeping. A return to Tier 2 needs human sign-off
  whatever this phase finds.

## Data and statistics (`scripts/hdr807.py`)
- **Data.** PHASE_796's loader and features, imported from `order796.py`.
  - F8 folios: at least 8 lines, labels excluded.
  - Lines in numeric order.
  - Two arms: the registered parser (git 90ddca37) **decides**; today's parser is reported.
  - The check asserts that the lines and features equal `order796.load_arm`'s, and that S0 reproduces PHASE_796's
    four values to 1e-9.
- **Paragraph first line.** The first line of each paragraph, as PHASE_796 builds paragraphs (a line whose first
  token carries `par_initial` opens a paragraph). The folio's first line always counts; 77 of 79 carry the flag.
- **Position.** li / (n − 1), over the folio's n lines. A line keeps this position in every configuration.
- **Statistics** (PHASE_796's folio block):
  - **rare_tok (C932):** token-weighted mean position of RARE-MIDDLE tokens minus that of all MIDDLE tokens. RARE
    means a MIDDLE found in 2–5 folios.
  - **prep_mid (C933, MIDDLE-exact):** mean position of tokens whose MIDDLE is te, pch, tch or lch.
  - **prep_pfx (C933, PREFIX):** mean position of tokens whose PREFIX is in that set.
  - **rare_r_q:** C932's quintile correlation. Descriptive only.

## Configurations and nulls
Each null keeps every line whole (all its tokens) and moves lines only inside their own folio. R = 10,000, seed 807,
one stream per arm and configuration.

| Config | Lines used | Null |
|---|---|---|
| S0 | all | lines permuted among all slots (PHASE_796) |
| S1 | all but the folio's first line | retained lines permuted among retained slots |
| S2 | all but paragraph first lines (body lines) | the same |
| S3 | paragraph first lines only (descriptive) | the same |
| SN | all | paragraph first lines permuted among the folio's paragraph-first slots; other lines among the other slots |

- **What SN does.** It keeps which slots are paragraph first lines, so the null already contains whatever early shift
  their placement and richness produce. SN asks whether the arrangement within the two line classes adds to it.
- **Why SN was added, and when.** After the power run showed S2 below power for C932's size (detectable 0.048
  against 0.041). This was before any S1–S3 or SN statistic was computed.

## Reading rule
- **Bars** (PHASE_796's for these statistics).
  - Side: rare_tok two-sided; prep_mid and prep_pfx lower, so early.
  - Labels: EXCEEDS if p ≤ 0.01; WITHIN if p > 0.05; MARGINAL otherwise.
- **early** = null mean − observed; positive means early.
- **mde80** is the 80% detectable size, computed as in PHASE_796 (`run796.mde80`).
- **Power references** are PHASE_796's registered S0 effects: rare_tok 0.0414, prep_mid 0.0810, prep_pfx 0.0246.
- **Per configuration and statistic:**
  - EXCEEDS and early: SURVIVES. EXCEEDS and late: REVERSES.
  - WITHIN with mde80 ≤ reference: NOT DETECTED (powered). WITHIN otherwise: NOT DETECTED (below power).
  - MARGINAL: MARGINAL.
- **Header question (SN decides; S2 and S3 locate):**
  - SURVIVES → **NOT EXPLAINED BY PARAGRAPH FIRST LINES**. S2 and S3 then say whether body lines or paragraph
    first lines carry the arrangement.
  - NOT DETECTED (powered) → **CARRIED BY PARAGRAPH FIRST LINES**. If S2 nonetheless SURVIVES on the same statistic,
    the reading is **UNRESOLVED**.
  - REVERSES → reported as such.
  - Below power or MARGINAL → **UNRESOLVED**.
- **Folio's first line (S1):**
  - SURVIVES → **PRESENT WITHOUT THE FOLIO'S FIRST LINE**.
  - NOT DETECTED (powered) → **CARRIED BY THE FOLIO'S FIRST LINE**.
  - Otherwise **UNRESOLVED**.
- **Body lines (S2):** PRESENT / NOT DETECTED / UNRESOLVED as above.
- **C933** combines its two token sets. If they agree, that is the call; if not, MIXED, with both reported.
- **How a CARRIED call is reported.** It always appears with its decomposition and its mde80. It means no excess was
  detected beyond the line class, powered for the original size. It does not exclude a residual smaller than the
  mde80.
- **Decomposition** (descriptive), per statistic, registered arm:
  - S0's early shift;
  - the part predicted by the placement of paragraph first lines (SN null mean − S0 null mean);
  - the part beyond it (SN early).
- **Also descriptive:**
  - S3 (an early gradient among paragraph first lines themselves);
  - rare_r_q and the RARE share by quintile in each configuration;
  - by line class (folio first line, other paragraph first lines, body lines): RARE share, the share of RARE tokens
    containing p or f, prep tokens per 100, and counts by MIDDLE (te, pch, tch, lch);
  - the current-parser arm.

## Power (null draws only; `results/log_power807.txt`)

| Registered arm, mde80 | S0 | S1 | S2 | S3 | SN | reference |
|---|---|---|---|---|---|---|
| rare_tok | 0.0374 | 0.0373 | 0.0480 | 0.0494 | 0.0355 | 0.0414 |
| prep_mid | 0.0560 | 0.0554 | 0.0719 | 0.0770 | 0.0536 | 0.0810 |
| prep_pfx | 0.0309 | 0.0313 | 0.0381 | 0.0452 | 0.0296 | 0.0246 |

- **rare_tok and prep_mid** are powered in S1 and SN. prep_mid is also powered in S2.
- **rare_tok in S2 is below power.** A WITHIN there reads UNRESOLVED.
- **prep_pfx is below power everywhere,** S0 included; PHASE_796's S0 EXCEEDS came at p 0.006. A WITHIN there reads
  UNRESOLVED, so the C933 combination can read MIXED on power alone.

## Expectations (written now)
These are rough calculations from the counts above, assuming paragraph-first slots average about 0.41 and other slots
about 0.52 in position.
- **C932.**
  - The folio's first line is about 2.3× as dense in RARE tokens. Placed at position 0, it alone would shift RARE
    position by about −0.025 of the −0.041.
  - The placement of paragraph first lines as a whole predicts about −0.02 to −0.03.
  - Expected: S1 and SN NOT DETECTED, so CARRIED, with a residual of about −0.015 left below the detectable size.
    Not confident.
- **C933 (MIDDLE-exact).**
  - The placement of paragraph first lines predicts only about 0.03 of the 0.081. The folio's first line predicts
    about 0.01.
  - Expected: S1 SURVIVES. SN is near its detectable size (residual ~0.05 against mde80 0.054), so it could go
    either way.
  - pch contains the gallows p, which concentrates on paragraph first lines (PHASE_803). Whether the prep
    concentration is a p effect is not tested here; the counts by MIDDLE describe it.
- **C933 (PREFIX):** below power; expect UNRESOLVED.

## What this can and cannot say
- **It can say** whether the folio effects exceed what the placement of paragraph first lines and of the folio's
  first line predicts.
- **It cannot say:**
  - why first lines are rich in RARE or prep tokens;
  - whether the "prep verb" reading of te/pch/tch/lch means anything (a gloss; not tested);
  - anything about a residual smaller than the mde80.
- **Tier.** Any registry change, a return to Tier 2 included, waits for bookkeeping and human sign-off.

## Limits
- F8 approximates the originals' blocks of ≥ 8 consecutive line numbers (PHASE_796).
- One parser decides.
- Paragraphing follows the transcript's `par_initial` flags.
- The RNG streams for S0–S3 were already drawn in the power run, and the locked run redraws the same streams.
