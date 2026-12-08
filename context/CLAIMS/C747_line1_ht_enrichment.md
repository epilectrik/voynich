# C747: Line-1 HT Enrichment

**Tier:** 2 (was 0; re-tiered 2026-09-28 — Tier 0 holds only the restated conclusion, C121/C124) — FROZEN FACT

> **Note (v7.49).** PHASE_802/803 (exploratory; 2026-12-07, v7.49): restated as rare-vocabulary position (HT = the rare words outside the manuscript's 480 most frequent). On the first line of folios and paragraphs the rare share is 1.68× / 1.69× the other lines, above three line controls (Aberdeen, Brunschwig 1500, Gaskell–Bowern gibberish: 0.81–1.08). About three quarters of the excess is carried by rare tokens containing p or f (C1788): with each text's own two most first-line-enriched units removed by one rule, B's ratio is 1.16 (controls at most 1.05). That residual stays above every line control at k = 1–3, runs through the whole first line, and is UNRESOLVED. The rare first-line words are mostly not one-glyph respellings of common words. Descriptive: three line controls without confidence intervals of their own; the symmetric-removal rule was written after PHASE_803's Parts A–C had been seen.

> **Script-fault flag (v7.49, PHASE_797).** lettered line ids (e.g. '4a') sort before line 1, so in 11 of 82 folios the true line 1 is pooled into "lines 2+". The fault biases toward the null; fixed, the effect is stronger: on a read-only reconstruction line-1 HT is 52.3% vs 29.7% (+22.6 points, d 1.22, z 13.15) against the registered +20.3, d 0.99. Same-model code review, not a locked re-test; tier unchanged.

**Phase:** B_LINE_POSITION_HT
**Scope:** Currier B, all folios

## Statement

The opening line (position 1) of Currier B folios has dramatically elevated HT (unclassified token) density compared to all subsequent lines. Mean line-1 HT fraction is 50.2% vs 29.8% for lines 2+, a +20.3 percentage point enrichment.

## Evidence

| Metric | Value |
|--------|-------|
| Folios analyzed | 82 |
| Mean line-1 HT fraction | 50.2% |
| Mean lines-2+ HT fraction | 29.8% |
| Mean delta | +20.3pp |
| Direction | 69 positive / 0 zero / 13 negative |
| Wilcoxon signed-rank | W=3127, p < 10^-6 |
| Paired t-test (one-sided) | t=8.955, p < 10^-6 |
| Cohen's d | 0.989 |
| Permutation test (10,000x) | z=11.07, p=0.0000 |

The effect is present in all major sections:
- H (Herbal): +27.1pp, p=0.0000 (32 folios)
- B (Bio): +19.1pp, p=0.0004 (20 folios)
- S (Stars/Recipe): +14.7pp, p=0.0006 (23 folios)

## Interpretation

Opening lines of B folio-programs contain a disproportionate concentration of vocabulary outside the 49-class operational grammar. This is consistent with a "header" or "identification" zone that uses non-operational vocabulary before the executable control sequence begins.

## Depends On

- C166 (HT identification)
- C740 (HT = UN population identity)
- C404 (HT non-operational)

## Source

`phases/B_LINE_POSITION_HT/results/ht_line_position.json` (T1, T5)
