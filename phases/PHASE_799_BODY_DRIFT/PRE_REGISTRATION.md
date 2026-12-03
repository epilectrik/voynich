# PHASE_799 — Pre-registration: composition drift through Currier B paragraph bodies

**Status:** v2, locked at `phase799-lock` (lean-expert design audit: 14 required edits applied; calibration on
surrogates run before the lock; dry run on a surrogate passed).

## Question
With lines in correct order, several results point to a drift in line composition through Currier B paragraph bodies:
- terminal-heavy lines thin out (C2111, registered parser; marginal under today's);
- the ch/sh-prefix share rises (C965, replicated in C2111);
- lines shorten (C2111);
- the qo-prefix share falls after length control (PHASE_798 arm B of C963's script; SEED-UNCERTAIN under that
  script's test).

Three questions:
1. Is there a drift with position in the body, or with the paragraph's position in the folio?
2. If so, where does it live: does it restart at paragraph boundaries or run continuously across paragraphs?
3. Does it survive without the first and last body lines, and without the line-edge tokens?

## Data
- Currier B, H track, labels and uncertain tokens excluded, lines in numeric order (PHASE_796's loader; 23,096
  tokens, 82 folios, 537 paragraphs).
- A paragraph's first line is its header and is excluded from the body.
- Numeric order equals the transcript's file order in every B folio except f66r. B body lines with lettered ids: 10.
- **Parser:** today's (`scripts/voynich.py`) decides. The parser the C12xx rows were registered with (git 90ddca37) is
  a second arm. Terminal status differs between the two parsers for 3,467 of 23,096 tokens (15.0%).
- **Sets:**

| Set | Rule | Paragraphs | By section |
|---|---|---|---|
| P | ≥ 4 body lines | 187 (1,315 lines) | B 71, S 50, H 49, C 15, T 2 |
| F | ≥ 2 body lines, folios with ≥ 2 such | 71 folios, 385 paragraphs | S 228, B 80, H 54, C 15, T 8 |
| R | ≥ 3 body lines, folios with ≥ 2 such | 70 folios, 262 paragraphs | S 119, B 77, H 47, C 15, T 4 |

  The correlation of paragraph size (body lines) with folio position, within folio, is −0.03. P and F therefore
  weight sections differently: F is mostly Section S.

## Line features (PHASE_796's `tok_rec` / `line_feat`)
- **term:** share of tokens in the terminal-suffix category. Under today's parser e- and h-initial suffixes are
  blocked (C1957), so this is mostly y-final suffixes, not C1231's terminal share as registered.
- **qo:** share with prefix `qo`.
- **chsh:** share whose prefix family is `ch` or `sh`, the exact prefixes; pch, tch, lch and kch count as other.
- **len:** tokens in the line.
- qo and chsh are shares of mutually exclusive categories and can move against each other by construction.
- **Line-edge-trimmed arm:** the same shares computed on tokens 2 to n−1, for lines of ≥ 3 tokens (9 body lines
  dropped).

## Length control
Composition features are residualised on len and 1/len. Line-edge tokens contribute 1/len to a share, and line edges
have their own profiles (C1426, C1427, C1486, C2104). Length is not controlled for `len` itself.

## Tests (two-sided; empirical p = 2·min((1+k)/(1+R)); R = 20,000; seeds from SeedSequence.spawn)
**P: within-paragraph position.**
- Feature, position (rank/(n_body − 1)), len and 1/len are centred within each paragraph.
- Statistic: the partial correlation of feature and position.
- Two nulls:
  - EXCH: body-line order permuted within each paragraph;
  - REV: each paragraph's body order reversed with probability ½. REV keeps serial structure, such as C2111's lag-1
    carryover and C1830's lag-1 dependence, and removes only direction.
- **Arms:** full; PI (first and last body line dropped, positions re-ranked); P_trim (line-edge-trimmed shares).

**F: folio position of paragraphs.**
- Statistic: the partial correlation of paragraph mean feature and folio position q, given mean len and mean 1/len,
  centred within folio. q = mean folio line index of the paragraph's body lines / (N − 1), where N counts the folio's
  lines that have at least one certain, non-label token.
- Two nulls:
  - EXCH: whole paragraphs, every one of the folio's, permuted within the folio;
  - REV: the folio's paragraph order reversed with probability ½.
- **Arms:** full; F_trim; F_nolast (paragraph means without the last body line).
- **Sensitivities (reported):** F_nofirst (each folio's first paragraph dropped from the set; C844, C857, C1782);
  F_nbody (paragraph size as a covariate).

**R: where the drift lives.**
- Set: one paragraph set for both slopes, the R set.
- **β_w:** the within-paragraph slope per line step, given len and 1/len, with paragraph fixed effects.
- **β_b:** the slope of paragraph means against their mean folio line index, given mean len, mean 1/len and
  (nbody − 1)/2, with folio fixed effects. The coefficient of (nbody − 1)/2 is reported: it separates start-anchored
  from centre-anchored resets.
- 2,000 bootstrap resamples of folios.
- Also computed with the last body line dropped (R_nolast); `len` uses this version only.
- Point estimates are reported per section.
- **Labels:**
  - BETWEEN-PARAGRAPH SLOPE BELOW WITHIN (RESET OR PARTIAL): β_w's CI excludes 0, the difference's CI excludes 0,
    and β_b's CI includes 0 or β_b has the opposite sign.
  - CONTINUOUS ACROSS PARAGRAPHS: β_w's and β_b's CIs exclude 0, with the same sign, and the difference's CI lies
    within ±½|β_w|.
  - UNRESOLVED: otherwise.

**What P and F do and do not separate.** P and F use disjoint randomisations: P changes only with line order inside
paragraphs, F only with the order of paragraphs in the folio. Under the joint null their p values are therefore
independent. Under alternatives they are not separate:
- a drift running continuously through the folio raises both;
- a drift anchored at each paragraph's start shifts paragraph means with paragraph size, which F can detect if size
  changes with folio position.

P and F detect; attribution comes only from R. F has about half P's resolution (mde80 about 0.20 against 0.10): F
WITHIN is not evidence of no folio-level effect.

## Calibration before the lock (on surrogates: real lines with line order and paragraph order shuffled)
- **Plant worlds** (100 draws each, R = 1,000, B = 200):
  - null;
  - continuous: β × folio line index;
  - start-anchored: β × body index from 0;
  - centre-anchored: β × (body index − (nb − 1)/2).

  β is chosen per feature so that P's mean is −0.10. The confusion matrix of R labels (and of R_nolast for `len`) is
  recorded.
- **Attribution rule (locked):** a label is issued only if it occurs in ≤ 10% of draws of every competing world.
  Otherwise the result reads "DRIFT DETECTED, ATTRIBUTION UNRESOLVED". The competing worlds are null and continuous
  for the reset label, and null, start and centre for the continuous label.
- **K_ATT:** the mean PI/P ratio under the start-anchored plant, used by the interior qualifier.
- **Length-only control** (200 draws, R = 1,000):
  - each body line keeps its length, and its shares are replaced by those of a random B body line of the same length
    (lengths ≥ 16 merged);
  - a feature passes if the mean z of P, PI and F lies within ±0.5 and their rejection rate at p ≤ 0.05 is ≤ 0.10;
  - a feature that fails may not be reported as "beyond length".

## Calibration result (run before the lock; `results/calib/calib799.json`, 3,892 s)
- **β per line step** (P mean −0.10): term −0.0055, qo −0.0043, chsh −0.0048, len −0.074.
- **Detection rate** (P or F EXCEEDS under both nulls, R = 1,000):

| World | term | qo | chsh | len |
|---|---|---|---|---|
| null | 0.02 | 0.01 | 0.01 | 0.03 |
| continuous | 1.00 | 1.00 | 1.00 | 1.00 |
| start-anchored | 0.72 | 0.59 | 0.74 | 0.58 |
| centre-anchored | 0.69 | 0.63 | 0.74 | 0.66 |

  Mean F under the continuous plant is about −0.46, and near 0 under both reset plants.
- **Confusion of R labels** (R; R_nolast for len):
  - **Reset label:** issued in 86–97% of start-anchored and centre-anchored draws, and in 3–9% of null draws. It
    never appears in the continuous world.
  - **Continuous label:** issued in only 4–32% of continuous-world draws, never in the null or reset worlds.
- **Both labels are issuable for every feature** under the ≤ 10% rule (the largest false rate is 9%: the reset label
  in the null world for len under R; R_nolast, which len uses, gives 7%).
- **The continuous label has low power.** A real continuous drift will usually read UNRESOLVED, so UNRESOLVED is not
  evidence against continuity.
- **K_ATT** (PI/P under the start plant): term 0.92, qo 0.88, chsh 0.94, len 0.96.
- **Length-only control:** passes for term, qo and chsh. Mean z of P, PI and F lies within ±0.27, and the rejection
  rate at p ≤ 0.05 within 0.035–0.075.

## Verdicts (per feature; family 4 features × {P, F} = 8 tests, bar α = 0.05/8 = 0.00625)
- **Test labels:**
  - EXCEEDS: p ≤ α under both EXCH and REV;
  - WITHIN: EXCH p > 0.05;
  - MARGINAL: otherwise.
- **Detection:**
  - DRIFT DETECTED: P or F EXCEEDS. For `len`, PI replaces P (the paragraph ends mid-line, so the last body line is
    short) and F_nolast replaces F.
  - NO DRIFT DETECTED: both WITHIN, marked "below power" if P's mde80 exceeds the reference.
  - UNRESOLVED: otherwise.
- **Attribution (only when detected):** R's label (R_nolast for `len`), if issuable by the calibration; otherwise
  ATTRIBUTION UNRESOLVED.
- **Qualifiers (share features, when P EXCEEDS):**
  - **Interior:**
    - SURVIVES WITHOUT FIRST AND LAST BODY LINES: PI EXCEEDS with the same sign.
    - CARRIED BY FIRST/LAST BODY LINES: PI WITHIN and PI's mde80 ≤ K_ATT·|P|.
    - INTERIOR UNRESOLVED: otherwise.
    - PI's bar is α.
  - **Line edge:**
    - SURVIVES LINE-EDGE TRIM: P_trim EXCEEDS with the same sign.
    - CARRIED BY LINE-EDGE TOKENS: P_trim WITHIN and its mde80 ≤ |P|.
    - LINE-EDGE UNRESOLVED: otherwise.
  - **Length:** LENGTH CONTROL NOT CERTIFIED if the length-only control fails.
- **References for "below power"** (P scale; today's parser):
  - term 0.08 (C2111);
  - qo 0.16 (PHASE_798 arm B);
  - chsh 0.10 (C965);
  - len 0.107 on PI (C2111 without the last body line).

  P is underpowered for term and chsh (mde80 about 0.10–0.11).
- **Parser:** today's parser decides. If the registered arm lands on the other side of EXCEEDS/WITHIN for a feature,
  the feature is labelled PARSER-DEPENDENT. A WITHIN for term under today's parser is not a non-replication of C2111,
  which was decided on the registered parser.

## Blindness
- **Not blind:**
  - P and PI for term: C2111 gave −0.122 under the registered parser, interior lines included, and −0.081 (p 0.013)
    under today's.
  - P for qo: PHASE_798 arm B, C963 script 08, partial ρ −0.159, with a different feature set and parser.
  - P for chsh: C965, +0.10 in C2111.
  - P for len: −0.335 on Mode B lines in C2111, and −0.107 without the last body line, which also informs PI for len.
  - F direction for term, qo and len: C2111's C676 leg (qo −0.086 and bare +0.092 against folio position), C932 at
    folio level (terminal share and tokens per line fall by folio quintile), and C1782/C1783 (body line length falls
    across paragraph ordinals). These used line-level folio positions, not paragraph blocks.
- **Partly informed:** F for chsh, through C1206 (h-kernel share by folio quintile, a different variable).
- **Known before the lock:** every mde80, since the dry-run nulls equal the real ones.
- **Blind:** PI for qo and chsh; R; the length-only, reversal, trimmed and plant arms; the registered arm for qo,
  chsh and len.

## Claims the write-up may not make
- Not "the paragraph is a composed unit". At most: "a property tied to paragraph boundaries".
- No reset or continuity claim from the P and F labels.
- No "beyond length" unless the length-only control passes.
- qo falling and chsh rising are not two independent findings.
- Today's-parser term is not C1231's terminal share.
- P-qo bears on C963 (Tier 2) only as a different statistic. Any change to C963 needs its own re-test.
- "Through the body" may not be used if the result is CARRIED BY FIRST/LAST BODY LINES or CARRIED BY LINE-EDGE
  TOKENS.
- Nothing about meaning. A drift is equally what topic-driven writing, a scribal habit (abbreviating more, fitting the
  page) or a structured generator could produce.

## Limits
- Shares are taken on lines of about 9 tokens.
- Folio position uses line indices and ignores drawings and layout.
- Paragraph starts come from par_initial marks.
- The plant worlds are linear and additive.
- P and F sample different section mixes (see the sets table).

## Revision record
- v1: P, F, R and PI with one null each; attribution from P and F labels.
- v2: lean-expert audit, 14 required edits:
  1. the leak sentence corrected;
  2. detection separated from attribution, with plant calibration;
  3. R fixed: one set, nbody covariate, R_nolast, per section, corrected label code;
  4. length-only calibration and len + 1/len control;
  5. reversal nulls;
  6. line-edge-trimmed arm;
  7. len decided on PI and F_nolast;
  8. interior qualifier with K_ATT and a stated bar;
  9. references corrected;
  10. blindness text;
  11. structure counts;
  12. F sensitivities and renaming;
  13. parser rule;
  14. claims list.

  Optional items adopted: per-test seeds (SeedSequence.spawn).

## Files
- `scripts/drift799.py`.
- `results/check799_{current,registered}.json`, `results/compare799.json`.
- `results/dryrun/dry799_summary.json`.
- `results/calib/calib799.json`.
- `results/locked/phase799_{current,registered}.json`.
