# C933: Prep Verb Early Concentration

**Tier:** 3 (was 2; registry cascade 2026-09-28, v7.26 — see INDEX.md row)

> **Note (v7.48).** PHASE_796 (2026-12-02, v7.48, C2111): the v7.26 reason below is withdrawn: C1259 T3's p (0.639) counted rounding outcomes of a permutation of 21 averages, not a test. This row's 'paragraph' was the folio (runs of ≥ 8 consecutive line numbers, headers included). As a folio-position measurement it replicates (MIDDLE-exact tokens mean position 0.419, p 0.0005; PREFIX tokens 0.476, p 0.006; registered parser, the same under today's). Inside paragraph bodies there is no early concentration on the registered parser's token sets (PREFIX tokens 0.493, p 0.36, powered). The replicated quantity is the folio position of tokens whose MIDDLE (or PREFIX) is te, pch, tch or lch; the 'prep verb'/Brunschwig reading is a gloss and is not tested. Tier 3 is kept until a human signs off a return to Tier 2; whether headers or a folio's first lines carry it is not tested.
**Scope:** B
**Phase:** PARAGRAPH_EXECUTION_SEQUENCE

## Constraint

Brunschwig-grounded prep verbs (pch=chop, lch=strip, tch=pound, te=gather) concentrate 2-3x in the first quintile of B paragraphs compared to the last quintile. This is consistent with material preparation being specified early in a "job card" rather than executed mid-procedure.

## Evidence

Analysis of 80 B paragraphs with 8+ lines:

**Prep verb quintile distribution:**

| Prep MIDDLE | Gloss | N | Avg Pos | Q0 | Q4 | Ratio |
|-------------|-------|---|---------|-----|-----|-------|
| te | GATHER | 549 | 0.394 | 30% | 11% | 2.7x |
| pch | CHOP | 255 | 0.429 | 33% | 12% | 2.8x |
| tch | POUND | 371 | 0.424 | 26% | 14% | 1.9x |
| lch | STRIP | 576 | 0.445 | 22% | 17% | 1.3x |

All four prep verbs have average positions below 0.45 (early half).

**Specification vs execution vocabulary (permutation test):**

| Category | N | Avg Position |
|----------|---|-------------|
| Specification (prep + fire degree + thermal compounds) | — | Earlier |
| Execution (generic heat/cool/monitor + control flow) | — | Later |
| Permutation p-value (one-sided) | | 0.0697 |

The permutation test is marginal (p=0.070) because fire degree parameters (ke, kch) are uniformly distributed — they're ongoing operations, not one-time specifications. When restricted to prep verbs alone, the early concentration is unambiguous.

## Interpretation

Material preparation vocabulary front-loads within paragraphs. This parallels Brunschwig recipe structure where material identity and preparation instructions appear at the beginning of each recipe ("Take three pounds of turpentine, chop finely...") before the procedural body begins.

The prep verbs specify *what materials are being processed*. This is specification vocabulary, not execution vocabulary — you don't keep re-specifying materials mid-loop.

## Relationship to Existing Constraints

| Constraint | Relationship |
|------------|--------------|
| C932 | VALIDATES - Prep verbs are one mechanism driving the body vocabulary gradient |
| C840 | COMPATIBLE - Body gradient sits below header; prep verbs in early body, not header |
| C893 | COMPATIBLE - Paragraph kernel signature is orthogonal to prep verb position |

## Provenance

- Script: `scratchpad/prep_verb_position_test.py`
- Phase: PARAGRAPH_EXECUTION_SEQUENCE

## Status

ARTIFACT — Phase 451 retest (C1259 T3) found that 77% of prep verb tokens (te, pch, tch, lch) occur on Mode A lines. The early concentration reflects Mode A vocabulary character, not a paragraph-positional gradient. Within Mode B lines only, prep verbs show no positional bias (combined mean position 0.473, permutation p=0.639). The original test pooled all lines without mode awareness.

**Provenance:** `phases/GRADIENT_DECOMPOSITION/results/gradient_decomposition.json` (T3), C1259.
