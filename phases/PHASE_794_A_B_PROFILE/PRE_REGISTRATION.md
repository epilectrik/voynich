# PHASE_794 — How do Currier A and B differ, and do the differences follow the language/scribe or the subject?

**Pre-registration v3 (after the design audit; revision record at the end).** Follows PHASE_791–793 (locked, run,
not registered):
- A and B share one junction table (r +0.70);
- B's junction coupling is about twice A's;
- A's is ordinary for written language, while B's sits at or above the top of the language range.

## Question
Three things change together between A and B: the language, the scribe (in Davis's attribution, Scribe 1 writes
all of A) and the subject (A is mostly herbal and pharmaceutical; B is mostly bathing figures, stars text and some
herbal pages). This phase measures a profile of statistics on page groups that hold one or two of these fixed. It
asks, statistic by statistic, whether an A–B difference survives when the subject is held fixed, and whether a
change of subject alone (same scribe, same language) reproduces it. It is descriptive and structural and reads
nothing about meaning.

## Material and groups
ZL transcription, paragraph text (P lines), uncertain spaces merged, text before a line's first drawing break (such
lines are flagged as cut), lines with an unreadable glyph (@) dropped. The page labels are ZL's: language $L,
illustration type $I and hand $H (Davis's scribes). Sizes were counted before any statistic (order-free):

| Group | Definition | Pages | Words | Words per line |
|---|---|---|---|---|
| A_all | language A | 113 | 7,887 | 5.8 |
| B_all | language B | 83 | 18,638 | 8.3 |
| A_H1 | A, herbal, hand 1 | 95 | 5,623 | 5.2 |
| A_P1 | A, pharmaceutical, hand 1 | 15 | 1,538 | 8.7 |
| B_H | B, herbal, hands 2, 3, 5 (66% hand 2) | 32 | 2,386 | 7.1 |
| B_H2 | B, herbal, hand 2 | 20 | 1,583 | 7.2 |
| B_B2 | B, bathing figures, hand 2 | 19 | 5,181 | 7.5 |
| B_S3 | B, stars text, hand 3 | 22 | 8,516 | 9.2 |
| B_H3, B_H5 | B, herbal, hand 3 / hand 5 | 6 / 6 | 433 / 370 | |
| A_S3 | A, hand 3 (f58r, f58v) | 2 | 592 | |

**Line length is not held fixed by any contrast.** Herbal A lines are short (5.2 words), herbal B lines longer
(7.1). The line-position statistics are built to be independent of line length (below). J is not; its sensitivity
is reported.

## Contrasts
| Name | Group 1 → group 2 | What changes | Role | W |
|---|---|---|---|---|
| all | A_all → B_all | everything | existence and sign of the A–B difference | 3,900 |
| all_HH, all_s | A_all → B_all | everything | size reference at HH's and at s1/s2's W | 1,150; 750 |
| HH | A_H1 → B_H | language + scribe; subject fixed (herbal) | classification | 1,150 |
| s1 | A_H1 → A_P1 | subject only (hand 1, language A) | classification | 750 |
| s2 | B_H2 → B_B2 | subject only (hand 2, language B) | classification | 750 |
| s3 | B_H3 → B_S3 | subject only (hand 3, B) | descriptive | 200 |
| h3, h5 | B_H2 → B_H3, B_H5 | scribe only (herbal B) | descriptive | 200, 150 |
| L3 | A_S3 → B_S3 | language only (hand 3) | descriptive | 250 |

W = 0.5 × the smaller group's words, rounded down to 50. Scribe and language cannot be separated except in L3,
which is too small for a rule. A "subject" contrast also changes the quire and the occasion of writing.

## Statistics (`scripts/ab794.py`, `stats`)
On the whole sample of W words:
- **WLEN**: mean word length in EVA glyph units.
- **J**: word-junction coupling. Excess MI between the last unit of a word and the first unit of the next, over
  adjacent interior pairs (lines of 4 or more words, first and last word excluded), against the interior permuted
  within its line (20 permutations). This null differs from the band null of PHASE_791–793, and the values are not
  comparable with theirs.
- **JT2**: J over the pairs in which neither word is among the sample's frequent words (the 29.4% share cut), at
  equal pair counts in the observed order and the permutations.
- **START**: Jensen–Shannon divergence between the first units of line-first words and those of an equal number of
  other words drawn at random from the same lines, minus its mean under within-line permutation. With equal counts
  it does not depend on the share of line-first words, that is, on line length.
- **END**: the same for the last units of line-last words, over lines not cut at a drawing break or at the sample's
  end.

On the first 750 words of the sample (count-sensitive):
- **TOP20**: share of word tokens held by the 20 most frequent word types (formulaicity).
- **HF, HL**: entropy (bits) of the first and of the last glyph unit.
- **REP**: adjacent identical words within lines, log((O + 0.5) / (E + 0.5)), with E under random order within the
  line.

Descriptive only: **LLEN** (words per line; layout) and **J6** (J on lines of 6 or more words, the line-length
sensitivity of J).

Statistic families, for the overall reading (the statistics within a family are dependent):

| Family | Statistics |
|---|---|
| word length | WLEN |
| formulaicity | TOP20 |
| first unit | HF, START |
| last unit | HL, END |
| junction | J, JT2 |
| repetition | REP |

## Sampling and intervals
- **Sampling.** Each replicate draws, for each group, pages in random order *without replacement* and appends
  whole lines while the total stays within W words. A page bootstrap with replacement was rejected: duplicated
  pages inflate the junction excess and the frequent-word share.
- **Values.** A group's value is the mean over 1,000 replicates (locked run).
- **Uncertainty.** The uncertainty of that mean is estimated by scaling each replicate's deviation by
  √(m / (n − m)), the half-sampling (delete-d) estimator, with m = W, or 750 for the head statistics, and n = the
  group's words. The interval of a difference is the percentile interval of the scaled differences.
  - The audit checked this on herbal-A halves: the estimator matched the true SD of the half difference (0.069).
  - The earlier 1/√(1 − m/n) scaling gave the SD of a single sample, not of the mean, and was 1.45–5 times too wide.
- **Interval level per statistic, from the calibration (before the lock).** Random page halves of one group (A_H1,
  A_P1, B_H, B_H2, B_B2, B_S3; 20 splits each, 120 in all) are compared with the same machinery at the same
  sampling fraction. Only rates and widths are logged.
  - A statistic is classified at **95%** if its 95% false rate is at most 7.5%.
  - Otherwise at **99%** if its 99% false rate is at most 5%.
  - Otherwise it is descriptive only.
  - The levels are written into `run794.py` before the lock. Results below.

## Classification rule (per statistic)
The sign of the A–B difference comes from *all* (W 3,900). Its size reference for HH is *all_HH*, and for s1 and
s2 it is *all_s*: the same contrast measured at their W. Each of HH, s1 and s2 is then in one of three states:
- **CARRIES**: interval clear of zero, same sign, size at least 0.5 × the reference;
- **DOES NOT CARRY**: the interval's bound in the reference direction is below 0.5 × the reference;
- **INCONCLUSIVE**: otherwise.

| Label | Condition |
|---|---|
| **NO A–B DIFFERENCE** | the *all* interval includes zero |
| **MASKED** (no overall difference, but herbal A and B differ) | the *all* interval includes zero; the HH interval is clear |
| **FOLLOWS LANGUAGE/SCRIBE** | HH CARRIES; s1 and s2 both DO NOT CARRY |
| **FOLLOWS SUBJECT** | s1 or s2 CARRIES; HH DOES NOT CARRY |
| **BOTH** | HH CARRIES; s1 or s2 CARRIES |
| **UNRESOLVED** | anything else (inconclusive states) |

A "does not carry" must be shown by the interval, not inferred from a failed test.

**Families.** A family takes its members' label if they agree, and is MIXED otherwise. The **overall reading** is
taken over the families with an A–B difference: everything except NO A–B DIFFERENCE and descriptive-only.
- MASKED, BOTH, UNRESOLVED and MIXED count in the denominator.
- **MOSTLY FOLLOWS LANGUAGE/SCRIBE** if at least two thirds are FOLLOWS LANGUAGE/SCRIBE.
- **MOSTLY FOLLOWS SUBJECT** if at least two thirds are FOLLOWS SUBJECT.
- **MIXED** otherwise.

## Readings fixed in advance
- **MOSTLY FOLLOWS LANGUAGE/SCRIBE.** A and B differ as two writers' (or two dialects') ways of writing, not because
  they write about different things. Herbal pages written in B (mostly by hand 2) look like B, not like herbal A,
  and changing the subject within one hand does not reproduce the A–B differences.
- **MOSTLY FOLLOWS SUBJECT.** A and B differ mainly with the subject, or with the quire and occasion of writing that
  go with it. Herbal B looks like herbal A, and one hand's subject change reproduces the differences.
- **MIXED.** Reported family by family. A split in which the spelling families (word length, formulaicity, first and
  last unit) follow the language and the order families (junction, repetition) follow the subject would point to
  one spelling system per scribe used for different kinds of text. The reverse would point the other way.

| Explanation | Pattern it predicts |
|---|---|
| Two scribes' (or dialects') habits | MOSTLY FOLLOWS LANGUAGE/SCRIBE |
| Two subjects or genres | MOSTLY FOLLOWS SUBJECT |
| Two text types (entries against running procedures) | order families follow subject, spelling families follow language |
| B is A made "formulaic" | the junction family's difference shrinks from J to JT2 (descriptive) |
| Two stages of one system; two encoding settings | not tested here |

- **Bundling.** FOLLOWS LANGUAGE/SCRIBE cannot say which of the two it is. FOLLOWS SUBJECT cannot separate subject
  from quire or occasion.
- **No meaning.** Nothing here is a statement about meaning.

## Calibration (before the lock): levels set
`results/calib/`: 120 null splits (random page halves of one group), 300 replicates each.

| Statistic | 95% false rate | 99% false rate | Level |
|---|---|---|---|
| WLEN | 10 / 120 (8.3%) | 4 / 120 (3.3%) | 99% |
| TOP20 | 9 / 120 (7.5%) | 6 / 120 (5.0%) | 95% |
| HF | 10 / 120 (8.3%) | 7 / 120 (5.8%) | descriptive only |
| HL | 10 / 120 (8.3%) | 6 / 120 (5.0%) | 99% |
| J | 4 / 120 (3.3%) | 1 / 120 | 95% |
| JT2 | 2 / 120 | 1 / 120 | 95% |
| START | 2 / 120 | 0 / 120 | 95% |
| END | 4 / 120 | 0 / 120 | 95% |
| REP | 8 / 120 (6.7%) | 5 / 120 (4.2%) | 95% |

- The levels are written into `run794.py`.
- TOP20 passes at exactly the 7.5% limit.
- A family whose only classified members are descriptive is descriptive. The other members decide the family's
  label; the first-unit family is decided by START alone.
- The spelling statistics run slightly above nominal at 95%; the order statistics run below it.

## Dry run (before the lock, final code): passed
Page contents were shuffled among all A and B pages before grouping. Every classified statistic came out NO A–B
DIFFERENCE, and the overall reading was NO A–B DIFFERENCE IN ANY FAMILY. That run also exposed a fault in the
family rule, which counted a family whose only other member was descriptive (HF) as MIXED. It was fixed before the
lock and the dry run repeated. Results are in `results/dryrun/`.

## Blindness
- **Known before this phase:**
  - A's and B's junction coupling under the band null (PHASE_791/793);
  - their line-start avoidance (C2101);
  - Currier's vocabulary differences, qualitatively;
  - the group sizes and words per line (order-free, in the table above);
  - from the audit's within-group checks: word length and START/J on stars-B and herbal-A halves only.
- **Not computed before the lock:** any between-group contrast.

## Limits
- Language and scribe are inseparable (except in a two-page set). Herbal B is mostly hand 2.
- The hand-1 subject contrast (herbal against pharmaceutical) is a weak change of subject. The hand-2 contrast
  (herbal against bathing figures) is strong, but the bathing pages are essentially one quire.
- The calibration splits pages at random within a group. It cannot detect clustering by quire or writing session,
  so between-group intervals may still be too narrow.
- J depends on line length, which differs between groups. J6 shows how much.
- Shared groups (A_H1 in HH and s1; hand-2 herbal pages in HH and s2) make the contrast states correlated.
- Classification uses one ratio (0.5) and calibrated levels. Sizes and both 95% and 99% intervals are reported.

## Revision record
- **v1 → v2 (first calibration; no between-group statistic computed).** At a common 750 words the intervals were
  wide (J 0.29 bits wide against an expected A–B difference of about 0.1). Each contrast is now measured at half its
  smaller group, and the level is set per statistic from the calibration. Files: `results/calib_v1/`.
- **v2 → v3 (design audit, lean-expert; no between-group statistic computed).** All required edits applied:
  1. Interval scaling corrected (√(m/(n − m)), with m = 750 for the head statistics).
  2. REP moved to the 750-word head.
  3. Three-state contrasts, with "does not carry" shown by the interval, and the MASKED label.
  4. Size references measured at each contrast's own W.
  5. START and END redefined at equal counts, independent of line length; cut lines excluded from END; samples
     no longer cut a line.
  6. The layout statement corrected with figures; the overall vote over families; FOLLOWS SUBJECT read as
     subject-or-quire; the herbal-B reading narrowed to "mostly hand 2"; stale docstrings and contrasts removed.
  7. The lock check refuses when a partial result or log exists; the dry run is repeated under the final code.

  Optional edits adopted: J6 (J on lines of 6 or more words); drawing-break line counts per group. The v2
  calibration was stopped when the audit arrived (`results/calib_v2_stopped/`).
