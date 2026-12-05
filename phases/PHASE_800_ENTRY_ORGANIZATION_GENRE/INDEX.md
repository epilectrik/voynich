# PHASE_800 — Which kind of book is each section organized like?

**Status:** STAGE 1 LOCKED (2026-12-04, tag `phase800-stage1-lock`). Stage 1 uses comparison books only; no Voynich
feature has been computed. Stage 2, the Voynich placement, will be specified in pre-registration v3 after Stage 1.
Bookkeeping not done.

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

## Files
- `PRE_REGISTRATION.md`, `CORPUS_SPEC.md`, `DECISIONS_800.md`.
- `scripts/stage1_800.py`: features, admission, gates and selftest.
- `scripts/dep800.py`: the dependence check.
- `scripts/corpus/`: one builder per work, plus the validator.
- `results/`: inventory, build reports, `stage1/`.
