# PHASE_804 — Page drift and local respelling as productions of Currier B's page-level rare-word profile

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). No constraint row (exploratory). The status lines below are as recorded at the run.

**Status:** EXPLORATORY. The reading rule (PLAN.md) was written before any generator was run. Not externally reviewed.
Phase record only; no constraint; no bookkeeping.

**Question.** PHASE_801 §7 left Currier B between memoryless productions and real books on five page-level rare-word
statistics. No tested production gave B's middle position:
- priv: page-private token share;
- rep: share of page-private types that repeat on their page;
- loc2: twice-occurring types on the same page, × chance;
- near: one-glyph look-alikes on the same page vs other pages;
- close: look-alike pairs within 5 tokens vs a within-page shuffle.

Can page-level drift of a generator's word weights, or local respelling, produce that position?

**Generators** (`scripts/gen804.py`).
- All use the class-Markov backbone M1 (49 classes plus the UN bucket), estimated from B. Output is poured into B's P
  skeleton: 80 folios, 21,610 certain tokens. Two seeds per setting.
- G0: M1.
- G1(κ): per-folio Gamma(κ, 1/κ) multipliers on each word type's emission weight.
- G2(κ): the same multiplier shared by a MIDDLE family (1,302 families).
- G3(λ): with probability λ, a uniform edit-1 neighbour (among B's 4,640 types) of one of the previous 5 tokens.
- G4: G2 and G3 together.
- κ ∈ {0.25, 1, 4}; λ ∈ {0.05, 0.15, 0.3}. That makes 19 settings.

**Scoring.**
- PHASE_801's `stats` is imported unchanged.
- The same 50 half-splits of the folios are used for every corpus, giving 100 half-samples.
- B's band is the 2.5–97.5% range of its own half-sample values. A setting matches a statistic when its half-sample
  median falls inside that band.

## Result

| | priv | rep | loc2 | near | close |
|---|---|---|---|---|---|
| **B band (half-samples)** | **0.174–0.206** | **0.012–0.020** | **2.03–3.22** | **1.56–1.73** | **1.32–1.66** |
| G0 (M1) | 0.122 | 0.013 * | 1.00 | 1.18 | 1.14 |
| G1 κ = 1 | 0.127 | 0.030 | 2.27 * | 1.19 | 1.05 |
| G1 κ = 0.25 | 0.133 | 0.060 | 4.28 | 1.17 | 0.98 |
| G2 κ = 1 | 0.125 | 0.023 | 1.83 | 1.26 | 0.92 |
| G2 κ = 0.25 | 0.130 | 0.057 | 4.13 | 1.51 | 0.94 |
| G3 λ = 0.05 | 0.126 | 0.013 * | 0.97 | 1.35 | 3.95 |
| G3 λ = 0.15 | 0.124 | 0.019 * | 1.28 | 1.64 * | 8.12 |
| G4 κ = 1, λ = 0.05 | 0.126 | 0.026 | 1.83 | 1.43 | 3.69 |
| G4 κ = 0.25, λ = 0.3 | 0.130 | 0.055 | 3.20 * | 2.40 | 10.08 |

\* = inside B's band. The full table is in `results/log_gen804.txt`.

- **No setting reproduces B's profile.** The best match is 2 of 5 (G3 λ = 0.15). The closest by summed distance are
  G2 κ = 1 (5.09) and G0 (5.16).
- **priv fails everywhere.** Every setting gives 0.12–0.13 at half size (full size 0.055–0.067), against B's
  0.17–0.21 (full 0.146).
  - These generators draw only B's own word types at B's frequencies. A B type that occurs once is drawn on average
    once, often zero or two times, and the two draws land on different folios.
  - So B's page-private share needs new word forms, an open vocabulary. Drift and respelling within B's existing
    word list cannot produce it.
  - PHASE_801's memoryless productions and the Naibbe cipher were also low (0.06–0.10).
- **Drift raises repeats with locality, as expected.**
  - Word drift reaches B's loc2 at κ = 1 (2.27), but rep then doubles to 0.030, outside B's band.
  - MIDDLE-family drift decouples them only partly. At κ = 1, loc2 is 1.83 (below band) with rep 0.023 (above
    band).
  - B has page locality with fewer exact repeats than either kind of drift gives.
- **Local respelling overshoots closeness.**
  - Even λ = 0.05 gives close about 4 against B's 1.3–1.7. λ = 0.15 matches near (1.64) only with close at 8.
  - B's look-alikes sit closer together than chance, but far more weakly than any respelling of recent words at
    these rates.

## Reading
1. **Closed-vocabulary drift and respelling are excluded as productions of B's page-level profile, on these five
   statistics and this grid.**
   - Page drift of word weights (G1) or of MIDDLE-family weights (G2), local respelling into existing types (G3), or
     both (G4) do not produce it.
   - The binding failure is the page-private share. Its causal explanation (B coins new forms) is a reading of the
     generators' design, not a tested claim.
2. **B's position needs three things at once:**
   - a high page-private share, i.e. many forms used once;
   - modest page locality with few exact repeats;
   - weak sequential closeness of look-alikes.
   No tested production combines them, in this phase or in PHASE_801.
3. **The open next model is an open-vocabulary one.** It would coin new forms by small edits, with a page-level
   source of the edited forms and a low local rate. That is the "respelling model" deferred since PHASE_801. Per
   PLAN.md, the grid is not extended here.
4. **Limitations.**
   - One grid, two seeds per setting.
   - The band is B's own half-sample range, which may be narrower than true sampling variation. The priv and close
     failures are far outside it, so the conclusions do not rest on its width.
   - close was computed with 20 shuffles: G0 gives 1.14 at half size and 1.29 at full size, against PHASE_801's M1
     0.75–1.04 with 50 shuffles.
   - No rival exclusion (C2077, C2080) is re-tested.
  - **Added after PHASE_805.** near depends on Python's string-hash seed, which sets which comparison folios each
    page-private type gets. The noise is about ±0.02; the other four statistics are unaffected (PHASE_805,
    `check805_hashseed.py`).
    - G4 κ = 1, λ = 0.15 (near 1.724) matched this band by 0.001, so its near match is within that noise.
    - No conclusion here changes.

## Files
- `PLAN.md`: the reading rule, written before the runs.
- `scripts/gen804.py`.
- `results/gen804.json`: every run's full and half-sample statistics, B's band and the summary.
- `results/log_gen804.txt`; `results/run_gen804.out` (the progress log).
- Runtime: about 10 min (6 workers at Idle priority).
