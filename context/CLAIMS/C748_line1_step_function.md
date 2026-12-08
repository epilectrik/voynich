# C748: Line-1 Step Function

**Tier:** 2 (was 0; re-tiered 2026-09-28 — Tier 0 holds only the restated conclusion, C121/C124) — FROZEN FACT

> **Note (v7.49).** PHASE_802 (exploratory; 2026-12-07, v7.49): restated as rare-vocabulary position (HT = the rare words outside the manuscript's 480 most frequent). The first-line excess it rests on is above all three line controls (descriptive; about three quarters carried by p/f tokens, C747 as restated); its step-function shape is not compared with controls (PHASE_802, PHASE_803).

> **Script-fault flag (v7.49, PHASE_797).** lettered line ids are sorted before line 1, so in 11 folios a lettered line takes position 1 and the true lines shift down. The fault smooths the profile: on a read-only reconstruction the step is sharper (position 1 52.3%, position 2 29.1% against the registered 31.7%) and table values move by up to 2.6 points; the conclusion holds with changed numbers. Same-model code review, not a locked re-test; tier unchanged.

**Phase:** B_LINE_POSITION_HT
**Scope:** Currier B, all folios

## Statement

HT enrichment at folio opening is a sharp step function, not a gradient. Line position 1 has 50.2% HT density; position 2 drops immediately to 31.7%, and positions 3-10 remain flat at 27-33%. The enrichment is confined to a single line.

## Evidence

| Position | n folios | Mean HT% | SE |
|----------|----------|---------|----|
| 1 | 82 | 50.2% | 2.3% |
| 2 | 82 | 31.7% | 1.8% |
| 3 | 82 | 29.5% | 1.9% |
| 4 | 82 | 28.2% | 1.7% |
| 5 | 82 | 29.7% | 2.0% |
| 6 | 81 | 26.7% | 2.0% |
| 7 | 81 | 30.4% | 1.7% |
| 8 | 79 | 32.8% | 2.0% |
| 9 | 78 | 30.7% | 2.2% |
| 10 | 74 | 32.8% | 2.6% |

Mann-Whitney position 1 vs positions 2-5: U=20,852, p < 10^-6.

## Interpretation

The folio "header" is exactly one line. The transition from header to operational content is abrupt and complete. This matches the visual impression from manual folio inspection where opening lines appeared morphologically distinct from the working body.

## Depends On

- C747 (line-1 HT enrichment)
- C233 (LINE_ATOMIC — line is the control block unit)

## Source

`phases/B_LINE_POSITION_HT/results/ht_line_position.json` (T2)
