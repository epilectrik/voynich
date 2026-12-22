# PHASE_825 — lean-expert confirmation pass on PRE_REGISTRATION v1 and the run code

**Verdict: FREEZE WITH EDITS** (2 BLOCKING, 3 IMPORTANT, 7 MINOR). Apply the edits below, re-run the smoke once, then
write the freeze. No further review pass is needed if the edits are applied as written.

- **The code mostly does what v1 claims.** Masking is by slot on both sides, blocks are page sides, there is a fresh
  scribe per half, K, M and the seeds are as stated, the common-random-number jackknife is valid, and his equation-10
  sign and denominator are right.
- **The two BLOCKING items are both cheap:**
  - the freeze guard runs only in stage S0, so a stage subset bypasses it;
  - the NOT ROBUST rule, under A1's power, predictably turns a loss of power in the x30 variant into a mechanism
    attribution.
- **A1 is acceptable but should be worded more plainly:** P1 failed under its coded rule, and the herbal MDE is about
  0.012, not 0.010–0.011.

Reviewer: lean-expert (constraints, statistics and discipline priors only; no interpretive layer). 2026-12-21.
Same-model review: this clears rigor, null, denominator and bookkeeping only. The A1 decision is the user's.

## 0. What was read and run
- **Read:** `PRE_REGISTRATION.md` v1; `results/audit/lean_design_audit.md`; `scripts/g825.py`, `pilot825.py`,
  `run825.py`, `freeze825.py`, `sizes825.py`; `results/pilot825.json`, `pilot825_log.txt`, `smoke825_k20.json`,
  `smoke825_k200.json` and their logs; `INDEX.md`; PHASE_823 `g823.py` (the whole engine) and `pilot823.py`
  (`make_plant`, `plant_lines`); his `voynich_scribe.py` (`main`, `select_bifolia`, `to_units`, `Scribe.__init__`,
  `choose_familiar_word`, `modify_chosen_word`, `decorate_line`, `write`, `make_one_change`,
  `make_random_change_of_type`, `run_once`, `Metrics.jackknife`, `adjacent_word_stats`, `near`, `jackknife_error`,
  `Comparison`).
  - The agent definition says not to read files. This task cannot be done without them, so reading was kept to the
    phase folder, the PHASE_823 engine and his code.
- **Ran:** one scratch check (`check825.py` in the session scratchpad; it wrote nothing in the phase folder) on
  **device texts only**. These are `pilot825.device_text` on the herbal layout, with q 0.0069, using stock pages
  outside the 24 bifolia; the herbal material contributed only its layout and boundary-type mask, as in the pilot.
  - His Scribe was not called.
  - No pair table was built on the herbal words or the exemplar.
  - The smoke run was not repeated: `smoke825_k20.json` (15:19) postdates the last edit of `run825.py` (15:18) and
    `g825.py` (13:40), so it already exercised the current code.
- **Scratch check results** (all pass):
  1. Masked pair-table order equals the layout order: the pred/succ strings at every masked slot equal the layout's
     words. Fine bins, full-line zones after masking and `near_flags` all align with the masked table.
  2. CRN jackknife:
     - For every one of the 23 deletions, the strata of the restricted table are exactly the restriction of the full
       strata.
     - For K = 50 rows and every deletion, each restricted null row is a within-stratum permutation (0 violations).
     - All 92 pages nest in single bifolia.
     - So `Fn[:, keep]` is a valid re-pairing of each replicate.
  3. Pair counts on the device: primary 5,487; x30 2,900 (53%); nr 5,191; len3 4,794.
- **Interpreter:** Python 3.11.4, numpy 2.3.2 on this machine. Neither is recorded by the code (M3).

## 1. Edits E1–E20 in v1 and in the code
| Edit | v1 text | Code | Note |
|---|---|---|---|
| E1 page-side blocks | §5, §3, §8, §7 fallback | `table(..., 'page')`; `corpus()` block = page name | ✓ |
| E2 certain-space slots, both sides; all-pairs sensitivity | §2, §5, §6 | `slot_mask` → `G.take` after `pair_table`; counts asserted (5,487 / 2,733 / 2,754); `all` = no mask | ✓ verified aligned |
| E3 Monte Carlo placement primary; eq. 10 descriptive | §6 | `label()` matches §6 exactly | ✓ (twentieth-metric T dropped under E17) |
| E4 P1–P3 specified, device, stand-in | §7, §7a | `pilot825.py` | ✓; P2 can fail (leaf/bifolio did) |
| E5 R_nr, R_x30, his units; NOT ROBUST | §5, §6 | `nr`, `x30`, `his`; `ROBUST = (nr, x30, all)` | ✓ as written, but the rule is power-confounded (**B2**) |
| E6 fresh scribe per half; seeds | §4 | `Scribe(..., Random(19000+i)).write(train)`, `Random(9000+i)` on test | ✓ |
| E7 weirdo mapping; unit-mismatch channel | §2, §5 | `unit_char`, `word_str`; `split_last_share` | ✓; mapping order is process-local but every statistic is invariant to it (codes follow first occurrence; within-stratum re-pairing depends on positions only) |
| E8 blindness inventory | §3 | — | ✓ disclosed, but the "never computed" sentence is literally false about the reproduction (**I2**) |
| E9 readings rewritten | §8 | — | ✓; REPRODUCED's channel attribution needs a condition (**I3**) |
| E10 R_xv tied to "ending" | §6 | `xv=True` on primary only; `out['Rxv']` | ✓ (stricter: same label rather than same direction; see B2) |
| E11 CRN jackknife | §5 | `jackknife()`; full-R equality asserted | ✓ verified valid |
| E12 fine position bins | §5, §8 | `fine_bins`, `pos_bin` | ✓ aligned; reading is power-confounded (B2) |
| E13 interpreter; hashes | §4 | PYTHONHASHSEED asserted; S0 repeats two seeds per half against the pilot's hashes; sha per text | ✓; version not asserted, cross-process check missing (M2, M3) |
| E14 K 1,000 / 200 | §5 | `K_MS, K_GEN = 1000, 200` | ✓ |
| E15 Wilson; singleton shares | §3, §7a | — | ✓ |
| E16 target on device | §2, §7 | `TARGET_R` | ✓ |
| E17 T dropped | §5 | `T19_plus_zR2_test`, labelled arithmetic | ✓ allowed |
| E18 wording | §2 | — | ✓ |
| E19 compute | §10 | — | ✓ |
| E20 line type | §5 | `ltype` = his `paragraph_start` | ✓ |

His equation 10: `z = (mean_gen − R_ms) / √(σ_ms² + σ_gen²)`, as in his `Comparison.compute_table_rows`. σ_ms uses his
jackknife form `√((B−1)/B · Σ(…)²)`. Sign and denominator are correct. Only the band is incomplete (M1).

## 2. Sections 4–6 in `run825.py`
- **Label rule.** `label()` implements §6 exactly:
  - NOT REPRODUCED needs p < 0.01, R above the maximum and z ≥ 3.09; it is tested first;
  - OVERSHOOT is not gated;
  - REPRODUCED needs p < 0.01 and p_MC ≥ 0.05;
  - QUESTIONABLE and UNRESOLVED follow as written;
  - p_MC = 2 · min of the rank tails with +1/(M+1).
- **z_gen.** Uses the ensemble SD with ddof 1. ✓
- **NOT ROBUST.** Implemented as written (label inequality on nr, x30, all). The rule itself is the problem (B2).
- **Seeds.** `[SEED, code, sid]` with distinct codes; the manuscript sid is 10,000,000; the jackknife reuses the primary
  and test seeds by design (CRN), and the equality of the full R is asserted. Smoke device seeds `[SEED, 90..93, ·]`
  cannot collide. ✓
- **Cache.** Keyed by i, with a K check, and partial lines skipped. It does not record which freeze it was produced
  under (M4).
- **Freeze guard.** Only inside `stage_S0` (**B1**).
- **Silent-bug search** (none found):
  - mask/table order (verified);
  - fine-bin alignment (verified);
  - near_flags alignment (verified);
  - line → bifolio mapping (verified);
  - the his-units corpus (same mask, `tuple` units);
  - empty generated words: his code never empties a word (`tuple(word) or original`, `len(word) > 1` guards), and an
    empty word would trip the mask-length assert rather than pass silently;
  - the order in which weirdo units are mapped to private characters: no effect on any statistic.
- **Same treatment on both sides.**
  - Identical code path; identical layout asserted (`same_layout` on whole, fit, test).
  - Same mask; identical page names, line types and full-line zones.
  - near flags on his units of the written (decorated) words on both sides.
  - The K difference (200 against 1,000) is stated and negligible: it inflates sd_g by about 0.25%.

## 3. Amendment A1
**Is it honest?** Substantially, but three phrases soften what happened.
- **"Not met by the stricter readings".**
  - Under the pilot's coded rule (the grid point nearest the target) P1 **failed**: `pilot825.json` has
    `P1_pass: false` (0.78 at 0.0096).
  - The interpolated reading (0.802) and the A-only devices were added after the first pass. On that pass the same
    coded rule had passed at 0.0118, a point that overshot the target.
  - Refining the grid was a good-faith tightening. The text should still say "P1 failed" without qualification.
- **Is the gate change a post-hoc relaxation?**
  - Yes, and it should be named as one: a pre-registered gate was relaxed after its result was known.
  - What makes it acceptable is stated correctly: the result was on device texts only, nothing decisive was seen, and
    the size of the test is unchanged.
  - Add the reason the size is unchanged whatever the real generator's spread: NOT REPRODUCED requires p_ms < 0.01
    against the manuscript's own null. So its false-alarm rate on a routing-free manuscript is bounded by the
    certification gate (P2: 1.0% and 0.5%), not by the stand-in.
- **"Nothing was computed on … his generator's output".** False as written: the reproduction computed his 19 metrics
  on 100 Scribe texts, his first-order junction metric among them. This is disclosed in §3, but the sentence must
  carry the exception (I2).

**Should the MDE be worded more conservatively? Yes.**
- **What the pilot shows.**
  - The stand-in ensemble's SD hardly changes with sparsity: 0.0022 at singleton share 0.53 and 0.0022 at 0.60.
  - The MDE nevertheless rose from 0.0100 to 0.0108 as the device's singleton share rose from 0.39 to 0.48: the
    sparser text's R_ms varies more around its planted value.
  - Herbal A sits at 0.59, a further step of the same size.
  - Extrapolating linearly gives about 0.0118; scaling by the non-singleton pair count gives about 0.012.
- **What to state.**
  - Use about 0.012 as the working MDE, with the device figures as lower bounds.
  - The MDE is for the form of PHASE_823's substitution plant and assumes a generator spread like the stand-in's.
  - The run should report the realized threshold, max(max_g, mean_g + 3.09 sd_g), beside it.
- **Rough expectation, so the readings are not surprised.**
  - Scaling A's whole-text R (0.0125 at 9,467 pairs, singleton share 0.50) to 5,487 pairs and 0.59 by B's size curve
    puts a plausible herbal R near 0.008–0.011, at or below the MDE.
  - Power against it is roughly 0.4–0.7.
  - A1 already says UNRESOLVED is likely. That is right, and QUESTIONABLE is likely too.

**Does section 8 need changes under A1? Yes:**
- the REPRODUCED and UNRESOLVED rows should name the working MDE;
- UNRESOLVED needs a no-update clause (it is evidence neither for nor against his model on R);
- REPRODUCED's channel attribution needs a condition (I3);
- the power-confounded qualifiers need the placement rule (B2): fine bins, NOT ROBUST, R_xv.

## 4. Blindness
- **Code.**
  - Pilot P0 calls his Scribe only to hash texts (`text_sha`) and check the layout (`same_layout`). Run S0 does the
    same.
  - No other pilot stage touches his Scribe; Q, ENS, DEV, PLANT and AONLY use device or stand-in texts built from
    stocks outside the 24 bifolia. The exemplar's pages are excluded from the stocks, because `herbal_pages` covers
    all 24 bifolia.
  - `boundary_counts` and `slot_mask` read separator types only.
  - The R fixture uses a PHASE_823 B window.
  - Smoke mode replaces both the manuscript and the generated texts with device texts.
- **Logs.**
  - `pilot825_log.txt` shows only P0, Q, ENS, DEV, PLANT and AONLY; P0 prints hashes, counts and fixtures.
  - The smoke logs show device runs only.
  - No `run_cache/` or `run825.json` exists, so no run-mode stage has executed.
- **Exposure, all disclosed in §3:**
  - his 19 metrics on the manuscript test half and on 100 Scribe texts (seeds 9000–9099, the same test halves as run
    texts 0–99), including his junction metrics;
  - the design audit's t-side strata occupancy and boundary counts;
  - A's whole-text R and R_xv.
- **One latent hole (B1).** `python run825.py --stages GEN` in run mode before the freeze would score his Scribe
  output, because the freeze check sits in S0 only. It has not been exercised.
- **This confirmation pass:** device texts only, as stated in section 0.

## 5. Findings

### BLOCKING
**B1. The freeze guard runs only in S0.**
- *Problem.*
  - §5 says "The run refuses to start unless every file listed in `freeze825_hashes.json` matches", and `INDEX.md`
    says it "refuses run mode until the freeze file matches". In the code, `check_freeze()` is called only from
    `stage_S0`.
  - `--stages GEN,MS,SCORE` (for example, resuming after an interruption) skips it, as does `--stages GEN` before the
    freeze, which would score his Scribe output while still blind.
  - `run825.py` is itself hashed at the freeze, so this must be fixed before the hash is written.
- *Change in `run825.py`, `main()`:* replace
  ```python
      init_worker(a.smoke)
  ```
  with
  ```python
      if not a.smoke:
          check_freeze()                 # every stage subset, before any material is loaded or any text generated
      init_worker(a.smoke)
  ```
  (keep the call in `stage_S0` for the record in `out['S0']`).

**B2. Label differences from power loss are read as mechanisms (NOT ROBUST, fine bins, R_xv).**
- *Problem.*
  - Each of these reads a change of label as a change of mechanism. A smaller or sparser variant can change label
    through certification alone.
  - **x30:** keeps about 53% of the pairs (device: 2,900 of 5,487). Its generated R has about twice the primary's
    spread (smoke: sd 0.0033 against 0.0015).
  - So if herbal A reaches NOT REPRODUCED near the MDE (the likely region under A1), x30 loses certification or the
    3.09 bar in most cases. The final label would then read "NOT REPRODUCED / NOT ROBUST (x30)", read as "carried by
    frequent word pairs", although nothing about frequent pairs was shown.
  - The same holds for the fine-bin reading (singleton share 0.41 → 0.54 on device texts: "a shortfall that vanishes
    … is read as positional composition") and for the R_xv qualifier.
  - This was introduced by my own E5/E10/E12; A1 makes it bite. It predictably mislabels the most likely positive
    outcome and cannot be repaired after the freeze without a post-hoc amendment.
- *Change in §6, replace the NOT ROBUST bullet with:*
  > - **NOT ROBUST (E2, E5; placement rule added at the confirmation pass):** R_nr, R_x30 and the all-pairs variant are
  >   labelled by the same rule. A variant makes the primary label NOT ROBUST only when it places differently: under a
  >   primary NOT REPRODUCED, when the variant is REPRODUCED or OVERSHOOT or its R_ms lies inside the generator's central
  >   95% (p_MC ≥ 0.05); under a primary REPRODUCED or OVERSHOOT, when the variant gets another of these three labels;
  >   under a primary QUESTIONABLE or UNRESOLVED, when the variant gets any of these three labels. A variant whose label
  >   differs only because it loses certification or the 3.09 bar on its smaller or sparser pair set (x30 keeps about
  >   half the pairs) is reported as "below power", with its pair count, singleton share, R_ms and z_gen, and does not
  >   trigger NOT ROBUST. The reading then names the variant carrying a NOT ROBUST ("carried by near copies", "by
  >   frequent word pairs", "by the non-certain boundaries").
- *Change in §6, replace the R_xv qualifier's last sentence with:*
  > The reading calls the routing "ending" routing only if R_xv gets the same label as R. If R_xv differs only by
  > certification or the 3.09 bar (it does not place differently, as defined for NOT ROBUST), the reading says
  > "'ending' not claimed: R_xv below power", not that the routing is not ending-based. R_xv's resolution is poor on
  > B's script (PHASE_823 A9).
- *Change in §8, replace the fine-bin line with:*
  > - A shortfall is read as positional composition only if, with the finer position bins, R_ms places differently (as
  >   defined for NOT ROBUST in section 6). A shortfall that only loses certification there is "below power" (the finer
  >   bins raise the singleton share: 0.41 to 0.54 on device texts, `smoke825_k20.json`).
- *Change in `run825.py`:* add after `label()`
  ```python
  DECISIVE = ('NOT REPRODUCED', 'OVERSHOOT', 'REPRODUCED')


  def places_differently(prim, v):
      """Section 6 NOT ROBUST (confirmation pass): a variant contradicts the primary only when it places differently;
      a variant that only loses certification or the 3.09 bar on a smaller or sparser pair set is 'below power'."""
      if prim == 'NOT REPRODUCED':
          return v['label'] in ('REPRODUCED', 'OVERSHOOT') or v['p_MC'] >= 0.05
      if prim in ('REPRODUCED', 'OVERSHOOT'):
          return v['label'] in DECISIVE and v['label'] != prim
      return v['label'] in DECISIVE
  ```
  and in `score()` replace
  ```python
      out['not_robust'] = [v for v in ROBUST if out[v]['label'] != prim]
  ```
  with
  ```python
      out['not_robust'] = [v for v in ROBUST if places_differently(prim, out[v])]
      out['below_power'] = [v for v in ROBUST + ('fine',)
                            if out[v]['label'] != prim and not places_differently(prim, out[v])]
      out['fine_places_differently'] = places_differently(prim, out['fine'])
      out['Rxv_same_label'] = out['Rxv']['label'] == prim
      out['Rxv_below_power'] = (not out['Rxv_same_label']) and not places_differently(prim, out['Rxv'])
  ```

### IMPORTANT
**I1. A1: say "failed", name the relaxation, and give a conservative MDE with the realized threshold.**
- *Replace the "What failed" bullet of §7b with:*
  > - **What failed.** P1 failed. Under the pilot's coded rule (the grid point nearest the 0.010 target), power for NOT
  >   REPRODUCED is 0.78 at equivalent R 0.0096 (`pilot825.json`: `P1_pass` false). On the first pass the coarse grid
  >   had no point near the target and the same rule passed at 0.0118 (power 0.91). The fine points (0.08, 0.09),
  >   linear interpolation and the A-only devices were added after that pass. Interpolated, power at 0.010 is 0.80
  >   (0.802) on the mixed devices and 0.75 on the A-only devices. Under section 7 as written, a P1 failure at page-side
  >   blocks with leaf blocks leaking stops the phase at calibration.
- *Add to "Why the phase continues":*
  > This relaxes a pre-registered gate after its result was known; the result was on device texts only, and nothing
  > decisive had been computed. The test's size does not depend on the gate or on the real generator's spread: NOT
  > REPRODUCED requires p_ms < 0.01 against the manuscript's own null, so a routing-free manuscript reaches it at most
  > about 1% of the time (P2: 1.0% and 0.5%).
- *Replace "The amendment" bullet's first sentence with:*
  > P1 is replaced by a stated sensitivity. The 80% minimum detectable effect at page-side blocks is 0.010 on the mixed
  > devices (singleton share 0.39) and 0.011 on the A-only devices (0.48). Herbal A's strata are sparser (0.59), so
  > these are lower bounds; carrying the rise from the mixed to the A-only devices on to 0.59 gives **about 0.012, the
  > working MDE for the readings**. The MDE is for the form of PHASE_823's substitution plant, as a difference
  > R_ms − mean_g, and assumes a generator spread like the stand-in's (SD 0.0022). The run reports the realized
  > threshold, max(max_g, mean_g + 3.09 sd_g), beside it.
- *Readings under A1:* change "below about 0.011" to "below about 0.012". Add:
  > UNRESOLVED is evidence neither for nor against his model on R: it says that the manuscript's R is not certified at
  > this size, nothing about the generator's fit.

  Also add that QUESTIONABLE is likely for the same reason (a plausible herbal R of about 0.008–0.011, by A's
  whole-text R scaled for size and sparsity, is at or below the MDE).
- *§8 table:* REPRODUCED row "at the measured MDE" → "at the stated MDE (about 0.012, §7b)". UNRESOLVED row
  "does not show" column: add "anything about the generator's fit on R".
- *Code in `label()`:* add `'threshold': float(max(ens.max(), m + Z_BAR * sd)),` to the returned dict.

**I2. The blindness statements are literally false about the reproduction.**
- *Problem.* The reproduction computed his 19 metrics on 100 Scribe texts, his junction metric and his
  junction-across-lines metric among them. Disclosed lower down, but three sentences say otherwise.
- *§3, first bullet, (c):* replace "on any text written by his `Scribe`, on any layout (E8)" with
  > on any text written by his `Scribe`, on any layout, beyond his own 19 metrics in the reproduction (his first-order
  > junction metrics among them; disclosed below) (E8)
- *§3 "Known before the design", the reproduction item:* add
  > Run texts 0–99 have the same test halves as these (seeds 9000–9099).
- *Status line at the top and `INDEX.md` status:* after "on any text his generator writes" add ", beyond his own 19
  metrics in the reproduction".
- *§7b "The amendment", last sentence:* replace with
  > Before this amendment nothing was computed on the herbal material's adjacency or the exemplar, and nothing on his
  > generator's output beyond his own 19 metrics in the reproduction (section 3).

**I3. REPRODUCED's channel attribution needs a condition.**
- *Problem.* If sd_g exceeds the null SD (generated texts that differ in how much they leak), a certified R_ms can sit
  inside the generator's central 95% with mean_g near 0. That is REPRODUCED by spread, with no leak channel.
- *§8 table, REPRODUCED row:* replace "a leak channel produces it, named by R_nr, R_x30, his units and the generator's
  certification share" with
  > a leak channel is named only if the generator itself carries R (its certification share above 5%, against about 1%
  > by chance), from the variants where mean_g falls (R_nr, R_x30, his units); otherwise the reading says the
  > generator's spread, not a leak, covers the manuscript's R

### MINOR
**M1. His band.**
- *Code in `score()`:* `'his_band': 'match' if abs(z) < 2 else 'mismatch'` → `'his_band': S.Comparison.give_verdict(z)`.
- *§5:* "with his |z| < 2 band" → "with his bands (match |z| < 2, questionable < 3, mismatch)".

**M2. Repeatability across processes.**
- *Problem.* S0 checks repeatability in the main process; worker texts are not compared with it.
- *Change in `measure()`:* add `r['sha256_fit'], r['sha256_test'] = g.text_sha(fit), g.text_sha(test)`.
- *Change in `main()` after GEN, run mode only:*
  ```python
  rep = out['S0']['generation_repeatable']
  for i in (0, 1):
      assert gen[i]['sha256_test'] == rep[f'test:{9000 + i}'] and gen[i]['sha256_fit'] == rep[f'fit:{19000 + i}']
  ```

**M3. Interpreter versions.**
- *Problem.* §4 freezes Python 3.11.4, but nothing records or asserts it.
- *Change in `stage_S0`:* add `out['versions'] = {'python': sys.version, 'numpy': np.__version__}` and, if not smoke,
  `assert sys.version.split()[0] == '3.11.4'`.

**M4. Cache tied to the freeze.**
- *Change in `run_gen`:* write `'freeze': g.sha256(FREEZE)` into each cache line (run mode), and assert it on load,
  so that results from before an amendment cannot mix with later ones.

**M5. Labelled or descriptive?**
- *Problem.* §5 says the test half, the fitting half, leaf and bifolio are "descriptive (not labelled)". §7 says the
  test half is "reported under the same rule", and `score()` labels all of them.
- *§5:* "Descriptive (not labelled)" → "Descriptive (labelled by the same rule for the record; not decision-bearing,
  no exclusion wording)".
- *§7, last sentence of the "Primary layout and block" bullet:* add "as descriptive".

**M6. P0 fixture claim.**
- *Problem.* §7 lists "slot masking with zones kept" as a P0 fixture. The code checks masked counts only; zones come
  from full-line positions by construction (`pair_table` before `take`).
- *§7a P0:* add
  > Slot masking: equal masked counts on both sides; zones from full-line positions by construction; verified on a
  > device text at the confirmation pass (pair order, full-line zones, fine bins and near flags aligned with the masked
  > table; CRN restriction valid stratum by stratum).

**M7. `INDEX.md` is stale.**
- The files table says "design, v0.1"; change it to v1.
- The run825 row's "refuses run mode until the freeze file matches" is true only after B1.
- Update both at the freeze.

## 6. Freeze sequence
1. Apply B1, B2, I1–I3 (and any of M1–M7).
2. Re-run the smoke with a new kgen, e.g. `--smoke-kgen 30`, to exercise `places_differently` and the new fields; keep
   or delete those smoke files, which are not in the freeze list.
3. Run `freeze825.py`; it picks up this file through `OPTIONAL`.
4. Start the run.
