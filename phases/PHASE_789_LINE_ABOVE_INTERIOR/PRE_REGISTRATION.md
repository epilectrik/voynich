# PHASE_789 — Pre-registration (v2, locked; after the lean-expert design audit)

**Questions.**
- **Arm V.** PHASE_786 to 788 found that a line's first glyph is chosen against the first glyph of the line above.
  In the middle of a line, is the word that sits overhead in the line above more or less often like the word below
  it than the rest of that line is?
- **Arm X.** Is the line-start avoidance made with words that are ordinary as they stand, or by a glyph put in
  front of a word? PHASE_787's prefixed-start test could only bound this at a fifth of the lines; the avoidance
  itself alters about 8% of the lines in A and 5% in B.

**Data.** ZL paragraph text (confirmatory), H track (descriptive), Currier A and B separately. Paragraphs with three
or more lines after their first line; the first line is dropped (as in PHASE_786 to 788). Units are EVA units
(`ch`, `sh`, benched gallows one unit each). A word with an unreadable glyph is never equal to anything.

## Arm V — the word overhead

- **Usable words:** word 2 of a line up to the word before the last one that precedes the line's first drawing
  break (`<->`), or the line end if there is none. Nothing after a drawing break is used: the offsets there are not
  known. (ZL: 342 of 1,271 A lines and 146 of 1,668 B lines have a break. The H track carries no break marks and
  is used whole.)
- **Overhead:** each word starts at an offset (the units of the words before it, plus one per space). The word
  overhead of a lower-line word is the upper-line word whose span (the word and the space after it) holds the lower
  word's start. A lower usable word enters when its overhead word is usable. This is a proxy for the word
  physically above: glyph widths and indents are not in the transcription.
- **Elsewhere:** the upper line's usable words two or more places from the overhead word.
- **Three relations** between a lower word and an upper word: **G** same first unit; **W** the same word; **U** the
  same word beneath the first unit, with a different first unit.
- **Statistic,** for each relation: for every pair of lines, O = matches overhead and
  E = (overhead pairs) × (matches overhead + matches elsewhere) / (pairs overhead + pairs elsewhere); the statistic
  is log((ΣO + 0.5) / (ΣE + 0.5)) over the adjacent line pairs. It compares the overhead word with the rest of the
  same upper line, pair by pair.
- **Null:** line order shuffled inside each paragraph, 10,000 times; two-sided p from the distance to the shuffle
  mean. α = 0.01 / 3 for each relation, each language.
- **Verdict:** `THE WORD OVERHEAD HAS THE SAME (relation) MORE / LESS OFTEN THAN THE REST OF THE LINE ABOVE`, or
  `NOTHING SPECIFIC TO THE WORD OVERHEAD DETECTED`.
- **Descriptive:** the pooled overhead and elsewhere rates against the shuffle (the elsewhere figure gauges how
  alike adjacent lines are in general); counts by displacement from the overhead word (−3 to +3 words); the
  word-count correlation of adjacent lines; the same statistic on four controls (Aberdeen Bestiary, Brunschwig 1500,
  human gibberish, Codex Seraphinianus), loaded as in PHASE_786.

**What a verdict can carry (fixed before the run).**
- The statistic is unmoved by differences in likeness between line pairs: line orders drawn to put like lines
  together fire 0 times in 600, with adjacent lines sharing words elsewhere at up to 1.7 times the shuffle rate.
- **MORE OFTEN** says adjacent lines are alike word for word in place. It is not separated from an order of
  near-duplicate lines aligned in place, which is the same observation; it does not say the writer copied.
- **LESS OFTEN** is not separated from one printed prose text: Brunschwig 1500 gives the same word overhead at
  about 0.73 of the shuffle rate (audit: z about −5 in G and W under this statistic; the locked run reports the
  figure). The manuscript-prose control (Aberdeen), the gibberish samples and Seraphinianus show nothing. It does
  not by itself say the writer looked up.
- **NOTHING DETECTED** is the informative outcome for the question asked, within the bounds below and only for
  effects specific to the word overhead. A likeness or unlikeness to the line above that does not depend on place
  moves overhead and elsewhere alike and is not tested here.

## Arm X — ordinary words or a glyph put in front

- **Interior vocabulary V:** counts of the words that are neither first nor last in their line, over every
  paragraph line of the language.
- **Class of a line's first word.** `plain`: V has the word twice or more. `dressed`: V does not (once or never),
  but has the word without its first unit twice or more. `other`: neither.
- **X2.** Adjacent pairs with the same first unit, counted by the class of the lower line, against shuffles of
  line order (one-sided low, α = 0.01 for each of plain and dressed, so 0.02 per language); ratio with a
  paragraph-bootstrap 95% interval from the exact expectation Σ (c − 1)/n over the class's lines; and the log
  ratio of dressed against plain, stratified by the lower line's first unit (Mantel–Haenszel form), with its 95%
  bootstrap interval.
  Verdicts: `HOLDS AMONG ORDINARY WORDS` (plain fires) with `STRONGER / WEAKER AMONG DRESSED STARTS` if the
  stratified interval excludes 0, else `NOT SEPARATED`; `DETECTED ONLY AMONG DRESSED STARTS`; `IN NEITHER CLASS`.
- **X3.** Adjacent pairs in which the lower first word is dressed and its second unit is the first unit of the line
  above (a glyph in front of a word that would have started like the line above). Null: line orders drawn uniformly
  among the orders that have the paragraph's own number of same-start pairs (full enumeration up to 8 lines; above
  that, 5,000 independent swap chains of 20 proposed swaps per line, a swap kept only if the count is unchanged).
  One-sided high, α = 0.01. Excess in lines, and as a share of the deficit.
  Verdict: `A GLYPH PUT IN FRONT WHERE THE STARTS WOULD AGREE: DETECTED / NOT DETECTED`.
  The plain shuffle is not used for X3: an avoidance by itself raises the nested count against it in A (audit:
  excess about +3 lines, 8 false detections in 180).
- **Descriptive:** class shares of first words, and of middle words (each judged against V without itself,
  reweighted to the first words' first units); the nested count without the class restriction; both nested counts
  against the plain shuffle.

**What a verdict can carry.**
- **X2 in A is decided before the run.** The exact expectations do not depend on line order (plain 78.4,
  dressed 37.9, other 28.3), and PHASE_786 counted 58 same-start pairs in all, so the plain count is at most 58:
  `HOLDS AMONG ORDINARY WORDS` is forced in A. Only its qualifier, and X3, are open there. In B everything is open.
- A glyph put in front only where the starts would agree lowers the plain ratio as well (the plain lines left are
  the ones that did not agree; calibration: plain fires 40 of 40 at the strongest clash cell). So `HOLDS AMONG
  ORDINARY WORDS` excludes only a dressing applied whether or not the starts agree; the clash form is X3's.
- `q` cannot be tested as an added glyph: nearly every `qo` word is a word without its `q`, and `qo` words are
  ordinary interior words. The same holds for any glyph whose removal leaves an ordinary word and whose result is
  itself ordinary. X3 sees only dressings that make a form the interior does not use.

## Calibration (seed 7892, v2 code, run in full after the audit edits; the true line order is never evaluated)
Every cell starts from the manuscript's lines in random order inside each paragraph. 1,000 shuffles, 300
count-matched orders and 500 bootstrap resamples per replicate. Figures are detections at the registered α.

| Cell | A | B |
|---|---|---|
| null: V, any relation | 2 of 200 | 1 of 200 |
| null: X2 plain / dressed; X3 | 3, 0, 0 of 200 | 0, 2, 2 of 200 |
| drift 0.5, 1, 3 (elsewhere W at 1.16, 1.34, 1.66 / 1.12, 1.24, 1.58 of shuffle): V any | 0, 0, 0 of 100 | 0, 0, 0 of 100 |
| copy the word overhead on 1%, 2%, 5% of usable words: W | 5, 29, 40 of 40 | 36, 40, 40 of 40 |
| the overhead word with another first glyph, 1%, 2%, 5%: U | 7, 32, 40 of 40 | 40, 40, 40 of 40 |
| a word with the overhead first glyph, 2%, 5%, 10%: G | 7, 35, 40 of 40 | 23, 40, 40 of 40 |
| avoid an agreeing first glyph, a quarter / half of the agreeing pairs: G | 38, 40 of 40 | 40, 40 of 40 |
| choice (whole lines ordered to avoid; ratio 0.50, 0.34, 0.22 / 0.54, 0.39, 0.27): X2 plain | 100, 100, 100 of 100 | 100, 100, 100 of 100 |
| choice: X2 dressed | 93, 100, 100 of 100 | 89, 100, 100 of 100 |
| choice: X3 | 0, 0, 0 of 100 | 1, 0, 0 of 100 |
| choice: stratified interval excludes 0 (below, above) | (2,1), (7,1), (5,2) of 100 | (3,4), (2,3), (3,6) of 100 |
| clash q 0.1: words dressed 14 / 21, deficit made 7 / 12: X3 | 5 of 40 | 18 of 40 |
| clash q 0.2: dressed 28 / 42, deficit 19 / 24: X3 | 13 of 40 | 39 of 40 |
| clash q 0.35: dressed 51 / 72, deficit 38 / 48: X3 | 34 of 40 | 40 of 40 |
| clash q 0.6: dressed 86 / 125, deficit 63 / 85: X3 | 40 of 40 | 40 of 40 |
| clash: X3 excess per word dressed; per line of deficit | 0.32; 0.45 | 0.43; 0.67 |
| redress a quarter, half, all of the dressed starts: X2 plain | 0, 0, 0 of 40 | 0, 0, 0 of 40 |
| redress: X2 dressed | 7, 30, 40 of 40 | 7, 28, 40 of 40 |
| redress: stratified interval below 0 | 9, 30, 40 of 40 | 10, 31, 40 of 40 |

One criterion throughout: a size is bounded when it is caught 36 times in 40 or more.
- **V bounds, A:** the overhead word copied on 5% of usable words; the overhead word with another first glyph on
  5%; the overhead first glyph on 10%; avoidance of a quarter of the agreeing pairs. (2% copies: 29 of 40.)
- **V bounds, B:** copies on 1%; another first glyph on 1%; the overhead first glyph on 5%; avoidance of a quarter.
- **X3 bound, A:** 86 words dressed, making 63 lines of deficit, which is 71% of A's deficit of 89 lines. At 51
  words and 38 lines (43%) it is caught 34 times in 40, just under the criterion.
- **X3 bound, B:** 42 words dressed, making 24 lines of deficit, about a third of B's deficit of 75.
- **X3's excess understates:** about a third (A) or 0.43 (B) of the words dressed, because a glyph in front of a
  word that is not itself ordinary is not classed as dressed.
- **Stratified interval:** under choice alone it excludes 0 in 3 to 9 of 100 (nominal 5).

## Blinding record
- **Seen:** the start-to-start table and its direction (exploration after PHASE_788); PHASE_786's ratios at the
  first unit of words 2 and 3 (0.96 to 1.10) and its count of same-start pairs (which fixes X2's plain verdict in
  A, above); PHASE_787's third-word guard (B z −0.15) and its nested count under the exchange null (A 273 against
  265.3, B 127 against 127.6); C731 (adjacent lines of A share PP MIDDLEs at 1.10 times); C1417 (articulated starts
  0.16 of line starts against 0.03 mid-line); the class shares of first and middle words (order-free: A
  0.59 / 0.23 / 0.18 against 0.73 / 0.09 / 0.17; B 0.67 / 0.20 / 0.13 against 0.79 / 0.10 / 0.11); the four
  controls in their true order, under the v1 and v2 statistics.
- **Not seen:** any arm V statistic on the manuscript's true line order; X2 by class beyond the bound above; X3.

## Design audit (lean-expert, before lock): LOCKABLE AFTER EDITS; all ten applied
The audit verified against brute force: the pair matrices, the shuffle indexing, the X counts, the exact
expectation, the bootstrap, the verdict branches and the smoke path (`scripts/audit/`).
1. **V statistic replaced.** The pooled log ratio fired under drift (81 of 100 in A) because it mixed line pairs
   with different shares of overhead pairs. The within-pair contrast above does not (0 of 600).
2. **"Unmoved by likeness"** restated as what the calibration shows.
3. **Verdict labels** made descriptive; the NOT DETECTED statement confined to effects specific to the overhead word.
4. **The Brunschwig statement** confined to one printed text; the other controls named.
5. **Drawing breaks:** words after a line's first break are no longer placed (28% of A lines had one).
6. **X3's null replaced** by orders that keep the paragraph's number of same-start pairs (the plain shuffle is
   biased by the avoidance itself in A). Sampler checked against enumeration.
7. **X3 bounds** restated in words dressed and in lines of deficit, on one criterion.
8. **X2's forced verdict in A** recorded.
9. **Dressed against plain** stratified by first unit.
10. **Lock check** now fails on a path missing from the tag; the control loaders are in the lock list; the
    calibration was re-run in full on the final code.

## Run
`run789.py`: seed 7891, stages `default_rng([7891, stage])`; refuses unless the locked files equal the tag
`phase789-lock`, every locked path is in the tag, and no run log exists; `--smoke` runs every stage on a random
line order. One run.

These are statements about how lines are arranged. None says what the text means.
