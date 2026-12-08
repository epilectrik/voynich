# PHASE_807 — Are C932's and C933's folio effects carried by paragraph first lines?

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). Registered as C2113 (Tier 2). C933 Tier 3 → 2 (human sign-off); C932 restated, Tier 3. The status lines below are as recorded at the run.

**Status:** RUN under a locked reading rule.
- **Lock.** PLAN.md, the script, the reproduction check and the power run were committed and tagged `phase807-lock`
  (6a2aebdf) before any S1–S3 or SN statistic was computed.
- **SN.** The stratified null was added after the power run (null draws only) showed S2 below power for C932. This
  is disclosed in PLAN.md.
- **Post hoc.** The paragraph-order null below was written after the locked run and is outside the reading rule.
- **Review.** Not externally reviewed.
- Phase record only; no constraint; no bookkeeping.

**Question.**
- PHASE_796 found C932 (RARE MIDDLEs early in the folio) and C933 (te/pch/tch/lch tokens early in the folio) replicate
  as folio-position measurements.
- Are those effects carried by paragraph first lines or by the folio's first line, or are they a gradient through the
  folio?

**Method** (`scripts/hdr807.py`).
- PHASE_796's loader, features and statistics, imported. The check reproduces its four folio-level values exactly in
  both arms.
- 79 F8 folios, 2,401 lines, 533 paragraph first lines.
- Each line keeps its folio position. The nulls move whole lines inside their folio, R = 10,000.
- Configurations:
  - S1: the folio's first line removed;
  - S2: paragraph first lines removed, so body lines only;
  - S3: paragraph first lines only (descriptive);
  - SN: all lines, with paragraph first lines permuted only among paragraph-first slots and other lines among the
    rest.
- The registered parser decides; today's parser is reported.
- "early" = null mean − observed; positive means early. Bar 0.01 (EXCEEDS); WITHIN if p > 0.05.

## Results

**Registered parser (decides).** Each cell gives early, p and label, with mde80 where the label is WITHIN or
MARGINAL.

| Config | C932: RARE position (ref 0.041) | C933: MIDDLE-exact (ref 0.081) | C933: PREFIX (ref 0.025) |
|---|---|---|---|
| S0 all lines | 0.041, p 0.0002 EXCEEDS | 0.081, p 0.0001 EXCEEDS | 0.024, p 0.006 EXCEEDS |
| S1 without the folio's first line | 0.017, p 0.12 WITHIN (0.037) | **0.068, p 0.0002 EXCEEDS** | 0.012, p 0.11 WITHIN (0.031) |
| S2 body lines only | 0.019, p 0.17 WITHIN (0.048) | **0.096, p 0.0001 EXCEEDS** | 0.008, p 0.25 WITHIN (0.038) |
| SN beyond paragraph-first placement | 0.025, p 0.016 MARGINAL (0.036) | **0.063, p 0.0002 EXCEEDS** | 0.012, p 0.095 WITHIN (0.030) |
| S3 paragraph first lines only | 0.031, p 0.033 MARGINAL | 0.024, p 0.16 WITHIN | 0.019, p 0.096 WITHIN |

**Today's parser (reported).**

| Config | C932: RARE position | C933: MIDDLE-exact | C933: PREFIX |
|---|---|---|---|
| S0 | 0.048, p 0.0002 | 0.102, p 0.0001 | 0.024, p 0.006 |
| S1 | **0.031, p 0.002 EXCEEDS** | 0.098, p 0.0001 EXCEEDS | 0.012, p 0.11 WITHIN |
| S2 | **0.033, p 0.006 EXCEEDS** | 0.109, p 0.0001 EXCEEDS | 0.008, p 0.25 WITHIN |
| SN | **0.034, p 0.0004 EXCEEDS** | 0.079, p 0.0001 EXCEEDS | 0.012, p 0.10 WITHIN |

**Decomposition of the S0 early shift** (descriptive): the part that the placement of paragraph first lines predicts
(SN null mean − S0 null mean), and the part beyond it.

| | C932 RARE | C933 MIDDLE-exact | C933 PREFIX |
|---|---|---|---|
| Registered | 0.041 = 0.016 + 0.025 | 0.081 = 0.018 + 0.063 | 0.024 = 0.012 + 0.012 |
| Today's | 0.048 = 0.013 + 0.034 | 0.102 = 0.023 + 0.079 | 0.024 = 0.012 + 0.012 |

**Line classes** (registered parser).

| | Folio first line | Other paragraph first lines | Body lines |
|---|---|---|---|
| Lines (tokens) | 79 (845) | 454 (4,630) | 1,868 (17,297) |
| RARE share of MIDDLE tokens | 8.5% | 6.6% | 2.6% |
| Share of those RARE tokens containing p or f | 56% | 44% | 6% |
| te/pch/tch/lch MIDDLE per 100 | 2.1 | 2.6 | 0.9 |
| MIDDLE counts te / pch / tch / lch | 1 / 14 / 2 / 1 | 24 / 50 / 24 / 23 | 62 / 14 / 37 / 50 |
| te/pch/tch/lch PREFIX per 100 tokens | 7.0 | 6.7 | 3.7 |

## Verdicts (the reading rule; registered parser)
- **C932, the folio's first line: CARRIED BY THE FOLIO'S FIRST LINE.**
  - Without that one line, the shift falls from 0.041 to 0.017 (p 0.12). The test was powered for 0.041 (mde80
    0.037).
  - Without paragraph first lines: UNRESOLVED (0.019, below power).
  - Beyond their placement: UNRESOLVED (0.025, p 0.016, marginal).
  - **Parser-dependent.** Under today's parser the effect survives all three tests: without the folio's first line
    0.031 (p 0.002), body lines 0.033 (p 0.006), beyond placement 0.034 (p 0.0004).
  - Both parsers give a body-line shift in the same direction. The registered parser's is about 60–70% of today's and
    below its detectable size.
- **C933, MIDDLE-exact set: NOT EXPLAINED BY PARAGRAPH FIRST LINES; PRESENT WITHOUT THE FOLIO'S FIRST LINE; PRESENT IN
  BODY LINES.** This holds in both parsers. Placement predicts 0.018 of the 0.081.
- **C933, PREFIX set: UNRESOLVED everywhere** (below power, as the power run showed).
  - About half of its S0 shift goes with the folio's first line.
  - The prefixed tokens are nearly twice as frequent on paragraph first lines (6.7–7.0 against 3.7 per 100).
  - The combined C933 call is therefore **MIXED**.

## Post hoc: paragraph-order null (`scripts/post807.py`; not in the reading rule)
- **Why.** The locked nulls move single lines. If te/tch/lch tokens cluster by paragraph, one rich early paragraph
  would look like an early concentration.
- **The null.** Whole paragraphs are permuted inside each folio, keeping their line order. R = 10,000.

| Body lines (P-BODY) | Registered | Today's |
|---|---|---|
| C933 MIDDLE-exact | 0.425 against 0.500, early 0.075, **p 0.0004** | 0.420 against 0.500, early 0.081, **p 0.0005** |
| C933 PREFIX | early −0.004, p 0.61 | early −0.003, p 0.60 |
| C932 RARE | early 0.025, p 0.073 (mde80 0.047) | early 0.037, **p 0.003** |

- **C933's early concentration in body lines survives with paragraphs kept whole.** The paragraphs rich in these
  tokens stand early in the folio.
  - PHASE_796 found no early concentration inside paragraph bodies, below power for MIDDLE-exact. Whether these
    tokens also sit early within their paragraphs is therefore unresolved.
- **By MIDDLE, body lines, registered parser** (paragraph-order null; descriptive):

  | MIDDLE | n | mean position | null | p |
  |---|---|---|---|---|
  | te | 62 | 0.385 | 0.500 | 0.0015 |
  | lch | 50 | 0.426 | 0.501 | 0.028 |
  | tch | 37 | 0.459 | 0.513 | 0.11 |
  | pch | 14 | 0.510 | 0.465 | 0.74 |

  - pch belongs to paragraph first lines (64 of 78 there), not to early position.
  - Today's parser gives the same picture (te 0.414 against 0.493, p 0.005).

## Expectations (PLAN.md)
- **C932.**
  - Expected S1 not detected: **met**.
  - Expected SN not detected, so CARRIED: **not met**. SN is marginal.
    - Placement predicted 0.016, less than the 0.02–0.03 estimated.
    - The folio's first line is richer than other paragraph first lines (8.5% against 6.6%), and SN does not keep
      that.
- **C933 MIDDLE-exact.** Expected S1 to survive: met. SN either way: survived.
- **C933 PREFIX.** Expected UNRESOLVED: met.

## Reading
1. **C932 is mostly the folio's first line (registered parser).**
   - RARE MIDDLEs (2–5 folios) are about 2.5–3.3× as frequent on paragraph first lines as in body lines, and most of
     all on the folio's first line.
   - About half of those RARE tokens contain the gallows p or f, against 6% in body lines. This is the first-line
     enrichment already registered (PHASE_802/803; C1788).
   - Removing the folio's first line removes the detectable folio effect.
   - A smaller gradient through the body lines is in the same direction in both parsers. It is detected under
     today's parser only, so it is parser-dependent.
   - C932 does not stand as an independent folio gradient on the parser it was registered under.
2. **C933's MIDDLE-exact effect is a folio-level placement of paragraphs, not a header effect.**
   - Tokens whose MIDDLE is te (most clearly), lch or tch stand in the folio's early paragraphs.
   - It survives removing every paragraph first line, the stratified null, and the paragraph-order null, in both
     parsers.
   - pch behaves differently: it is a paragraph-first-line token.
   - The "prep verb" reading of these MIDDLEs is a gloss and is not tested.
3. **C933's PREFIX set** is a paragraph-first-line concentration with no body gradient detected (below power).

## Bearing on bookkeeping (proposed, not applied; Tier changes need human sign-off)
- **C932.** Restate as: rare vocabulary concentrates on paragraph first lines, most on the folio's first line, which
  carries the folio-position effect (registered parser). A body-line residual is parser-dependent.
  - Suggest it stays Tier 3, or is folded into the first-line enrichment rows (C747/C840/C844/C851, as restated after
    PHASE_803).
- **C933.** Restate as: tokens with MIDDLE te, lch or tch stand early in the folio, in its early paragraphs:
  - body lines 0.425 against 0.521 under line permutation (p 0.0001), and against 0.500 under paragraph permutation
    (p 0.0004), both parsers;
  - not carried by paragraph first lines;
  - pch is a paragraph-first-line token; the PREFIX set is unresolved; the "prep verb" gloss is dropped.
  - A candidate for a return to Tier 2 as a measurement, on the user's sign-off.

## Limits
- One parser decides, and C932's result depends on it.
- The token sets are small: 302 prep-MIDDLE tokens, 163 of them in body lines. The per-MIDDLE rows are descriptive,
  with no multiplicity correction.
- The paragraph-order null was chosen after the locked run.
- Paragraphing follows the transcript's `par_initial` flags. The folio's first line always opens a paragraph.
- F8 approximates the originals' ≥ 8-line blocks (PHASE_796).
- About 15 labelled tests across the configurations; under a global null, about 0.15 false EXCEEDS are expected at
  0.01.

## Files
- `PLAN.md` (locked); `scripts/hdr807.py` (check, power, locked run); `scripts/post807.py` (post hoc).
- Results:
  - `check807.json`, `log_check807.txt`;
  - `power807.json`, `log_power807.txt`;
  - `hdr807.json`, `log_hdr807.txt`, `run_hdr807.out`;
  - `post807.json`, `log_post807.txt`, `run_post807.out`.
- Statistics only.
- Runtimes: check 46 s, power 73 s, locked 81 s, post hoc 54 s, all at Idle priority.
