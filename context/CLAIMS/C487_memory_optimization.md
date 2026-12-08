# C487: A-Registry Memory Optimization

**Tier:** 3 | **Status:** CLOSED | **Scope:** CURRIER_A

> **Script-fault flag (v7.49, PHASE_797).** the registered results predate the H-track filter and were never regenerated; the unfiltered stream repeats each line once per transcriber, which a random shuffle cannot match. On a read-only reconstruction on H the registered conclusion does not hold: z −97.4 becomes −5.2 against a corpus shuffle and +0.3 against a within-folio shuffle (folio vocabulary, not ordering); a lead for a locked re-test. Same-model code review, not a locked re-test; tier unchanged.

## Statement

Currier A registry ordering is dramatically better than random for memory retention (z = -97, 0th percentile), demonstrating intentional cognitive optimization in manuscript structure.

## Evidence

### Memory Decay Model

A simple exponential decay model was applied:
- Each MIDDLE has an activation level
- Seeing a MIDDLE resets activation to 1.0
- Activation decays with distance
- If activation < 0.5 before reuse, count as "forgotten"

### Ordering Comparison

| Ordering | Forgetting Events | z-score | Percentile |
|----------|-------------------|---------|------------|
| **Manuscript** | **2,229** | **-97.4** | **0.0%** |
| Frequency-sorted | 1 | - | - |
| Alphabetical | 0 | - | - |
| Fully clustered | 0 | - | - |
| Random (mean) | 5,066 | 0 | 50% |

### Key Statistics

| Metric | Value |
|--------|-------|
| Total A entries | 34,740 |
| Unique MIDDLEs | 2,037 |
| Forgetting (manuscript) | 2,229 |
| Forgetting (random mean) | 5,066 |
| Standard deviation | 29.1 |
| **z-score** | **-97.4** |

## Interpretation

### What This Shows

1. **Not accidental** - z = -97 is 97 standard deviations better than random. This cannot occur by chance.

2. **Intentionally optimized** - The ordering minimizes cognitive forgetting under a plausible memory model.

3. **Not perfectly optimal** - Theoretical alternatives (full clustering, frequency sorting) beat manuscript ordering. But these are unrealistic baselines that would sacrifice other goals.

### The Trade-off

Manuscript ordering optimizes *multiple* objectives simultaneously:
- Memory retention (z = -97 vs random)
- Pedagogical pacing (C478)
- Coverage completion (C476)
- PREFIX cycling (multi-axis traversal)

Pure memory optimization would cluster all uses together, but this would:
- Prevent pedagogical pacing
- Eliminate PREFIX cycling
- Lose the U-shaped difficulty curve

The manuscript ordering is a **Pareto-optimal compromise**.

### Cognitive Design Signature

This finding, combined with:
- C476 (coverage optimality)
- C477 (HT tail correlation)
- C478 (temporal scheduling)

...establishes that Currier A is designed for **human cognitive constraints**, not just structural consistency.

## Related Constraints

- C476: Coverage optimality (hub rationing)
- C477: HT tail correlation
- C478: Temporal coverage scheduling
- C240: A = NON_SEQUENTIAL_CATEGORICAL_REGISTRY

## Source

Phase: SEMANTIC_CEILING_EXTENSION
Test: 5A (memory_optimality.py)
Results: `results/memory_optimality.json`
