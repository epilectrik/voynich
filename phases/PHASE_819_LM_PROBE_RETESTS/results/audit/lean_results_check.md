# PHASE_819 — lean results check (rigor only)

**Reviewer:** lean-expert (constraints, statistics and discipline priors only; no interpretive layer).
**Inputs:**
- the locked run: raw results in commit 21889d55, lock tag `phase819-lock` at 639d7068;
- PRE_REGISTRATION.md v2.2 as locked (byte-identical at HEAD: `git diff phase819-lock` shows no change to the scripts,
  the pre-registration or `cal819.json`);
- `results/run819.json`, `run819_log.txt`, `run819_stdout.txt` and `cal819.json`;
- the two earlier audits;
- `scripts/run819.py`, `pos819.py` and `byt5_819.py`;
- the rows C2016, C2022, C2015 and C132 (CONSTRAINT_TABLE);
- the C2022 passages in STATUS_BRIEF, `CORE/frozen_conclusion.md`, `CORE/falsifications.md` and `CORE/model_boundary.md`.

**Disclosures.**
- My agent definition bars file-reading tools, but this check cannot be done without the phase files. I read only the
  files listed above, plus PHASE_810's `build_corpora810.py` and `entropy810.py` (the k/β grid). I read no
  SPECULATIVE or interpretation file.
- I made one construction check on raw NL **source** files: counts of line-ending hyphen characters (finding E1). It
  is a provenance check on how a comparison corpus was built. It is not a statistic of either arm, and it touches no
  Voynich data. No script of the phase was run, and no statistic was computed on any test corpus.
- All numbers below are read from `run819.json`. The only arithmetic is checking that the stored values are
  consistent with each other.

---

## 0. Verdict

- **Calls applied as registered:**
  - **Arm A: PARTIAL**, with raw U not holding. The like-for-like status is "not reproduced on C2016's own corpora".
  - **Arm B: DESCRIPTIVE**, with 2 of 6 positive controls.
- **C2016 → Tier 3 as a whole**, from the 3×2 table cell PARTIAL × raw U does not hold.
  - The figure is demoted on the named flaw (unequal fit). That is the pre-written sub-reading for "not reproduced on
    C2016's own corpora".
  - Two routes back are recorded: the D_rot result, and a fit-gated transformer re-run for the figure.
- **C2022:**
  - item (3) is void;
  - the NL-contrast clause goes to Tier 3 ("untested by a sensitive instrument");
  - the row is restated to items (1)–(2), and the closing sentence is struck;
  - C2022 leaves the natural-language exclusion basis in four documents, and C132 remains;
  - two decisions are flagged for the user (§6).
- **One inherited construction error bounds the reading of the GER-BR1500 pair (E1).** It is not grounds to re-decide
  the call.

---

## 1. Lock and provenance

| Check | Result |
|---|---|
| `smoke` | false |
| `provenance.git_head`, `provenance.lock_tag` | both 639d7068e4ac…, which is `phase819-lock^{commit}` |
| Provenance checksums equal to `input_checksums819.json` | yes (35 entries, including `_environment` and `_model_files_sha256`) |
| `input_checksums819.json` equal to its copy at the tag | equal as JSON. The raw sha256 values differ only because of CRLF line endings (core.autocrlf=true), and `git diff phase819-lock` shows no change. `run819.py` makes the same JSON comparison before it runs |
| Gates from `cal819.json` | non-smoke; `all_passed` true; A1, A2, B1, B2 and B3 all pass. In A2, all 7 Bonferroni intervals cover 0, and the stored values match §9 (GER-BR1500 −0.137, half-width 0.191) |
| Fidelity repeated in the locked run, before any per-position scoring | `all_ok` true: 8 of 8 PHASE_810 corpora and 3 of 3 R3 sets, |diff| ≤ 1.1e-14 |
| Run once | One raw-results commit. No `run819_cutoff*` or `.partial.json` files. `run819.py` refuses to run if `run819.json` or the log exists. The log and stdout agree; stdout adds only a huggingface `resume_download` FutureWarning (model `source: cache`) |
| Settings | R 10, nboot_A 2,000, KMAX rule [8, 2, 16], n_B 300, 3 within-shuffles, nboot_B 5,000, at least 4 positive controls, byt5-small at commit 68377bdc, float32 on CUDA. All as registered |

---

## 2. The calls, recomputed from the stored values

### Arm A (§3.6). Code order: opposite sign, then NOT REPRODUCED, then SURVIVES, then PARTIAL.

This order is equivalent to §3.6: SURVIVES requires a lower interval bound above 0 and every pair above 0, which
implies that Voynich exceeds the largest NL point estimate.

| Item | Value | Rule |
|---|---|---|
| D_rot(VOY-ALL) | +0.303 [+0.195, +0.382] | interval above 0 |
| Largest NL D_rot | GER-BR1500 +0.259 | Voynich exceeds it, so not NOT REPRODUCED |
| Pair differences | LAT-691 +0.352 [+0.178, +0.510]; ENG-691 +0.346 [+0.188, +0.485]; LAT-EBEN +0.297 [+0.141, +0.446]; LAT-PICC +0.282 [+0.121, +0.421]; ITA-DANTE +0.241 [+0.050, +0.433]; **GER-BR1500 +0.044 [−0.140, +0.214]** | one pair reaches 0, so not SURVIVES |
| VOY-ALL__B direction | +0.344 [+0.212, +0.402] > 0 and > +0.259 | agrees |
| **Call** | **PARTIAL**, failing pair GER-BR1500 (print-line fragment) | matches the code |
| Raw U (descriptive rule) | pairs: LAT-691 +0.137 [−0.056, +0.314]; ENG-691 +0.346 [+0.179, +0.480]; LAT-EBEN +0.305 [+0.144, +0.451]; LAT-PICC +0.265 [+0.107, +0.396]; GER-BR1500 −0.024 [−0.210, +0.146]; ITA-DANTE +0.158 [−0.017, +0.332] | **does not hold**. Failing: LAT-691 (clause chunk), GER-BR1500 (print-line fragment), ITA-DANTE (verse line) |
| Masked (descriptive) | VOY +0.258 [+0.146, +0.342]; only the GER-BR1500 pair fails (+0.035 [−0.141, +0.196]) | `masked_holds` false |
| Like-for-like status | U VOY-691 +0.329 ≤ max(LAT-691-orig +0.364, ENG-691-orig −0.089) | "not reproduced on C2016's own corpora" (§7 point rule; code l.504) |

D_rot = U_pool − rotated term holds exactly for all eight corpora; the stored residual is 0.0.

### Arm B (§4.6). The code checks DESCRIPTIVE first, as registered.

| Plain-NL Δ_within (unit bootstrap) | Interval | Control |
|---|---|---|
| LAT-691 | −0.019 [−0.041, +0.002] | fails |
| ENG-691 | −0.035 [−0.058, −0.012] | passes |
| LAT-EBEN | +0.009 [−0.010, +0.029] | fails |
| LAT-PICC | −0.015 [−0.036, +0.006] | fails |
| GER-BR1500 | −0.046 [−0.072, −0.018] | passes |
| ITA-DANTE | +0.022 [−0.009, +0.053] | fails |

- 2 of 6 pass, against the 4 required: **DESCRIPTIVE**. This matches the code.
- Voynich Δ_within: +0.0015 [−0.0144, +0.0187], reported as +0.002 [−0.014, +0.019]. It is a descriptive only.

---

## 3. Findings, ranked

### ERROR

**E1. GER-BR1500 corpus build (inherited from PHASE_810): line-end hyphenation marked with `=` is not rejoined.**
- **The fault.** `build_corpora810.raw_lines` rejoins words split across print lines only when the mark is `-` or `¬`
  (regex `[-¬]\s*\n\s*`, commented "rejoin words hyphenated across print lines").
- **The source.** The GER-BR1500 source (`sources/brunschwig_1500/brunschwig_1500_corrected.txt`) marks hyphenation
  with `=` at 459 of 26,197 non-empty line ends, for example "ma=", "tru=", "ge=". It also has 838 `-` line ends, which
  are rejoined.
- **The other arbitrary-cut sources.** Ebendorfer has 2 `=` line ends, Piccolomini 0 (its 4,407 `-` are rejoined), and
  Dante 0.
- **Consequence.** GER-BR1500 lines can begin and end with word fragments. That is unlike the intent of the build, and
  unlike the other print-line texts. GER-BR1500 is the one text that blocks separation.
- **What this does not license.**
  - The corpus was checksummed at the lock. Re-deciding the call after repairing the one text that blocked the result
    would be the asymmetric-update pattern. **The call stands as PARTIAL.**
  - Whether the fragments carry GER-BR1500's D_rot is **not tested**. A corrected build could leave it positive.
- **Action.**
  - Record the fault in the write-up and in PHASE_810's record; PHASE_810's GER-BR1500 figures use the same build.
  - Any re-test is a new pre-registered phase, open in both directions.
  - Do not cite E1 in the C2016 registry note as an explanation. At most add "a construction fault in that corpus is
    recorded (PHASE_819 results check)".

No other error was found. Every call and consequence was applied as registered.

### WORDING

**W1. Currier B's D_rot is +0.344 at three decimals (0.34449), not +0.345.** The +0.345 in the brief comes from
rounding the log's +0.3445 a second time. Use +0.344 (or +0.3445).

**W2. Don't describe the GER-BR1500 failure as the expected width failure.**
- The confirmation pass expected a PARTIAL naming an arbitrary-cut text, because GER-BR1500's interval is the widest.
- What happened is different. GER-BR1500's own D_rot is +0.259 [+0.112, +0.405], which excludes 0. The pre-registered
  expectation for print-line fragments (§2, D7: "D_rot ≈ 0 is expected") **did not hold** for this text.
- Write that plainly. It also means that a positive D_rot at Voynich's size is not by itself a Voynich-specific
  signature on this instrument.

**W3. "Not reproduced on C2016's own corpora" overstates the like-for-like result.**
- Against Latin it is not reproduced: −0.035 [−0.227, +0.148], unseparated in either direction.
- Against English it is reproduced: +0.417 [+0.234, +0.609].
- Write "not reproduced against Latin on C2016's own lines". The sub-reading still applies, because §7's rule is "≤ the
  larger of" the two.
- Never write "Latin's U exceeds Voynich's".

**W4. Raw U is not a line-position measure across corpora, even under an equal fit.**
- It contains context truncation at the line edges (component (b) of D1). That component scales with how much context
  the fitted model uses: Voynich k 2, Latin-orig k 9, ENG-orig k 10.
- "Unequal fit" is the named flaw of C2016's figure, which is the pre-written attribution. It is **not** a claim that NL
  lines carry a line-position effect like Voynich's. Avoid "Latin also has a U-shape".

**W5. The `edge_placement_route_named: True` flag and the arm B "pairs not separated" list are printed under
DESCRIPTIVE.** Both belong only to the HOLDS and PARTIAL readings (§4.6, §7). Do not report them as findings.

**W6. D_rot is not a new registered finding.** No pre-written reading registers it; in this cell it is "recorded as the
route back". Do not create a row for it, and do not call it "the line-position effect survives".

**W7. Under PARTIAL, the "extended k grid" phrase needs its exception named.** One fit reached the ceiling: LAT-EBEN
rotation 7, k 16 at KMAX 16 (`kmax_ceiling_binds` true). If the write-up uses "extended k grid", name that fit (§7
SURVIVES rule, applied by analogy). The registry text below avoids the phrase.

### NOTE

- **N1. The plain-NL pair differences in the JSON carry no "uninformative" marking.** §8 requires it. Mark LAT-691,
  LAT-EBEN, LAT-PICC and ITA-DANTE uninformative in the write-up, because their positive controls failed.
- **N2. The per-corpus log line shows the ceiling flag only for the real fit.** LAT-EBEN rotation 7's binding appears
  only in its rotation line and in `rotations_k_beta_kmax_ceiling`. It has no material effect on the call: the
  LAT-EBEN pair is +0.297 [+0.141, +0.446].
- **N3. One VOY-ALL rotation (8) selected β 16, the top of `BETAS`.** The pre-registration has no β-ceiling rule. It
  affects one rotation in ten, and there is no call effect.
- **N4. Real and rotated fits sometimes select different k.**
  - Examples: LAT-PICC, real k 11 against rotations at 6–9; ITA-DANTE, real k 6 against 4–5; LAT-EBEN, rotations at
    6–16.
  - Because component (b) grows with k, these mismatches add noise to per-corpus D_rot magnitudes.
  - This is the registered procedure (refit and reselect per rotation), and gate A2 calibrated it under exchangeability.
    It is a caution on reading individual NL D_rot sizes, not on the call.
- **N5. The pre-registration's status line, as locked, reads "Not locked".** The lock is recorded by the tag and commit
  639d7068. State the lock in the phase INDEX and write-up; do not edit the locked file.
- **N6. C132 alone now carries "natural language written one token per word: excluded".** Its row text is the bare label
  "Language encoding CLOSED" (Tier 1). Confirm at bookkeeping what C132's stated basis is. That is outside PHASE_819,
  but the exclusion now rests on it alone.
- **N7. Registry citations of C2022 outside the four named documents.**
  - C173's scope note (CONSTRAINT_TABLE l.55) lists C2022 in "Tested and excluded: natural language written one token
    per word". It needs the same edit as the four documents (§6).
  - C2032, C2033, C2055 and C2036 cite C2022 as a companion axis. Give each a pointer in PHASE_810 style.
  - The retracted C131's text lists C2022 as independent support. It is historical; leave it, or add a pointer.
  - RESEARCH_AGENDA l.334–335 (the open flags), CLAUDE.md, MODEL_CONTEXT, PROJECT_SYNTHESIS and CLAUDE_INDEX cite the
    flags or the row. Run `registry_integrity_check.py`.
  - `context/SPECULATIVE/engineered_substrate_triad.md` has uncommitted working-tree edits. Don't overwrite them during
    bookkeeping.
- **N8. Registry changes for both rows are applied at bookkeeping with the user's word (§7).** C2016's demotion of the
  figure is null-driven. The Tier-3 assignment in the PARTIAL cell is a pre-registered rule, adopted from the
  confirmation pass.

---

## 4. C2016: consequence and exact registry text

- **Cell.** Layer 1 PARTIAL × layer 2 raw U does not hold gives **"Tier 3 as a whole: neither layer separates Voynich
  from every NL text; the D_rot result is recorded as the route back."** Confirmed.
- **Cause sub-reading (layer 2).** The like-for-like status is "not reproduced on C2016's own corpora", so the **estimator**
  sub-reading applies.
  - The figure goes to Tier 3 on the named flaw, unequal fit (null-driven). Route back: a transformer re-run with a fit
    gate.
  - The other three sub-readings do not apply: "only against the new texts", "LAT/ENG among the failing pairs" and
    "unresolved".
  - The like-for-like run shows the Latin value moving from +0.091 (C2016's transformer) to +0.364 (equal-fit n-gram)
    on the same lines, while Voynich (+0.281 to +0.329) and English (−0.066 to −0.089) barely move. That is what the
    pre-written cause names. Wording limits are in W3 and W4.
- **Is there a pre-written reading for "GER-BR1500 print lines not separated"?** Only the PARTIAL scope-note rule: name
  the unseparated text with its unit type.
  - No reading interprets an arbitrary-cut text with a large positive D_rot.
  - The text, its unit type and its interval may be stated. Any cause (E1's fragments, cuts at `. ! ? ;` giving
    sentence-initial lines, the shortest lines of the set) is a NOTE for a future pre-registered test. Nothing is
    registered.
- **Tier column:** 2 → 3. Prepend the annotation below. Mark the PHASE_810 review flag "CLOSED (PHASE_819)" and leave
  its text for traceability. Optional data fields: `phase819_D_rot_voy=0.303[0.195,0.382].
  phase819_D_rot_ger=0.259[0.112,0.405]. phase819_voy_minus_ger=0.044[-0.140,0.214]. phase819_U_voy=0.324.
  phase819_lfl_U=voy 0.329, lat 0.364, eng -0.089.`

**Exact annotation (C2016; the version number is whatever bookkeeping assigns, shown as v7.51):**

> **[PHASE_819 (2026-12-13, v7.51): Tier 2 → 3 as a whole. Re-measured, pre-registered and locked at phase819-lock,
> under an equal fit: PHASE_810's smoothed n-gram cloze, k and β chosen on each corpus's own validation lines, line
> context, PHASE_691's position rule. Line position (D_rot: this row's U in real lines minus its mean over 10
> within-line word rotations of the same lines, each refitted): Voynich +0.303 [+0.195, +0.382]; Currier B alone +0.344
> (8 test folios; its interval under-covers). The excess is larger than in LAT-691 and ENG-691 clause chunks, ITA-DANTE
> verse lines and LAT-EBEN and LAT-PICC print-line fragments (pair intervals above 0), but not larger than in
> GER-BR1500 print-line fragments (D_rot +0.259 [+0.112, +0.405]; difference +0.044 [−0.140, +0.214]): PARTIAL. This
> row's figure (raw U) does not hold under the equal fit: Voynich's +0.324 is not separated from LAT-691 (+0.187),
> ITA-DANTE (+0.165) or GER-BR1500 (+0.348). On this row's own corpora and first 300 test lines, Voynich's U is +0.329
> against Latin's +0.364 (difference −0.035 [−0.227, +0.148]) and English's −0.089 (the PHASE_691 transformers gave
> +0.281, +0.091 and −0.066). The contrast with Latin is not reproduced, so the figure is demoted on a named flaw,
> unequal fit of the comparison estimators (null-driven). Neither layer separates Voynich from every NL text, so the
> row goes to Tier 3 as a whole under the pre-registered consequence table. Routes back: the D_rot result above; for
> the figure, a transformer re-run with a fit gate. The interpretive clauses were not tested. Closes PHASE_810's review
> flag]**

Optional, after E1 is recorded: append "(a construction fault in the GER-BR1500 build, `=` line-end hyphens not
rejoined, is recorded in the PHASE_819 results check; not tested)". Do not phrase it as a cause.

---

## 5. Descriptives (§8): what may and may not be read

| Descriptive | May say | May not say |
|---|---|---|
| U_pool and rotated term per corpus | The values. The rotation-invariant part (word-edge composition plus truncation) is +0.021 in Voynich and +0.013 to +0.236 in NL | "Voynich has no word-edge composition effect". Cross-corpus comparison of the rotated term ignores the model order k (N4, W4) |
| Bins with intervals | The values | Any shape reading ("boundary-loaded", "monotonic") |
| D_masked | VOY +0.258 [+0.146, +0.342] stays above 0 and separated from five texts; `masked_holds` fails on the same GER-BR1500 pair | Anything about the wrap junction. The junction sentence of §7 belongs to SURVIVES only, and the variant is not like-for-like (K_r is 2 for Voynich, 4–8 for NL) |
| D_rot(w20) | Same pattern as the primary (VOY +0.290 [+0.168, +0.379]; GER +0.283 [+0.114, +0.444]) | Any added support for the call |
| Stream-context D_rot | Each corpus's point and own interval: VOY +0.281 [+0.171, +0.356]; B +0.342; LAT-EBEN −0.002; LAT-PICC −0.000; ITA −0.013; GER +0.096 [−0.051, +0.251] | Any separation claim (no pair intervals were computed in stream context); "GER-BR1500's effect disappears with context" (a different statistic, with truncation removed; untested); any rescue of the call |
| Like-for-like | Its values and the pre-written cause reading, with the W3 wording | "Latin's U exceeds Voynich's"; anything beyond the estimator reading |
| GER-BR1500's D_rot (+0.259) | "On this instrument a print-line-fragment NL text gives a D_rot comparable to Voynich's; the cause is not identified." State E1 as a recorded construction fault | Any reading of early-print typography, of German, or of "print lines carry position structure". **NOTE only** |
| k, β, KMAX | The values; name LAT-EBEN rotation 7 (ceiling) and VOY rotation 8 (β 16) | — |
| Arm B Δ_rot, Δ_across | The values. Δ_across is negative in every corpus (VOY −0.119 [−0.187, −0.044]) | "ByT5 detects Voynich line coherence": Δ_across is not byte-matched (D16) |
| Enciphered-NL Δs | The values: LAT-691 −0.020, ENG +0.009, LAT-EBEN −0.027 [−0.051, −0.004], LAT-PICC +0.003, GER −0.018, ITA −0.057 [−0.077, −0.036]. Enciphering does not make ByT5's order response uniform: two texts show it only after encipherment | Any Voynich-vs-enciphered contrast. No call was made, so the six pair intervals (two above 0) are not readable |
| Plain-NL pair differences | ENG-691 +0.036 [+0.008, +0.065] and GER-BR1500 +0.048 [+0.015, +0.079], descriptive with no call; the other four marked uninformative (N1) | "Voynich lacks NL's order preference" |
| VOY-ALL__B | Δ −0.013 [−0.029, +0.000], 16 units | "Currier B's word order is ByT5-expected like NL" |
| bpc levels | The values (VOY 6.963; plain NL 5.72–6.77; enciphered NL 7.14–8.08) | Any level comparison (byte length, script and EOS share differ): no "familiarity" reading |
| Line bootstrap, Wilcoxon | The values (VOY Wilcoxon p 0.81) | Use in any call |

**What the failed plain-NL controls say about ByT5 here.**
- **May say:** under PHASE_691's scoring (one pad token as encoder input, the line as the teacher-forced decoder
  target, bits per byte including EOS), ByT5-small's response to within-line word shuffles of lowercase, unpunctuated
  NL lines is small. Plain-NL Δ runs from −0.046 to +0.022 bits per byte, separated from 0 in 2 of 6 texts at n 300
  under unit clustering. This probe is not sensitive enough to word order in such text to carry a C2022-type contrast.
- **May not say:** anything about ByT5 in general, about other preprocessing (case, punctuation) or scoring modes, or
  about the languages. The cause is not identified. Possible causes (a scoring mode off the pretraining objective,
  removed case and punctuation, short lines) are untested.
- **Descriptive context only:** the old item-(3) gap (+0.31) is about 7 times the largest plain-NL order response here (|Δ| ≤ 0.046). This
  is consistent with the sampler explanation, but it is not a confirmation; the void rests on the shuffled-data smoke.

---

## 6. C2022: consequence and exact registry text

- **Under every outcome:**
  - all of item (3) is void (the classifier's 67%, its MWU p 0.003, and 6.96 against 6.65);
  - item (2) is unaffected;
  - the closing "combined evidence" sentence is struck;
  - the tier decision on item (3)'s classifier part is the user's.
- **Under DESCRIPTIVE:**
  - the NL-contrast clause goes to Tier 3 ("untested by a sensitive instrument");
  - the row is restated to at most items (1)–(2);
  - the rival-exclusion documents are changed as under FAILS, with C132 remaining.

**C2022's tier as a whole.** §7 moves only the NL-contrast clause; no reading moves items (1)–(2). So the restated row
**stays Tier 2**, as a bare measurement of items (1)–(2). The clause's Tier 3 is recorded in the annotation (precedent:
C2023's scope note). **Flag for the user:** items (1)–(2) have no shuffled-text or NL control (D20). They show that a
fine-tuned TinyLlama fits Voynich text, which is a floor. Whether that warrants a Tier-2 row is the user's call; §7 does
not require Tier 3. I recommend dropping "exceeds pre-registered >=50% threshold": it is an uncalibrated threshold with
no control.

**Two user decisions to flag:**
1. The tier of item (3)'s classifier part: record it as retracted (Tier 1 language), or only as void inside the
   annotation.
2. Whether the restated items (1)–(2) row stays at Tier 2. §7 implies it does.

**Exact restated row (C2022; tier 2; prepend the annotation; keep the old text struck through after it, or move it to
the phase record):**

> **[PHASE_819 (2026-12-13, v7.51): restated (pre-registered, locked at phase819-lock; arm B DESCRIPTIVE). Item (3) is
> void, all of it: the ByT5-small classifier's 67% and its Mann–Whitney p 0.003, and real 6.96 against "shuffled"
> 6.65 bits per byte. It is a broken baseline. PHASE_691's two samplers draw lines of different lengths (5+ words
> against 8–15; 52 against 62 bytes), and on within-line letter-shuffled lines, which have no word or letter order,
> they give 7.86 against 7.38 (+0.48, Mann–Whitney p 0.0073, n 10 each; PHASE_819 v1 smoke; null-driven). The
> natural-language contrast ("contradicts natural-language priors", "structurally distinct from natural language",
> "alien to natural language") is Tier 3, untested by a sensitive instrument. Its paired replacement (ByT5-small, 300
> lines per corpus, real word order against three within-line shuffles of the same line, unit bootstrap) made no call,
> because only 2 of 6 plain-NL texts gave a real-minus-shuffle interval below 0 (4 needed); Voynich +0.002 [−0.014,
> +0.019] bits per byte, descriptive. The closing "combined evidence" sentence is struck (C171 and C2015 are Tier 3).
> Items (1)–(2) were not re-tested and have no shuffled-text or NL control. Removed from the basis of "natural language
> written one token per word: excluded" (C132 remains). The tier of item (3)'s classifier part is the user's decision.
> Closes PHASE_810's review flag]** **TinyLlama-1.1B's perplexity on Voynich text falls 57× with fine-tuning (no
> control).** (1) TinyLlama-1.1B base perplexity on the H track: 1388 (10.44 bits per token). (2) After 3 epochs of
> fine-tuning on the H-track train split: 24.2 perplexity (4.60 bits per token) on held-out test, a 57× drop (56% fewer
> bits per token). No shuffled-text or NL fine-tuning control was run; pretrained TinyLlama's perplexity on Python code
> (22.4) is on a different corpus and tokenization, and is not a control.

- **Tags:** LM, pretrained_probe, fine_tune, TinyLlama. Drop ByT5, C171, C2015 and C2018 as support tags.
- **Data:** base_ppl=1388. ft_ppl=24.2. ft_drop_pct=56.0. ppl_ratio=57.4x. Mark byt5_* "void (PHASE_819)", and drop
  anti_correlation_with_NL=true.
- **Struck old text:** keep "(3) ByT5-small … contradicts NL char-level priors." and "Combined evidence … alien to
  natural language." struck, for traceability.

**Rival-exclusion edits, file by file (C132 remains in each):**

1. **`context/SYSTEM/STATUS_BRIEF.md`.**
   - **§4, l.252.** "- Natural language written one token per word (C132, C2022; C2022 carries an open review flag,
     PHASE_810)." → "- Natural language written one token per word (C132). C2022 was removed from this basis in v7.51:
     its ByT5 evidence is void (a sampler artefact), and the replacement test made no call because ByT5-small failed
     its plain-NL positive controls (PHASE_819); its NL-contrast clause is Tier 3." The following C2015 and C130
     sentences are unchanged.
   - **§3, l.247.** "Review flags OPEN on C2022 and C2016 (tiers unchanged)" → "PHASE_819 (v7.51): C2016 Tier 3 as a
     whole; C2022 restated to its TinyLlama items, its NL-contrast clause Tier 3".
   - **§3, two new rows:**
     - C2016: "Demoted v7.51 (PHASE_819, pre-registered): under an equal fit, the line-position measure (D_rot)
       separates Voynich from five of six NL texts but not from GER-BR1500 print-line fragments, and the raw contrast
       is not reproduced against Latin on C2016's own lines (unequal fit of the comparison estimators). Routes back:
       the D_rot result; a fit-gated transformer re-run." Registry column: C2016 Tier 3.
     - C2022: "Withdrawn v7.51 (PHASE_819): item 3 (ByT5 real 6.96 against shuffled 6.65; the 67% classifier) is void,
       a sampler artefact shown on letter-shuffled lines; the paired replacement made no call (ByT5-small passed 2 of 6
       plain-NL positive controls)." Registry column: C2022 restated to items 1–2; NL-contrast clause Tier 3.
2. **`context/CORE/frozen_conclusion.md`, l.114–116.** "(C132, C2022, the latter under an open review flag; the old
   "0.19% reference rate" is tainted and not relied on). C2015 (demoted to Tier 3 in v7.50) was removed from this
   basis: unequal fit of the comparison estimators (PHASE_810)." → "(C132; the old "0.19% reference rate" is tainted
   and not relied on). C2015 (demoted to Tier 3 in v7.50) was removed from this basis: unequal fit of the comparison
   estimators (PHASE_810). C2022 was removed in v7.51: its ByT5 evidence is void and its replacement test made no call
   (PHASE_819)."
3. **`context/CORE/falsifications.md`.**
   - **l.22 (table).** Scope cell: "…; C2022 carries an open review flag" → "…; C2022 removed in v7.51 (PHASE_819: its
     ByT5 evidence void; the replacement test made no call)". Registry cell: "C132, C2022" → "C132".
   - **l.40.** "Current basis: C132, C2022 (C2015 demoted to Tier 3 in v7.50, PHASE_810)." → "Current basis: C132
     (C2015 demoted to Tier 3 in v7.50, PHASE_810; C2022 removed in v7.51, PHASE_819)."
   - **l.76.** "see C132, C2022; C2015 demoted to Tier 3 in v7.50" → "see C132; C2015 demoted to Tier 3 in v7.50;
     C2022 removed in v7.51".
4. **`context/CORE/model_boundary.md`.**
   - **l.55.** "(C132, C2022; C2015 demoted to Tier 3 in v7.50, PHASE_810);" → "(C132; C2015 demoted to Tier 3 in
     v7.50, PHASE_810; C2022 removed in v7.51, PHASE_819);".
   - **l.69.** "now C132, C2022 (C2015 demoted to Tier 3 in v7.50, PHASE_810)" → "now C132 (C2015 demoted to Tier 3 in
     v7.50, PHASE_810; C2022 removed in v7.51, PHASE_819)".
5. **Registry consistency (not in §7's list, same edit; N7).**
   - C173's scope note: "(C132, C2022; C2015 demoted …)" → "(C132; C2015 demoted …; C2022 removed in v7.51,
     PHASE_819)".
   - Pointers on C2032, C2033, C2055 and C2036: "[Pointer (PHASE_819, v7.51): C2022, cited here as a companion axis,
     is restated; its NL-contrast clause is Tier 3 (its ByT5 evidence void); this row's own measurements are not
     re-tested]".

---

## 7. Wording: over-claims to avoid, and the result statements

**Avoid:**
- "Voynich is NL-like", "Voynich lines behave like print lines" or "like German".
- "C2016 refuted" or "falsified". It is Tier 3 (not Tier 1), and D_rot separates Voynich from five of six texts.
- "Voynich has no line-position structure". D_rot(VOY) is above 0, and C956 and C357 are untouched; the Tier-0 basis is
  unaffected.
- "The line-position effect survives" or "is confirmed". The call is PARTIAL (W6).
- "GER-BR1500's printed lines carry position structure" or "early typography explains it". Cause unidentified (E1 is a
  recorded fault, not a cause).
- "Masking rules out the wrap junction" (descriptive, not like-for-like). "In stream context Voynich separates from all
  NL" (no pair intervals).
- "Latin's U is larger than Voynich's" or "C2016's transformers fit Latin badly, so its Latin value was wrong". Write:
  the contrast with Latin depends on the estimator and is not reproduced under an equal fit.
- "ByT5 shows no structure in Voynich", "Voynich word order is as good as random" or "Voynich word order is NL-like
  under ByT5". There was no call, and the instrument was not sensitive.
- "C2022 refuted" or "contradicted". The FAILS sub-reading "contradicted" does not apply. Item (3) is void, and the
  clause is untested.
- "Natural language is no longer excluded" or "Voynich may be NL". Removing C2022 from the basis is not evidence for NL;
  C132 remains.
- "Voynich is more familiar to ByT5 than enciphered NL" (a level comparison). "Edge-placement route" (HOLDS only).
- "PHASE_819 confirms the sampler artefact on real lines". The void rests on the shuffled smoke; the paired Δ is
  context only.
- Anything that calls a near-miss positive control "nearly passed". It failed.

**Result statement, arm A (for the write-up):**

> **Arm A (C2016): PARTIAL; raw U does not hold.** Under an equal fit (PHASE_810's smoothed n-gram cloze, fitted and
> selected on each corpus's own validation lines), C2016's edge-minus-middle contrast is larger in Voynich's real lines
> than in within-line word rotations of the same lines: D_rot +0.303 [+0.195, +0.382]; Currier B alone +0.344. That
> excess is larger than in five of six NL texts (LAT-691 and ENG-691 clause chunks, ITA-DANTE verse lines, LAT-EBEN and
> LAT-PICC print-line fragments), but not larger than in GER-BR1500 print-line fragments, whose own D_rot is +0.259
> [+0.112, +0.405] (difference +0.044 [−0.140, +0.214]). C2016's figure itself does not hold under the equal fit.
> Voynich's U (+0.324) is not separated from LAT-691, ITA-DANTE or GER-BR1500. On C2016's own lines, Voynich's U
> (+0.329) is not above Latin's (+0.364; difference −0.035 [−0.227, +0.148]), though it is above English's (−0.089).
> Under the pre-registered consequence table, C2016 goes to Tier 3 as a whole. The D_rot result is recorded as the route
> back, and for the figure a transformer re-run with a fit gate.

**Result statement, arm B (for the write-up):**

> **Arm B (C2022's NL-contrast clause): DESCRIPTIVE, no call.** ByT5-small did not pass its positive-control rule: in
> only 2 of 6 plain-NL texts (ENG-691, GER-BR1500) did real word order score lower than three within-line shuffles of
> the same line with a unit-bootstrap interval below 0, against the 4 required. Pre-written reading: "ByT5's scoring
> shows no order sensitivity on enough NL texts; no call." Voynich's real-minus-shuffle difference, +0.002 [−0.014,
> +0.019] bits per byte, is descriptive only. Whatever arm B found, C2022's item (3) (the 67% classifier, its p 0.003,
> and 6.96 against 6.65) is void, because PHASE_691's two samplers give a larger gap on letter-shuffled lines. As
> pre-written, the NL-contrast clause goes to Tier 3 (untested by a sensitive instrument), C2022 is restated to its
> items (1)–(2), and C2022 leaves the basis of the natural-language exclusion; C132 remains.

**Both arms:** neither bears on the Tier-0 sentence. Registry changes are applied at bookkeeping with the user's word.
