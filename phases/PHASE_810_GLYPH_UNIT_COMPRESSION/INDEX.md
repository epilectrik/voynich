# PHASE_810 — Character compression in glyph units (re-measurement of C2015)

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). No constraint row. C2015 Tier 2 → 3 (option (b): a named flaw, declared deviation from §5.1, null-driven; route back: the §5.1 transformer re-run with a fit gate); pointer notes on C2032, C2033 and C2055; the review flags on C2022 and C2016 recorded as OPEN, tiers unchanged. C2015 removed from the basis of the natural-language exclusion in STATUS_BRIEF §4, `CORE/frozen_conclusion.md`, `CORE/falsifications.md` and `CORE/model_boundary.md` (C132 kept; C2022 under its flag). The R17 edit to `SPECULATIVE/engineered_substrate_triad.md` was not made: that file carries uncommitted changes outside this bookkeeping. No lock tag: the pre-registration was committed (503cb23e) before any entropy figure was computed. The status lines below are as recorded at the run.

**v7.51 (PHASE_819–820):** both review flags closed (C2016 and C2022 now Tier 3). Inherited build fault (PHASE_819 results check E1; PHASE_820): `build_corpora810.raw_lines` rejoins print-line hyphenation only for `-` and `¬`, so GER-BR1500 (459 `=` line ends, and about 1,760 detected unmarked breaks, recall on marked breaks 0.42) keeps line-end word fragments. This record's GER-BR1500 figures use that build; their effect on the C2015 decision is not assessed (C2015 was demoted on other grounds).

**Status:** RUN COMPLETE 2026-12-10. The write-up was revised after the lean-expert results check (`results/audit/lean_results_check.md`): the locked reading stands, and the must-fixes R5–R7 and should-fixes R3, R4, R9–R11, R15 and R17 are applied. Bookkeeping is not done. C2015 decision: option (b), demote to Tier 3 (decided 2026-12-10 under the user's delegation; see the last section).

**Records:**

- Pre-registration: `PRE_REGISTRATION.md`, committed 503cb23e before any entropy figure was computed.
- Scripts:
  - `scripts/build_corpora810.py` builds the corpora;
  - `scripts/entropy810.py` is the registered run;
  - `scripts/diag810_p691.py` is a post hoc diagnostic;
  - `scripts/posthoc810_checks.py` holds post hoc checks R3 and R8 from the results check.
- Results:
  - registered run: `results/entropy810.json` and `.txt`, plus `results/run810_log.txt`;
  - post hoc: `results/posthoc/`;
  - audit: `results/audit/`.
- Raw results were committed before the write-up (3746774f).
- `data/` is not committed. `build_corpora810.py` regenerates it deterministically, and `data/build_report.json` is committed.

**Implementation details not in §4:**

- Kneser–Ney discounts take a 0.5 default when a table has neither singletons nor doubletons. This affects only the unigram tables; their totals are in the tens of thousands, so the effect is negligible (R1).
- The 0.1 discount floor in §4 never binds on these corpora; every discount from order 2 up is 0.39–0.85.

## Question

C2015 (Tier 2) reports that Voynich is "approximately 2× more compressible at the character level" than matched natural language. The measure is masked-transformer bits per EVA letter divided by log2 of the alphabet size: Voynich 0.207, Latin 0.362, English 0.299 (PHASE_691.6).

EVA spells some single glyphs as several letters: ch, sh, cth/ckh/cph/cfh, and in/iin/ir and similar. **How much of the contrast survives when glyphs are counted as units?**

## Locked reading (as pre-registered)

1. **Instrument check: FAIL.** The full-size set is primary, as §5.2 implies. With the n-gram cloze estimator, G0 (EVA) cloze/log2 V is:
   - Voynich 0.228 [0.207, 0.254];
   - LAT-691 0.271;
   - ENG-691 0.188 [0.175, 0.200].

   This is not a near miss: the Voynich and English intervals do not overlap.
2. **Consequence.** Under §5.1 the n-gram instrument differs from the PHASE_691 LM. **The glyph-unit figures are descriptive, and no reading about C2015 is drawn from this phase's registered run.** The "UNIT EFFECT" lines the script prints are descriptive only.
3. **B-size secondary.** It passes the instrument check only as a tie on 8 test folios: Voynich B 0.212 [0.188, 0.245], ENG 0.219 [0.200, 0.239], LAT 0.300.

## Results (descriptive)

Full-size set: VOY-ALL has 37,429 words; each NL corpus has about 37,400.

| Corpus | Seg | V | h1 | Units/word | KN order | Causal bits/unit | Causal/h1 [95% CI] | Cloze k, β | Cloze bits/unit | Cloze/h1 [95% CI] | Cloze/log2 V |
|---|---|---|---|---|---|---|---|---|---|---|---|
| VOY-ALL | G0 EVA | 20 | 3.858 | 5.06 | 4 | 2.128 | 0.552 [0.530, 0.585] | 2, 8 | 0.984 | 0.255 [0.234, 0.285] | 0.228 |
| VOY-ALL | G1 bench | 26 | 3.873 | 4.54 | 4 | 2.410 | 0.622 [0.597, 0.672] | 2, 16 | 1.344 | 0.347 [0.318, 0.395] | 0.286 |
| VOY-ALL | G2 bench+minim | 39 | 3.859 | 4.23 | 4 | 2.602 | 0.674 [0.643, 0.726] | 2, 16 | 1.594 | 0.413 [0.381, 0.459] | 0.302 |
| VOY-ALL | G3 max | 42 | 3.986 | 4.10 | 4 | 2.670 | 0.670 [0.639, 0.719] | 2, 16 | 1.646 | 0.413 [0.382, 0.457] | 0.305 |
| LAT-691 | letters | 26 | 4.047 | 4.75 | 8 | 2.426 | 0.599 [0.584, 0.615] | 4, 2 | 1.274 | 0.315 [0.297, 0.335] | 0.271 |
| ENG-691 | letters | 26 | 4.178 | 4.52 | 8 | 2.035 | 0.487 [0.475, 0.499] | 4, 1 | 0.883 | 0.211 [0.196, 0.226] | 0.188 |
| LAT-EBEN | letters | 26 | 4.056 | 6.00 | 6 | 2.183 | 0.538 [0.525, 0.552] | 4, 2 | 0.969 | 0.239 [0.226, 0.252] | 0.206 |
| LAT-PICC | letters | 26 | 4.058 | 5.67 | 6 | 2.449 | 0.603 [0.588, 0.620] | 4, 2 | 1.223 | 0.301 [0.281, 0.323] | 0.260 |
| GER-BR1500 | letters | 26 | 4.180 | 4.56 | 8 | 1.792 | 0.429 [0.407, 0.451] | 4, 2 | 0.873 | 0.209 [0.190, 0.227] | 0.186 |
| ITA-DANTE | letters | 23 | 4.012 | 3.92 | 6 | 2.529 | 0.630 [0.620, 0.640] | 4, 2 | 1.252 | 0.312 [0.299, 0.324] | 0.277 |

The intervals carry test-sampling variance only; training-set and selection variance are not included. Treat them as optimistic for between-corpus contrasts (R1).

**Placement against the six NL texts.** The NL range is the same with LAT-PICC left out.

- **G0 (EVA):** Voynich is inside the range on both ratios.
- **G1 (benches merged):**
  - causal/h1 is inside the range;
  - cloze/h1 is above the NL maximum, but the intervals overlap: 0.347 [0.318, 0.395] against 0.315 [0.297, 0.335].
- **G2 and G3 (benches and minim groups merged):**
  - cloze/h1 is above all six NL texts with separated intervals: G2 0.413 [0.381, 0.459] against the NL maximum, LAT-691, 0.315 [0.297, 0.335];
  - causal/h1 is at or just above the NL maximum (Dante). At G2 the intervals are separated by 0.003 (0.674 [0.643, …] against 0.630 […, 0.640]); at G3 they overlap.
  - The move past the NL texts therefore depends on counting the minim groups as single glyphs.
- **Robustness to NL digraphs** (post hoc, R8). Merging common NL digraphs raises NL cloze/h1 by only 0.007–0.015:
  - Latin qu/ae/oe/ch/ph/th;
  - German sch/ch/ck/qu;
  - English th/sh/ch/ph/wh/qu/ck.

  Voynich moves by 0.158 from G0 to G2. Scoring NL letter by letter does not explain the G2 cloze contrast.

**B-size secondary.** VOY-B has 23,096 words; the NL texts are truncated to match.

- At G0 both ratios are inside the NL range: causal/h1 0.528, cloze/h1 0.237.
- At G2:
  - causal/h1 (0.643) stays inside the range (Dante 0.667);
  - cloze/h1 (0.383 [0.345, 0.434]) is above the NL maximum but overlaps Dante (0.363 [0.346, 0.381]).

**Gap ratio and share removed (§5.3).** The gap ratio is the NL median divided by the Voynich value, at G0 and at G2. The share is the part of the G0 excess that G2 removes; a share above 1 means G2 removes more than the whole G0 excess.

| | Causal/h1 | Cloze/h1 | Cloze/log2 V |
|---|---|---|---|
| Full set, gap G0 → G2 | 1.03 → 0.84 | 1.06 → 0.65 | 1.02 → 0.77 |
| B size, gap G0 → G2 | 1.11 → 0.91 | 1.26 → 0.78 | 1.22 → 0.92 |
| B size, share removed by G2 | 1.83 | 1.84 | 1.35 |

On the full set the share is not meaningful: the G0 gap is about 1, so its denominator is near zero, and the script printed 6.0, 6.8 and 10.3.

**Bits per word** is 11.79–11.81 for Voynich at every segmentation. Its pre-registered role was this check: the unit choice redistributes information among symbols without changing the model's fit. Bits per word is not compared with the NL texts, because it scales mainly with letters per word (R15).

**Context length** (descriptive; consistent with C2018 and C2055, not new). Voynich's best Kneser–Ney order is 4 at every segmentation, against 6–8 for the NL texts (8 is the cap, reached in three corpora). Its best cloze window is 2 units each side, against ≥ 4 for the NL texts: 4 is the grid maximum, and an extended grid selects 6 for LAT-691 and ENG-691 (R2, R10). At about 37K words the best order also reflects how sparse the data are, not only how far back the source's dependencies reach.

## Post hoc diagnostics (written after the instrument check failed; not pre-registered)

**Estimator or corpus?** `diag810_p691.py` runs the same n-gram estimators on the PHASE_691 corpora with their own train, validation and test files. Those are the corpora C2015 used: labels included, NL lines split at random.

- The n-gram ordering is reproduced: cloze/log2 V is Voynich 0.228, Latin 0.274, English 0.190.
- **The failed check comes from the estimator, not the corpus build.**

**Like-for-like with PHASE_691.6** (R3, `posthoc810_checks.py`). The n-gram cloze is scored on exactly the positions `three_lm_comparison.py` scored: the first 300 test lines, the same truncation and the same content letters. The position counts are identical: 11,792, 12,804 and 11,453.

| Corpus | 691.6 transformer (bits/letter) | n-gram cloze, same positions | n-gram − transformer | Best bound, /log2 V |
|---|---|---|---|---|
| Voynich | **0.893** | 1.012 | +0.119 | 0.207 |
| Latin | 1.704 | **1.267** | −0.436 | 0.270 |
| English | 1.403 | **0.909** | −0.495 | 0.193 |

**What the bound argument covers** (R4).

- Each estimator's held-out cross-entropy bounds from above the test text's conditional entropy given that estimator's context. That entropy is at least H(letter | rest of its line). So for each corpus both figures are upper bounds on one common target, H(letter | rest of line), and the smaller one is the better estimate. This holds for the two-sided case and for a transformer bound on one corpus against n-gram bounds on others.
- On the best available bounds, EVA Voynich lies between English and Latin. Using C2015's own normalisation:

  | Ratio to Voynich | C2015 | Best available bounds |
  |---|---|---|
  | Latin | 1.75 | 1.30 |
  | English | 1.44 | 0.94 |

- A comparison of upper bounds does not order the true entropies.
- The "~2×" is not supported. A difference of about 1.3× from Latin remains, with Voynich lower.
- C2015's NL figures sit 0.44–0.49 bits per letter above an achievable bound on the same positions, while its Voynich figure is the better of the two bounds. The comparison estimators were not near the achievable bound on NL while near it on Voynich (unequal fit). The cause (training length, capacity or the masking objective) is not diagnosed.

**A possible reason for the unequal fit** (R12; a hypothesis, not shown here). Truncating the NL texts to B size loosens the n-gram NL bounds in 5 of 6 corpora. A data-limited estimator at about 38K words may sit closer to the entropy of a short-context source (Voynich) than to that of a long-context one (NL). If so, unequal convergence would produce a gap in C2015's direction.

**An undocumented later training** (R11).

- The working tree holds an uncommitted re-run of `three_lm_comparison.json`, dated 2026-06-14. It used retrained checkpoints, which are no longer on disk, and its validation losses differ from C2015's.
- In it the NL figures moved by 0.13–0.20 bits per letter (Latin 1.507, English 1.276) while Voynich moved by 0.003 (0.896).
- On the same positions its NL figures are still 0.24 and 0.37 bits above the n-gram.
- Its ratios (0.207, 0.321, 0.271) keep C2015's direction.

## What this says

1. **C2015's "~2×" is not supported.** This rests on the post hoc diagnostics and the descriptive G0 figures, not on the locked call.
   - On C2015's own corpora and scored positions, its NL figures are beaten by 0.44–0.49 bits per letter.
   - On the best available bounds, EVA Voynich lies between English and Latin.
   - On this phase's matched corpora, EVA Voynich lies inside the range of six NL texts.
2. **In glyph units, Voynich's per-glyph predictability from context is lower than in EVA letters.** This is descriptive.
   - On the cloze ratio it is lower than every NL text, once the minim groups are counted as glyphs.
   - On the causal ratio it is level with the least predictable NL text.
   - With benches merged alone, it stays within or near the NL range.
3. **Voynich's useful context is shorter.** This was already known (C2018, C2055).

**Limits:**

- The registered instrument (n-gram) is not C2015's transformer.
- A transformer re-run in glyph units, with a fit gate, would give C2015's own instrument a glyph-unit answer (R20).
- As an indication only: the transformer's like-for-like advantage on Voynich (0.12 bits per letter, about 0.14 per glyph) is smaller than the G2 distance to the NL cloze maximum (0.38 bits per glyph: 1.594 − 0.315 × 3.859). This assumes the advantage carries over from letters to glyphs, which is untested.
- Abbreviated manuscript Latin is not represented in the NL set.
- C2016 (the U-shaped position entropy) used the same transformers and is not re-tested here.

## Deviation from §5.1 (post hoc; for the user's decision)

§5.1 bars any reading about C2015 without a transformer re-run, and the pre-registration capped this phase's registry outcome at a scope note. The diagnostics above are post hoc. Acting on them in the demotion direction, while §5.1 would equally have barred a reading in C2015's favour, would be an asymmetric update unless it is declared and decided by the user.

The flaw is a named methodological one (unequal fit of the comparison estimators), not bare disagreement. It tests the same claim at the same layer, on the same corpora, the same scored positions and the same normalisation. The demotion would be null-driven, so the echo gate does not apply. That exemption does not override the pre-registration.

**Options:**

- **(a) Scope note only** (within the pre-registered ceiling). Note on C2015: "The contrast is not reproduced on the best available bounds. On the same scored positions a smoothed n-gram beats the PHASE_691 NL transformers by 0.44–0.49 bits per letter, while the transformer is the better bound on Voynich. On the best bounds, EVA Voynich lies between English and Latin (Latin/Voynich 1.30, English/Voynich 0.94, against 1.75 and 1.44) (PHASE_810, post hoc). Any tier change waits on a transformer re-run with a fit gate."
- **(b) Demote C2015 to Tier 3 now**, on explicit sign-off for the deviation, with the same row note. The project has demoted rows on exploratory evidence with human sign-off before (v7.49, PHASE_802).
- **(c) The §5.1 transformer re-run.** Pre-register it with a fit gate: train the PHASE_691 architecture on each corpus until its validation cloze is at or below the n-gram's on the same positions, or report that it cannot. Then score G0 and G2 on identical positions. This is the locked route to a tier decision. It needs GPU training.

**Decision (2026-12-10): (b).** The user delegated the choice. C2015 goes to Tier 3 at the next bookkeeping, with the row note from (a) minus its last sentence, plus: "Demoted on a named flaw (unequal fit of the comparison estimators; PHASE_810, post hoc, declared deviation from §5.1). Route back: the §5.1 transformer re-run with a fit gate."
- **Why not (a).** The post hoc check tests the same claim, on the same corpora, scored positions and normalisation, and it names a baseline flaw in C2015's own evidence. A Tier-2 row known to rest on an unequal comparison would keep feeding the rival-exclusion list as live (the stale-row failure).
- **Why not wait for (c).** The demotion does not claim the opposite (it does not say Voynich is as predictable as NL), so it needs no positive measurement. It only withdraws support that is shown to be unequal. Option (c) stays open as the route to restore the row, and nothing in this decision blocks it.
- **Asymmetry check.** §5.1 would equally have barred a pro-C2015 reading from this phase. The deviation is declared here, and it runs in the self-correcting direction. It is not used to support any new claim.
- **What still stands.** The natural-language exclusion in STATUS_BRIEF §4 keeps C132 (Tier 1). C2022 stays under its review flag below.

**Consequent edits at bookkeeping** (R17):

- **Rival-exclusion documents.** Remove C2015 from the basis of "natural language written one token per word: excluded" in STATUS_BRIEF §4, `CORE/frozen_conclusion.md`, `CORE/falsifications.md` and `CORE/model_boundary.md`. The remaining citations (C132, C2022) are not examined here.
- **Speculative triad and pointers.** Mark the C2015 axis in `SPECULATIVE/engineered_substrate_triad.md` as not reproduced, and add pointer notes to C2032, C2033 and C2055, which cite C2015 as a companion axis.

**Separate review flags** (whichever option is chosen):

- **C2022.** Its registry text cites C2015 in its combined support. Its own legs have no NL model fitted the same way: the TinyLlama leg compares with code, and the ByT5 leg compares real with shuffled Voynich.
- **C2016.** Its NL curves come from the same transformers. An n-gram cloze re-test by line position is cheap.
