# PHASE_792 — Is Currier A's word-junction coupling carried by a few frequent word pairs?

**Pre-registration v3 (after the design audit and one calibration revision; revision record at the end).** Follows PHASE_791 (locked, run, not yet registered), whose
"Not done" list names this question.

## Question
PHASE_791 found that inside Currier A lines the last glyph unit of a word predicts the first unit of the next beyond
position and line composition (J excess +0.085 bits against band permutations). That statistic counts junctions, so
it cannot tell these apart:

1. a few ordered word pairs that recur (the excess would sit in the repeats of those pairs);
2. the frequent words only (the excess would sit in junctions that involve the handful of very common words);
3. habits of single word types (each word with its own preferred followers, not shared by words that end alike);
4. a dependence that holds across the vocabulary and is shared by different words with the same edge units.

Readings 1 to 3 are what "a by-product of preferred word pairs" would mean; reading 4 is what "a rule on glyph
units" would mean. Nothing here addresses which word adapts to which, or meaning.

## Material
The same as PHASE_791: ZL transcription, Currier A paragraph text, words before a line's first drawing break,
uncertain spaces merged, the interior of each line (first and last word dropped), interiors of 4 or more words:
647 lines, 3,187 adjacent interior pairs, 1,424 word types. The 30 most frequent word types hold 29.4% of the
interior words (daiin 161, chol 114, chor 73, s 60, shol 46, … sheey 18).

## Statistics (`scripts/wp792.py`)
- **T1** — J (plug-in mutual information, last unit of word *i* by first unit of word *i*+1) with **every distinct
  ordered word pair counted once**, however often it occurs. Against reading 1.
- **T2** — J over the junctions in which **neither word is one of the 30 most frequent** word types (about half the
  junctions: 1,602 in a full shuffle). Against reading 2. The set of 30 is fixed by frequency in the interiors,
  ties by first appearance.
- **H** — generalisation across words. The word types are split into two halves, balanced by frequency (types in
  frequency order taken two at a time, one of each two to the first half); 20 such splits, fixed by seed. For a
  split, the junction table among first-half words and the junction table among second-half words are each
  expressed as standardised departures from their band-permutation expectation, (count − expected) / √(expected +
  0.5), and multiplied cell by cell; H is the mean over the 20 splits. No junction and no word type contributes to
  both sides of a product, so H is positive only if words in one half are coupled to their neighbours the way
  *different* words in the other half are. Against reading 3.
- **H2** (descriptive, no call) — H over the junctions in which neither word is one of the 30 most frequent. H's
  weight comes mostly from the frequent words; H2 asks whether the sharing is also seen without them. Its rate of
  p ≤ 0.01 in each calibration cell is reported.
- Descriptive, no call: J itself (PHASE_791's value, already known); **Tnid**, J over junctions whose two words
  differ; **R**, the number of junctions whose ordered word pair occurs more than once; the 20 ordered word pairs
  that occur most often, with their band-permutation expected counts; T2 with 10, 100 and 300 words removed; the
  comma-free lines; the H track; Currier B.

## Null
Band permutation, as in PHASE_791: each interior permuted within three position bands. T1, T2 and the filters are
functions of the arrangement and are recomputed on every draw. For H, a first set of draws gives the expected
tables; the observed order and a second, independent set of draws are scored against those same tables.
Locked run: 5,000 draws for the scalars, 5,000 + 5,000 for H; seed 7921. One-sided (high) p = (1 + #null ≥ obs) /
(draws + 1).

## Decision rules
- **T1 PRESENT** if p ≤ 0.002, else NOT DETECTED. **T2 PRESENT** if p ≤ 0.002, else NOT DETECTED. (0.002 is
  PHASE_791's threshold for J-type statistics under the band null.)
- **H GENERALISES ACROSS WORDS** if p ≤ 0.01 **and z ≥ 6.0**, else NOT DETECTED. The z bar was set in calibration
  (revision record): in worlds where every word type has its own random habit, the two halves' tables line up by
  chance more widely than under the permutation null (z from −5.9 to +4.7 over 200 members), so the permutation p
  alone is not enough.

Three tests, no correction across them; each answers its own reading.

## Readings fixed in advance
| T1 | T2 | H | Reading |
|---|---|---|---|
| PRESENT | PRESENT | GENERALISES | The coupling is not carried only by the repetition of recurring pairs; it is present among junctions of words outside the 30 most frequent; and it contains a component shared between frequency-balanced halves of the vocabulary (different words, the same departures). |
| NOT DETECTED | any | any | With recurring pairs counted once the coupling is not detected: it sits in recurring pairs, which may themselves follow a glyph rule (cell RF). Power: R1. |
| any | NOT DETECTED | any | Without the 30 most frequent words the coupling is not detected: it is carried by junctions that involve them (cells RF, RT). Power: R1, Rh. |
| PRESENT | PRESENT | NOT DETECTED | Present across pairs and beyond the frequent words, but not shown to be shared between different words: habits of single words are not excluded. Power: R1, Rh. |

If T1 and T2 are both NOT DETECTED, the second and third rows both apply.
A NOT DETECTED is read as an absence only at the size for which the calibration shows power (below).

**What bounds readings 1 and 3 at A's size.** The calibration could build no world of word-level preferences
(glued frequent pairs, a random preference for every ordered pair, a random habit for every word type) that
reaches more than about a quarter of A's J excess while each line keeps its own words. So T1 and H are shown to be
specific against those readings only at those smaller sizes; at A's size readings 1 and 3 are bounded by that
failure of the generators, which depends on their form (random tables, lines keeping their words), and not by T1
or H alone. A word-level table that happens to be aligned with edge-unit classes is reading 4 by construction.

"A component shared between halves of the vocabulary" is the operational meaning of "a rule on glyph units" here.
It would also be produced by word *families* (words related in form) with common preferences; the test does not
separate a rule on glyphs from a rule on such families, and the record says so.

## Calibration (`scripts/cal792.py`)
Worlds are built from Currier A's line skeleton and word stock (each line keeps its own words), Currier B's
junction table, and two figures of A's real order known before PHASE_791 (J excess 0.0845, position dependence
0.0172). No statistic of this phase is computed on A's real order before the lock. 1,000 draws per member.

| Cell | What it is | Bar |
|---|---|---|
| N0 | interiors fully permuted | each test called in ≤ 6 of 200 |
| P0 | A's exact position profile, no adjacency rule (words exchanged between lines at the same position) | ≤ 6 of 200 |
| P1 | position preferences of A's size, no adjacency rule | ≤ 6 of 200 |
| R1 | a rule on glyph units (B's table), tuned to A's J excess | each test called in ≥ 36 of 40 |
| Rh | the same at half A's J excess | reported (the size at which a NOT DETECTED is read) |
| RF | B's table acting only where both words are among the 30 most frequent, at its greatest reachable strength | T2 ≤ 3 of 100 |
| RT | B's table acting only where at least one word is among the 30, tuned to A's J excess | T2 ≤ 3 of 100 |
| WPf | 40 ordered pairs of the 30 most frequent words glued, at greatest strength; no glyph rule | each test ≤ 3 of 100 |
| WL | every ordered word pair with its own random preference, at greatest strength; no glyph rule | each test ≤ 3 of 100 |
| WU | every word type with its own random preference for the next word's first unit, at the strength of greatest J excess (it cannot reach A's) | H ≤ 1 of 100; T1, T2 and H2 rates reported (T1 and T2 are expected to see what coupling such a world has; H is what separates it from reading 4) |
| WUm | the mirror: every word type's own preference for the previous word's last unit | the same |

If a bar fails the design is revised before the lock and the revision recorded here.

**Calibration results (`results/cal792_log.txt`, `cal792.json`; 1,000 draws per member). All bars met.**

| Cell | n | T1 | T2 | H | H2 (descr.) | mean J excess | H z, lowest to highest |
|---|---|---|---|---|---|---|---|
| N0_shuffle | 200 | 1 | 1 | 0 | 0 | +0.0005 | -2.6 to +2.5 |
| P0_slot | 200 | 1 | 0 | 0 | 0 | +0.0006 | -2.6 to +2.5 |
| P1_position | 200 | 0 | 0 | 0 | 0 | -0.0003 | -2.3 to +2.3 |
| R1_rule_B | 40 | 40 | 40 | 40 | 36 | +0.0830 | +11.9 to +25.4 |
| Rh_rule_B_half | 40 | 40 | 36 | 32 | 3 | +0.0398 | +4.0 to +13.6 |
| RF_rule_top_both | 100 | 7 | 0 | 0 | 0 | +0.0141 | -1.2 to +4.9 |
| RT_rule_top_any | 100 | 100 | 0 | 100 | 0 | +0.0836 | +8.4 to +22.2 |
| WPf_glue_frequent | 100 | 0 | 0 | 0 | 0 | +0.0007 | -2.8 to +2.3 |
| WL_lexical | 100 | 0 | 0 | 0 | 0 | +0.0008 | -2.0 to +3.6 |
| WU_word_habits | 100 | 31 | 2 | 0 | 0 | +0.0137 | -5.0 to +4.7 |
| WUm_word_habits_prev | 100 | 74 | 9 | 0 | 0 | +0.0221 | -5.9 to +4.4 |

- Null cells: at most 1 call in 200 for any test.
- R1 (a glyph rule of A's size): all three tests in 40 of 40. Rh (half the size): T1 40, T2 36, H 32 of 40; a NOT
  DETECTED is read as an absence at half A's size with those rates.
- RT (the rule only where a frequent word is involved, at A's size): T2 silent, 0 of 100. RF (only where both words
  are frequent) reaches a J excess of 0.014 at most: frequent-with-frequent junctions cannot carry A's coupling.
- Word-level worlds with no glyph structure: glued frequent pairs (WPf) and a random preference for every ordered
  pair (WL) give no J excess at their greatest strength; word habits give 0.014 (WU) and 0.022 (WUm). None reaches
  more than about a quarter of A's J excess. T1 is called in 31 and 74 of 100 habit members and T2 in 2 and 9: they
  see what coupling those worlds have, as expected. H: 0 of 200.
- H2 (descriptive): 36 of 40 in R1, 3 of 40 in Rh; it has power only at A's full size.

## Run
`python scripts/run792.py --dry` (A's interiors permuted first; checks the code path), then, after tag
`phase792-lock`, `python scripts/run792.py --locked`, once. The script refuses to run if the tag is missing, if a
locked file has changed, or if a results file exists.

## Blindness
J is known (PHASE_791). T1, T2, Tnid, R, H and H2 have not been computed on Currier A's or Currier B's real order
(the dry run permutes both). The word-frequency
list and the number of junctions that survive each filter under a shuffle were looked at (they do not depend on
word order).

## Limits
- The 30-word cut is one choice; 10, 100 and 300 are reported as descriptive.
- T1 still counts a recurring pair once, so it lowers, and does not remove, the weight of recurring pairs.
- The tests share PHASE_791's limits: the band null's slight lenience (answered by the 0.002 threshold), definite
  spaces that may fall inside words, the exclusion of line-first and line-last words, of short lines and of words
  after a drawing break.
- H tests sharing between halves of the vocabulary. It does not show that the dependence is the same rule for every
  word, and it cannot separate glyph units from word families. Most of H comes from the frequent words; sharing
  among the other words is looked at only descriptively (H2).
- The phase does not test which feature of the left word carries the coupling: its last unit, or something that
  goes with it (first unit, prefix, length). "At the junction" rests on PHASE_791's reversed-direction result, which
  bounds a likeness of neighbours that reads the same both ways.
- Word families defined by their ending cannot be told apart from a rule on the last unit. Families defined by the
  first unit are bounded by PHASE_791's direction test.
- The cut at 30 falls inside a three-way tie at 18 occurrences, broken by first appearance in the text.

## Revision record
- **v1 → v2 (design audit, lean-expert; no statistic of the phase had been computed on real order).** The audit
  found no fault in the code or in the permutation logic. Required edits, all applied: the WU cell described at
  its greatest reachable strength, not "tuned to A's J excess" (it reaches about 0.013); the paragraph on what
  bounds readings 1 and 3; the WU bar for H tightened from 10 to 3 of 100; the reading table reworded (first three
  rows); Currier B permuted in the dry run; limits added. The audit also asked for T2 ≤ 3 of 100 in WU. Not
  adopted as a bar: T2 is a J statistic over half the junctions and should see whatever coupling a habit world
  has; the first row of the reading table needs H as well, and H is the statistic that must be silent there.
  T2's rate in WU is reported. Optional items adopted: H2; the mirrored habit world WUm; calibration script and
  results under the lock; exits instead of asserts; 1,000 draws for the Currier B variant; the tuner takes the
  grid value of greatest J excess when the target is out of reach. Not adopted: J over pairs that occur only
  once (dropping recurring pairs makes holes in the table at exactly their cells, which the null draws do not
  have); a different tie break for the 30th word.
- **v2 → v3 (calibration; no statistic of the phase had been computed on real order).** Under v2's rule (p ≤ 0.01)
  H was called in 7 of 100 members of WU and 4 of 100 of WUm: the bar of 3 failed. In those worlds H's mean z is
  below zero (−0.8, −0.9) but its spread is twice the permutation null's (sd 1.9), because two random sets of word
  habits line up or oppose each other by chance. Fix: H also needs z ≥ 6.0 (the largest z in the 200 habit members
  was +4.7, in RF +4.9; in R1 the smallest was +11.9). The habit-world bar was tightened to ≤ 1 of 100. On the v3
  members the new rule gives 0 calls in the null and word-level cells, 40 of 40 in R1 and 32 of 40 in Rh; the whole
  calibration was run again under it. The habit worlds reach only a quarter of A's J excess, so how wide their
  chance alignment would be at A's size is not known; the record gives the observed z beside the R1 range.
- Calibration files: `cal792_v1_log.txt` (before WU, WUm and H2; complete), `cal792_v2_partial_log.txt` (stopped
  when the audit came in), `cal792_v3_log.txt` (complete; H by p alone), `cal792_log.txt` (the one that counts).
