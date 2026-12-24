# PHASE_826 — Markelov's copying scribe refitted to Currier B

**Status: v1, FREEZE A (2026-12-23): Q2 frozen, B's R not yet measured.** Q1 stays open until freeze B. See `PRE_REGISTRATION.md`.

- **Question:** refitted to B (hand 3, Stars), does the scribe match 18 of his 19 metrics on fitted and held-out pages (Q1,
  open)? Can settings sampled from his ranges reach B's R (Q2, anticipated no)?
- **Follows:** PHASE_825 (published parameters on herbal A: NOT REPRODUCED on R).

## Record
1. **Draft v0.**
2. **Design audit** (`results/audit/design_audit.md`; general-purpose agent under lean rules): REDESIGN (limited),
   6 BLOCKING, 8 IMPORTANT, 7 MINOR, all adopted in v0.1. Main changes: the Q1 rule allows for fitting error; the loss is
   changed for three-sheet layouts; Bio is optional; line starts are a check; recovery and negative-control gates; staged
   with stops.
3. **Re-audit of v0.1** (`results/audit/design_reaudit.md`): EDITS NEEDED, 17 edits, all adopted in v0.2. Main changes: two
   freezes; a three-part Q2 rule for stage 0; corrected planted sizes; a specified gate device; an exact p_bound.
4. **Stage 0 code** (`scripts/g826.py`, `scripts/fast826.py`, `scripts/stage0_826.py`): constants taken (line-start weights 61,
   62, 62, 17; p share 0.918; longest word 9); G1 passes (19 of 19 rows, search loss identical on three sets); smoke test
   with a device text in place of B runs through every stage. The stages that measure B's R refuse to run before freeze A.
5. **Code check** (`results/audit/stage0_code_check.md`): EDITS NEEDED, 10 edits, all made before the gates: near-copy limit on
   R_nr; tighter seal; the word rules depend on the gates; a stricter freeze lock; own seeds for smoke mode; plant rate 0.36.
6. **Gates** (`results/stage0_826.json`, about 90 minutes at 4 workers): G1 pass; G3 pass (false alarms on R 0.75%); G4 passes for
   R (power 0.82 at 0.010) and fails for R_x30 (0.44) and R_xv (target never reached). Q2 can go ahead on R. "Routing" and
   "ending" are lost for stage 0.
7. **Freeze A** (`freeze826A_hashes.json`, 18 files), on the user's word, 2026-12-23. B's R is measured after this commit.
