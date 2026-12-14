# C121: 49 Instruction Equivalence Classes

**Tier:** 2 (was 0; Tier-0 restatement 2026-12-07, v7.49, human sign-off: a defined partition, a tool — see INDEX.md row) | **Status:** RESTATED 2026-12-07 | **Phase:** Phase 20

> **Note (v7.49).** Tier-0 restatement (2026-12-07, v7.49, human sign-off; PHASE_802, exploratory): Tier 0 → 2, restated as a defined partition, a tool and not a finding. The 49 classes are the Phase 20A Ward clustering of the manuscript's 480 most frequent words on hand-coded features (a first-two-letter operator code, frequency rank, length capped at 8, hand lists, a constant); no transition feature is used. k = 49 is the upper bound of the search loop: the between/within ratio can only rise along a Ward tree, so the last k tried always wins. The partition in use is the 2026-01-16 re-run, whose Phase 19A input fell back silently to a constant (ARI 0.60 to the 2025-12-31 original on the 459 shared types). C330's cross-validation is word-level and involves no classes; C331 finds no natural class count; held out, the classes carry about as much context information as their first-two-letter groups (chance-corrected R² excess +0.069 against +0.080). Rows that use the classes use a defined grouping.

---

## Claim

The Currier B grammar compresses 479 unique token types into exactly 49 instruction equivalence classes, achieving 9.8x compression.

## Evidence

- 479 distinct token types in canonical B vocabulary
- Merge to 49 classes preserving transition structure
- 9.8x compression ratio (479 ÷ 49)
- Asymptotic: further merging loses structural information
- Cross-validated: no single folio dominates (max 0.25% entropy change)

## Significance

This compression proves the text is:
- NOT random (would not compress)
- NOT natural language (different compression signature) [historical: the compression contrast C2015 is Tier 3 (v7.50) and C132 is Tier 3 (v7.52); natural language written one token per word is excluded only in the measured cases of C2091 and C2114]
- A FORMAL SYSTEM with finite instruction set

## Related Constraints

- C124 - 100% grammar coverage
- C331 - 49-class minimality confirmed
- C411 - Grammar deliberately over-specified (~40% reducible)

## Key Metric

| Metric | Value |
|--------|-------|
| Raw token types | 479 |
| Equivalence classes | 49 |
| Compression ratio | 9.8x |
| Grammar coverage | 100% |

---

## Navigation

← [INDEX.md](INDEX.md) | ↑ [../CLAUDE_INDEX.md](../CLAUDE_INDEX.md)
