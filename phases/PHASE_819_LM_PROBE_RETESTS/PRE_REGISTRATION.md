# PHASE_819 — Do the PHASE_691 language-model contrasts with natural language survive a fitted re-test? (C2016; C2022 leg 3)

**Status:** PRE-REGISTRATION v1 (2026-12-13), draft for a lean-expert design audit. Not locked.
- **Blindness.** No per-position bits of any real corpus and no ByT5 score of any real line have been computed by this
  phase. The smokes (§9) scored within-line letter shuffles and synthetic strings only.
- **Origin.** PHASE_810 (v7.50) demoted C2015 to Tier 3: the PHASE_691 transformers behind it fit the natural-language
  (NL) corpora worse than Voynich (unequal fit). It left open review flags on C2016 and C2022. The C2016 flag reads "an
  n-gram cloze re-test by line position is owed". This phase is that re-test, and a re-test of C2022's NL-contrast leg.
- **Design.** Fixed by the user (2026-12-13). Points the draft thinks may be wrong are listed in §11, not changed.

## 1. Question, origin and scope
- **C2016 (Tier 2).** "Voynich position-conditional entropy U-shape externally distinct from natural language."
  - **Measurement (PHASE_691.6, `three_lm_comparison.py`).** Masked character LMs, one per corpus. Each letter is
    masked with only its line as context, over the first 300 test lines per corpus.
  - **Position.** The letter's index among the line's letters (spaces excluded), with pos_frac = index / (L − 1),
    in 10 bins.
  - **U-signal.** Mean bits of bins 0 and 9 minus mean bits of bins 4 and 5: Voynich +0.281, Latin +0.091,
    English −0.066.
  - **NL "lines".** Sentence or clause chunks (split at `. ! ? ;` and newlines, 3–30 words), not physical lines.
  - **The flaw.** The NL curves come from the transformers that PHASE_810 found 0.44–0.49 bits per letter above an
    achievable bound on NL, while the Voynich figure was the better bound.
- **C2022 (Tier 2).** "Voynich has substantial learnable structure that contradicts natural-language priors."
  - Legs 1–2 (TinyLlama fine-tuning drop; ByT5 tells real from shuffled Voynich) make no NL comparison. They are not
    re-tested.
  - **Leg 3** carries the NL-contrast clause: ByT5-small bits per byte, real Voynich 6.96 against shuffled 6.65.
  - **Its flaws:**
    - n = 50;
    - the "shuffled" lines are not the real lines reordered: they are fresh lines of 8–15 tokens drawn from the whole
      corpus, while the real lines keep their own lengths;
    - no NL text was shuffled as a control.
- **Q-A (arm A).** With an estimator fitted to each corpus by its own validation selection (the best bound per corpus
  within PHASE_810's grid), and C2016's line-bounded context, is Voynich's U-signal above every NL corpus's?
- **Q-B (arm B).** With each line scored against the same line word-shuffled (paired: same words, same bytes), does
  ByT5 find real Voynich order less expected than its shuffle while every NL text shows the reverse?
- **Not tested:**
  - why Voynich lines are shaped as they are (C956, C357, C1430);
  - C2016's interpretive clauses ("SPEC-WORK-CLOSE", "line-as-instruction-block"), which are readings, not
    measurements;
  - C2022 legs 1–2;
  - a transformer re-run with a fit gate (the route back named for C2015).

## 2. Data
- **Arm A corpora.** PHASE_810's full-size set, from `phases/PHASE_810_GLYPH_UNIT_COMPRESSION/data/`.
  - `build_corpora810.py` builds it deterministically. `data/` is present and not committed; `build_report.json` is
    committed. Every file is checksummed at the lock.
  - All text is lowercase a–z words; lines are kept as units.

  | Corpus | Role | Test lines / units | Letters per test line (p10 / p50 / p90) |
  |---|---|---|---|
  | VOY-ALL (EVA letters, G0) | primary | 445 / 21 folios | 10 / 38 / 62 |
  | LAT-691 | NL | 400 / 20 blocks | 16 / 42 / 64 |
  | ENG-691 | NL | 400 / 20 | 18 / 36 / 60 |
  | LAT-EBEN | NL | 489 / 25 | 24 / 47 / 54 |
  | LAT-PICC | NL | 460 / 23 | 17 / 42 / 69 |
  | GER-BR1500 | NL | 540 / 27 | 15 / 31 / 38 |
  | ITA-DANTE | NL | 500 / 25 | 24 / 28 / 31 |
  | VOY-ALL__B | descriptive | 225 / 8 folios | 31 / 56 / 63 |

- **Lines.**
  - **VOY-ALL.** H track; labels, uncertain and empty words excluded; lines by `line_key` in transcript order. It
    holds Currier A, Currier B and AZC text: rings and radii count as lines.
  - **NL.** Chunks at `. ! ? ;` and newlines, 3–30 words.
    - LAT-691 and ENG-691 are the PHASE_691 corpora: clause chunks, pooled in PHASE_691's random line order.
    - The raw sources are also cut at the source's own newlines. Their "lines" are therefore mostly print-line
      fragments (LAT-EBEN, LAT-PICC, GER-BR1500) or verse lines (ITA-DANTE).
- **Splits.** PHASE_810's:
  - Voynich uses the PHASE_691 folio split;
  - NL uses blocks of 20 lines, assigned at random (seed 810) in VOY-ALL's word shares.
- **Arm B lines.**
  - **Eligible.** Test and validation lines with 5–30 words. VOY-ALL 683, LAT-691 623, ENG-691 662, LAT-EBEN 828,
    LAT-PICC 693, GER-BR1500 792, ITA-DANTE 927.
  - **Sample.** N = 300 per corpus without replacement, `random.Random(819300 + crc32(name) mod 100000)`.
  - **Text.** The words joined by single spaces, as PHASE_691's samplers do.
- **G0 lines.** PHASE_691's own samplers in `code_lm_probe.py`, imported unedited:
  - `voynich_lines(50)`: lines of ≥ 5 tokens from PHASE_691's `corpus_test.jsonl`, seed 691;
  - `shuffled_voynich(50)`: 8–15 tokens sampled from all PHASE_691 tokens, seed 691.

## 3. Arm A: statistic and call (`scripts/pos819.py`)
1. **Estimator.** PHASE_810's `Cloze` class, imported from `entropy810.py` unedited.
   - Fitted on train in G0 (EVA letters for Voynich, letters for NL).
   - (k, β) chosen on validation by total bits over k 1–4 × β {0.25, 0.5, 1, 2, 4, 8, 16}, with entropy810.run's
     construction and tie order. This is the fit gate: each corpus at its own best bound within PHASE_810's grid.
2. **Context.**
   - **Line-bounded (primary).** PHASE_810's own streams already end at the line: one stream per line, padded at both
     edges, with spaces in the context. This is C2016's setting, and PHASE_810's class supports it as it stands.
   - **Stream (descriptive).** A wrapper concatenates each folio's or block's line streams in order, with the
     end-of-line units kept, so the context crosses line ends. (k, β) are re-selected on validation the same way.
3. **Scored positions.** Every test-split letter, with PHASE_691's position rule:
   - content letters only, spaces excluded;
   - the 256-id truncation, and the skip of lines with fewer than 4 ids. Checked against PHASE_691's
     `encode_for_eval` on 5,000 synthetic lines: no mismatch.

   Each position's bits are the Cloze recursion at that position (`Cloze.bits` on one position). Per line, they must
   sum to `Cloze.bits` on the line.
4. **Statistic.** PHASE_691's `buckets()` and `u_shape_signal()`, copied verbatim (they are nested in its `main()`):
   - position bits pooled over lines, in 10 bins of pos_frac = index / max(1, L − 1);
   - an empty bin counts as 0.0;
   - U = (bin 0 + bin 9) / 2 − (bin 4 + bin 5) / 2.
5. **Uncertainty.** A unit bootstrap over test folios (Voynich) or blocks (NL), as PHASE_810's `boot_ci`:
   - 2,000 draws, with bins recomputed from pooled unit sums;
   - percentile 95% intervals for U and for every bin;
   - seed `default_rng((819100 + crc32(name) mod 100000, context))`.
6. **Call (primary: line-bounded context; VOY-ALL against the six NL corpora).**
   - **SURVIVES** iff Voynich's lower U bound exceeds every NL corpus's upper U bound.
   - **NOT REPRODUCED** iff Voynich's U point estimate is at or below the largest NL point estimate.
   - **PARTIAL** otherwise.
7. **Null.** No permutation null enters the call. The comparison class is six NL texts measured the same way. Gate A
   (§5) describes the instrument.
8. **Implementation check, run first in the locked run (fidelity).**
   - On each real corpus the wrapper must reproduce PHASE_810's G0 cloze fit in `entropy810.json`: (k, β), bits per
     letter to 1e-9, and the number of test letters. These are whole-split aggregates, known before this phase.
   - If any corpus fails, arm A is **DESCRIPTIVE** (no call).
   - On shuffled corpora the same match against `entropy810.run` is checked before the lock (§5).

## 4. Arm B: statistic and call (`scripts/byt5_819.py`)
1. **Model and scoring.**
   - **Model.** `google/byt5-small`, Hugging Face commit 68377bdc18a2ffec8a0533fef03b1c513a4dd49d, from the local
     cache. It was downloaded anonymously (token=False, telemetry off); 299,637,760 parameters, as PHASE_691.
   - **Score.** PHASE_691's `compute_byt5_bpc`, imported from `byt5_probe.py` unedited:
     - the source is one pad token;
     - the line's bytes and EOS are the teacher-forced decoder labels;
     - the score is the mean decoder cross-entropy, in bits per byte.
   - One line per forward pass; max length 512 bytes (no line reaches it).
2. **Device and precision.**
   - CUDA if `torch.cuda.is_available()`, else CPU with 4 threads. Idle priority.
   - **float32 everywhere.** PHASE_691 loaded float16 on CUDA. On CUDA, G0 is also run in float16 as a descriptive.
3. **Conditions per line.**
   - **real**;
   - **within (PRIMARY, paired).** The line's own words in a uniform random order (seeded). Identity permutations
     are not re-drawn; the number of unchanged strings is recorded;
   - **across (secondary).** The 300 lines' pooled words, shuffled and cut to each line's word count.
4. **Statistic.**
   - Per corpus, Δ_i = bpc(real_i) − bpc(within_i), and its mean.
   - A 95% percentile bootstrap over lines: 5,000 draws, seed per corpus.
   - A Wilcoxon signed-rank test: two-sided, scipy's default zero handling. Reported, not part of the call.
5. **Instrument check G0, run first.**
   - PHASE_691's comparison is re-run with its own samplers (`voynich_lines(50)`, `shuffled_voynich(50)`), in float32.
   - **Passes** iff the real mean is within 0.2 of 6.96 **and** the shuffled mean is within 0.2 of 6.65 (references
     6.9608 and 6.6491 from `byt5_probe.json`).
   - **Also recorded:** the sign of the difference, the Mann–Whitney p, the mean bytes of each sample, and float16
     on CUDA.
   - If G0 fails, arm B is **DESCRIPTIVE**: every statistic is reported and no call is made.
6. **Call (on Δ within).**
   - **HOLDS** iff Voynich Δ > 0 with its interval excluding 0, **and** every NL corpus has Δ < 0 with its interval
     excluding 0.
   - **FAILS** iff Voynich's interval includes 0 or lies below it, **or** Voynich Δ is at or below the largest NL Δ.
   - **PARTIAL** otherwise.

## 5. Gates (controls and synthetic strings only, before the lock; `scripts/cal819.py`)
- **Gate A (descriptive of the instrument).**
  - **Input.** The within-line letter shuffle of VOY-ALL and of ENG-691: full size, every split shuffled, word lengths
    kept.
  - **Measurement.** Fitted, selected and scored exactly as arm A's primary; U with its 95% unit-bootstrap interval.
  - **Expectation.** U near 0. A large U on a corpus's own shuffle means the estimator has an edge artefact. Its size
    is reported beside the call and nothing is subtracted.
  - **Wrapper check, on the same shuffles.** The wrapper must reproduce `entropy810.run`'s own (k, β) and bits per
    letter. Otherwise the code is fixed before the lock.
- **Gate B (pass / fail).** A sanity set of synthetic strings, 5 per group:
  - repeated-word strings (8–15 copies of one word);
  - random a–z-and-space strings of 60–150 characters (as PHASE_691's `random_chars`);
  - random printable-ASCII strings of 60–150 characters.

  **Passes** iff mean bpc is ordered repeated < random letters < random printable. If it fails, the phase stops for a
  fix before the lock; `run819.py` refuses to start without a passed gate B in `cal819.json`.
- **Also logged** (no bits): line-length distributions, arm B eligible counts, the environment and the device.

## 6. Expected outcome (written before any run)
- **Arm A: SURVIVES expected** (the user's expectation).
  - Voynich line edges carry their own vocabularies: C956 (192 of 334 tokens zone-exclusive, 2.72× shuffle) and
    C357 (lines 3.3× more regular than random).
  - C1430 (a token-information U at line boundaries) points the same way.
  - A SURVIVES could be helped by line-length composition (§11 Q1).
- **Arm B: no expectation.**
  - The pairing removes the length and sampling difference behind 6.96 against 6.65.
  - The smoke (§9) shows that difference alone gives a gap of the same sign on letter-shuffled lines.
  - Whether ByT5 finds Voynich's real word order less expected than a shuffle is open.

## 7. Pre-written readings
**Arm A**
- **SURVIVES.**
  > "With PHASE_810's cloze n-gram fitted to each corpus by its own validation selection and scored with line-bounded
  > context, Voynich's line-position U-signal is U [CI], above all six NL texts (largest NL upper bound, corpus).
  > C2016's contrast survives an equally fitted estimator."

  - **Registry:** C2016 stays Tier 2 with a re-measurement note giving the values, the estimator, the NL set and the
    gate A size.
  - **Wording limits:**
    - the note covers the measurement only, not C2016's interpretive clauses;
    - the NL "lines" are clause chunks, print-line fragments or verse lines;
    - the values are n-gram bits, not comparable with the transformer's.
- **NOT REPRODUCED.**
  > "With an equally fitted estimator, Voynich's U-signal (U [CI]) is at or below the largest NL value (U, corpus). The
  > excess in C2016 came with NL curves from transformers that fit NL worse than Voynich (PHASE_810)."

  - **Registry:** C2016 to Tier 3 on a named flaw (unequal fit), null-driven. Route back: a transformer re-run with a
    fit gate.
  - **Wording limits:**
    - Voynich's own U and profile are recorded;
    - never "Voynich lines have no U-shape";
    - C1430 (token information, a different layer) is not touched.
- **PARTIAL.**
  > "Voynich's U-signal is above every NL point estimate, but its interval reaches the interval of [named NL texts]."

  - **Registry:** a scope note on C2016 naming those texts; no tier change.
- **DESCRIPTIVE (the fidelity check failed).**
  - The wrapper did not reproduce PHASE_810's fit; no call.
  - **Registry:** the C2016 flag stays OPEN with the descriptive figures attached; the failure is diagnosed first.

**Arm B**
- **HOLDS.**
  > "Under ByT5-small, real Voynich lines cost more bits per byte than the same lines with their words shuffled
  > (Δ [CI], n 300), while six NL texts cost fewer than their shuffles (Δ range)."

  - **Registry:** C2022 kept with a scope note.
  - **Wording limits:**
    - the contrast is relative to ByT5's pretrained priors and its out-of-design scoring (§11 Q8);
    - it is not a fitted model of Voynich;
    - never "alien to natural language" or "constructed notation" on this leg alone.
- **FAILS.**
  - C2022 is restated to its supported core, legs 1–2: "Voynich has substantial learnable structure". The
    NL-contrast clause is demoted to Tier 3 (named flaws: unpaired, length-mismatched samples; no NL control).
  - **Rival-exclusion documents** (at bookkeeping, as PHASE_810 did for C2015): C2022 is removed from the basis of
    "natural language written one token per word: excluded" in STATUS_BRIEF §4, `CORE/frozen_conclusion.md`,
    `CORE/falsifications.md` and `CORE/model_boundary.md`. C132 remains.
  - **Wording limit:** never "Voynich is natural language"; this leg simply no longer separates it.
- **PARTIAL** (Voynich Δ > 0 and above every NL Δ, but at least one NL text without a clear reverse effect).
  - **Registry:** a scope note on C2022 naming those texts; no tier change.
- **DESCRIPTIVE (G0 failed).**
  - The instrument does not reproduce PHASE_691's numbers. The paired results are reported descriptively.
  - **Registry:** the C2022 flag stays OPEN with them attached.

**Both arms.**
- Neither arm bears on the Tier-0 sentence.
- Registry changes are applied at bookkeeping with the user's word.

## 8. Locked descriptives (same run; no call)
- **Arm A:**
  - per-bin profiles with intervals for every corpus;
  - the stream-context run for every corpus;
  - VOY-ALL__B (line and stream context);
  - line-length distributions in words and letters, test and all splits;
  - (k, β), bits per letter, positions and units per corpus.
- **Arm B:**
  - Δ against the across-line shuffle for every corpus;
  - bpc levels per condition;
  - per-line records;
  - G0's Mann–Whitney p, the bytes of each sample, the sign of the difference, and float16 on CUDA.

## 9. Exposure
- **Known before this phase:**
  - C2016's figures (U +0.281 / +0.091 / −0.066; Voynich bins 0, 4–5 and 9 at 1.055, 0.804 and 1.154);
  - C2022's figures, and `byt5_probe.json` in full (real 6.961, shuffled 6.649, char-permuted 7.451, Latin prose
    5.264, English prose 5.027, random 7.172);
  - PHASE_810's whole-split cloze figures and (k, β) per corpus, and its R3 like-for-like totals.
- **Computed by this phase before the lock:**
  - line counts and lengths (words, letters) per corpus, and arm B's eligible counts;
  - the position rule's check on synthetic lines;
  - a CPU timing on synthetic strings;
  - the smokes, on within-line letter shuffles (a quarter of the units for arm A; 10 lines per corpus for arm B):
    - **cal819 smoke, gate A.** VOY-ALL shuffle U +0.055 [+0.010, +0.174]; ENG-691 +0.024 [−0.093, +0.149]; k 1,
      β 16 for both; wrapper = entropy810.run on both.
    - **cal819 smoke, gate B.** 3.534 < 7.162 < 10.354.
    - **run819 smoke, arm A** (another shuffle seed). Shuffled VOY-ALL U +0.149 [+0.106, +0.276]; the six NL
      shuffles −0.090 to +0.063.
    - **run819 smoke, G0** (on the samplers' lines, letter-shuffled, 10 each). "Real" 7.86 against "shuffled" 7.38;
      mean bytes 52 against 62; float16 within 0.01 of float32.
    - **run819 smoke, arm B Δ (within).** Between −0.18 and +0.02 on n = 10.
- **Not computed:**
  - per-position bits of any real corpus;
  - any ByT5 score of a real line, G0 included. G0 scores PHASE_691's real lines, so it runs only in the locked run.

## 10. Procedure
1. Design audit (lean-expert) of this draft and the scripts.
2. Calibration (`cal819.py`): gates A and B. Any revision is logged.
3. Smoke (`PHASE819_SMOKE=1 run819.py`).
4. Lock: `run819.py --write-checksums`, commit, then tag `phase819-lock`. The checksum file covers:
   - the scripts, this file and `cal819.json`;
   - PHASE_810's eight corpora, `build_report.json`, `entropy810.py`, `entropy810.json` and `build_corpora810.py`;
   - PHASE_691's `byt5_probe.py`, `code_lm_probe.py`, `corpus_{train,val,test}.jsonl` and `byt5_probe.json`;
   - an environment line: Python, numpy, scipy, torch and transformers versions, and the model commit.

   `run819.py` refuses to run if the tag, the checksum file or a passed gate B is missing, or if any checksum differs.
5. One run (`run819.py`). It refuses to start if `run819.json` or `run819_log.txt` exists. Raw results are committed,
   then a lean results check, then the write-up.

**Interpreter.** `C:\Users\epilectrik\AppData\Local\Programs\Python\Python311\python.exe` (Python 3.11.4, torch
2.2.1+cu121, transformers 4.31.0, numpy 1.26.3, scipy 1.12.0). It is the only install with transformers: the default
pyenv Python and `.venv_gpu` lack it.

**Runtime and memory** (per-line and per-fit costs measured on the smokes at Idle priority; totals extrapolated):
- **Arm A.** 13 s for all 16 fits on a quarter of the units, so about 1–2 minutes at full size.
- **Arm B on CUDA.** 24 ms per line (210 smoke lines in 5 s), so about 3 minutes for 6,300 lines plus G0 (100 lines in
  float32, 100 in float16) and two model loads.
- **Arm B on CPU.** 270 ms per line (synthetic strings of about 65 bytes), so about 30 minutes.
- **Peak memory.** Host RSS 3.3 GB on CUDA (2.7 GB on CPU); GPU 1.2 GB allocated.

**Interruptions.**
- `run819.py` writes `run819.partial.json` after every corpus, and `run819.json` atomically after each call and at the
  end.
- If a run is cut off, its log and JSON are kept as `run819_cutoff_log.txt` and `run819_cutoff.json`. The run is
  repeated once with the same inputs and seeds, and both records are committed.

## 11. Open design questions (for the audit; nothing here has been changed in the design)
1. **Line-length composition can move U with no positional effect.**
   - **Mechanism.** Every line puts its first and last letters in bins 0 and 9. Lines of 2–5, 7 or 9 letters put
     nothing in bin 4. If bits per letter differ by line length (composition), U moves.
   - **Why it matters here.** VOY-ALL has many short lines: AZC rings and radii, with a test p10 of 10 letters against
     15–24 for NL.
   - **Smoke hint.** The smoke edge bins hold 470 and 479 positions against 398–435 elsewhere, and two letter
     shuffles of a quarter of VOY-ALL gave U +0.055 and +0.149, against −0.090 to +0.063 for the NL shuffles. At that
     size the noise is about ±0.07, so this is a hint, not a measurement; gate A measures it at full size.
   - **The gap.** The design subtracts nothing, so a SURVIVES could rest partly on composition × length. C2016 pooled
     the same way.
   - **Options:**
     - call on U(real) − U(own letter shuffle);
     - restrict to a common line-length band (for example ≥ 20 letters);
     - make VOY-ALL__B co-primary (B lines 31–67 letters);
     - fixed-weight length strata.
2. **Gate A cannot see the context-truncation artefact.**
   - A letter shuffle removes context dependence, so the cloze selects k = 1 (smoke) and the edges lose nothing.
   - On real text, line-bounded edges lose the context each corpus uses (k 2 for Voynich, 4 for NL), so the artefact
     scales with each corpus's context use.
   - A within-line **word** shuffle control would keep within-word dependence and remove line-position vocabulary.
3. **The k grid binds for NL.**
   - PHASE_810 chose k = 4, the grid maximum, for all six NL corpora; an extended grid chose 6 for LAT-691 and
     ENG-691 (PHASE_810 R2, R10). The NL fits are therefore not at their best bound.
   - A larger k helps interior letters more than edge letters, so the cap plausibly lowers NL U: a bias toward
     SURVIVES.
   - A descriptive with KMAX 6 (set in the wrapper's process, no file edited) would size it.
4. **What an NL line is.**
   - The corpora use clause chunks, print-line fragments and verse lines; a Voynich line is a physical line.
   - LAT-691 and ENG-691 are in PHASE_691's random line order: their stream-context descriptive is not meaningful, and
     their blocks are random line sets.
5. **The intervals carry test-sampling variance only**, not training or selection variance (PHASE_810 R1).
   - VOY-ALL__B has 8 test folios.
   - Gate A has no threshold and no consequence ("near 0" is undefined).
6. **G0's rule.**
   - Both levels within 0.2 allows the difference to range from −0.09 to +0.71, or change sign. Should the same sign
     be required as well?
   - The smoke shows the samplers' length mismatch alone gives a gap of the same sign on letter-shuffled lines.
   - PHASE_691's transformers version is unrecorded; G0's registered instrument is float32.
7. **Wilcoxon is reported but not used in the call.**
   - Six NL comparisons, no correction.
   - HOLDS needs all six NL texts to be clearly negative. ITA-DANTE lines are short (35 bytes in the smoke).
8. **`compute_byt5_bpc` is not a masked LM, although its docstring says so.**
   - It is ByT5's decoder scoring the line from a single pad token. That is out of design for a span-corruption
     model, and the mean includes EOS.
   - It is C2022's instrument and is kept. Δ measures order preference under a pretrained NL prior, not Voynich's own
     structure.
9. **Text form.**
   - The NL lines are lowercase a–z without punctuation (PHASE_691's NL prose samples kept both).
   - The form is symmetric across conditions, but the levels are not comparable with 5.26 and 5.03.
10. **The fidelity check sits inside the locked run** (§3.8).
    - A failure would come after the real per-position bits exist.
    - A pre-lock check on the real corpora would compute only known aggregates, but it would also compute per-position
      bits in memory, which §9 excludes.
