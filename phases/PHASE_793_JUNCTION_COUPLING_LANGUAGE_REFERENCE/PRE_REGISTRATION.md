# PHASE_793 — Is Currier A's word-junction coupling ordinary for written language?

**Pre-registration v2 (after the design audit; revision record at the end).** Follows PHASE_791 and PHASE_792
(locked, run, not yet registered).

## Question
Inside Currier A lines the last glyph unit of a word predicts the first unit of the next (PHASE_791: excess +0.085
bits over a band-permutation null). Most of it survives without the 30 most frequent words (PHASE_792: +0.079), and
it is shared between different words. Written language also has junction effects: function-word sequences ("of
the"), agreement, and in some orthographies sound changes written across word boundaries (Sanskrit sandhi). Two
questions, both **on this statistic only (last unit of a word → first unit of the next)**:

- **Q1 (size).** Where does A's junction coupling fall among written-language texts measured the same way?
- **Q2 (beyond the frequent words).** Where does A's coupling *among junctions without the frequent words* fall
  among the same texts? In language most junction coupling is expected to sit in function words.

This is an external comparison: the reference corpus lies outside the project's priors. It is not a test of meaning.
A placing inside the language range would not show that A is language, and a placing outside it would not show that
A is not.

## Reference texts and inclusion rule (fixed before any text was measured)
Source: **the meaningful corpus of Gaskell & Bowern (2022)** (`external/gaskell-bowern/data/meaningful.zip`,
SHA-256 684edcf2a4e6abe08ce85b147c38d0e0dc5d48bd4d56cf81276c1251444342bd, git-ignored, not redistributed).

**Primary set:** texts in categories *Historical* and *Modern* (natural languages) that
1. have at least 5,128 words after cleaning (one full Currier A skeleton);
2. have words, not syllables, between spaces (excludes the syllable-spaced Chinese pinyin text, the only one);
3. lose at most **10%** of their written characters to the primary cleaning, counted as: characters of Unicode
   categories L, M, N (NFC) inside whitespace tokens of which no letter survives NFD. This drops dependent vowel
   signs and viramas (Devanagari), vowel points (Arabic, Hebrew), and digits used as letters; accents on letters do
   not count (the base letter survives).

The rule was fixed before the per-text dropped shares were computed. They are order-free and are printed in the log
with the decision for each text.

**Descriptive only:** texts failing rule 2 or 3; the *Conlangs* category; and the two **Antidotarium Nicolai**
texts from the project's sources (Latin and Middle Dutch, target genre). The design audit found that the
Antidotarium files keep editorial footnotes, spliced glosses, folio references and line-end hyphenation, so they
are not clean running text.

Texts that are versions of one another (plain and abbreviated Latin of the same work, several New Testaments) stay
separate entries. The labels compare A with the most extreme text, which duplicates do not change, but the set looks
broader than it is. The number of distinct languages is reported, along with each language's largest value.

**Cleaning (primary): PHASE_764's rule**, so the two phases agree: whitespace tokens, lower case, Unicode NFD,
letters only; empty tokens dropped; line breaks, headings and verse divisions ignored (each text is one running word
stream). A unit in a reference text is one letter. Variant (descriptive): NFC with marks and digits kept.

## Layout and measurement
Each text is laid word by word onto **Currier A's own line skeleton**: the 647 ZL lines whose interior has 4 or more
words, in manuscript order, with their exact lengths (5,128 words). Every segment therefore has exactly A's lines,
interiors and number of junctions (3,187). Up to four non-overlapping segments are taken per text, evenly spaced
through it. A text's value is the mean over its segments. Each segment is measured by the code that measured A,
with the band-permutation null of PHASE_791 (1,000 draws per primary segment).

Statistics (`ref793.measure`):
- **J**: excess of the plug-in mutual information between the last unit of an interior word and the first unit of
  the next.
- **T2: J over the junctions in which neither word is among the segment's most frequent words, at equal junction
  counts.** The cut is the smallest number of words holding at least the share of interior words that A's 30 most
  frequent words hold (29.4%); for A it is the PHASE_792 cut of 30.
  - Plug-in MI depends on the number of junctions (its bias is roughly df / 2N ln 2), and the number of retained
    junctions differs between the real order and the null draws (in language, function words alternate with other
    words).
  - So the observed order and every draw are subsampled to the same N\* = ⌊0.9 × the smallest count among them⌋.
    The observed value is the mean of 20 subsamples, each draw's the mean of 3.
  - The audit's synthetic check: a shortfall from 1,600 to 1,275 junctions inflates plug-in MI by 0.05 to 0.09 bits
    with no dependence present, as large as A's T2.
  - PHASE_792's T2 used unequal counts. For A the real order kept more junctions than the null (1,656 against about
    1,620), which errs on the conservative side; this phase re-measures A at equal counts.
- **Three scales**, because alphabets differ in size and spread:
  - (a) **raw** excess, in bits.
  - (b) **normalised**: the excess divided by the smaller of the first-unit and last-unit entropies of the interior
    words.
  - (c) **coarse**: every corpus keeps its 11 most frequent first units and its 11 most frequent last units, with
    the rest pooled into a twelfth category. All corpora then have K = 12.
  - Not used: the excess divided by the null mean, which is mostly plug-in bias and favours small alphabets.
  - The audit's synthetic check: at 3,187 pairs the raw excess recovers 0.98–0.99 of a true 0.085 bits at K = 20,
    0.86–0.95 at K = 35 and 0.85–0.88 at K = 50. The raw scale favours small alphabets slightly; the coarse scale
    removes that.
- **Two unit choices for A:**
  - EVA glyph units (ch, sh, cth … as one unit; PHASE_791's choice);
  - single EVA characters (c and h separate).
  - Nobody knows what a Voynich unit corresponds to, so a label must hold under both.
- Descriptive:
  - H (sharing between halves of the vocabulary), with its z;
  - D (written direction);
  - T1 (each ordered pair once, equal counts);
  - T2 with unequal counts, as in PHASE_792;
  - T2 / J, for texts whose J has z ≥ 4;
  - J without junctions whose joined form is an attested word, equal counts (for A: attested anywhere in the ZL
    manuscript);
  - the **re-chunked stream**: each segment's letters re-split at random with its own word lengths, so most
    "junctions" fall inside words;
  - the NFC variant;
  - the primary texts on **Currier B's skeleton** (one segment each, texts of 17,016 words or more) beside B's own
    values;
  - A with uncertain spaces split.

Currier A is re-measured on the same code path: 5,000 draws for the EVA-glyph-unit version, 1,000 for the others.
A's J is known (+0.085). Its T2 at equal counts, its coarse values and its EVA-character values have not been
computed.

## Decision rules
For each question, for each unit choice of A, and on each scale, A's value is placed among the primary texts'
values with a margin m = 2 · SD_seg · √(1 + 1/k) + λ. Here:
- **SD_seg** is the pooled between-segment SD of that statistic over the four-segment texts, measured in the run. It
  stands in for A's own sampling SD; A's bootstrap SD of J was about 0.009 bits.
- **k** is the segment count of the extreme text compared against.
- **λ** = 0.001 bits is the band null's leniency under A's exact position profile, rounded up from the calibration
  worlds of PHASE_791 (mean J excess +0.0009) and PHASE_792 (mean T2 excess +0.0004). On the normalised scale it
  is λ divided by A's normaliser.

A's placing on each scale:
- **ABOVE EVERY LANGUAGE TEXT** if A > max + m;
- **BELOW EVERY LANGUAGE TEXT** if A < min − m;
- **AT THE TOP EDGE OF THE RANGE** if |A − max| ≤ m; **AT THE BOTTOM EDGE OF THE RANGE** if |A − min| ≤ m (within
  sampling error of the extreme text);
- **WITHIN THE RANGE OF LANGUAGE TEXTS** otherwise. A's rank and the texts above it are reported.

The question's label:
- if all six placings (2 unit choices × 3 scales) agree, that label;
- if the three scales agree within each unit choice but the two unit choices differ, **DEPENDS ON UNITS**;
- otherwise **DEPENDS ON SCALE**.

Q1 uses J; Q2 uses T2 (equal counts).

## Readings fixed in advance (on this statistic only)
| Q1 \ Q2 | ABOVE | TOP EDGE | WITHIN | BOTTOM EDGE / BELOW |
|---|---|---|---|---|
| **ABOVE** | Larger than in every language text, both overall and among junctions without the frequent words. | Larger overall than every text; among junctions without frequent words at the top of the language range. | Larger overall than every text; without the frequent words within the language range. | Larger overall; weak or absent without the frequent words (the opposite of PHASE_792; would signal a fault). |
| **TOP EDGE** | At the top of the range overall; without the frequent words beyond every text. | At the top of the range on both. | At the top of the range overall; ordinary without the frequent words. | — (as left) |
| **WITHIN** | Ordinary overall; **without the frequent words larger than in every language text**: A differs from language in where its coupling sits, not in its size. | Ordinary overall; at the top without the frequent words. | Ordinary for written language on both. The texts above A are named. If they share a feature (for example sandhi written across word boundaries), that is stated as descriptive. | Ordinary overall; weaker than language without the frequent words. |
| **BOTTOM EDGE / BELOW** | — | — | Weaker than language overall. | Weaker than language on both. |
| **DEPENDS ON SCALE / UNITS** | No reading on that question; the scales or unit choices that disagree are reported. | | | |

- A claim about how much of the coupling sits in the frequent words (a ratio) is made only descriptively, from
  T2 / J. The labels are about T2's size, not its share.
- No reading about meaning in either direction. A cipher, a notation or a generated text could fall anywhere on
  this statistic.

## Dry run (before the lock): passed
Every text's words are shuffled through the whole text before layout, and A's interiors are permuted (100 draws
per segment, 300 for A). The dry run reads no real word order. Results are in `results/dryrun/`.
- **Null behaviour.** Over the 117 primary segments, J has z mean +0.09, SD 0.89, maximum +2.83; T2 at equal counts
  has z mean +0.08, SD 0.91, maximum +2.21. At the smallest p the 100 draws allow, J fires in 2 of 117 and T2 in 0 of
  117. The coarse forms, H, T1, the descriptive texts, the NFC variant and the B-skeleton layout behave the same:
  z SD between 0.8 and 1.2, and at most 3 of up to 117 at the smallest p.
- **A, permuted.** J −0.003, T2 −0.002, both near zero. Junction counts: real-order layout 1,615 against 1,619 in
  the null, subsampled to 1,431.
- **Positive control.** The re-chunked stream gives J excesses of +0.22 to +0.68 bits in every segment.
- **Between-segment SD under the null:** J 0.0044, T2 0.0089. The locked run measures its own.
- **Inclusion rule.** 37 primary texts in 19 languages. The Quran (45.5% of written characters dropped) and both
  Sanskrit texts (40.0% and 42.7%) fall under rule 3. Pinyin falls under rule 2. The Kaqchikel text (4.3%, digits
  used as letters) stays in.
- **Memory.** About 2.3 GB in total (4 workers), with 11 to 12 GB free.

## Blindness
- The dry run's per-text table and labels come from shuffled texts and carry no information about real order.
- A's J is known; its T2 is known only at unequal counts (+0.079).
- No junction statistic of this phase has been computed on any reference text in its real word order.
- PHASE_764 computed a different statistic on this corpus: raw plug-in MI at folio scale, 200–400 pairs, dominated
  by estimator bias. Compared with Currier B, B exceeded most meaningful chunks (AUC 0.78), but 63% of the chunks fell
  within B's band. That result is known and does not fix the values here.
- Looked at, all order-free: text sizes and segment counts; about 25 lines of each Antidotarium file (read by the
  auditor); the first lines of seven corpus texts (to check scripts and encodings).

## Run and crash rule
`python scripts/run793.py --dry`, then, after tag `phase793-lock`, `python scripts/run793.py --locked`, once.
- The script refuses to run if the tag is missing, a locked file has changed, the corpus zip has another SHA-256, or
  the final results file exists.
- Results are written to a `.partial` file and renamed at the end.
- If the locked run crashes, the fault is fixed without changing any statistic, rule or seed. The fix and the
  crashed partial file (renamed `…_crashed.json`) are recorded here, and the run is made again once.

## Limits
- One letter is not one Voynich glyph unit. The two unit choices for A and the three scales bound this; they do not
  remove it.
- The reference texts are mostly printed or modern editions, many of them New Testaments. Spelling is regularised;
  medieval abbreviation appears only in the "abbreviated Latin" versions. Junction behaviour in a 15th-century
  manuscript of the same language may differ.
- Laying a running text onto A's lines treats each line as a stretch of running text. If A's lines are separate
  entries, A's junctions all fall within an entry. The same holds for every text.
- Inclusion rule 3 removes scripts whose cleaning would drop vowel signs or vowel points. Those texts appear
  descriptively under both cleanings.
- SD_seg is measured on language texts and stands in for A's sampling SD. A's lines are not a random sample of a
  longer text.
- Gibberish improvised by people (the other half of the Gaskell & Bowern data) is too short to fill A's skeleton
  (PHASE_764 compared it with B at folio scale).

## Revision record
- **v1 → v2 (design audit, lean-expert; no junction statistic had been computed on any real order).** Required
  edits:
  1. **Applied.** T2 at equal junction counts (`filtered_equal_n`).
  2. **Applied.** The fixed SD sentence removed; the margin taken from the run's between-segment SD.
  3. **Applied.** The leniency λ added to the margin.
  4. **Applied.** A placed with EVA characters as well, and the DEPENDS ON UNITS label added.
  5. **Applied.** The coarse scale added; the null-mean normaliser rejected, with the reason.
  6. **Applied.** The Antidotarium texts made descriptive.
  7. **Applied.** The readings table completed, with every reading limited to this statistic and Q2 read as size,
     not share.
  8. **Applied.** An inclusion rule fixed (syllable-spaced text; dropped-character share), with the per-text table
     printed in the run.
  9. **Applied.** Partial-file writing and the crash rule.

  Optional edits:
  - **Adopted:** per-language extremes; a log of K, the cut, N and the segment SD; A with uncertain spaces split;
    index-permutation shuffle in the dry run; the blindness note.
  - **Covered differently:** the K-dependence check, done by the auditor on synthetic data (results above).
  - **Not adopted:** a cut matched on remaining junctions (equal-count subsampling addresses the same bias); the T2
    normaliser on the T2 subset.
- The first dry run was stopped twice: it used too much memory (each worker loaded the whole corpus), and then a
  peer session needed quiet time on the machine. Nothing from it was used. Workers now receive only their slice.
