# C844: Folio Line 1 Double-Header Effect

**Tier:** 2

> **Note (v7.49).** PHASE_802/803 (exploratory; 2026-12-07, v7.49): restated as rare-vocabulary position (HT = the rare words outside the manuscript's 480 most frequent). On the first line of folios and paragraphs the rare share is 1.68× / 1.69× the other lines, above three line controls (Aberdeen, Brunschwig 1500, Gaskell–Bowern gibberish: 0.81–1.08). About three quarters of the excess is carried by rare tokens containing p or f (C1788): with each text's own two most first-line-enriched units removed by one rule, B's ratio is 1.16 (controls at most 1.05). That residual stays above every line control at k = 1–3, runs through the whole first line, and is UNRESOLVED. The rare first-line words are mostly not one-glyph respellings of common words. Descriptive: three line controls without confidence intervals of their own; the symmetric-removal rule was written after PHASE_803's Parts A–C had been seen. PHASE_807 (C2113): rare MIDDLEs (found in 2–5 folios) are 8.5% of MIDDLE tokens on folio first lines, 6.6% on other paragraph first lines and 2.6% on body lines (registered parser; today's 8.0 / 6.7 / 3.1%).
**Scope:** B
**Phase:** B_PARAGRAPH_STRUCTURE

## Constraint

B folio line 1's elevated HT rate (50.2% per C747) results from the overlap of folio-level header and first paragraph header functions. Folio line 1 is a double-header.

## Evidence

From paragraph_analysis.json:

| Position | First Token HT% | Paragraph Line 1 HT% |
|----------|-----------------|----------------------|
| Folio line 1 | 79.0% | 44.9% (overlaps with folio header) |
| Mid-folio paragraph start | 73.8% | 43.6% |

**Component analysis:**
- C747 folio line 1: 50.2% HT
- C840 paragraph line 1: 44.9% HT
- C840 paragraph body: 29.1% HT

The extra ~5pp in folio line 1 (50.2% vs 44.9%) represents the folio-level identification component that only appears once per folio.

## Structural Interpretation

```
FOLIO LINE 1 = FOLIO HEADER + PARAGRAPH 1 HEADER
  ↓
Combined HT rate: 50.2%

PARAGRAPH 2+ LINE 1 = PARAGRAPH HEADER ONLY
  ↓
Single-function HT rate: 43.6%
```

## Why This Matters

C747 documented the phenomenon; C844 explains the mechanism:
1. Every paragraph has a header zone (C840)
2. Folios have an additional identification layer
3. Folio line 1 combines both, producing the highest HT density

## Provenance

- Script: `phases/B_PARAGRAPH_STRUCTURE/investigate_paragraphs_v2.py`
- Data: `phases/B_PARAGRAPH_STRUCTURE/results/paragraph_analysis.json`
- Depends: C747 (folio line 1 HT), C840 (paragraph structure)

## Status

CONFIRMED - Mechanistic explanation for C747.
