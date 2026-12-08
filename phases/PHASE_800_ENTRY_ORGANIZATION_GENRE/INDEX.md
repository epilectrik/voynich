# PHASE_800 — Which kind of book is each section organized like?

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). No constraint row: Stage 1 stopped at its pre-registered gates, and no Voynich value was computed. The status lines below are as recorded at the run.

**Status:** STAGE 1 COMPLETE (2026-12-04): **STOP** at the pre-registered gates. Organization carries genre above
chance in plain text, but below the bar, not within English, not under the encoding forms, and no better than
composition alone. Stage 2 (the Voynich placement) is therefore not run, and no Voynich feature was ever computed in
this phase. Locked at `phase800-stage1-lock` (335bec75). Bookkeeping not done.

**Question.** For each Voynich section with paragraph text, which kind of medieval book is its entry organization
most like? Or is it unlike all of them? Stage 1 first asks whether entry organization identifies genre in real books
at all: across languages, under several things a script might do to words, and beyond composition.

**Design.** `PRE_REGISTRATION.md` v2. Two lean-expert design audits:
- v0: NEEDS REDESIGN (R1–R16).
- v1: STAGE 1 LOCKABLE AFTER REQUIRED EDITS (U1–U4, N1–N13, S1–S5). All edits applied.

**Comparison corpus.** 45 works built under `CORPUS_SPEC.md` v2 by five builder agents. Every file passes
`scripts/corpus/validate800.py`, and every work's 20-break check by eye is recorded in the file.

| Genre | Families | Languages |
|---|---|---|
| HERBAL | 6 | de, la, fr, en |
| RECIPE | 6 | la, de, en |
| ASTRO | 5 | en, la, es |
| REGIMEN | 8 | en, de/la, es |
| TREATISE | 4 | la, it |
| RECORDS | 5 | la, de, cak |

- Cleaned text is kept in the git-ignored `external/phase800_corpora/_clean/`, because several sources are
  research-only. The build reports are in `results/corpus_build_*.md`, and the inventory is in
  `results/corpus_inventory.md`.
- Decisions taken before any feature are in `DECISIONS_800.md`:
  - D1–D6: corpus cuts and rules;
  - D7: a 6-gram dependence check, which made no merges (`results/stage1/family_merges.json`).

**Found on the way (outside this phase; for a later check):**
- `sources/brunschwig_1512/brunschwig_1512_assembled.txt` repeats some passages, because it joins overlapping page
  ranges. Earlier phases that counted words in it counted those passages twice.
- `sources/antidotarium_nicolai/antidotarium_nicolai_latin_plain.txt` keeps footnote digits and folio marks, includes
  7 recipes inserted from the 1581 edition, and follows the 1917 edition's order. Earlier Section S matching used it.

## Stage 1 results (comparison works only)

**Admission (label-free).**

| Feature | Split-half reliability | Stability against E0 (E1 / E2 / E3 / E4) | Admitted |
|---|---|---|---|
| F1 opening private words | 0.85 | 0.92 / 0.86 / 0.82 / **0.51** | no (E4) |
| F2 opening formula | 0.78 | 0.98 / 0.99 / 0.97 / 0.93 | yes |
| F3 ending formula | 0.72 | 0.93 / 0.82 / 0.82 / 0.78 | yes |
| F4 restart at the break | 0.61 | 0.93 / 0.74 / **0.65** / **0.60** | no (E3, E4) |
| F5 private vocabulary | 0.57 | 0.90 / 0.92 / 0.89 / 0.75 | yes |
| F6 neighbour similarity | 0.67 | 0.92 / 0.98 / 0.89 / 0.88 | yes |

**Gates** (35 family-genre units, 6 genres, chance 0.167; p values from label permutations within language strata,
1,000 each).

| Gate | Bar | Result | Pass |
|---|---|---|---|
| G1 genre | ≥ 0.50 and p < 0.01 in every form | E0 0.468 (p 0.002); E1 0.426 (0.009); E2 0.421 (0.005); E3 0.332 (0.055); E4 0.271 (0.124) | **no** |
| G2 English (HERBAL, RECIPE, ASTRO, REGIMEN) | p < 0.05 in E0 and E3 | E0 0.333 (p 0.26); E3 0.167 (p 0.61) | **no** |
| G2b Latin (reported only) | — | E0 0.633 (p 0.003); E3 0.267 (p 0.31) | — |
| G3 language control | reported | above chance: genre +0.30, language +0.13 (E0); E3 +0.17 vs +0.14 | genre beats language |
| G4 transfer (E0 centroids) | ≥ 0.40 | E1 0.342, E2 0.386, E3 0.383, E4 0.256 | **no** |
| G5a composition alone | reported | E0 0.469, E1 0.442, E2 0.510, E3 0.482, E4 0.524 | — |
| G5b residualized on size and type–token ratio | G1's bars | E0 0.392 (p 0.006) … E4 0.285 (p 0.10) | **no** |
| G6 attested breaks only | G1's bars | E0 0.424 (p 0.007) … E4 0.290 (p 0.12) | no |

**Verdict: STOP.** G1, G2, G4 and G5b fail. Under the pre-registration, an organizational fingerprint of this kind
cannot place the Voynich sections, so Stage 2 is not run.

**What the numbers say.**
- In plain text, entry organization does carry genre: 0.47 against a chance of 0.17, p 0.002. But the four
  organizational features do no better than four plain composition measures: entry size, type–token ratio, hapax
  share and word length (0.47).
- The signal shrinks under the encoding forms, i.e. several spellings per word, sub-word units and marked openings.
  It reaches chance under E3 and E4, the forms closest to what is known of the Voynich script.
- Within English it is absent.
- By genre:
  - **HERBAL and ASTRO** keep a recall of at least 0.5 in every form (HERBAL 0.67 / 0.50 / 0.67 / 0.67 / 0.67;
    ASTRO 0.67 / 0.67 / 0.50 / 0.67 / 0.67).
  - **RECIPE, REGIMEN, TREATISE and RECORDS** collapse.
  - **REGIMEN and TREATISE** are mostly confused with each other: 4 of 8 REGIMEN units go to TREATISE, and 3 of 4
    TREATISE units to REGIMEN. Both are books of discursive chapters.
- The HERBAL signal comes from the printed headings. Without headings, HERBAL recall falls from 4/6 to 1/6. Plant
  entries open with a formula ("Of …", "Von … wasser"), which a Voynich page need not have. Framework-as-null applies:
  this is not an herbal signature of the text itself.
- ASTRO recall stays at 4/6 in most sensitivities.

**Sensitivities** (E0, G1 statistic; reported, not deciding).

| Run | Balanced accuracy (p) | Notes |
|---|---|---|
| primary | 0.468 (0.001) | |
| no headings | 0.413 (0.002) | HERBAL 4/6 → 1/6 |
| label words included | 0.475 (0.001) | |
| numerals dropped | 0.468 (0.001) | |
| size-matched L = 31 | 0.458 (0.008) | 22 units, 4 genres |
| size-matched L = 52 | 0.400 (0.008) | |
| size-matched L = 83 | 0.453 (0.002) | |
| size-matched L = 107 | 0.517 (0.001) | |

Feature–size correlation over units: F2 +0.20, F3 −0.44, F5 +0.31, F6 +0.03.

**What this does and does not say.**
- **It does not say** the Voynich is unlike these genres, or that its sections lack organization. No Voynich value
  was computed.
- **It says** that, with these books and these features, entry organization does not identify genre well enough to
  place a text whose words are disguised. The pre-registered alternative was "an organizational fingerprint could
  then not place the Voynich either", and that is what holds.
- A narrower question, such as "astrological/calendar book or not", would need its own pre-registration and *new*
  books. These books have now been seen, so reusing them would be circular.

**Disclosed after the lock.** A `--sens` mode was added to `stage1_800.py` after the lock to tabulate the
pre-registered sensitivities (headings, labels, numerals, size-matched). The gate code was not changed, and the
gates had already run from the locked script.

## Files
- `PRE_REGISTRATION.md`, `CORPUS_SPEC.md`, `DECISIONS_800.md`.
- `scripts/stage1_800.py`: features, admission, gates and selftest.
- `scripts/dep800.py`: the dependence check.
- `scripts/corpus/`: one builder per work, plus the validator.
- `results/`: inventory, build reports, and `stage1/`: features800_*.json, admission800.json, gates800.json,
  sensitivity800.json and the run logs.
