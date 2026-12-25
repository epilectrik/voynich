# PHASE_826 — Markelov's copying scribe refitted to Currier B

**Status: v1, FREEZE A (2026-12-23); Q2 run and checked (ACCEPT WITH EDITS), reading signed off; Q1: gate G2 FAILED (6.2% against 5%); the user chose one revision, gate G2R, which PASSED (4.0%); nothing fitted to B.** Q1 stays open until freeze B. See `PRE_REGISTRATION.md`.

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
8. **Q2 result** (`results/stage0_826.json`, 2026-12-23): **NOT REPRODUCED OVER HIS RANGES** (anticipated). B's R on arm S is
   0.0173 (p 0.001). Highest R of any generated text: reference 0.0060 (1,000 texts), envelope 0.0076 (200 sets),
   candidates 0.0124 (17 sets, 100 texts each; smallest z 3.7). R_nr gets the same label (not scored for 51 of the
   200 sets); R_xv too, but its gate failed; R_x30 is QUESTIONABLE and its gate failed.
   "Routing" and "ending" are not claimed (gates failed before the run). Reading below.
9. **Results check** (`results/audit/stage0_results_check.md`, 2026-12-23): **ACCEPT WITH EDITS**. Labels rebuilt from the caches,
   B's R reproduced by independent code. Wording edits: the 17 candidate sets are the top five on each of four statistics, not
   the 17 closest on R; previous-word length is a further open explanation (post hoc: holding it fixed lowers B's R to 0.0074,
   against about 0.0124 for a random factor of the same sizes); no setting has been fitted to B yet.
10. **Fast code for Q1** (`scripts/markelov_fast.py`): 600 of 600 texts identical to his; search driver identical.
11. **Q1 code check** (`results/audit/q1_code_check.md`): EDITS NEEDED, 8 edits, none blocking, all made; both equality checks
   repeated on the final code (600 of 600 texts identical).
12. **Gate G2** (`results/stage1_826.json`, 2026-12-23): **recovery FAILS**. DOES NOT FIT averages 6.2% over the three deciding
   sets (17%, 0.5%, 1%; limit 5%). All three p_fit pass (0.85, 0.98, 0.10). NOT DISTINGUISHED averages 38% (5.5%, 89%, 19.5%).
   The Naibbe control passes with DOES NOT FIT. By the frozen rule Q1 stops here. B's metrics have not been measured.
   - The failure comes from one search (T1a): its set fits the text it was fitted to, but not new texts from the same scribe
     (p_test < 0.01 in 84%).
   - Reported only: the three second texts gave 0%, 0.5% and 0%. They cannot change the gate.
   - G2 used one search in place of the six that Q1 would use. Whether six would behave better is not tested.
13. **Revision G2R** (`PLAN_Q1.md` section 6, on the user's decision, 2026-12-24): a second gate with six searches per text, on new
   texts. The frozen plan does not provide for it. Check (`results/audit/g2r_check.md`): EDITS NEEDED, 5 edits, none blocking, all
   made before the run. If G2R fails, Q1 ends in this phase.
14. **Gate G2R** (`results/stage1r_826.json`, 2026-12-24; files unchanged since `g2r_hashes.json`): **PASSES**. DOES NOT FIT averages
   4.0% over six texts and 1.7% over the first three (limit 5% on both). Every chosen set's p_fit is at least 0.20. The new Naibbe
   passage gets DOES NOT FIT (all six sets p 0.001).
   - Per text DOES NOT FIT: R1a 0%, R2a 4.5%, R3a 0.5%, R1b **16%**, R2b 3%, R3b 0%. The published herbal A set again has a text far
     over 5%, so six searches do not remove the problem seen in G2; the pass is on the average.
   - NOT DISTINGUISHED averages 40% (10% to 66.5%), UNCLEAR 56%. This is below 50%, so UNCLEAR is the likeliest result for B even if
     B were written by such a scribe. The plan requires telling the user this before stage 2.
   - B's metrics have still not been measured. Next: stage 2 and 3 code, its check, freeze B on the user's word.

## Reading of Q2 (signed off by the user, 2026-12-23; phase record only)
> In Currier B (hand 3, Stars, bifolia T1–T6; 8,254 certain-space pairs), the first unit of a word depends on the previous word
> beyond that word's last unit (R 0.0173 bits, p 0.001). Markelov's scribe, given B's exemplar, layout and three constants, does
> not reach this value. The highest R was 0.0060 in 1,000 texts at his published parameters, 0.0076 in one text at each of 200
> settings (the published one, 99 random, 100 at range limits), and 0.0124 in 100 texts from each of 17 of those settings (the
> five highest on each of four statistics). This was anticipated: his scribe sees only the last glyph of the previous word. No
> setting was fitted to B; that test is still to come. "Routing" and "ending" are not claimed: their gates failed, and without
> the most frequent words the result is QUESTIONABLE. Recurring word pairs and the previous word's length remain open
> explanations. This does not exclude copying in general, or a scribe with a longer memory. Phase record only, no constraint.
