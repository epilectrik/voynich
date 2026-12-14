# PHASE_822 — Redesigned NL-contrast test for the natural-language exclusion (C132)

**Status:** DESIGN (2026-12-13). Pre-registration v1 is drafted, and the engine and calibration scripts are
smoke-tested on synthetic data only. No NL statistic of §4 and no B statistic has been computed. The class-S corpus
build is in progress.
- **Origin.** PHASE_821 stopped at calibration, and C132 was demoted to Tier 3 (v7.52). The user said "do it" to the
  redesign (2026-12-13).
- **What changed from PHASE_821.**
  - The statistic is G_EB: an empirical-Bayes type-level line-edge gain, with no identity cut-off, a marginal
    likelihood and a paired within-line null.
  - The decision rule is chosen from a menu by measured power on plants before B.
  - A new class S holds prose with completely marked splits, rejoined, to reach low-repetition prose.
  - The design is declared NL-unblind; it stays B-blind.
- **Synthetic checks (no NL or B data).**
  - The null is centred: median −0.001, 95% interval −0.049 to +0.027, on high-type-token text. A pairing fault was
    found and fixed first: the null permutation must precede resampling.
  - Map invariance is exact.
  - Power against planted edge codes beats PHASE_821's G_edge. Low type-token text at p 0.2: 0.96 against 0.30. High
    type-token text at p 0.4: 1.00 against 0.68.
  - Power at the B-matched strength is low at N = 1,800, so rule selection uses p = 0.4, with a p = 1.0 fallback.

## Files
- `PRE_REGISTRATION.md` (v1 draft)
- `scripts/`: `g822.py` (engine), `cal822.py` (calibration, 4 workers)
- `data/` (git-ignored)
- `results/`: smokes
