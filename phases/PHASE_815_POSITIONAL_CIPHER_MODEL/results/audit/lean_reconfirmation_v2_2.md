# PHASE_815 re-check of the v2.2 record before the lock (lean-expert)

**Read:** PRE_REGISTRATION.md at 3d0427f2 (sections 2, 4.4–4.6, 7, 8, 10) and its diff from d1805eb2;
`results/fit815.json` (including the 72-point joint grids), `fit815_log.txt`; `scripts/run815.py`; `scripts/fit815.py`
(joint grid, stage 2, verification); `results/audit/fit815_v2_1.json` (family-A identity); `lean815_checks_log.txt`
(the 6.31). **Not run:** any script. No statistic computed on B or model output; no held-out statistic is in these
files.

**Verdict: no BLOCKING item. Apply FIX 1–3 before `--write-checksums` (PRE_REGISTRATION.md is checksummed).**

**Item 1.** Every number matches.

**Item 2.** "Procedure misses" verified: ν stayed 0.30 from the joint grid through pass 2's λD fit (fit815_log.txt:97–125),
then moved to 0.50 (log:127), the last step.

**FIX 1** — PRE_REGISTRATION.md:209–213. "Only at ν 0.40–0.50" contradicts log:32; "no setting visited reached all
targets" claims a check never made. Replace with:
"**One null (B1): on these grids (λZ ≤ 6, λD ≤ 8), the null rate traded D3 against D6 and the same-start ratio.** On the
joint grid D3 and D6 came near B together only at its two best points (ν 0.15/λZ 5, ν 0.20/λZ 6), where D3 was −0.02
to −0.04, and D3's median reached zero only at ν 0.40–0.50 (once at ν 0.30 on a stage-2 curve). Stage 2 moved ν to
0.40 / 0.50; there, with λZ at its maximum, D6 was 0.13 / 0.09 and the same-start ratio 0.86 / 0.95, and B lies just
above D3's band. Search points were scored only on their knob's target (D3 and D6 jointly on the joint grid)."

**FIX 2** — :214–215. Replace "**Three nulls (B3): D3 was not reached anywhere.** No point of the joint grid reached D3:
its median was at most" with "**Three nulls (B3): D3's median stayed below B at every point evaluated:** at most
−0.025 / −0.052 on the stage curves; on the joint grid at most".

**FIX 3** — :207–208, header: before "):**" add "; stage 2 stopped at its three-pass cap in all four fits, unconverged".

**NOTE 1** — :217: "after λJ and λZ had been fitted at 0.30." → "after all four strengths had been fitted at 0.30;
D3's median at ν 0.30 was also below B (−0.06 to −0.09)."
**NOTE 2** — :183–184: the score's SD is the grid median of per-point SDs (fit815.py:129–132).
**NOTE 3** — :75: also cite fit815.json; its joint grids hold D3 at ν 0.025–0.05 (bears on family A's not-blind D3).
**NOTE 4** — :239: "D3 in B1, B3 (not run)". Otherwise S2 is fully applied.

**Item 4.** N5 correct (parsed-JSON comparison; git failure stops); checksums cover PRE_REGISTRATION.md, fit815.json,
the transcript and all phase scripts. ALLOW_UNLOCKED bypasses every check and is only
recorded; add to §9: "An ALLOW_UNLOCKED run carries no reading."

**Item 5.** Nothing else blocking. The smoke (160d2f02) predates the D4 gate and N5 code; re-smoke optional.
