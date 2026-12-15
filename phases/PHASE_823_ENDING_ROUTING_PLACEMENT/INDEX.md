# PHASE_823 — Ending routing outside Currier B

**Status: FROZEN (v1, 2026-12-14); the run waits for oracle-a8's overnight hold to clear.** No statistic has been
computed on B, on any decisive natural text or on either PHASE_778 survivor; the decisive texts' sizes are known, and
the survivors' already-exposed D2–D6 were regenerated exactly (section 13.8).

**Questions** (PRE_REGISTRATION.md):
- **Q1:** do the two table-and-grille variants that PHASE_778 left NOT EXCLUDED place B outside their ensembles on
  ending routing (R and R_xv, same direction)? R's independent certification on natural texts is read before the
  rivals are scored.
- **Q2:** where does B's R sit among written natural-language texts? (R_xv descriptive only, A9.)

**Statistics:**
- **R:** I(penultimate unit of t; first unit of t+1 | last unit of t), minus a stratified re-pairing null. The strata
  fix the last unit of t, its first unit, the pair zone, the line type and the page, by the menu of section 4.1.
- **R_xv:** the cross-vocabulary transfer of the ending departure table, i.e. its correlation between two disjoint,
  frequency-balanced halves of the predecessor vocabulary. Word-pair memory does not transfer; a rule on endings does.

## Record so far
1. **Design draft v0.** Blindness inventory by survey: ending routing has been measured only on B (PHASE_764 S2: 0.0086
   bits on ZL, shuffle null) and on the PHASE_779 device.
2. **Lean-expert design audit:** PROCEED WITH EDITS (5 BLOCKING, 7 IMPORTANT, 3 MINOR), all adopted in v0.1
   (`results/audit/lean_design_audit.md`).
3. **Smoke** (`scripts/smoke823.py`, `results/smoke823.json`; one held-out Castilian text and one G-EDGE member). Two
   independent implementations agree: CMI to about 1e-15, R_xv exactly, and the null means within 1.6 SE.
4. **Development changes D1** (R_xv as a departure-table correlation) **and D2** (the full first unit of t in the
   strata): PRE_REGISTRATION section 12, `results/devcheck823*.json`. Controls only.
5. **Pilot** (`scripts/pilot823.py`; `results/pilot823.json`; PRE_REGISTRATION section 13). All gates passed:
   - P5 code checks pass.
   - P2 picks strata level S4 (page block). At S1–S3 the routing-free device control R2aL shows spurious routing
     (R about 0.0016 bits, a third of members at p < 0.05): page composition read as routing. S4 removes it.
   - P1 picks N = 8,000 (sd_w / sd_b 0.21 on R; 0.59 on R_xv). 20 decisive texts are labelled at N = 8,000
     (`scripts/counts823.py`, sizes only).
   - P4 (C3, B-side plant) passes at exactly 0.80 at an equivalent R of 0.0074 bits (target 0.010).
   - P6: walk memory raises R on PUBLISHED grille walks (26–74% of members p < 0.01); R_xv mostly does not respond.
6. **Run script** (`scripts/run823.py`): benchmarked (about 200,000 CPU-seconds) and smoke-tested on stand-ins
   (`results/smoke_run/`). The smoke found that the with-replacement folio bootstrap inflates R through duplicated
   folios (+0.006 to +0.009 bits on a routing-free stand-in); amendment A3 replaces it with folio half-sampling.
7. **v1** with amendments A1–A9 (PRE_REGISTRATION section 14).
8. **Lean-expert confirmation pass** (`results/audit/lean_confirmation_v1.md`): FREEZE WITH EDITS (3 BLOCKING,
   3 IMPORTANT, 6 MINOR), all adopted (section 15):
   - R_xv becomes descriptive in Q2 (it does not resolve texts on B's script: sd_w/sd_b ≈ 5.8), keeping its role in
     Q1 (A9);
   - the readings table is rewritten;
   - ABOVE/BELOW need both B's half-sample CI and B's own contiguous window interval to clear every text (the
     half-sample CI mixes sections: `scripts/hscheck823.py`);
   - diagnostics, a leave-one-out operating characteristic (`scripts/oc823.py`) and code fixes.
   - Diff check: FREEZE WITH EDITS, nothing blocking. The survivor regeneration check moved to stage 1 and was run
     before the freeze (exact, 50 members; `scripts/regen_prefreeze823.py`).
9. **Freeze** (`freeze823_hashes.json`), committed before the run.

## Scripts
- `g823.py`: engine.
- `gen823.py`: generators and controls.
- `smoke823.py`, `devcheck823.py`, `devcheck823_f1c.py`: smoke and development checks.
- `pilot823.py`: the section 6 pilot.
- `counts823.py`: decisive-text sizes at each candidate N (pairs only).
- `run823.py`: the locked run (section 5.5); `--freeze`, `--bench`, and a smoke mode (`PHASE823_SMOKE=1`).
- `oc823.py`: label operating characteristic on the pilot texts (section 13.3).
- `hscheck823.py`: B-blind check of the half-sampling CI's centring on composite natural corpora (A3).
- `regen_prefreeze823.py`: the survivors' D2–D6 regeneration check before the freeze.
