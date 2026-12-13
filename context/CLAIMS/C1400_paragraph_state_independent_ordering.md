# C1400: Paragraph State-Independent Ordering

**Tier:** 3 (was 2; demoted 2026-12-07, v7.49 — see INDEX.md row; human sign-off 2026-12-09, recorded v7.50: stays at Tier 3)

> **Note (v7.50).** PHASE_808 (2026-12-09, v7.50): stays at Tier 3. State clause UNRESOLVED in a locked re-test (PHASE_808; locked at phase808-lock; 109 truly adjacent same-block pairs, position-stratified null; the registered parser decides, and the call is parser-dependent because P1's label differs between the arms, below power on the registered parser and NOT DETECTED on today's; both estimates are null). The −0.161 alternation is within its null (registered construction −0.138 against a null mean of −0.152, p 0.88) and is withdrawn: removing each folio's mean from a few paragraphs gives about −0.15 with no dependence at all. The numeric-order T6 positive (PHASE_798) does not survive a null that keeps folio composition (χ² 12.6 against a null mean of 11.2, p 0.32), and the next-zone test (P2) gives a null estimate (UNRESOLVED, below power). With today's parser, no 17-feature coupling larger than about 0.06 beyond position (MDE80); P2 and P3 stay unbounded. The locked re-test owed in the v7.49 note below is this one.

> **Note (v7.49).** PHASE_797/798 (2026-12-07, v7.49): Tier 2 → 3. The '0/8' verdict depended on line ids sorted as text. Re-run unchanged with lines in numeric order (PHASE_798, pre-registered), 3 of 8 of the script's own tests pass after disambiguation, among them T3 (cross-zone transitions become STATE_PREDICTIVE) and T6 (the tail product predicts the next zone, χ² 10.1, p 0.12 → 23.8, p 0.0006; the old statistic and null, not a new finding); the thermal disambiguation moves from SHARED_ENVIRONMENT to MIXED (lag-1/2/3 e ρ 0.31, 0.26, 0.15 against 0.23, 0.18, 0.23). The shuffle and adjacent-vs-non-adjacent legs keep their verdicts. PHASE_797's code review reasons (not computed) that the folio-residualised −0.161 (now −0.196) is what removing each folio's mean from about 3.3 paragraphs gives under no dependence. 'Paragraph state does not predict the next paragraph' is not established; a locked re-test with a proper null is owed.

> **Script-fault flag (v7.49, PHASE_797).** besides the line order, the folio-mode baseline (0.685) is scored in-sample. Same-model code review.

**Scope:** B, paragraph, ordering, thermal, state
**Phase:** PARAGRAPH_STATE_DEPENDENT_ORDERING (Phase 512)
**Extends:** C1399 (paragraph ordering null), C1398 (paragraph operational gradient), C845 (paragraph self-containment)
**Relates to:** C1260 (B-track thermal state tracking), C1288 (within-folio paragraph coherence), C1121 (folio-level domain determination), C1295 (termination memoryless)

---

## Statement

Terminal physical state (kernel balance, category profile, tail product type) of paragraph N does **NOT** predict the zone of paragraph N+1 across the Currier B corpus. 0/8 tests positive after disambiguation. The apparent thermal continuity between consecutive paragraphs (raw rho=+0.230) is entirely explained by **folio-level shared thermal environment** — all paragraphs in a folio share similar thermal profiles because they operate under the same REGIME and section, not because heat carries over sequentially via state-coupling.

> **SCOPE NOTE (added 2026-04-25, Phase 643):** This finding is a corpus-aggregate state-coupling test. It does **NOT** establish operational interchangeability of paragraphs (whether shuffled paragraph order preserves operational outcome was never tested). It does NOT test whether paragraph layout-order on the page reflects external operational sequence on individual folios. The earlier framing "ordered neither by position nor by state" combined two separate claims; the measurement supports the state-coupling-absence claim only.

### Disambiguation Evidence

The raw consecutive-paragraph e_frac correlation (+0.230) was disambiguated between physical continuity and shared environment:

| Test | Result | Verdict |
|------|--------|---------|
| Adjacent vs non-adjacent | +0.230 vs +0.194 (p=0.690) | SHARED_ENVIRONMENT |
| Shuffle control (1000 perms) | Shuffled mean +0.240, p=0.565 | SHARED_ENVIRONMENT |
| Lag gradient | Flat (0.230/0.177/0.233) | SHARED_ENVIRONMENT |
| Folio-residualized | rho flips to **-0.161** (p=0.029) | Thermal alternation, not carryover |

The folio-residualized sign flip indicates weak within-folio thermal **anti-correlation**: consecutive paragraphs compensate rather than propagate thermal state. Consistent with cycling architecture (C1228, C1229).

---

## Key Findings

### State Prediction Tests (8 tests, 0/8 PASS after disambiguation)

| Test | Question | Result | Key Numbers |
|------|----------|--------|-------------|
| T1 | Terminal kernel → next zone? | FAIL | LR=0.380, baseline=0.685 |
| T2 | Terminal category → next zone? | FAIL | LR=0.457, baseline=0.685 |
| T3 | Cross-zone transitions state-driven? | FAIL | LR=0.296, baseline=0.407 |
| T4 | Different transitions from different thermal states? | FAIL | KW p=0.172 |
| T5 | Thermal continuity across boundaries? | FAIL (disambiguated) | Raw rho=+0.230, shuffle p=0.565 |
| T6 | Tail product → next zone? | FAIL | chi2=10.11, p=0.120 |
| T7 | Combined model beats zone-only? | FAIL | Combined=0.484, zone-only=0.566 |
| T8 | Within-section state prediction? | FAIL | Mean gain=-0.126 |

### Folio-Mode Baseline Dominance

The folio-mode baseline (predicting the folio's most common zone) achieves 68.5% accuracy, crushing all state-based models. Just knowing "this folio is mostly Zone 0" is the best available predictor. Adding terminal state features to any model degrades performance.

### Combined Picture (Phases 510-512)

| Finding | Constraint | Implication |
|---------|-----------|-------------|
| Continuous operational gradient | C1398 | Paragraphs vary by emphasis, not type |
| No fixed ordering | C1399 | No thermal-first/monitoring-last ramp |
| No state-dependent ordering | C1400 | Terminal state doesn't route next zone |
| Zone inertia (O/E=2.02) | C1399 | Folio theme drives clustering |
| Thermal anti-correlation | C1400 | Weak compensatory cycling within folio |

Paragraphs are independently composed subroutines within a folio's thematic envelope. The folio specifies WHAT operational concerns to address, HOW MUCH of each, and the thermal character of the environment. Individual paragraphs are then composed independently, without reference to what other paragraphs said or how the process is currently unfolding.

---

## Falsification Criteria

1. If a finer-grained state representation (token-level rather than line-level) predicts next zone, the feature resolution was too coarse
2. If cross-folio paragraph pairs show zero correlation while within-folio show +0.230, the shared-environment interpretation is confirmed (already confirmed by shuffle test)
3. If the thermal anti-correlation (rho=-0.161) replicates at higher significance with more data, it becomes a standalone constraint

---

## Method

- 184 consecutive paragraph pairs across 80 folios (from 264 Phase 510 paragraphs with 3+ body lines)
- Terminal features: kernel fractions (k/e/h), category profile, headless fraction, bare suffix, qo PREFIX fraction — computed from last 2 body lines
- Prediction models: logistic regression and random forest with 5-fold CV
- Disambiguation: adjacent vs non-adjacent, folio residualization, lag gradient, 1000-permutation shuffle
- Random seed 42

**Script:** `phases/PARAGRAPH_STATE_DEPENDENT_ORDERING/scripts/state_dependent_ordering.py`
**Disambiguation:** `phases/PARAGRAPH_STATE_DEPENDENT_ORDERING/scripts/thermal_disambiguation.py`
**Results:** `phases/PARAGRAPH_STATE_DEPENDENT_ORDERING/results/state_dependent_ordering.json`
**Disambiguation results:** `phases/PARAGRAPH_STATE_DEPENDENT_ORDERING/results/thermal_disambiguation.json`
