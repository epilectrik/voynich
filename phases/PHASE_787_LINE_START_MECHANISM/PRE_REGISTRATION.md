# PHASE_787 — What trace does the line-start avoidance leave?

**Status: v3, LOCKED at the git tag `phase787-lock`.** After the lean-expert design audit (LOCKABLE AFTER EDITS; nine
required edits), a confirmation pass (LOCKABLE AFTER EDITS; six required edits) and a full re-calibration after each.
All edits applied; both lists are at the end.**

## Question
PHASE_786 found that consecutive lines of a paragraph begin with the same glyph far less often than chance (ratio
0.39 in Currier A, 0.65 in B), that the rest of the line carries no trace of the start, and that no text or generator
tested shows it. This phase looks for the trace that different ways of producing the avoidance would leave.

| Candidate | Trace it would leave | Test |
|---|---|---|
| **A break moved one word early** (or the first two words exchanged) | the avoided start sits second in the lower line | Q2, confirmatory |
| **A break moved two words early** | the avoided start sits third in the lower line | Q3, reported as a channel |
| **A word squeezed onto the line above** | the avoided start sits last in the upper line | Q1, descriptive only |
| **A glyph prefixed to a word that begins like the line above** | the second glyph of one first word equals the neighbour's first glyph | nesting, confirmatory (partly unblinded) |
| **Like words with their first glyph changed** | neighbouring first words are more alike underneath the first glyph | K above its null |
| **Different first words** | neighbouring first words are less alike underneath too | K below its null |

A K at its null does not distinguish the last two rows from "the first glyph alone differs".

## Blinding record
- **Seen:** everything in PHASE_786, including the exploratory counts in its pre-registration. Those bearing on this
  phase: the second unit of the first word shows a weak deficit in A (ratio 0.88); the line-above → line-below table
  (A: `o`→`q` 1.9, `q`→`ch` 2.2); the nesting count "second unit of the lower first word equals the upper start",
  split by word type and against line-order shuffles (A, ordinary first words: 0.149 against 0.106, z +5.6; B +1.8).
  The nesting test here uses a different null, but its direction is known in A: **partly unblinded**.
- **Not seen:** Q1, Q2, Q3 and K on any real data; nesting under the exchange null.
- The calibration computes none of these on the real text: the exchange cells redraw every first word at random
  given its start glyph, and the break cells move every line break before an avoidance is made.
- The audit computed the within-line table P(glyph of word k | glyph of word 1) and R on the real text, and nothing
  else.

## Data
As PHASE_786 (`ls786.py` loaders, locked there): ZL paragraph text, confirmatory; the H track, descriptive; Currier A
and B separately; the paragraph's first line dropped; paragraphs with three or more remaining lines; glyph units with
`ch`, `sh` and the benched gallows as one unit; a word beginning with a rare or unreadable glyph has no label.

## Break placement
All counts are sums over paragraphs, and their expectation under shuffles of line order inside a paragraph is exact:
(1/n) × the sum over ordered pairs of different lines.
- **R:** adjacent pairs with the same start. Deficit = expected − observed.
- **Q2:** adjacent pairs in which the *second* word of the lower line begins with the upper line's start glyph.
  **Q3:** the same for the third word.
- **Correction.** The avoidance alone moves Q2 and Q3 a little, because a line's second and third words depend on
  its first (C549, C1212, C2082). The induced amount is computed with the indicator replaced by
  P(word k begins with the upper start | the lower line's own start), estimated without the paragraph, and
  subtracted. Corrected excess = (observed − expected) − induced.
- **Share** = corrected Q2 excess / deficit, with a 95% interval from resampling paragraphs 2,000 times. The share is
  not a fraction: a break moved early also lowers the expected count. It is converted to **f**, the fraction of the
  avoidance made by early breaks, through the calibration below.
- **Verdict, per language, ZL:**
  - deficit ≤ 0: **NO DEFICIT**.
  - lower bound ≥ the calibrated share at f = 0.5: **EARLY BREAK ACCOUNTS FOR MORE THAN HALF OF THE DEFICIT**.
  - lower bound > the bar: **EARLY BREAK ACCOUNTS FOR PART OF THE DEFICIT**, with f read from the calibration. The
    bar is the largest of 0 and the two calibrated mean shares with no early breaks at all (avoidance made by
    exchanging lines; avoidance made by replacing the first word).
  - otherwise: **EARLY BREAK: NOT DETECTED**, with the upper bound converted to f.
  - f is relative to the calibration's alternatives (line exchange and word replacement), not an absolute fraction.
- **Q1 (descriptive).** For lines of five words or more: (last word begins like the line's own start − like a
  neighbouring line's start) − (the same for interior words, words 3 to n−1), summed over lines, for lines with a
  line below them and, separately, for paragraph-last lines, which cannot have taken a squeezed word. The audit showed
  that a difference of two percentage points between how line-final and interior words echo their own line's start
  moves this by 10 to 35 lines with no squeezing, and no calibration cell can supply line-final forms. Q1 therefore
  carries no verdict, and nothing is concluded about squeezing by elimination.

## The exchange tests: K and nesting
- **Null for both:** every line keeps its first glyph, and the first words are exchanged among the lines of the
  paragraph that share that glyph; 5,000 times. This is exact for "given its first glyph, a line's first word is
  unrelated to its neighbours' first words", and it holds the avoidance and the whole sequence of starts fixed. First
  words of one unit are left out.
- **Kin of two words:** similarity (1 − edit distance / longer length, on glyph units) allowing one leading unit to
  be ignored on either word or both: the largest of rest-against-rest, whole-against-rest and rest-against-whole.
  `okeedy` and `qokeedy` have kin 1, as do `dchedy` and `ychedy`.
- **K:** mean kin of first words one line apart minus mean kin two lines apart. Two-sided, α = 0.01, ZL, A and B
  separately. The subtraction shrinks any gradient of likeness with distance; it does not remove one.
- **Guard for K:** the same test on the *third* word of each line, exchanged among lines sharing the third word's
  first glyph. If K is significant and the third-word test is significant at 0.05 in the same direction, adjacent
  lines are alike (or unlike) in general and the first word is not special.
- **K verdict:** p ≥ 0.01: **NO LIKENESS (bounded: a tenth of the lines) OR UNLIKENESS (not bounded) BENEATH THE
  FIRST GLYPH DETECTED**. p < 0.01:
  **ALIKE UNDERNEATH THE FIRST GLYPH** or **UNLIKE UNDERNEATH THE FIRST GLYPH**, or, if the guard fires,
  **… NOT SEPARATED FROM ADJACENT-LINE LIKENESS**.
- **Nesting:** adjacent pairs in which the second unit of one first word equals the first unit of the other, counted
  in both directions. One-sided (high), α = 0.01, ZL, A and B separately. **PREFIXED START (partly unblinded)** or
  **PREFIXED START: NOT DETECTED**.

## How the results will be read
Per language. Each row states a trace, not what the writer did.

| Result | Reading |
|---|---|
| early break accounts for more than half | for more than half of the avoidance, the avoided start sits one word away, as a break moved by one word, or an exchange of the first two words, would leave |
| early break accounts for part | the same for about the fraction f (relative to the calibration's alternatives); the rest is not explained by it |
| early break not detected | at most about the stated f of the avoidance leaves that trace |
| prefixed start | a first word has, after its first glyph, the first glyph of the neighbouring line more often than first words with the same first glyph elsewhere in the paragraph: the form "glyph + a word beginning like the neighbour" |
| alike underneath | neighbouring first words are more alike beneath their first glyph than first words with the same starts elsewhere in the paragraph |
| unlike underneath | they are less alike beneath it too |
| K at null | likeness on a tenth of the lines or more is excluded; unlikeness is not bounded; not a finding that only the first glyph differs |

None of these says what the text means, and none names an external referent. Confirmatory tests: Q2 by interval, and
K and nesting at 0.01 each, in two languages.

## Calibration (seed 7872; `scripts/cal787.py`, `results/cal787.json`, `results/cal787_log.txt`)
**Break cells** (30 replicates each; the avoidance is made on text whose breaks were first moved, with the ratio
tuned to the manuscript's; the estimator is the locked run's):

| Language | Avoidance made by | f achieved | Ratio of same-start pairs | Q2 share, mean (sd) | Q3 share, mean (sd) |
|---|---|---|---|---|---|
| A | replacing the first word only | 0.00 | 0.41 | +0.08 (0.09) | +0.28 (0.13) |
| A | exchanging lines only | 0.00 | 0.41 | +0.06 (0.09) | +0.10 (0.08) |
| A | early breaks, f asked 0.25 | 0.27 | 0.38 | +0.24 (0.09) | +0.08 (0.07) |
| A | early breaks, f asked 0.5 | 0.54 | 0.42 | +0.46 (0.11) | +0.16 (0.14) |
| A | early breaks only | 1.00 | 0.40 | +0.94 (0.14) | +0.18 (0.12) |
| B | replacing the first word only | 0.00 | 0.65 | +0.05 (0.19) | -0.06 (0.15) |
| B | exchanging lines only | 0.00 | 0.69 | -0.00 (0.14) | -0.04 (0.13) |
| B | early breaks, f asked 0.25 | 0.29 | 0.70 | +0.25 (0.20) | -0.08 (0.14) |
| B | early breaks, f asked 0.5 | 0.54 | 0.63 | +0.53 (0.17) | -0.07 (0.15) |
| B | early breaks only | 1.00 | 0.65 | +1.19 (0.25) | -0.09 (0.14) |

- **Bar for "accounts for part":** 0.08 (A) and 0.05 (B), the larger of the two no-early-break means and 0.
- **Share at f = 0.5**, used by "more than half": 0.46 (A) and 0.53 (B).
- With no avoidance at all (breaks moved, nothing made) the corrected Q2 excess is -0.8 ± 8.5 lines (A) and -1.5 ± 6.5 (B).
- The audit checked that the interval from resampling paragraphs is about 2.1 times the spread across replicates, as a 95% interval should be.
- Q3 in Currier A carries a baseline of about +0.1 in these cells (+13.9 lines with nothing made), an effect of the moved breaks; Q3 is reported, not judged.

**Exchange cells** (first words redrawn at random given the start glyph; detections at p < 0.01):

| Cell | Language | K above | K below | Nesting |
|---|---|---|---|---|
| null | A | 0 of 200 | 2 of 200 | 2 of 200 |
| null | B | 1 of 200 | 2 of 200 | 0 of 200 |
| alike: the lower first word becomes its own first glyph plus the rest of the upper one, with probability 0.05 | A | 17 of 40 | 0 of 40 | 1 of 40 |
| alike: the lower first word becomes its own first glyph plus the rest of the upper one, with probability 0.1 | A | 37 of 40 | 0 of 40 | 0 of 40 |
| alike: the lower first word becomes its own first glyph plus the rest of the upper one, with probability 0.2 | A | 40 of 40 | 0 of 40 | 0 of 40 |
| alike: the lower first word becomes its own first glyph plus the rest of the upper one, with probability 0.05 | B | 13 of 40 | 0 of 40 | 0 of 40 |
| alike: the lower first word becomes its own first glyph plus the rest of the upper one, with probability 0.1 | B | 40 of 40 | 0 of 40 | 1 of 40 |
| alike: the lower first word becomes its own first glyph plus the rest of the upper one, with probability 0.2 | B | 40 of 40 | 0 of 40 | 0 of 40 |
| unlike: the lower first word becomes the least kin of eight words with its first glyph, with probability 0.1 | A | 0 of 40 | 4 of 40 | 0 of 40 |
| unlike: the lower first word becomes the least kin of eight words with its first glyph, with probability 0.2 | A | 0 of 40 | 15 of 40 | 0 of 40 |
| unlike: the lower first word becomes the least kin of eight words with its first glyph, with probability 0.4 | A | 0 of 40 | 29 of 40 | 0 of 40 |
| unlike: the lower first word becomes the least kin of eight words with its first glyph, with probability 0.1 | B | 0 of 40 | 2 of 40 | 0 of 40 |
| unlike: the lower first word becomes the least kin of eight words with its first glyph, with probability 0.2 | B | 0 of 40 | 15 of 40 | 0 of 40 |
| unlike: the lower first word becomes the least kin of eight words with its first glyph, with probability 0.4 | B | 0 of 40 | 27 of 40 | 0 of 40 |
| prefixed: the lower first word becomes a word whose second glyph is the upper start, with probability 0.05 | A | 0 of 40 | 0 of 40 | 7 of 40 |
| prefixed: the lower first word becomes a word whose second glyph is the upper start, with probability 0.1 | A | 0 of 40 | 0 of 40 | 23 of 40 |
| prefixed: the lower first word becomes a word whose second glyph is the upper start, with probability 0.2 | A | 1 of 40 | 0 of 40 | 39 of 40 |
| prefixed: the lower first word becomes a word whose second glyph is the upper start, with probability 0.05 | B | 0 of 40 | 0 of 40 | 3 of 40 |
| prefixed: the lower first word becomes a word whose second glyph is the upper start, with probability 0.1 | B | 0 of 40 | 0 of 40 | 21 of 40 |
| prefixed: the lower first word becomes a word whose second glyph is the upper start, with probability 0.2 | B | 0 of 40 | 0 of 40 | 40 of 40 |

- Null bar: at most 6 of 200 for each test.
- **Bounds (36 of 40 or more), A / B:** alike 0.1 / 0.1; prefixed start 0.2 / 0.2; unlike None / None (None = not bounded on this ladder).
  Where unlike is not bounded, a K at its null says little against "different first words".

## Procedure
1. Scripts and smoke run on a synthetic corpus. Done.
2. Lean-expert design audit; edits; full re-calibration. Done.
3. Confirmation pass by the lean-expert on this version.
4. Lock at the git tag `phase787-lock`; one run (`run787.py`, seed 7871).
5. Phase record. Bookkeeping only if asked.

## Audit record
Lean-expert design audit of v1, 2026-11-28: LOCKABLE AFTER EDITS. Scratch scripts in `scripts/audit/audit_*.py`.
1. **Q2 is biased by the avoidance itself** (about ±0.06 of the deficit), and Q3 is not a reference for it. The
   induced amount is now subtracted from both, and Q3 is reported as the two-word channel.
2. **The share is not a fraction** (a full early-break process gives 1.0 to 1.4). It is now calibrated against f, with
   the rest of the avoidance made by exchanging lines and the ratio tuned to the manuscript's.
3. **Verdicts on point estimates.** Now on interval bounds from resampling paragraphs; all counts are additive by
   paragraph with exact expectations; a non-positive deficit has its own label.
4. **Q1 has no baseline for line-final words.** Now descriptive, also reported on paragraph-last lines; no reading by
   elimination.
5. **Q1 population** now matches R and Q2 (paragraphs of three kept lines or more).
6. **K needed a reference for general likeness of adjacent lines.** Third-word guard added; the wording about the
   lag-2 subtraction corrected.
7. **A prefixed glyph was invisible to the design.** Nesting test added under the exchange null, with a plant.
8. **Interpretation table** rewritten as traces; "continuous stream" removed (an exchange of the first two words
   leaves the same Q2 trace); the part-accounts row added; a null K no longer assigned a reading.
9. **Blinding record** extended with the PHASE_786 facts that bear on K and nesting.
- Optional items adopted: the alike plant is skipped when the two starts are equal; the unlike plant compares with
  the original upper word; a failure on ZL is logged before it stops the run. Not adopted: the last-glyph to
  first-glyph coupling across the break (PHASE_786 D3 covers the line-end route).

Confirmation pass on v2, 2026-11-28: LOCKABLE AFTER EDITS (`scripts/audit/audit_v2.py`, `audit_verdicts.py`). It
verified the exact expectations against brute-force shuffles, the direction of the conditional, the nesting indexing,
the calibration of the bootstrap interval, and every branch of the verdict block.
1. **The bar for "accounts for part" was 0**, which fires about 7% of the time in A with no early breaks. The bar is
   now the larger of 0 and the calibrated no-early-break means.
2. **The no-early-break cell exchanged lines only.** A second cell, in which the avoidance is made by replacing the
   lower line's first word and keeping the rest of the line, was added and enters the bar.
3. **"Accounts for the deficit" overclaimed**; it is now "accounts for more than half of the deficit", and f is stated
   as relative to the calibration's alternatives.
4. **The K null label** now says which direction is bounded.
5. **The prefixed-start reading** now states its comparison.
6. **Verdict branches** are a function, and the smoke run asserts every branch on constructed results.
- Optional items adopted: no induced term where the lower line lacks the word; the number of resamples without a
  deficit is reported.
