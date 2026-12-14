# PHASE_821 — A measured basis for the natural-language exclusion (C132)

**Status:** STOPPED AT CALIBRATION (2026-12-13). The pre-registered code check C3 (a full positional-code plant must be
detected in every text) failed in 13 of 20 texts. Under §6 a failed code check stops the phase before B is placed.
- **What did not happen.** There is no lock and no run. **Currier B was not placed**, and no B statistic of §4 was
  computed. B therefore stays unexposed on G_edge, which keeps any redesign blind on the B side.
- **Phase record only.** At bookkeeping (v7.52, 2026-12-13, on the user's word) the scoping fallback was applied: C132 is demoted 1 → 3 and restated to the measured cases (C2091, C2114), its v7.51 flag closed; pointer on C119 and scope note on C173 updated. No new row. Runtime: calibration 2,632 s.
- **Origin.** The v7.51 C132 flag: with C2015 and C2022 demoted, C132 is the only registry basis for "natural language
  written one token per word: excluded", and no independent measurement is stated for it (RESEARCH_AGENDA Tier A
  item 1d). Started under the user's "proceed as you see fit" (2026-12-13).
- **Design history.**
  1. Scoping v1, then a lean scoping audit (REVISE SCOPE); scoping v2 and v2.1.
  2. Corpus scouting and follow-up (`data_scout/MANIFEST.md`). Corpus Middelnederlands downloads were deleted, because
     its robots.txt disallows ClaudeBot.
  3. Pre-registration v1, then a design audit (REVISE, D1–D20); v2.
  4. v2.1: rule (a) became a difference test, after a synthetic power check.
  5. Corpus build: 20 decisive texts in 10 languages, N = 1,800 (CORPUS_SPEC, `results/build821_report.md`); v2.2.
  6. Confirmation pass (FIX FIRST, B1–B5) and its diff check (D1); v2.3, frozen at tag `phase821-freeze` (bff7d846).
- **Calibration.** `results/cal821.json`, `cal821_log.txt`, per-replicate logs in `cal821_reps.jsonl.gz`. NL texts and
  controls only, one process at Idle priority, 2,632 s, announced to the coordinator.

## What calibration found (NL and controls only)

**1. Gates.**
- **C1** (a permuted copy covers 0) and **C2** (one-to-one map invariance, bit for bit): pass.
- **C4, floor check:** passes. On the case-folded, fillers-dropped variant, the median G_edge of the 15 verse texts is
  +0.187, against +0.068 for the three pure run-on texts. So the statistic tracks line organisation.
- **C3 code check: FAILS.** At p = 1.0 (every line-initial and line-final token replaced by a position-specific variant
  of its type), the both arm is detected (planted G above the text's own 97.5th percentile in at least 80% of 200
  replicates) in only 7 of 20 texts: Märterbuch, Rimado, Baena, Dante, Teseida, Kaufmann and Syriac. At p ≤ 0.4
  detection stays at the false-positive rate (0–5%) in 18 texts, and reaches 14% and 22% in Kaufmann and Syriac.

**2. Why C3 fails (post hoc diagnosis; `scripts/diag821_c3.py`; NL only).**
- **The plant works, but raises G only a little.** In Seneca's *Medea* the full plant moves median G from +0.062 to
  +0.086.
- **The cause is the map-invariant feature design (§4.2).**
  - Only frequent types keep an identity; rarer types are pooled into frequency bands.
  - In real texts with a high type-token ratio, most planted variants are rare. They land in bands shared with ordinary
    rare words, so most of their position information is pooled away.
  - Where line edges already carry capitals or rhyme words, the plant adds little to what the text already shows.
- **The synthetic smoke could not reveal this.** Its Zipf vocabulary made planted variants frequent enough to keep
  identities.
- **So C3 was not a code check on real texts.** It measured the instrument's sensitivity to positional codes spread
  over rare words, and that sensitivity is low.

**3. Full-rule power check (descriptive).**
- A planted code at B-matched strength, and at p = 0.4, was put into each class's median text: *Libro de Alexandre* for
  L and the Veckinchusen letters for N. Judged against the rest of the panel, the planted text read INSIDE in all 20
  runs, in both classes.
- As frozen, the decision rule would almost never have returned OUTSIDE for codes of that kind.

**4. The NL bar (descriptive).** G_edge in bits per token, at N = 1,800, written forms with case kept:

| Text | Language | Class | G_edge median [95%] |
|---|---|---|---|
| ren_hartebok | Middle Low German | L | +0.380 [+0.125, +0.462] |
| laeme_havelok | Middle English | L | +0.349 [+0.294, +0.404] |
| ref_F002_runtinger | German | N | +0.332 [+0.039, +0.455] |
| mvn_bs | Middle Dutch | L | +0.327 [+0.262, +0.423] |
| mvn_vds | Middle Dutch | L | +0.322 [+0.257, +0.383] |
| galli_fr1376_erec | French | L | +0.313 [+0.257, +0.361] |
| ref_F069_ring | German | L | +0.305 [+0.244, +0.363] |
| ren_spieghel | Middle Low German | N | +0.292 [+0.171, +0.355] |
| ref_F024_maerterbuch | German | L | +0.261 [+0.199, +0.346] |
| hsms_ALX | Castilian | L | +0.189 [+0.084, +0.237] |
| hsms_BAE | Castilian | L | +0.177 [+0.090, +0.276] |
| hsms_RIM | Castilian | L | +0.122 [+0.071, +0.171] |
| htr_ita583_teseida | Italian | L | +0.097 [+0.055, +0.135] |
| htr_ita79_dante | Italian | L | +0.088 [+0.056, +0.117] |
| htr_arsenal1046_ovid | Latin | L | +0.077 [+0.048, +0.102] |
| petrarchive_rvf | Italian | L | +0.073 [+0.032, +0.150] |
| cremma_lat6395_medea | Latin | L | +0.072 [+0.042, +0.099] |
| ren_veckinchusen | Middle Low German | N | +0.067 [+0.007, +0.173] |
| dm_kaufmann | Hebrew | N | +0.008 [−0.030, +0.057] |
| syr_onb1_gospels | Syriac | N | +0.007 [−0.021, +0.035] |

- **The bars B would have had to clear.** 99% new-language bounds (REML; τ² 0.0118, σ² ≈ 0): L +0.557, N +0.420 on
  G_edge; L +0.913, N +0.783 on the normalised Ĝ_edge.
- **Reading, descriptive only.** NL manuscripts carry substantial word-level line-edge predictability. In verse it is
  0.07–0.38 bits per token. In run-on prose it is 0.29 (Spieghel) and 0.07 (Veckinchusen), and about 0.01 in the
  unvowelled abjads, which have no case. Case-folding lowers the case-kept texts by about 0.1 (for example Ring 0.305 to
  0.187, Hartebok 0.380 to 0.237).
- **Not a statement about B,** which was not measured.

## Why the phase stops rather than revises
- **The rule.** §6 says a failed code check stops the phase before B. Stopping is that rule applied.
- **Any redesign is now NL-unblind.** It would be designed after seeing NL values, and must be declared as such and
  pre-registered anew. It stays B-blind only because B was not placed.

## Consequence
- **The attempt to re-establish the exclusion did not reach a call.**
- **Applied at bookkeeping v7.52** (recommended here, approved by the user). The scoping memo's fallback applies in
  substance: re-establishment was not achieved. So C132 should be restated to the union of C2091 and C2114, its
  unscoped part should move to Tier 3, and the open part should be named. The lean scoping audit recommended the same
  if neither the test nor a rescope happened.
- **What a redesign would need.**
  - A map-invariant statistic sensitive to positional codes on rare words. One example: held-out type-specific edge
    rates under empirical-Bayes shrinkage across all types, with no identity cut-off.
  - A decision rule with measured power against the observed NL bar.
  - The C3 plant re-specified as a sensitivity report, not a code check.
  - Declared NL-unblindness.

## Never
- "B is NL-like", "B is inside the NL range", or "the NL exclusion is refuted". B was not placed.
- "Line position cannot distinguish B from NL." This statistic, as frozen, had no power to show it either way.
- "NL manuscripts are as line-structured as B." B's G_edge is not known.

## Files
- `SCOPING.md`; `PRE_REGISTRATION.md` (v2.3, frozen at `phase821-freeze`); `CORPUS_SPEC.md`.
- `data_scout/MANIFEST.md`. The corpora are git-ignored under `data_scout/` and `data/`.
- `scripts/`:
  - `g821.py`, `units821.py`, `cal821.py`, `run821.py` (`run821.py` never run except in smoke mode);
  - `skeleton821.py`, `diag821_c3.py`;
  - `build/`, `scout/`.
- `results/`:
  - `build821_report.*`, `build821_hashes.json`;
  - `cal821.json`, `cal821_log.txt`, `cal821_stdout.txt`, `cal821_reps.jsonl.gz`;
  - the smokes;
  - `audit/`: scoping audit, design audit v1, confirmation pass with diff check.
