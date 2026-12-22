# PHASE_825 — Ending routing in a copying-scribe generator (Markelov 2026)

**Status: DESIGN, ready to freeze (pre-registration v1: pilot done; power gate amended by the user's decision (A1);
lean-expert confirmation pass FREEZE WITH EDITS, all adopted). Nothing decisive computed: no routing or junction
statistic on the herbal material in Markelov's formatting, on the exemplar, or on any text his generator writes, beyond
his own 19 metrics in the reproduction.**

- **Question:** does the copying scribe of Markelov (2026; Zenodo 10.5281/zenodo.25258711, code
  10.5281/zenodo.25258612, MIT), run unchanged with its published parameters, reproduce the ending routing R (PHASE_823)
  of the herbal Currier A text (Scribe 1) it was fitted to? R is outside his 19 fitted metrics.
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
