# PHASE_825 — Ending routing in a copying-scribe generator (Markelov 2026)

**Status: COMPLETE (phase record only). Results check ACCEPT WITH EDITS, applied; reading signed off by the user.** No
registry row or exclusion wording registered. Pre-registered label: **NOT REPRODUCED (anticipated)**, with these limits:
- **Power gate:** the pre-registered power gate failed in the pilot (0.78 against 0.80) and would have stopped the phase;
  the user relaxed it before any decisive value was computed (A1). The decision rule was unchanged.
- **"Routing" and "ending" are not claimed:** R_x30 and R_xv are below power. "Ending routing" below is only the name of
  PHASE_823's statistic R.
- **Anticipated by construction:** the generator sees the previous word only through its last glyph.

- **Question:** does the copying scribe of Markelov (2026; Zenodo 10.5281/zenodo.25258711, code
  10.5281/zenodo.25258612, MIT), run unchanged with its published parameters, reproduce the ending routing R (PHASE_823)
  of herbal Currier A (Scribe 1)? His parameters were fitted on 11 of the 23 scored bifolia; 12 were held out. R is
  outside his 19 fitted metrics.
- **Why:** the preprint reports 19 of 19 metrics reproduced on herbal A and concludes the manuscript is most likely
  meaningless self-copying. His habit memory is first order across spaces, so R is a sharp out-of-fit prediction.
  Scope: herbal A only; nothing here concerns Currier B or the Tier-0 sentence.

## Record
1. **Paper and code obtained** (2026-12-21): `external/paper/` (PDF md5 6d5a62a2…, CC BY 4.0, and an extracted text),
   `external/markelov_v1.0/` (zip md5 89217c47…, MIT; standard-library Python; his `ZL3b-n.txt` matches the sha256 in
   his README).
2. **Main table reproduced** (`results/repro_main_table.txt`; Python 3.11.4, 27 s): 19 of 19, T 13.1, his largest
   deviations; the procedure column differs from the paper in the third decimal on several rows.
3. **Sizes** (`scripts/sizes825.py`, `results/sizes825.json`): test half 3,260 within-line pairs (12 bifolia),
   fitting half 3,222 (11), both 6,482.
4. **Draft v0** (`PRE_REGISTRATION.md`).
5. **Lean-expert design audit** (`results/audit/lean_design_audit.md`): PROCEED WITH EDITS, 3 BLOCKING, 10 IMPORTANT,
   7 MINOR, all adopted in v0.1:
   - page-side blocks, not bifolia (a bifolio pools four plant pages, so page vocabulary would read as routing on the
     manuscript side only);
   - certain-space pairs only, masked by slot on both sides (8.3% of pairs cross ZL uncertain spaces, which behave as
     word-internal);
   - a Monte Carlo placement among 1,000 generated texts as the decision rule (his equation 10 counts the sampling
     error twice);
   - required sensitivities for near copies, frequent pairs and his units, with a NOT ROBUST label;
   - a specified pilot: a routing-free page-stock device, a σ_gen stand-in that is never his generator, and PHASE_823's
     substitution plant.

   The audit confirms from his code that every choice of a word sees the previous word only through its last glyph.
6. **Pilot** (`scripts/pilot825.py`, `results/pilot825.json`): P0 code checks pass. The routing-free page-stock device
   passes the false-alarm control at page-side blocks (certified 1.0%, no false NOT REPRODUCED or OVERSHOOT). Leaf and
   bifolio blocks leak page composition into R (27% and 74% certified), so they are descriptive only. Power for NOT
   REPRODUCED at equivalent R 0.010 is borderline: 0.78 at the nearest grid point, 0.80 interpolated, 0.75 on an
   A-only device added after the first pass (the first device is mostly B vocabulary, less sparse than herbal A).
   80% MDE 0.010–0.011.
7. **Amendment A1** (user's decision, 2026-12-21): the phase continues with the power gate replaced by the stated MDE.
   The decision rule and every threshold are unchanged; lower power can only make an inconclusive label more likely.
8. **Run code** (`scripts/run825.py`, `scripts/freeze825.py`): smoke-tested on device texts in place of both the
   generator and the manuscript (`results/smoke825_k20.json`: every variant UNRESOLVED, as expected; jackknives of 23 and
   12 bifolia). About 28 s per text per worker at K = 200, about 2 hours at 4 workers.
9. **Lean-expert confirmation pass** (`results/audit/lean_confirmation.md`): FREEZE WITH EDITS (2 BLOCKING, 3 IMPORTANT,
   7 MINOR), all adopted. It checked every design-audit edit (E1–E20) in the text and the code, and verified on device
   texts that the masked tables, fine bins and near flags align and that the jackknife's restricted null rows are valid
   re-pairings. Fixes:
   - the freeze guard now runs for every run-mode stage subset (B1);
   - a variant overturns the primary label only when it places differently. One that merely loses certification on its
     smaller pair set is reported as "below power", not read as a mechanism (B2);
   - A1 is worded as a post-hoc relaxation, with a working MDE of about 0.012 and the realized threshold reported (I1);
   - the blindness sentences carry the reproduction exception (I2);
   - REPRODUCED names a leak channel only if the generator itself carries R (I3);
   - minor fixes: his three bands, cross-process hash check, version assert, freeze-tagged cache, labelling wording
     (M1–M7).
10. **Main run** (2026-12-21, freeze commit 01728bfd, 19 files, `--check` OK after the run; `results/run825.json`): see
    Results.
11. **Results check** (`results/audit/results_check.md`): ACCEPT WITH EDITS (0 BLOCKING, 6 IMPORTANT, 8 MINOR). Done by a
    general-purpose agent under lean rules; the lean-expert could not read files and gave no verdict. It recomputed every
    label and figure from the cache (0 mismatches), re-measured R with an independent implementation (0.0103), and found
    no code fault affecting the result and no undisclosed deviation. The manuscript stage took 728 s, not the "under a
    minute" of section 10 (no effect on results).

## Results
R in bits; manuscript against 1,000 generated texts. p_MC is two-sided with add-one, so 0.002 is the smallest attainable.

| Variant (pairs) | Label | R_ms | p_ms | gen mean | gen SD | gen max | z | gen ≥ R_ms | p_MC |
|---|---|---|---|---|---|---|---|---|---|
| **primary** (5,487) | **NOT REPRODUCED** | 0.0104 | 0.001 | 0.0000 | 0.0025 | 0.0076 | 4.15 | 0 | 0.002 |
| R_nr, no near copies (5,098) | NOT REPRODUCED | 0.0116 | 0.001 | 0.0001 | 0.0025 | 0.0080 | 4.53 | 0 | 0.002 |
| R_x30, no frequent pairs (2,658) | UNRESOLVED (below power) | 0.0079 | 0.019 | −0.0001 | 0.0035 | 0.0113 | 2.28 | 18 | 0.038 |
| all pairs (6,482) | NOT REPRODUCED | 0.0134 | 0.001 | 0.0001 | 0.0023 | 0.0077 | 5.85 | 0 | 0.002 |
| R_len3 (4,748) | QUESTIONABLE | 0.0100 | 0.001 | 0.0000 | 0.0026 | 0.0105 | 3.80 | 1 | 0.004 |
| his units (5,487) | NOT REPRODUCED | 0.0110 | 0.001 | 0.0000 | 0.0026 | 0.0081 | 4.21 | 0 | 0.002 |
| fine position bins (5,487) | NOT REPRODUCED | 0.0091 | 0.001 | 0.0000 | 0.0020 | 0.0075 | 4.57 | 0 | 0.002 |
| test half (2,733) | UNRESOLVED | 0.0094 | 0.019 | 0.0003 | 0.0042 | 0.0117 | 2.17 | 10 | 0.022 |
| fitting half (2,754) | QUESTIONABLE | 0.0101 | 0.009 | −0.0002 | 0.0040 | 0.0149 | 2.60 | 3 | 0.008 |
| R_xv | QUESTIONABLE (below power) | 0.1315 | 0.001 | 0.0017 | 0.0422 | 0.1526 | 3.08 | 2 | 0.006 |

- **Leaf and bifolio blocks** also give NOT REPRODUCED but are no support: on routing-free pilot devices they gave a false
  NOT REPRODUCED on 6.5% and 54% of texts.
- **NOT ROBUST** is not triggered, by a modest margin: 18 generated texts reach R_x30 and 25 would have triggered it.
- **Size:** jackknife SD of R_ms 0.0029. R_ms is above the realized threshold (0.0077) but below the working MDE (0.012), so
  its size may be overstated. z is a distance in SDs, not a tail probability.
- **His equation 10** (counts the sampling error twice): "questionable" on both halves (−2.71), "match" on his test half
  (−1.40). His own yardstick does not reject his model on R.
- **Open alternatives:** recurring word pairs (the main one; its controls R_x30 and R_xv are below power), other properties
  of the previous word such as length, drift within a page side, other parameter sets. Existing outputs argue against
  sparsity, null spread, near copies, unit mismatch, coarse line position and any single bifolio.
- His four external files are git-ignored; the freeze hashes and the Zenodo DOI fix them. Type counts were not stored per
  generated text; a follow-up should store them.

### Reading (signed off by the user, 2026-12-21; phase record only, no registry row)
> On herbal Currier A (Scribe 1; 23 bifolia, 5,487 certain-space pairs), the first unit of a word depends on the preceding
> word beyond that word's last unit, and Markelov's (2026) published scribe, run with its published parameters on the same
> layout, does not produce this. The limits listed in the status and results above are part of the reading.

Not claimed: that copying as a class is excluded, or that a scribe with a longer habit memory would fail; that his model
fails his own test; anything about other parameter sets; that the penultimate unit is the cause; anything about meaning,
Currier B, C2077 or the Tier-0 sentence.

## Files
| Path | What |
|---|---|
| `PRE_REGISTRATION.md` | design, v1 |
| `external/paper/` | the preprint (PDF) and its extracted text |
| `external/markelov_v1.0/` | his released code and data (read-only) |
| `external/dl/voynich-v1.0.zip` | the downloaded archive |
| `scripts/sizes825.py` | sizes of his material (pairs only) |
| `results/sizes825.json`, `results/repro_main_table.txt` | sizes; his main table reproduced |
| `results/audit/lean_design_audit.md` | design audit |
| `scripts/g825.py` | library: his material with boundary types, unit mapping, slot-masked pair tables |
| `scripts/pilot825.py`, `results/pilot825.json`, `results/pilot825_log.txt` | pilot and its results |
| `results/pilot_cache/` | pilot per-task results (776 KB; reproducible) |
| `scripts/run825.py`, `scripts/freeze825.py` | run (every run-mode stage refuses to start unless the freeze file matches); freeze hashes |
| `results/audit/lean_confirmation.md` | confirmation pass |
| `results/smoke825_k*.json`, `results/smoke825_k*_log.txt`, `results/smoke_cache_k*/` | smoke runs on device texts (K 20, 200, 30) |
| `results/run825.json`, `results/run825_log.txt` | main run and its log |
| `results/run_cache/gen.jsonl` | per-text generator values (2.5 MB; reproducible) |
| `results/audit/results_check.md` | results check |
