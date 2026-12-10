# PHASE_810 — lean-expert results check

**Reviewer:** lean-expert (constraints, statistics and discipline priors only; no interpretive layer).
**Checked:** `PRE_REGISTRATION.md` (503cb23e), `scripts/build_corpora810.py`, `scripts/entropy810.py`,
`scripts/diag810_p691.py`, `results/entropy810.{txt,json}`, `results/run810_log.txt`, `results/posthoc/diag810_p691.*`,
draft `INDEX.md`, and PHASE_691's `scripts/three_lm_comparison.py` and `tokenizer.py`.
**Reviewer's own checks (post hoc, small, not decision-bearing):** listed under R3, R2, R8 and R12. They import
`entropy810.py` unchanged and run in a few minutes. They are not in the repo; if the write-up uses their numbers, add
them as a labelled post hoc script under `scripts/` with outputs in `results/posthoc/`.

**Overall verdict:** the locked reading stands: the instrument check failed, so the glyph-unit figures are descriptive
and the estimator code is sound. The demotion proposal rests on a real flaw: on C2015's own corpora and on exactly the
positions it scored, C2015's NL figures are beaten by 0.44–0.49 bits per letter. It is still a post hoc reading that
§5.1 excluded, and it goes beyond the scope-note ceiling the pre-registration set. It has to be declared as a
deviation and decided by the human (or by the §5.1 transformer re-run). The glyph-unit claims and the proposed row
note have to be cut back to what the intervals support.

---

## Estimators and code

**R1 (NOTE) — Estimator code is correct. No bug found that moves a figure.**
- **Kneser–Ney.** Continuation tables are built from the next order up, keyed by the context suffix. Each (context,
  unit) pair counts once, so the lower-order tables hold distinct left extensions.
- **Interpolation.** It is p = max(c − D, 0)/T + D·N1+/T · p_lower, with N1+ = `len(c)`.
- **Normalisation.** It holds whenever D ≤ 1. The base is uniform over the vocabulary plus one OOV slot, and OOV units
  get mass only from that base. There were 0 OOV test units anyway.
- **Discounts** (recomputed on VOY G0/G2, LAT-691, ENG-691). The 0.1 floor never binds on these corpora: every D from
  order 2 up is 0.39–0.85.
  - The unigram tables have n1 = n2 = 0, so they take the code's 0.5 default. §4 does not mention that default. Its
    effect is negligible because T is in the tens of thousands, but record it as an implementation detail.
  - G2's raw unigram table has D = 1.0 (n1 = 4, n2 = 0). It is used only at order 1, which was never chosen.
- **Cloze estimator.** The recursion (c + β·P_{k−1}) / (T + β) is normalised at every level. The add-0.5 unigram
  normalises over the vocabulary plus OOV.
  - Only content units are counted and scored. Spaces, line ends and BOS/PAD padding appear only in the contexts, as
    §4 specifies.
  - k and β are chosen on validation.
- **Bootstrap.**
  - The resampling unit is the folio (Voynich) or the 20-line block (NL), with h1 held fixed and a percentile ratio of
    sums. That matches §4.
  - The intervals carry test-sampling variance only. They leave out training-set and hyperparameter-selection
    variance, so treat them as optimistic for between-corpus contrasts.
  - The B-size Voynich intervals rest on 8 test folios (full set: 21).

**R2 (NOTE) — Grid boundaries: small effects, in the direction that helps the draft.**
- NL cloze picks k = 4, the grid maximum, in all six corpora. On an extended grid (k ≤ 6, β ≤ 256), validation picks
  k = 6 for LAT-691 and ENG-691. Test cloze falls by 0.008 for LAT-691, 0.016 for ENG-691 and 0.000 for Dante.
- Voynich's choice (G0: k 2, β 8; G2: k 2, β 16) is interior: β up to 256 changes nothing.
- KN order 8 (the cap) is chosen for LAT-691, ENG-691 and GER-BR1500.
- So the NL n-gram bounds are slightly loose, and any tightening lowers NL further. That does not threaten the G0
  "inside the range" description or the G2 cloze contrast, but it does bear on R10.

## Comparability with PHASE_691.6

**R3 (SHOULD-FIX) — Replace the "approximate" comparison with a like-for-like one; the conclusion holds and gets
sharper.**
- `three_lm_comparison.py` masks one content letter at a time (ids ≥ 8; SPACE = 4 stays visible and is never scored),
  with the whole line (≤ 256 ids) visible on both sides. It averages bits over the first 300 test lines. That is the
  same scoring target as the n-gram cloze: content units only, one at a time, spaces in context.
- Scored on the first 300 lines of PHASE_691's own test files (K and β as selected in `diag810_p691`), the n-gram
  cloze scores exactly the same number of positions as 691.6 (Voynich 11,792; Latin 12,804; English 11,453). None of
  the 691 test tokens falls outside a–z.

| Corpus | 691.6 transformer | n-gram cloze, same 300 lines | Difference (n-gram − transformer) |
|---|---|---|---|
| Voynich | 0.893 | 1.012 | +0.119 (transformer better) |
| Latin | 1.704 | 1.267 | −0.437 |
| English | 1.403 | 0.909 | −0.494 |

- The transformer's Voynich advantage is 0.12, not 0.09.
- Better bound per corpus, cloze/log2 V: Voynich 0.207, Latin 0.270, English 0.193.

**R4 (SHOULD-FIX) — The "better bound" argument is valid. State its target, and do not read an ordering of true
values from it.**
- Both estimators condition on parts of the same line: a ±k window for the n-gram, the whole line for the
  transformer.
- By Gibbs' inequality, each one's held-out cross-entropy bounds from above the test text's conditional entropy given
  its own context. That conditional entropy in turn is at least H(letter | rest of its line).
- So for each corpus both are upper bounds on one common target, H(letter | rest of line), and taking the smaller is
  legitimate. This also covers the two-sided case and the mix of a transformer bound for Voynich with n-gram bounds
  for NL.
- **Write the target explicitly.**
- A comparison of upper bounds does not order the true entropies. Write "on the best available bounds, Voynich lies
  between English and Latin", not "Voynich sits between".
- Give the residual figures as well. On those bounds, Latin/Voynich = 1.30 and English/Voynich = 0.94, against
  C2015's 1.75 and 1.44. The "~2×" is not supported. A 1.3× difference from Latin remains (Voynich lower), and the
  draft does not mention it.

## Adherence to the pre-registration

**R5 (MUST-FIX) — The demotion proposal is a post hoc reading that §5.1 excluded, and it exceeds the declared outcome
ceiling. Declare it as a deviation.**
- §5.1 reads: if the instrument check fails, "no reading about C2015 is drawn without a transformer re-run." The
  header caps the possible registry outcome at "a scope note on C2015."
- "C2015's contrast came from comparison transformers …" plus "demote to Tier 3" is exactly such a reading. It is
  drawn from `diag810_p691`, which is post hoc and is not a transformer re-run.
- §5.1 was symmetric: it would also have barred a reading in C2015's favour. Bypassing it only in the demotion
  direction is the asymmetric-update pattern, even though the demotion is null-driven and the echo gate does not apply.
  The echo exemption and the pre-registration's own rule are separate disciplines.
- **Is "named methodological flaw" fair?** Yes. The fresh computation tests the same claim at the same layer: the same
  corpora, the same scored positions and the same normalisation (R3). It shows that C2015's NL figures are not
  estimates of the quantity C2015 compares: they sit 0.44–0.49 bits per letter above an achievable bound. That is a
  named flaw, not bare disagreement.
- **Name it accurately.** "Comparison estimators not near the achievable bound on the NL corpora while near it on
  Voynich (unequal fit)." "Under-fitted" names a cause the phase did not diagnose: training length, capacity and the
  15%-masking objective are all possible.
- **Required write-up change.** Put the proposal under a heading such as "Deviation from §5.1 (post hoc; for the
  user's decision)" and give the options:
  - (a) **Scope note only**, within the pre-registered ceiling. It states the R3/R4 facts, and any tier change waits
    on the §5.1 re-run.
  - (b) **Demotion now**, on the user's explicit sign-off for the deviation.
  - (c) **The §5.1 transformer re-run** with a fit gate, as in R20.

  The project has demoted rows from exploratory evidence before on human sign-off (v7.49, PHASE_802), so (b) is
  available. It must not be presented as this phase's locked outcome.

**R6 (MUST-FIX) — The proposed row note carries a glyph-unit claim the phase cannot support as a registry statement.**
- Drop "In glyph units Voynich's per-glyph context ratios exceed all six NL corpora (PHASE_810)". Under §5.1 those
  figures are descriptive, and the causal ratio is not separated from the NL maximum at interval level (R7).
- Use the like-for-like numbers: "beaten by 0.44–0.49 bits per letter on the same scored positions"; "on the best
  available bounds Voynich lies between English and Latin (Latin/Voynich 1.30, English/Voynich 0.94)".
- Keep the uncommitted re-run out of the row note (R11).

**R7 (MUST-FIX) — "Glyph units move Voynich the other way … below every one of the six NL texts (both ratios above
the NL maximum at G2 and G3)" overstates the intervals, and the B-size "same pattern" contradicts its own table.**
- **Cloze/h1, full set.** It is robust: G2 0.413 [0.381, 0.459] against the NL maximum, LAT-691, 0.315 [0.297, 0.335].
- **Causal/h1, full set.**
  - G2: 0.674 [0.643, 0.726] against Dante 0.630 [0.620, 0.640]. The intervals are separated by 0.003.
  - G3: 0.670 [0.639, 0.719]. The intervals overlap.
- **B size.**
  - Causal/h1 at G2 (0.643) is inside the NL range (Dante 0.667).
  - Cloze/h1 at G2, 0.383 [0.345, 0.434], overlaps Dante's 0.363 [0.346, 0.381].
- **G1 (bench merge only, the less contested segmentation).** Causal/h1 is inside the range; cloze/h1 is 0.347
  [0.318, 0.395] against 0.315 [0.297, 0.335], with overlapping intervals. The "other way" result depends on treating
  the minim groups as single glyphs.
- **Rewrite.** "Descriptive (instrument check failed): at G2 and G3 Voynich's cloze/h1 lies above all six NL texts on
  the full set; its causal/h1 lies at or just above the NL maximum (one text, Dante) with touching or overlapping
  intervals, and inside the range at B size; at G1 one ratio is inside." Change "Same pattern" in the B section to say
  what actually holds there.

**R8 (NOTE) — The glyph-vs-letter asymmetry does not explain the G2 cloze contrast (reviewer's post hoc check).**
- NL corpora are scored letter by letter, so their spelling digraphs still make some letters easy. Merging the common
  ones (Latin qu/ae/oe/ch/ph/th; German sch/ch/ck/qu; English th/sh/ch/ph/wh/qu/ck) raises NL cloze/h1 by only
  0.007–0.015:
  - LAT-691 0.315 → 0.330
  - LAT-EBEN 0.239 → 0.246
  - GER-BR1500 0.209 → 0.224
  - ENG-691 0.211 → 0.226
- Voynich moves from 0.255 to 0.413 between G0 and G2. The write-up may cite this as a post hoc robustness note
  pre-empting the "you merged Voynich digraphs but not NL ones" objection. Label it as such.

**R9 (SHOULD-FIX) — Report the B-size "share of the G0 excess removed".**
- The draft is right that the share is meaningless on the full set (G0 gaps 1.02–1.06).
- At B size the G0 gaps are 1.11–1.26, so the share is defined: 1.83 (causal/h1), 1.84 (cloze/h1) and 1.35
  (cloze/log2 V). A value above 1 means G2 removes more than the whole G0 excess.
- §5.3 asked for these figures. Report them as descriptive.

**R13 (NOTE) — The full-set instrument check is not a near-miss.**
- Voynich 0.228 [0.207, 0.254] against ENG-691 0.188 [0.175, 0.200]: the intervals do not overlap. Add this.
- The B-size "pass" is a tie on 8 test folios. §5.1 does not name a set, so say explicitly that the primary (full) set
  governs, as §5.2 implies.

## Overreach and wording

**R10 (SHOULD-FIX) — The "shorter useful context" description is censored and size-dependent, and it re-derives
C2018.**
- The NL cloze window of 4 is the grid maximum. Validation prefers 6 on an extended grid (R2). Write "2 against ≥ 4".
- The NL KN order is at its cap of 8 in three corpora.
- The optimal order also reflects data sparsity at 37K words (vocabulary diversity), not only the source's memory.
- State that this is consistent with C2018 and C2055 and is not new.

**R11 (SHOULD-FIX) — The uncommitted `three_lm_comparison.json`: add the facts and keep it a footnote.**
- **It comes from different checkpoints.** The validation losses changed too: Latin 1.371 → 1.195, English 1.180 →
  1.085, Voynich 0.657 → 0.654. The file is dated 2026-06-14; C2015's commit a7ddf0c9 is 2026-05-09. The training
  directory is now empty, so those checkpoints cannot be inspected.
- **The re-run NL figures are still far above the n-gram.** On the same positions they exceed it by 0.24 (Latin 1.507
  against 1.267) and 0.37 (English 1.276 against 0.909) bits per letter.
- **The re-run keeps C2015's direction.** Its ratios are Voynich 0.207, Latin 0.321, English 0.271. On its own it shows
  that the NL figures depend on the training run, not that the contrast vanishes.
- **Wording.** Replace "The NL side of C2015 is therefore not stable across trainings" with "in an undocumented later
  training the NL figures moved by 0.13–0.20 bits per letter while Voynich moved by 0.003". Keep it out of the row
  note.

**R12 (NOTE) — A possible structural statement of the flaw (suggestive, confounded).**
- With the same NL texts truncated to B size, the n-gram cloze/log2 V rises in 5 of 6 corpora (by +0.024 to +0.050;
  GER-BR1500 falls). Truncation also changes which stretch of text is used, so this is suggestive only.
- The NL bounds loosen with less data and with shorter windows (R2), as expected for longer-memory sources.
- At about 38K words, a data-limited estimator sits closer to the entropy of a short-context source (Voynich) than to
  that of a long-context one. A gap in the C2015 direction is then what unequal convergence predicts.
- This could be added as a hypothesis for why the flaw arose. It is not demonstrated here.

**R14 (NOTE) — The NL intervals in `diag810_p691.json` are degenerate.** The PHASE_691 NL test lines all carry one
folio id (`lang_latin_test`, `lang_english_test`), so the bootstrap has a single unit and lower = upper. The draft
does not cite them; keep it that way, or note it in the script docstring.

**R15 (SHOULD-FIX) — Bits per word.** Its pre-registered role, segmentation invariance at 11.79–11.81, is fine.
"Voynich bits per word (11.8) is inside the NL range (9.4–15.2)" is not a compression comparison: it scales mainly
with letters per word (EBEN 6.0 letters/word gives 14.4; Dante 3.9 gives 11.0) and with Voynich's uncertain word
spacing. Drop it, or label it as such.

**R16 (NOTE) — The 0.38-bit indication.**
- The arithmetic is right: 1.594 − 0.315 × 3.859 = 0.378.
- Use the like-for-like transformer advantage of 0.12 bits per letter. In bits per glyph that is about 0.14 (5.06 /
  4.23 letters per glyph).
- It assumes the advantage carries over from letters to glyph units, which is untested. Masking a whole glyph is a
  different task from masking one of its letters. Keep it as "an indication, not a test".

**R17 (SHOULD-FIX) — Consequential proposals must be conditional, and must not judge the remaining basis.**
- The rival-exclusion edits (STATUS_BRIEF §4, `frozen_conclusion.md`, `falsifications.md`, `model_boundary.md`) and
  the triad and pointer notes (C2032, C2033, C2055) follow only if the user accepts R5(b).
- Write them as conditional.
- **"After this phase the exclusion rests on C132 and C2022, and both deserve a look."**
  - Restate as: "C2015 leaves the cited basis; the remaining citations (C132, C2022) are not examined here."
  - C132 is Tier 1 with its own basis.
  - The C2022 flag is accurate to its registry text: the TinyLlama leg compares with code, the ByT5 leg compares real
    with shuffled Voynich, and no NL model is fine-tuned or fitted the same way. Keep it as a separate review flag.

**R18 (NOTE) — The C2016 flag is fine as a flag.** In the re-run the U-shape signs hold (Voynich +0.269, Latin
+0.141, English −0.084, against the registered +0.281 / +0.091 / −0.066). A poor fit to the NL levels does not by
itself mean a poor fit to their position profile. "An n-gram cloze re-test by line position is cheap" is the right
remedy.

**R19 (NOTE) — "What this says" item 1.** "Inside the range of six NL texts … that holds on PHASE_691's own corpora as
well." There are only two NL texts there. Write "between Latin and English on PHASE_691's corpora (post hoc)". Also
mark item 1 as resting on the post hoc diagnostic plus the descriptive G0 figures, not on the locked call.

**R20 (NOTE) — The cheapest locked route to a tier decision.** Pre-register the §5.1 transformer re-run with a fit
gate: retrain the 691 architecture on each corpus until its validation cloze is at or below the n-gram's on the same
positions, or report failure to reach it. Then score G0 and G2 on identical positions. That gives C2015's own
instrument a fitted answer, in EVA letters and in glyph units.

---

**Summary of must-fixes:** R5 (declare the demotion as a post hoc deviation from §5.1; the user decides; give the
options), R6 (row note: drop the glyph-unit reversal, use like-for-like numbers, no re-run JSON), R7 (glyph-unit
claims to interval-supported, descriptive wording; fix the B-size "same pattern").
