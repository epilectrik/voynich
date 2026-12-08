# C750: Opening-Only HT Asymmetry

**Tier:** 2 (was 0; re-tiered 2026-09-28 — Tier 0 holds only the restated conclusion, C121/C124) — FROZEN FACT

> **Note (v7.49).** PHASE_802 (exploratory; 2026-12-07, v7.49): restated as rare-vocabulary position (HT = the rare words outside the manuscript's 480 most frequent). The first-line excess it rests on is above all three line controls (descriptive; C747 as restated); its opening-only asymmetry is not compared with controls (PHASE_802, PHASE_803).

> **Script-fault flag (v7.49, PHASE_797).** lettered line ids are sorted before line 1, and the "interior" set includes the last line it is compared with. Both effects are negligible: with lines 2 to N−1 the last line is 30.8–30.9% HT against 29.6% (p about 0.45, registered 0.497), so there is still no closing enrichment. Same-model code review, not a locked re-test; tier unchanged.

**Phase:** B_LINE_POSITION_HT
**Scope:** Currier B, all folios

## Statement

The HT enrichment at folio boundaries is opening-only. The last line of B folios has 30.8% HT density, indistinguishable from interior lines at 29.8% (Wilcoxon p = 0.497). Folios have an asymmetric structure: an HT-enriched header at line 1, followed by uniform operational density through the final line.

## Evidence

| Position | Mean HT% | vs Interior p |
|----------|----------|---------------|
| Line 1 (first) | 50.2% | < 10^-6 |
| Interior (2 to N-1) | 29.8% | baseline |
| Line N (last) | 30.8% | 0.497 (ns) |

## Interpretation

Programs begin with identification but end without closure marking. This is consistent with a control system that runs to completion — the "end" is simply the absence of further instructions, not a formal termination signal using non-operational vocabulary.

## Depends On

- C747 (line-1 HT enrichment)
- C748 (step function)
- C233 (LINE_ATOMIC)

## Source

`phases/B_LINE_POSITION_HT/results/ht_line_position.json` (T6)
