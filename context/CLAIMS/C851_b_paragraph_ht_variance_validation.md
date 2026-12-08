# C851: B Paragraph HT Variance Validation

**Tier:** 2

> **Note (v7.49).** PHASE_802/803 (exploratory; 2026-12-07, v7.49): restated as rare-vocabulary position (HT = the rare words outside the manuscript's 480 most frequent). On the first line of folios and paragraphs the rare share is 1.68× / 1.69× the other lines, above three line controls (Aberdeen, Brunschwig 1500, Gaskell–Bowern gibberish: 0.81–1.08). About three quarters of the excess is carried by rare tokens containing p or f (C1788): with each text's own two most first-line-enriched units removed by one rule, B's ratio is 1.16 (controls at most 1.05). That residual stays above every line control at k = 1–3, runs through the whole first line, and is UNRESOLVED. The rare first-line words are mostly not one-glyph respellings of common words. Descriptive: three line controls without confidence intervals of their own; the symmetric-removal rule was written after PHASE_803's Parts A–C had been seen.
**Scope:** Currier-B
**Phase:** PARAGRAPH_INTERNAL_PROFILING

## Constraint

B paragraph HT enrichment pattern validated at full inventory scale. Line 1 HT rate is 46.5% vs body 23.7% (+13.4pp delta). 76.8% of multi-line paragraphs show positive delta.

## Evidence

| Metric | Value | Expected |
|--------|-------|----------|
| Mean HT rate | 36.4% | - |
| Line 1 HT rate | 46.5% | 44.9% (C840) |
| Body HT rate | 23.7% | 29.1% (C840) |
| HT delta | **+0.134** | +0.158 (C840) |
| Positive delta rate | **76.8%** | ~76% (C840) |
| First token is HT | 75.6% | - |

## Interpretation

C840 findings validated at full paragraph inventory:
- Header enrichment effect robust
- 76.8% positive delta exactly matches expectation
- First token being HT (75.6%) correlates with gallows-initial pattern

## Relationship to Existing Constraints

| Constraint | Relationship |
|------------|--------------|
| C840 | VALIDATES - B paragraph mini-program structure |
| C842 | VALIDATES - B paragraph HT step function |
| C843 | ALIGNS - B paragraph prefix markers |

## Provenance

- Script: `phases/PARAGRAPH_INTERNAL_PROFILING/scripts/06_b_ht_variance.py`
- Data: `phases/PARAGRAPH_INTERNAL_PROFILING/results/b_ht_variance.json`

## Status

CONFIRMED
