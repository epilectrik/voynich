# PHASE_821 — A measured basis for the natural-language exclusion (C132)

**Status:** PRE-REGISTRATION v2.3, ready for the freeze (2026-12-13). No NL line-position statistic and no Currier B
statistic computed.
- **Origin.** The v7.51 review flag on C132: with C2015 and C2022 demoted, C132 is the only registry basis for "natural
  language written one token per word: excluded", and no independent measurement is stated for it (RESEARCH_AGENDA
  Tier A item 1d). Started under the user's "proceed as you see fit" (2026-12-13).
- **Goal.** Re-establish the exclusion on a pre-registered NL contrast, or rescope it to the measured cases (C2091,
  C2114).
- **Design history.**
  1. Scoping v1, then a lean scoping audit (REVISE SCOPE); scoping v2 and v2.1.
  2. Corpus scouting and follow-up (`data_scout/MANIFEST.md`). Corpus Middelnederlands downloads were deleted, because
     its robots.txt disallows ClaudeBot.
  3. Pre-registration v1, then a design audit (REVISE, D1–D20).
  4. v2; v2.1 (rule (a) became a difference test after a synthetic power check).
  5. Corpus build: 20 decisive texts in 10 languages, N = 1,800 (CORPUS_SPEC, `results/build821_report.md`); v2.2.
  6. Confirmation pass (FIX FIRST: B1–B5); v2.3.
- **The test.** G_edge is the held-out gain, in bits per token, for predicting that a word is line-initial or line-final
  from its identity, beyond line length. Recoding the words cannot change it. It uses matched-size page-block replicates
  and a within-line permutation null.
- **The rule.** B must pass a one-sided difference test against every text of a class, and also clear a 99% prediction
  bound for a new language, on both raw and normalised gain. The two classes are line-unit verse and other text.
- **Order.** Freeze, then calibration (NL and controls only), then lock, then B placed once.

## Files
- `SCOPING.md`; `PRE_REGISTRATION.md` (v2.3); `CORPUS_SPEC.md`
- `data_scout/MANIFEST.md`; corpora git-ignored under `data_scout/` and `data/`
- `scripts/`: `g821.py`, `units821.py`, `cal821.py`, `run821.py`, `skeleton821.py`; `scripts/build/` (corpus builds);
  `scripts/scout/`
- `results/`: `build821_report.*`, `build821_hashes.json`; smoke outputs; `audit/` (scoping audit, design audit v1,
  confirmation pass)
