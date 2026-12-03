# C670: Adjacent-Line Vocabulary Coupling

**Status:** VALIDATED | **Tier:** 2 (was 0; re-tiered 2026-09-28 — Tier 0 holds only the restated conclusion, C121/C124) | **Phase:** B_LINE_SEQUENTIAL_STRUCTURE | **Scope:** B

> **Note (v7.48).** v7.48 (PHASE_795, C2110): the 'within the Mode-B voice' part of the SCOPE rests on C1258, now retracted (in numeric line order no within-mode track exceeds any null). The paragraph-level coupling (C1834, C1967) is not affected (not re-tested here); this row's line-to-line result stands.

## Finding

Adjacent lines within Currier B folios do **not** share elevated MIDDLE vocabulary. Mean Jaccard similarity of MIDDLE sets between consecutive lines = 0.1395, vs permuted baseline = 0.1257 (+0.0138 difference). Zero of 79 folios achieve p<0.05 on individual permutation tests (1000 shuffles).

## Scope note (2026-06)

**CROSS-VOICE measurement, predates the Mode A/B discovery (C1258, Phase 450).** This Jaccard null pools both suffix-mode voices. The "MIDDLEs selected independently per line" conclusion holds at the cross-voice / line-to-line level, but **understates within-voice continuity**: within the continuous Mode-B track vocabulary does couple — however a nested-null retest localizes that continuity to **paragraph-level homogeneity (C1967), not line-to-line propagation** (within-paragraph lag-1 ≈ lag-2, flat; C1834 paragraph-as-reset). Per-line independence is correct *for line-to-line coupling at every resolution*; it is cross-voice *pooling* that hides paragraph-scoped within-voice structure. See `context/SYSTEM/NEGATIVE_AUDIT.md` Disposition 5.

## Method

For each folio (>=8 lines), compute Jaccard similarity of MIDDLE sets between every pair of adjacent lines. Permutation baseline: shuffle line order within folio 1000 times, recompute. Per-folio p-value = fraction of permuted means >= observed.

## Key Numbers

| Metric | Value |
|--------|-------|
| Grand observed Jaccard | 0.1395 |
| Grand permuted Jaccard | 0.1257 |
| Difference | +0.0138 |
| Significant folios (p<0.05) | 0/79 (0.0%) |

## Regime Stratification

| Regime | Obs | Perm | Diff | Sig |
|--------|-----|------|------|-----|
| REGIME_1 | 0.162 | 0.143 | +0.019 | 0/23 |
| REGIME_2 | 0.127 | 0.120 | +0.007 | 0/22 |
| REGIME_3 | 0.143 | 0.134 | +0.010 | 0/8 |
| REGIME_4 | 0.129 | 0.113 | +0.016 | 0/26 |

## Interpretation

Consecutive lines do not share vocabulary identity. Each line selects its MIDDLEs independently from the folio's available pool. Combined with C664-C669 (class proportions stationary), this confirms that the control loop's token selection is stateless at the vocabulary level: the grammar constrains class deployment, but specific token choice within those classes is independent per line.

## Provenance

- Script: `phases/B_LINE_SEQUENTIAL_STRUCTURE/scripts/line_sequential_coupling.py` (Test 1)
- Data: `phases/B_LINE_SEQUENTIAL_STRUCTURE/results/line_sequential_coupling.json`
- Extends: C506.b (73% within-class MIDDLE heterogeneity → now shown to be line-independent)
