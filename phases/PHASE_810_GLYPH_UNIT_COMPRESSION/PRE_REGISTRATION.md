# PHASE_810 — Does the character-compression contrast (C2015) survive glyph units?

**Status:** PRE-REGISTERED 2026-12-10, written and committed before any glyph-unit or n-gram figure was computed on any corpus.
**Type:** re-measurement of a Tier-2 constraint (C2015). Descriptive, with a pre-declared reading. No new constraint is proposed from this phase; the possible registry outcome is a scope note on C2015, applied only at bookkeeping with the user's word.

## 1. Question

C2015 (Tier 2): with masked character LMs (PHASE_691.6), bits per character divided by log2 of the alphabet size is 0.207 for Voynich (H track, EVA letters), 0.362 for Latin (SISMEL) and 0.299 for English (Brunschwig 1512 translation): "Voynich is approximately 2× more compressible at the character level."

EVA writes some single glyphs as several letters: the benches ch and sh, the benched gallows cth, ckh, cph and cfh, and the minim groups (in, iin, ir, ...). A letter inside such a group is largely predictable from its neighbours by spelling. A two-sided (masked) predictor gets those letters almost free, as does a one-sided one for the second letter. This is the transliteration-unit artifact (memory note `feedback_transliteration_unit_artifact`; C1440, C1209, C1207, C521).

**How much of the C2015 contrast is left when Voynich is counted in glyph units?**

## 2. Corpora

All text is reduced to words of lowercase a–z. Lines are kept as units.

| Corpus | Source | Notes |
|---|---|---|
| VOY-ALL (primary) | H track via `scripts/voynich.py`. Labels, uncertain (`*`) tokens and empty words excluded. Lines grouped by `line_key` and ordered by `line_seq`. | Split by folio, using the PHASE_691 split (`data/split_assignment.json`, seed 691). Folios missing from it are assigned by crc32 in the same proportions. |
| VOY-B (secondary) | The Currier B subset of VOY-ALL | Same folio split |
| LAT-691 | The PHASE_691 Latin corpus (the C2015 Latin) | Lines pooled in file order |
| ENG-691 | The PHASE_691 English corpus (the C2015 English) | Lines pooled in file order |
| LAT-EBEN | Ebendorfer, *Chronica Austriae* (Latin, 15th c., edition text) | |
| LAT-PICC | Piccolomini, letters vol. 1, 1431–1445 (Latin, 15th c., OCR of edition) | |
| GER-BR1500 | Brunschwig 1500 (early New High German, corrected text) | Page markers removed |
| ITA-DANTE | Dante, *Inferno* (Italian verse) | |

**Excluded on a look at sample text, before any figure:**
- Codicillus Latin: a diplomatic transcription with editorial brackets and `[?]`.
- Mesue *Liber primus* and Rupescissa 1561: heavy OCR noise; Rupescissa reads long s as f.
- Caesar BG I: about 9K words, too short.
- Antidotarium Nicolai: about 19K words, short even for the B size.

**Normalisation (all NL corpora):**
- NFKD, combining marks stripped; ſ→s, ß→ss, æ→ae, œ→oe; lowercase.
- Words are a–z runs, so an elided apostrophe splits a word, as in the PHASE_691 builder.
- Lines are split on `. ! ? ;` and newlines, and kept if they have 3–30 words (PHASE_691 rule). Page-marker lines (`--- Page n ---`) are dropped.

**Size and split:**
- Each NL corpus is a contiguous run of lines starting 10% into the source. It is extended until its word count equals VOY-ALL's (the PHASE_691 corpora: all of their lines, if they fall short).
- Lines are grouped into blocks of 20 (the folio analogue). Blocks are assigned to train, validation and test at random (seed 810), in proportions matching VOY-ALL's per-split word shares.
- The PHASE_691 Latin and English corpora were split at random by line in PHASE_691. Here they get the same block split as the other NL corpora, applied to their pooled lines.
- **B secondary:** every NL corpus is truncated to VOY-B's word count (contiguous from the start of its run), with the same block procedure.

## 3. Voynich segmentations

Units are read left to right, longest match first, within each word.

| Code | Units merged | Role |
|---|---|---|
| G0 EVA | none: one unit per EVA letter | as C2015 |
| G1 BENCH | `cth ckh cph cfh ch sh` as single units | sensitivity |
| **G2 BENCH+MINIM** | G1, plus every i-run with its following n, r, l or m as one unit (in, iin, iiin, ir, iir, il, im, ...); an i-run with no such follower stays letter by letter | **primary** |
| G3 MAX | G2, plus e-runs of length ≥ 2 (ee, eee, ...) as one unit | stress test (ee is usually read as two glyphs) |

NL corpora are always scored letter by letter. Their digraphs (qu, sch, th) are written as separate letters in the originals, so they are content, not transliteration.

## 4. Estimators

Every estimator is fitted on train, has its hyperparameters chosen on validation, and is reported on test. The unit stream for each line is: content units, with a space unit between words, then an end-of-line unit.

**Causal estimator:**
- Interpolated Kneser–Ney over units, orders 1–8, with a per-order discount D = n1 / (n1 + 2·n2) from count-of-counts (continuation counts below the top order). Where count-of-counts gives D < 0.1 (a table with no singletons, at low orders with small alphabets), D is set to 0.1 so that unseen units keep non-zero probability (found when checking normalisation on synthetic text, before any corpus figure). The base is a uniform floor over the vocabulary plus one out-of-vocabulary slot.
- The order is chosen on validation by total bits.
- It reports:
  - **bits per content unit:** the cost of predicting the non-space, non-end units, divided by their number;
  - **bits per word:** all costs, including spaces and line ends, divided by the number of words.

**Cloze estimator** (the two-sided analogue of the PHASE_691 masked LM):
- P(x | k units left, k units right) is interpolated recursively down to the unigram: P_k = (c(L,x,R) + β·P_{k−1}) / (c(L,·,R) + β). The unigram has add-0.5 smoothing over the content vocabulary.
- k ∈ {1, 2, 3, 4} and β ∈ {0.25, 0.5, 1, 2, 4, 8, 16} are chosen on validation.
- Only content units are scored. Their context includes spaces and line edges, padded beyond the line.

**Reference quantities:**
- h1: the unigram entropy of content units (train plug-in).
- V: the number of distinct content units in the whole corpus.

**Ratios:**
- **causal/h1** and **cloze/h1** (primary normalisation): the share of single-unit uncertainty left after context.
- cloze/log2 V (the PHASE_691 normalisation): secondary, because V counts rare units and moves with segmentation.

**Uncertainty:** 95% block-bootstrap intervals (1,000 resamples of test folios or blocks) for every test-set ratio, with h1 held fixed.

## 5. Pre-declared reading

1. **Instrument check, run first.** On G0 (EVA), the n-gram cloze/log2 V must reproduce C2015's direction: VOY-ALL below both LAT-691 and ENG-691.
   - If it does not, the n-gram instrument differs from the PHASE_691 LM. The glyph-unit figures are then reported descriptively, and no reading about C2015 is drawn without a transformer re-run.
2. **Primary call** on VOY-ALL G2, using both ratios over h1, against the six NL corpora:
   - **SURVIVES IN GLYPH UNITS:** Voynich lies below every NL corpus on both ratios.
   - **UNIT EFFECT:** Voynich lies inside or above the NL range (min–max of the six) on both ratios.
   - **MIXED:** any other case; the report names which ratio stays below.
3. **Size of the gap.** For each ratio, report gap = median NL ratio / Voynich ratio at G0 and at G2, and the share of the G0 excess removed by G2: 1 − (gap_G2 − 1) / (gap_G0 − 1).
   - **Corpus caveat, recorded after building the corpora and before any figure.** The LAT-PICC run contains lines of German editorial apparatus, and LAT-691 contains some vernacular fragments, as in PHASE_691. The primary call is also reported without LAT-PICC (five NL corpora). If the two calls differ, both are given. LAT-691 stays in because it is the C2015 corpus.
4. **Descriptive, with no call:**
   - G1 and G3 (sensitivity);
   - cloze/log2 V at every segmentation;
   - bits per word: in principle independent of segmentation, so it checks that a unit choice has not degraded the model;
   - the VOY-B secondary.

**Scope.** This phase tests the character-level compression contrast only. C2016 (the U-shaped position entropy from the same LMs) is not re-tested here. The NL "range" comes from six corpora in four languages, all in edited or modern-print spelling. Abbreviated manuscript Latin is not represented, and that is a limit of the comparison.

## 6. Bookkeeping

Run once with `scripts/entropy810.py` after the corpora are built by `scripts/build_corpora810.py`. Results go to `results/`. A lean-expert results check follows before the write-up (`INDEX.md`).
