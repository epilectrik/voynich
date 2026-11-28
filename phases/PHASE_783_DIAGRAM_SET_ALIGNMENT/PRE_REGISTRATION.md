# PHASE_783 — Do diagrams with the same number of parts carry the same forms in the same cyclic order?

**Status: v3, LOCKED at the git tag `phase783-lock`.** After the lean-expert design audit (LOCKABLE AFTER EDITS; 14
required edits) and its confirmation pass (LOCKABLE AFTER EDITS; 11 further edits, no recalibration). All edits are
applied and listed at the end. No label has been compared with any other.

## Why
Reading anything needs an external anchor: a place where we know, from outside the text, what a set of words ought to
be (RESEARCH_AGENDA, Tier C; C2091/C2092). The astronomical and cosmological foldouts (f67–f68) hold several diagrams
cut into 12 parts and several cut into 8. In medieval sources a division into 12 or 8 is often a closed set with a
fixed cyclic order (months, signs, winds).

If two diagrams carry the same forms for the same parts, some rotation and direction of one lines its labels up with
the other's. That can be tested without reading a word. A hit would give ordered sets of forms with a known count.

**Prior rows.** C2090 (zodiac labels are not a repeated per-sign set); C2084 (fragment labels do not recur on the
plant's herbal page); C759/C760 (AZC position and folio vocabulary, computed on collapsed placement codes); C763/C764
(f57v). No row compares label sequences across diagrams of equal count. DATA/AZC_NOTATION_PROVENANCE governs how the
loci are read.

## Blinding record
- The sets were chosen from the transcriber's notes, locus types and word counts in ZL, printed without word forms
  (`scripts/audit/azc_inventory.py`, `scripts/audit/azc_structure.py`).
- **Exposure:** while checking the file format, Claude saw the word forms of f67r2 loci 1–60 in one listing (sets A2,
  most of A3, part of A4). No other set's words were seen and no cross-set comparison was made or attempted.
  - The three pairs with both sides inside that listing (A2–A3, A2–A4, A3–A4) are **partly unblinded**. They are also
    on one page. They are descriptive only (below).
- **What was fixed when.** Before the exposure: nothing. After it, and before any comparison: the sets, N1, the
  joined form, the sector grouping (block text plus its heading words), the scoring weights. After the audit: the
  repeated-form filter, the removal of the 0.25 weight for short identical words, the guards, the removal of the
  same-page pairs and of B1.
- **Scan check (layout only, no reading):** `data/scans/hires/page_121.jpeg` (f67v2 and f67v1) and `page_123.jpeg`
  (f68v3, f68v2, f68v1), reduced to 1,600 pixels. Used only for the geometry decisions below.
- **The audit's exposure** (lean-expert): locus marks, types, word counts and clock tags, and the transcriber notes
  with quoted strings masked. Its checks ran on synthetic sets and on Currier B paragraph text.
- The calibration takes from the real sets only the number of words in each item, in file order.

## Data
Source: ZL (`data/transcriptions/reference/ZL_official.txt`). An item is the words of one locus; words are split at
definite spaces, uncertain spaces are joined, `[a:b]` takes the first reading. Order is the transcriber's file order.
ZL only; no second transcription is tested.

| Set | Page | Loci | Transcriber's note (quoted) | Words |
|---|---|---|---|---|
| A1 | f67r1 | 8–19 | "Radii of the circle, clockwise, starting from the North" | 16 |
| A2 | f67r2 | 1–12 | "One outer circle in red ink, with 12 pieces of scattered writing in red ink" | 27 |
| A3 | f67r2 | 13–51 | "Middle circle is divided in 12 radial sections with short paragraphs" (page description); "Blocked text and individual words in sectors, starting at 10:00" (section header); one item per sector (its block text and its heading word) | 97 |
| A4 | f67r2 | 52–63 | "Labels near moon or planet faces" (12 Ls loci) | 14 |
| A5 | f67v1 | 1–12 | "Large outer circle, divided into 12 sectors, here identified as L0 loci. There may have been more than 12 but any additional ones are outside the visible part of this page ... 1st label starts at 10 o'clock" | 15 |
| A6 | f68v2 | 7–18 | "Radiating text, clockwise, starting at 00:30" | 25 |
| B2 | f67v2 | 11–18 | "Radiating texts. Text alternates between outside in and inside out" (8 lines from and towards the central square) | 19 |
| B3 | f68v1 | 3–10 | "Radiating texts, starting point cf. ThP" | 19 |
| B4 | f68r3 | 2–9 | "Radiating lines ordered cf. ThP, starting at 10:30" | 37 |
| B5 | f68v3 | 6–13 | "Spiralling lines, transcribed as radiating ... 4 are long ... and 4 are short" | 45 |

**Geometry decisions (audit edits 2 and 3).**
- **A5 is kept.** On the scan the outer circle of f67v1 lies wholly on the page and the label cartouches run all the
  way round it, so the 12 loci close the circle. The cartouches are not evenly spaced, and the transcriber's doubt
  about a 13th stands: A5's count is uncertain, which can cost power but cannot make a call.
- **B1 is dropped** (f67r2 loci 64–71). The transcriber files these as "Words inside moon or planet faces"; there are
  12 faces, so the 8 words are part of the 12-part ring with gaps, not an 8-part cycle. (The page note also speaks of
  "8 words around an 8-point star" and calls them "Ls loci", although the Ls loci are the 12 at 52–63; the same slip
  is in DATA/AZC_NOTATION_PROVENANCE §3. Flagged for the maintainer. A second slip there: §5 attributes "Radiating
  text, clockwise, starting at 00:30" (ZL line 3246) to "f70v2-ish"; the page header in force is f68v2, so the A6
  quote above is the correct one.)

**Families and pairs.**
- **K12:** A1–A6. Confirmatory pairs are the **12 pairs on different pages**. The three pairs within f67r2 are
  descriptive, labelled within-page and partly unblinded: words written at registered angles on one page can agree
  in order without two diagrams sharing a set.
- **K8:** B2–B5, all on different pages: 6 pairs.
- Panels of one foldout side (f67r1 and f67r2; f68v1 and f68v3) count as different pages: they are separate
  diagrams with no registered angles.
- No locus belongs to two sets (asserted in code).

**Left out, with reasons (fixed now):**
- f57v's 8 inner labels: transcribed as two groups of four with no stated cyclic order.
- f69v (28 radial words), f68r1 / f68r2 (29 and 24 labelled stars), f69r (16 segments, 22 radii), f67v1's 17 radii:
  no second diagram of the same count, or no cyclic order.
- The four-part diagrams (f67v2, f85r2): with K = 4 there are 24 orders and 8 alignments; no power.
- The zodiac pages: no single label per sign.

## Statistic
- **Normalisation:** N1 (runs of e collapsed to one e, runs of i to one i), in glyph units (ch, sh, benched gallows
  and minim groups are single units).
- **Repeated-form filter:** a form counts only if it occurs in exactly one item of its own set. A word repeated round
  a ring (a formula, a common word) cannot score.
- **Word score:** 1 if the two forms are identical and have at least 3 units; 0.5 if both have at least 4 units and
  differ by one unit (substitution, insertion or deletion); otherwise 0. Identical forms of fewer than 3 units score
  0. A form with an unreadable glyph scores 0.
- **Item score:** the largest word score over all pairs of forms, one from each item. A multi-word item also offers
  its joined form.
- **Pair statistic T:** the largest total item score over the 2K alignments (K rotations, K reflections).
- **Leave-one-out statistic T°:** the largest, over alignments, of the total minus its largest single term.
- **Pair reference:** both sets' orders permuted uniformly, 4,000 permutations.
- **Family tests,** over the confirmatory pairs, with every set of the family permuted independently (4,000 joint
  draws): the smallest pair p (**minP**), and Fisher's sum of −ln p (**Fisher**). minP is aimed at one pair of
  matching diagrams; Fisher at several diagrams sharing one list.
- Calibration and run use the same 4,000 / 4,000.

**What the null is.** It is "every set's file order is exchangeable, independently of the others". It fixes each
set's contents, so common words, page vocabulary and item length cannot produce a call by themselves. It is narrower
than "no shared naming": order structure inside each set that recurs across sets could reject it. Those routes are
handled as follows.

| Route | Handling |
|---|---|
| A form repeated at regular positions in two sets | repeated-form filter; `periodic` null in the calibration |
| The same start word in every ring | leave-one-out guard; `start` null |
| Long and short items alternating (B2, B5) | the calibration keeps the real item sizes in file order |
| Running text drifting along a page | `drift` nulls (Currier B paragraphs; zodiac ring text) |
| Words at registered angles on one page | same-page pairs are not confirmatory |
| Two sets written in one session (panels of one foldout side: A1 with A2–A4; B3 with B5) sharing drifting vocabulary | audit check `drift_same` (one cross-page pair cut from two non-overlapping windows of one Currier B page): K12 8 / 1,300 and K8 4 / 1,300 calls (upper bounds 1.2% and 0.8%); in the 1,000-replicate run no call was carried by the same-page pair. Audit-only, not binding. |

## Verdicts (pre-registered, one per family)
Four confirmatory tests: 2 families × (minP, Fisher), each at 0.0025 (total false-call rate at most 0.01).

| Verdict | Rule |
|---|---|
| **ORDERED CORRESPONDENCE** | a family test has p < 0.0025 **and** passes its guard at 0.01 |
| **NOT RESOLVED (one position or one repeated form)** | a family test has p < 0.0025 but none passes its guard |
| **NOT DETECTED** — K12: (bounded); K8: (unpowered) | no family test has p < 0.0025 |

- **Guard for minP:** the pair that carries minP must have its own p on T°, adjusted over the pairs (the null
  probability that the smallest T° p over the pairs is at most that pair's), below 0.01. If several pairs share the smallest p, the first in the listed pair order
  carries minP and is the pair the guard tests; the choice does not depend on T°.
- **Guard for Fisher:** the same Fisher test on T° below 0.01.

## Interpretation (fixed now)
- **ORDERED CORRESPONDENCE** is a structural measurement.
  - By **minP**: the named pair has more matching forms at corresponding positions, under one rotation or
    reflection, than independently exchangeable file orders give, at the family-wise level; the best alignment and
    the matching positions are descriptive.
  - By **Fisher**: the family as a whole has more such matches than exchangeable orders give; it names no pair.
  - Neither says "the same things", "a closed set" or "the labels name the parts". Other explanations stay open: one
    text copied round two diagrams; repeated formulae the filter missed; an order convention shared by the diagrams.
  - Any identification (months, signs, winds, planets) is echo-class: a separate phase with an external genre
    baseline, a kill condition registered in advance, and human sign-off.
- K8's NOT DETECTED is labelled (unpowered) and carries no bound.
- **NOT DETECTED (bounded)** (K12) is bounded by the calibration table: per family, plant model and spelling-variation
  level, the smallest number of shared positions m of K that the rule detects in at least 80% of planted cases. Where
  no cell qualifies the family is **unpowered for that model at that level** and carries no bound. It does **not**
  exclude:
  - the same things labelled by different properties in different diagrams (month in one, sign in another);
  - names written with more variation than the edit model, or as unrelated spellings (C2092);
  - names shorter than 3 glyph units, or names that repeat within a set;
  - sharing below the bound;
  - diagrams of different counts, and the pages left out;
  - sets whose count or geometry is uncertain (A5; B2's alternating direction) or whose file order is not the cyclic
    order: the test has less or no power for them;
  - relations within one page (descriptive only);
  - readings other than ZL's.
- Neither outcome changes Tier 0 or bears on the three readings by itself.

## Calibration (binding; run before the lock)
`scripts/cal783.py`, seed 7831, at the run's settings. Items are filled with words drawn token-weighted from the
zodiac pages' ring texts (838 tokens, 570 types; none of the tested sets is there). Only the items' word counts, in
file order, come from the real sets.

**Nulls** (requirement for each: ORDERED CORRESPONDENCE in at most 1% of replicates, upper 95% bound at most 2%; the
family p-values' rates below 0.05 and 0.01 are reported against binomial limits):
- `null`: nothing shared (1,000 replicates per family).
- `periodic`: two cross-page sets carry one word at every third (K12) or second (K8) position (300).
- `start`: every set has the same word in its first item (300).
- `drift_B`, `drift_Z`: each set is consecutive running text from one page (Currier B paragraphs; non-overlapping
  104-word blocks of the zodiac ring text), a different page per set (300 each).

**Plants** (200 replicates per cell):
- `pair`: two sets on different pages carry the same names at m of K positions, in a random rotation or reflection.
  The name is one word of the item, copied with Poisson(λ) spelling edits (the PHASE_772 edit model). The planted
  pair is recorded.
- `all`: every set carries m names of one master list of K, chosen independently per set.
- Grid: m = 3, 4, 6, 8, 12 of 12 and 2, 3, 4, 5, 8 of 8; λ ∈ {0, 1, 2}. In the audit's measurement, at λ = 1 a copy
  is identical after N1 in 68% of cases, one unit off in 26%, lost in 6%; at λ = 2, 47%, 37% and 15%.
- A bound is stated only where detection is at least 80% at m ≤ 2/3 of K and stays there at larger m.

### Calibration results (`results/cal783.json`, 4,318 s; `results/cal783_ext.json`)

**Nulls: rate of ORDERED CORRESPONDENCE (count / replicates; Wilson 95% upper bound).**

| Null | K12 | K8 |
|---|---|---|
| nothing shared | 2 / 1,000 (0.7%) | 5 / 1,000 (1.2%) |
| periodic word | 1 / 300 (1.9%) | 0 / 300 (1.3%) |
| start word | 0 / 300 (1.3%) | 0 / 300 (1.3%) |
| drift, Currier B text | 0 / 300 (1.3%) | 2 / 300 (2.4%): **bar failed as written** |
| drift, zodiac ring text | 1 / 300 (1.9%) | 0 / 300 (1.3%) |

- **The one failure and its re-measurement.** K8 drift_B gave 2 calls in 300 (0.67%; Wilson upper bound 2.4%
  against the 2% bar). The bar was mis-set for 300 replicates: its upper-bound clause passes only with 0 or 1 call,
  so it fails 44% of the time at the nominal rate of 0.5% (the bar came from the audit's edit 7). The cell was
  re-measured once at 2,000 fresh replicates (`scripts/cal783_ext.py`, seed 7833) and judged on those alone:
  0 / 2,000 (upper bound 0.19%). Pooled with the first 300: 2 / 2,300 (0.09%, upper bound 0.32%). Any other
  failing cell would have been treated the same way; none failed. This step was not pre-stated and is recorded as
  a deviation.
- **Family p-values under the nulls.** Rates below 0.05: 0.020–0.062 across all ten null cells and both tests (99%
  binomial limits: 0.068 at 1,000 replicates, 0.082 at 300). Rates below 0.01: 0.000–0.017 (limits 0.018 and 0.025).
  No inflation is detected at these resolutions.
- NOT RESOLVED occurred in at most 0.5% of replicates of any cell.

**Power: rate of ORDERED CORRESPONDENCE, 200 replicates per cell.** m is the number of shared positions.

| K12 | m = 3 | 4 | 6 | 8 | 12 |
|---|---|---|---|---|---|
| one pair, λ = 0 | 0.05 | 0.17 | **0.86** | 0.99 | 1.00 |
| one pair, λ = 1 | 0.01 | 0.08 | 0.45 | 0.78 | 0.99 |
| one pair, λ = 2 | 0.01 | 0.03 | 0.20 | 0.51 | 0.90 |
| all six sets, λ = 0 | 0.03 | 0.13 | **1.00** | 1.00 | 1.00 |
| all six sets, λ = 1 | 0.01 | 0.04 | **0.86** | 1.00 | 1.00 |
| all six sets, λ = 2 | 0.00 | 0.02 | 0.51 | **0.99** | 1.00 |

| K8 | m = 2 | 3 | 4 | 5 | 8 |
|---|---|---|---|---|---|
| one pair, λ = 0 | 0.01 | 0.01 | 0.09 | 0.24 | 0.95 |
| one pair, λ = 1 | 0.00 | 0.01 | 0.04 | 0.12 | 0.60 |
| one pair, λ = 2 | 0.01 | 0.01 | 0.01 | 0.04 | 0.34 |
| all four sets, λ = 0 | 0.00 | 0.01 | 0.20 | 0.72 | 1.00 |
| all four sets, λ = 1 | 0.01 | 0.01 | 0.02 | 0.25 | 1.00 |
| all four sets, λ = 2 | 0.01 | 0.01 | 0.03 | 0.10 | 0.99 |

**Bounds that a NOT DETECTED carries** (the rule: at least 80% at m ≤ 2/3 of K, holding at larger m; planted-case
counts from `by_pair` in `results/cal783.json`):
- **K12, one pair of diagrams.** The bound depends on whether the pair includes A3, whose items are whole sector
  texts:
  - the 9 cross-page pairs without A3, taken together: 6 of 12 at λ = 0 (145 / 156 planted cases); 8 of 12 at
    λ = 1 (125 / 146); no bound at λ = 2 (8 of 12: 91 / 145);
  - the 3 pairs with A3 (A1–A3, A3–A5, A3–A6): 8 of 12 at λ = 0 (44 / 46; at 6 of 12: 26 / 44); no bound at λ = 1
    (8 of 12: 31 / 54) or λ = 2 (8 of 12: 11 / 55);
  - pooled over the 12 pairs: 6 of 12 at λ = 0; no bound at λ = 1 (78% at 8 of 12) or λ = 2.

  These are group figures. Single pairs rest on 9–23 planted cases per cell and vary (for example A2–A6: 13 / 17
  at 6 of 12, λ = 0).
- **K12, all six diagrams sharing one list:** 6 of 12 at λ = 0 and λ = 1; 8 of 12 at λ = 2.
- **K8: unpowered under the rule; no bound.** Detection reaches 80% only with a complete list: all four diagrams
  carrying all 8 names (98.5–100% at every λ), or one pair carrying all 8 identically spelled (95%; 60% at λ = 1;
  34% at λ = 2). Short of that it is at most 72% (all four diagrams, 5 of 8, λ = 0). A K8 NOT DETECTED says only
  that no complete shared list was present; it bounds nothing smaller.

## Descriptive (no verdict)
- Per pair: T, T°, their p-values, the best alignment, the aligned item scores and how many are identical or one
  unit off; the order-free total (each item's best score anywhere in the other set), with no null.
- The three within-page pairs of f67r2 (partly unblinded).
- The same family tests at N0 and N2.

## Run procedure
1. Full calibration; table into this file; confirmation pass (lean-expert). Done.
2. `python scripts/run783.py --checksums`; commit and tag `phase783-lock`.
3. `python scripts/run783.py --dry` (plant and structured-null cases through every path), then one run:
   `python scripts/run783.py`.
4. Commit the raw results before interpretation.

## Audit record
Lean-expert design audit, verdict LOCKABLE AFTER EDITS. Its finding on validity: the family tests are proper
permutation tests (reusing the pair reference for observed and null values is fine; ties are conservative). Required
edits, all applied:
1. Same-page pairs out of the confirmatory K12 family; the pair plant samples cross-page pairs only.
2. B1's geometry settled: dropped.
3. A5's count settled on the scan: kept, with the uncertainty stated.
4. The minP guard tied to the pair that fired, adjusted over pairs.
5. The repeated-form filter, in all four tests.
6. Calibration at the run's settings (both use 4,000 / 4,000).
7. Structured nulls in the binding calibration.
8. Bounds per family × model × λ, in positions; planted pair recorded.
9. Verdicts renamed and given per family; what each licenses.
10. Overreaching sentences reworded.
11. The list of what NOT DETECTED does not exclude extended.
12. Blinding record completed.
13. The 0.25 weight dropped.
14. Code: disjointness assertion; identical / one-off counts; structured nulls through `--dry`; per-family verdicts.

Optional suggestions taken: pair references permute both sets; Wilson intervals on detection rates.
Not taken: restricting K8 to label-like sets, or moving its α; a filler sensitivity using AZC labels from untested
pages; a null for the order-free total; an A3 first-word variant.

**Confirmation pass** (lean-expert): LOCKABLE AFTER EDITS, no recalibration; no bug or anti-conservative path found
in the guard, the filter, the pair selection or the lock check. Its 11 edits, all applied: (1) the bounds block
rewritten by pair group; (2) K8's miss labelled unpowered; (3) the deviation paragraph; (4) the extension script, its
result and the calibration log added to the locked files; (5) the same-session drift check (audit-only) and the
foldout-panel sentence; (6) the tie rule for the minP guard; (7) the minP and Fisher sentences; (8) "no inflation is
detected at these resolutions"; (9) the A3 quote split into its two sources; (10) this record; (11) the second
provenance-document slip. The audit's scripts and outputs are in `scripts/audit/`.
