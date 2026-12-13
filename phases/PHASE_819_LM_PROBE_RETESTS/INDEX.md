# PHASE_819 — Fit-gated re-tests of C2016 (line-position U-shape) and C2022 (NL contrast)

**Bookkeeping:** COMPLETE (v7.51, 2026-12-13). No constraint row. C2016 Tier 2 → 3 as a whole (the §4 annotation, plus the PHASE_820 scope sentence); C2022 restated to items (1)–(2) and Tier 2 → 3 (the §6 annotation). The two user decisions were made under the user's delegation: (1) item (3)'s classifier part is void inside the annotation, not a separate retraction; (2) the restated C2022 goes to Tier 3 (no control: a floor, not a discriminator). Both PHASE_810 flags closed. C2022 removed from the NL-exclusion basis in every rival-exclusion document; C173 scope note; pointers on C2032, C2033, C2036, C2055 and C119. Results check N6: C132, now the exclusion's only basis, has no independent measurement stated, so it carries a review flag (tier unchanged; RESEARCH_AGENDA Tier A 1d). Runtime: 2,392 s (arm A 1,760 s CPU; arm B 631 s GPU). The status lines and the "Registry decision" section below are as recorded at the write-up, before these bookkeeping decisions. Bookkeeping check: `results/audit/v751_bookkeeping_check.md` (3 required, 9 recommended; all applied)

**Status:** RUN (2026-12-13). Written up after a lean-expert results check (`results/audit/lean_results_check.md`:
one inherited ERROR, E1; WORDING and NOTE items adopted). Bookkeeping awaits the user's word.
- **Lock.** Tag `phase819-lock` (639d7068), pre-registration v2.2. The steps before the lock:
  - a lean-expert design audit of v1 (D1–D19, three blocking items);
  - v2, and v2.1, in which gate A2 became a Bonferroni rule, committed before calibration;
  - calibration, with all five gates passing (`results/cal819.json`);
  - a confirmation pass (FIX FIRST; three text-only blocking items, applied as v2.2; no script changed);
  - a smoke run on the final scripts, on shuffled and enciphered data only.
- **Run.** Once, at the tag, with every lock check passing. Single process, Idle priority, 2,392 s (arm A 1,760 s on
  CPU; arm B 631 s on the GPU). Peak RAM 3.4 GB; announced to the coordinator. Raw results were committed before this
  write-up (21889d55).
- **Origin.** PHASE_810 (v7.50) demoted C2015 for unequal fit of the comparison estimators. It left review flags on
  C2016 and C2022. The user said "go for it" (2026-12-13).
- **Interpreter.** `Python311` under AppData, the only Python here with transformers and CUDA; ByT5-small at commit
  68377bdc, from the local cache.

## Calls

### Arm A (C2016): PARTIAL; raw U does not hold
Under an equal fit (PHASE_810's smoothed n-gram cloze, with k and β chosen on each corpus's own validation lines), C2016's
edge-minus-middle contrast is larger in Voynich's real lines than in within-line word rotations of the same lines:

| Corpus (unit) | D_rot [95% CI] | Voynich − corpus [95% CI] |
|---|---|---|
| **VOY-ALL** (manuscript line) | **+0.303 [+0.195, +0.382]** | — |
| VOY-ALL__B (Currier B; direction check) | +0.344 [+0.212, +0.402] (8 test folios; under-covers) | — |
| LAT-691 (clause chunk) | −0.049 [−0.181, +0.092] | +0.352 [+0.178, +0.510] |
| ENG-691 (clause chunk) | −0.043 [−0.161, +0.083] | +0.346 [+0.188, +0.485] |
| LAT-EBEN (print-line fragment) | +0.006 [−0.127, +0.125] | +0.297 [+0.141, +0.446] |
| LAT-PICC (print-line fragment) | +0.021 [−0.087, +0.142] | +0.282 [+0.121, +0.421] |
| **GER-BR1500** (print-line fragment) | **+0.259 [+0.112, +0.405]** | **+0.044 [−0.140, +0.214]** (not separated) |
| ITA-DANTE (verse line) | +0.062 [−0.110, +0.230] | +0.241 [+0.050, +0.433] |

**C2016's own figure (raw U) does not hold under the equal fit.**
- Voynich's U (+0.324) is not separated from LAT-691 (+0.187), ITA-DANTE (+0.165) or GER-BR1500 (+0.348).
- On C2016's own corpora and first 300 test lines:

  | Corpus | U (PHASE_691 transformers) | U (equal-fit n-gram) |
  |---|---|---|
  | Voynich | +0.281 | +0.329 |
  | Latin | +0.091 | +0.364 |
  | English | −0.066 | −0.089 |

  The Voynich − Latin difference is −0.035 [−0.227, +0.148]. Latin's value depends on the estimator; Voynich's and
  English's barely move.

**Consequence** (pre-registered 3×2 table, PARTIAL × raw-U-fails): **C2016 goes to Tier 3 as a whole.**
- The figure is demoted on a named flaw, unequal fit of the comparison estimators (null-driven).
- Routes back: the D_rot result above; for the figure, a transformer re-run with a fit gate.
- The interpretive clauses (SPEC-WORK-CLOSE, "instruction block") were not tested.

### Arm B (C2022's natural-language contrast): DESCRIPTIVE, no call
- **The rule was not met.** ByT5-small did not pass its positive-control rule. In only 2 of 6 plain-NL texts (ENG-691,
  GER-BR1500) did real word order score lower than three within-line shuffles of the same line, with a unit-bootstrap
  interval below 0. Four were required.
- **Pre-written reading:** "ByT5's scoring shows no order sensitivity on enough NL texts; no call."
- **Voynich, descriptive only:** real minus shuffle +0.002 [−0.014, +0.019] bits per byte.
- **Item (3) is void either way.** C2022's ByT5 evidence (the 67% classifier, Mann–Whitney p 0.003, and real 6.96
  against "shuffled" 6.65) is a broken baseline.
  - PHASE_691's two samplers draw lines of different lengths (52 against 62 bytes).
  - On letter-shuffled lines, which have no word or letter order, the samplers alone give 7.86 against 7.38 (+0.48,
    p 0.0073; PHASE_819 v1 smoke, null-driven).
- **Consequence (pre-written):**
  - the NL-contrast clause goes to Tier 3 ("untested by a sensitive instrument");
  - C2022 is restated to its TinyLlama items (1)–(2), which have no shuffled-text or NL control;
  - the closing "combined evidence" sentence is struck;
  - C2022 leaves the basis of "natural language written one token per word: excluded". C132 remains.

## The inherited construction error (results check E1)
- **The fault.** PHASE_810's corpus build rejoins words hyphenated across print lines only when the mark is `-` or `¬`.
  The GER-BR1500 source marks line-end hyphenation with `=` at 459 line ends (Ebendorfer 2, Piccolomini and Dante
  none). So GER-BR1500's lines can begin and end with word fragments.
- **Untested as a cause.** Whether this produces GER-BR1500's D_rot was not tested.
- **The call stands.** GER-BR1500 is the only text Voynich was not separated from. Fixing that one text after seeing
  the result would be an asymmetric update.
- **What a fix needs.** A corrected re-test needs its own pre-registration: every corpus rebuilt with every line-end
  hyphen mark rejoined, and the same locked statistic.
- **PHASE_810.** The same build fed PHASE_810. The effect of the fault on its GER-BR1500 compression figures is not
  assessed.

## Locked descriptives (no call; results check §5 governs what may be read)
- **Stream-context D_rot** (LAT-691 and ENG-691 left out, since their line order is random): VOY +0.281
  [+0.171, +0.356]; GER-BR1500 +0.096 [−0.051, +0.251]; LAT-EBEN, LAT-PICC and ITA-DANTE about 0. No pair intervals
  were computed in stream context, so no separation is claimed.
- **Masked-junction D:** VOY +0.258; not like-for-like across corpora.
- **D_rot(w20):** the same pattern as the primary.
- **Arm B Δ_across:** negative in every corpus (VOY −0.119); not byte-matched.
- **Enciphered-NL Δs:** −0.057 to +0.009. Enciphering does not make ByT5's order response uniform.
- **bpc levels** (VOY 6.963; plain NL 5.72–6.77; enciphered NL 7.14–8.08) are not comparable across scripts.
- **GER-BR1500's D_rot** may be stated only as: "on this instrument a print-line-fragment NL text gives a D_rot
  comparable to Voynich's; the cause is not identified" (E1 recorded). A NOTE only.

## What may be said
- **C2016.** C2016's U-shape figure was an estimator artefact against Latin. Under an equal fit, Voynich's line-position
  excess (D_rot) exceeds five of six NL texts and its own Currier B subset agrees. The one text it does not exceed has a
  recorded construction fault.
- **C2022.** C2022's NL contrast never had valid evidence. Its ByT5 leg was a sampler artefact. The replacement probe
  could not see word order even in plain NL, so the clause is untested.
- **Never:**
  - "C2016 refuted" or "falsified" (it is Tier 3, not Tier 1);
  - "Voynich has no line-position structure" (C956 and C357 are untouched);
  - "the line-position effect is confirmed";
  - "Voynich is NL-like";
  - "C2022 refuted";
  - "natural language is no longer excluded" (C132 remains);
  - "ByT5 shows no structure in Voynich".
- **Tier 0** is untouched.

## Registry decision (at bookkeeping, on the user's word)
- **C2016:** Tier 2 → 3, with the exact annotation in `results/audit/lean_results_check.md` §4. The PHASE_810 review
  flag is marked CLOSED.
- **C2022:** restated (the row text is in the results check, §6). It stays Tier 2 as a bare measurement of items
  (1)–(2); the NL-contrast clause is Tier 3. The PHASE_810 review flag is marked CLOSED.
- **Rival-exclusion documents:** C2022 is removed from the NL-exclusion basis in STATUS_BRIEF, frozen_conclusion,
  falsifications and model_boundary (file-by-file edits in the results check, §6).
- **Consistency edits:** the scope note on C173, and pointers on C2032, C2033, C2055 and C2036.
- **User decisions** (flagged by the pre-registration and the results check):
  1. the tier of item (3)'s classifier part: retracted, or void inside the annotation;
  2. whether the restated C2022, with items (1)–(2) and no control, stays Tier 2.

## Would need a new phase
- **The corrected GER-BR1500 re-test** (E1): all corpora rebuilt with every line-end hyphen mark rejoined, and the
  locked D_rot statistic. This is the direct route back for C2016's line-position clause.
- **A sensitive order probe for the NL contrast:** cased and punctuated NL, a masked or span-corruption scoring mode
  matched to ByT5's pretraining, and positive controls that pass.
- **A fit-gated transformer re-run** for C2016's figure.

## Files
- `PRE_REGISTRATION.md`: v2.2, locked.
- `scripts/`: `pos819.py`, `byt5_819.py`, `cal819.py` and `run819.py`.
- `results/`:
  - `cal819.json` and its logs;
  - `run819.json` and its logs;
  - smokes (v1 kept as `_v1`);
  - `input_checksums819.json`;
  - `audit/` (design audit, confirmation pass, results check, and the audit's check scripts).
