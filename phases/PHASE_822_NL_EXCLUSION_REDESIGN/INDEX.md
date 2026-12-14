# PHASE_822 — Redesigned NL-contrast test for the natural-language exclusion (C132)

**Status:** FROZEN (2026-12-13, tag `phase822-freeze`). Pre-registration v2.2: v2 adopts the lean-expert design audit
(D1–D16); v2.1 adds seven implementation amendments (A1–A7, §11); v2.2 adopts the confirmation pass (FIX FIRST; §12),
and its diff check says FREEZE. The scripts implement v2.2 and pass synthetic smokes (workers 1 vs 4 identical; restart
reproduces). No NL statistic of §4 and no B statistic has been computed. Next: calibration (NL and plants only), lock,
B placed once.
- **Origin.** PHASE_821 stopped at calibration, and C132 was demoted to Tier 3 (v7.52). The user said "do it" to the
  redesign (2026-12-13).
- **What changed from PHASE_821.**
  - The statistic is G_EB: an empirical-Bayes type-level line-edge gain, with no identity cut-off, a marginal
    likelihood and a paired within-line null.
  - The decision rule is chosen from a menu by measured power on plants before B.
  - A new class S holds run-on text written with marked line-end splits, rejoined (11 texts, 5 languages; 7 with
    P5 < 8). Its rejoin artefact is declared; an S label needs a split-boundary sensitivity panel to agree, and INSIDE_S
    is never registered.
  - Size is checked by leave-one-out (every NL text plays B; own-class false OUTSIDE must be 0) and by 10,000
    model-based new-language draws (≤ 0.05).
  - The design is declared NL-unblind; it stays B-blind.
- **Synthetic checks (no NL or B data).**
  - The null is centred: median −0.001, 95% interval −0.049 to +0.027, on high-type-token text. A pairing fault was
    found and fixed first: the null permutation must precede resampling.
  - Map invariance is exact.
  - Power against planted edge codes beats PHASE_821's G_edge. Low type-token text at p 0.2: 0.96 against 0.30. High
    type-token text at p 0.4: 1.00 against 0.68.
  - Power at the B-matched strength is low at N = 1,800, so rule selection uses p = 0.4, with a p = 1.0 fallback.

## Files
- `PRE_REGISTRATION.md` (v2.2 draft); `CORPUS_SPEC_S.md` (class S, twelve judgement calls)
- `scripts/`: `g822.py` (engine and labels), `cal822.py` (calibration, 4 workers), `run822.py` (B placement and
  descriptives, after the lock), `freeze822.py` (freeze hashes), `build/` (class S build)
- `data/` (git-ignored)
- `results/`: `build822_report.*`, `build822_hashes.json`; `audit/` (design audit, confirmation pass); `*_smoke*` (synthetic smokes only)
