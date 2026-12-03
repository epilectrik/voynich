# PHASE_793 — Is Currier A's word-junction coupling ordinary for written language?

**Status:** COMPLETE (bookkeeping done in v7.48, 2026-12-02). Registered as C2108 (Tier 2). A lean-expert check of
the registry wording against the locked results was run before registration.

**Question.** PHASE_791/792 found that inside Currier A lines a word's last glyph unit predicts the next word's first
unit (J excess +0.085 bits), mostly outside the frequent words (+0.079). Is that unusual, or ordinary for written
language measured the same way?

**Design.** External comparison (`PRE_REGISTRATION.md` v2).
- **Reference set.** 37 natural-language texts in 19 languages from the Gaskell & Bowern (2022) meaningful corpus,
  selected by a fixed inclusion rule. Each text was laid word by word onto Currier A's exact 647-line skeleton:
  3,187 junctions per segment, up to 4 segments per text.
- **Measurement.** The texts were measured by the code that measured A, with the same band-permutation null and
  1,000 draws per segment.
- **Questions.** Q1: J (size). Q2: T2, the junctions in which neither word is among the most frequent words, with the
  frequent-word share matched to A's 29.4% and junction counts equalised between the real order and the null.
- **Label rule.** Each placing is made on three scales (raw bits; normalised by the smaller edge-unit entropy; a
  coarse 12 × 12 unit table) and for two Voynich unit choices (EVA glyph units; single EVA characters). It counts as
  above or below every text only beyond a margin of 2 × the between-segment SD plus the null's leniency.
- **Lock.** Tag `phase793-lock` (98179fa8), after a lean-expert design audit. Nine required edits, all applied;
  the most important was equal junction counts for T2. Dry run passed.
- **Blindness.** The reference side was blind. A's J was known; A's equal-count T2, its coarse values and its
  EVA-character values were not.

## Results (locked rules)

| | A (glyph units) | A (EVA characters) | 37 language texts: median | range | A's rank | Verdict |
|---|---|---|---|---|---|---|
| **Q1 J**, raw | +0.0847 | +0.0794 | +0.0577 | +0.018 to +0.182 | 7 / 38 (11 / 38) | |
| normalised | +0.0336 | +0.0315 | +0.0178 | +0.005 to +0.060 | 6 / 38 | |
| coarse | +0.0774 | +0.0767 | +0.0443 | +0.009 to +0.170 | 6 / 38 | **WITHIN THE RANGE OF LANGUAGE TEXTS** |
| **Q2 T2**, raw (equal counts) | +0.0799 | +0.0725 | +0.0379 | +0.004 to +0.178 | 4 / 38 (6 / 38) | |
| normalised | +0.0317 | +0.0288 | +0.0127 | +0.001 to +0.057 | 4 / 38 | |
| coarse | +0.0641 | +0.0731 | +0.0236 | −0.005 to +0.131 | 4 / 38 | **WITHIN THE RANGE OF LANGUAGE TEXTS** |

All twelve placings agree. Between-segment SD (pooled, 25 four-segment texts): J 0.017 bits, T2 0.016 bits.

**Texts above A on raw J:** Tagalog New Testament (+0.182), Tagalog technical wiki (+0.169), Greek *De odoribus*
(+0.134, one segment), English *Secreta Alberti* (+0.116), English KJV (+0.088), modern English New Testament
(+0.085). Per language, largest values: Tagalog +0.182, Greek +0.134, English +0.116, Italian +0.081, Kaqchikel
+0.081, French +0.079, Spanish +0.079, Maori +0.079, Arabic +0.068 …; Latin is lowest (Pliny +0.018, Vulgate
+0.027 to +0.036).

**A re-measured at equal counts.** T2 +0.0799 (z +8.6; 1,656 junctions in the real order against 1,632 in the null,
both subsampled to 1,433). PHASE_792's unequal-count value was +0.0794. The correction is negligible for A, as
predicted.

## Descriptive
- **What carries the coupling in language.** In language texts too, most junction coupling lies outside the frequent
  words: T2 / J has a median of 0.73 (interquartile 0.60–0.83, range 0.28–1.33) over the 35 texts with J z ≥ 4. A's
  0.94 ranks 7th of 36. PHASE_792's "not carried by the frequent words" is ordinary for language.
- **Sharing across the vocabulary (H).** A's z of +15.3 is above every language text, by a small margin: Tagalog New
  Testament +14.2, Greek *De odoribus* +13.6, Tagalog wiki +10.4, Swahili +6.4; the median is +1.0. Same number of
  junctions throughout; no margin rule applied.
- **Written direction (D).** A's +0.091 ranks 3rd of 38, behind the two Tagalog texts (+0.136, +0.118). Most
  language texts sit near zero (median +0.000). So does Greek *De odoribus* (+0.082).
- **Junctions whose join is an attested word.** 7.3% of A's junctions join into a word attested in the ZL
  manuscript (for example *s aiin* → *saiin*). The language texts' median is 0.7% (maximum 11.3%). Without those
  junctions A's J falls by 0.021, to +0.063 (rank 15 of 38). In the language texts it falls by a median 0.001
  (maximum 0.019). Two possible readings, which are not separated here:
  - some of A's spaces fall inside words;
  - A's vocabulary is combinatorial enough that joins of two words are often attested by chance.
- **Spaces are not arbitrary breaks.** Re-chunking each text's letters at random with its own word lengths gives J
  excesses of +0.26 to +0.66 bits, far above A and above every real text. A's spaces behave like word boundaries in
  this respect, not like random cuts in a letter stream.
- **A's other forms.** With uncertain spaces split, J rises to +0.119 and T2 to +0.088; the commas often join
  pieces of one word.
- **Currier B (its own skeleton, beside the 25 texts long enough for it).**
  - J +0.183 ranks 1st, level with Tagalog (+0.181); the next text is +0.107.
  - Normalised (+0.085 against Tagalog +0.059) and coarse (+0.180 against +0.158), B is above every text.
  - T2 +0.138 is 2nd, behind Tagalog (+0.161).
  - H z is +131 against a text maximum of +45.
  - One segment per text; no margin rule applied.
- **Texts outside the primary set.** With PHASE_764's cleaning, Sanskrit gives +0.034 to +0.041 and the Quran
  +0.062. With vowel signs and points kept, Sanskrit gives +0.144 to +0.150 and the Quran +0.102. The written sandhi
  becomes visible once vowel signs are units. Conlangs give +0.028 to +0.124 (Esperanto highest). Antidotarium
  Nicolai: Latin +0.076, Middle Dutch +0.095 (not clean text).

## Reading (pre-registered cell WITHIN / WITHIN)
- **On this statistic (last unit → first unit), Currier A's junction coupling is ordinary for written language, both
  in size and among junctions without the frequent words.** It sits in the upper part of the range: 4th to 11th of
  38 depending on question, scale and units.
- The texts above A share no single feature:
  - The two Tagalog texts lead on every measure, including direction and sharing across the vocabulary. Tagalog
    writes a linker whose form depends on the end of the preceding word (*-ng* after a vowel, *na* after a
    consonant). This is a junction rule in the spelling; it is a descriptive note and was not tested.
  - The English texts lead through J and T2, not through direction.
- A ranks higher on direction (D, 3rd) and on cross-vocabulary sharing (H, 1st) than on size. In those respects it
  resembles the Tagalog texts more than the European ones. These are descriptive placings without a margin rule.
- Nothing here is a statement about meaning. A cipher, a notation or a generated text could fall anywhere on this
  statistic. A placing inside the language range does not show that A is language.

## What it changes
- **PHASE_791/792 are not evidence of anything unusual.** A's word-junction coupling, including its spread beyond
  the frequent words, is of a size and kind that ordinary written languages show. (An informal expectation stated
  before this phase, that language coupling sits mostly in function words, was wrong: the median language text
  keeps 0.73 of it outside them.)
- **For Currier B** the descriptive picture differs: B is at or above the top of the language range on every scale,
  level only with Tagalog on raw J. A test for B with B's own margin rule would be a separate phase.
- **The attested-join excess** (7.3% of A's junctions against 0.7% in language) is a lead for the word-boundary
  question (uncertain and possibly missed spaces). It is not a result.

## Limits
- One letter is not one Voynich glyph unit. Two unit choices and three scales bound this; they do not remove it.
- The reference texts are mostly printed or modern editions, many of them New Testaments. Medieval manuscript
  spelling, with its abbreviations, is represented only by the abbreviated-Latin versions, which sit low.
- The margin uses the between-segment SD of language texts as a stand-in for A's sampling SD.
- Three texts were excluded from the primary set by the cleaning rule (Quran, two Sanskrit). With their vowel signs
  kept, Sanskrit would sit above A on raw J.
- Descriptive placings (H, D, B) carry no margin rule and no correction.

## Not done
- Bookkeeping for PHASE_791–793 (constraint rows, scope note on C2025, status brief, push).
- A test of B against the language range with its own pre-registered margin.
- The attested-join lead: compare with Voynich-like combinatorial vocabularies, or with the uncertain-space marks.

## Files
- `PRE_REGISTRATION.md`: design, inclusion rule, decision rules, dry run, revision record.
- `scripts/ref793.py`, `run793.py` (reuse `wp792.py`, `wj791.py`).
- `results/phase793_log.txt`, `phase793_results.json`, `phase793_stdout.txt`; `dryrun/`.
- Reference corpus: `external/gaskell-bowern/data/meaningful.zip` (git-ignored; SHA-256 in the pre-registration).
