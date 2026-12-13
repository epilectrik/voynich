# PHASE_820 — Does Voynich's D_rot separate from GER-BR1500 once that corpus's line-end hyphens are repaired in place? (C2016, corrected re-test)

**Status:** PRE-REGISTRATION v2 (2026-12-13), draft for a lean-expert design audit. Not locked.
- **v2 (the coordinator's revision).** The primary is now a split-preserving, in-place repair of PHASE_810's exact
  GER-BR1500 corpus. v1's full rebuild re-drew GER-BR1500's test split (27 of 520 test lines shared); it is demoted to a
  descriptive, labelled re-drawn and not attributable. v1 is kept in this file's history only.
- **Blindness.** No D_rot, U or per-position bit has been computed by this phase on any real corpus: not on the
  repaired, the re-drawn or the unrepaired GER-BR1500, nor on any other.
- **What has been computed:**
  - the source scan;
  - the corpus builds and the repair record (data construction and counts, no statistic);
  - smokes on letter-shuffled quarter corpora (§9).
- **Origin.** The PHASE_819 results check (`phases/PHASE_819_LM_PROBE_RETESTS/results/audit/lean_results_check.md`, E1)
  found that PHASE_810's `build_corpora810.py` rejoins line-end hyphens only for `-` and `¬`, while GER-BR1500's source
  marks them with `=` at 459 line ends.
  - GER-BR1500 was the only NL text Voynich's D_rot did not separate from (PHASE_819 arm A PARTIAL; raw U not holding;
    C2016 to Tier 3 as a whole).
  - E1: "Any re-test is a new pre-registered phase, open in both directions." The user asked for it (2026-12-13).
- **PHASE_819's call stands as recorded (PARTIAL).** This phase is a new measurement, not a re-decision.
- **Design.** Fixed by the user and the coordinator (v1, then v2 on 2026-12-13). Remaining disagreements are in §11.

## 1. Question and scope
- **Q.** GER-BR1500 is repaired in place, with every line, unit, split and seed kept. With that corpus in its place,
  does PHASE_819's locked arm A separate Voynich's D_rot from all six NL texts?
- **The attribution question** (descriptive). How much did the unrepaired fragments contribute to GER-BR1500's D_rot?
  Repaired minus unrepaired GER-BR1500 share every line and seed, so the difference measures exactly that.
- **Scope.**
  - Arm A only. The statistic, nulls, seeds, intervals and call are PHASE_819's, imported from the locked `pos819.py`;
    only the data directory changes.
  - C2016's other layers are as PHASE_819 left them:
    - raw U does not hold (LAT-691 and ITA-DANTE as well as GER-BR1500);
    - like-for-like: "not reproduced against Latin on C2016's own lines".

## 2. Data (`scripts/build_corpora820.py`)
1. **Scan.** Every NL source file `build_corpora810.py` reads, scanned for line-end marks after the build's page-marker
   removal.
   - "after a letter": the mark directly follows a letter.
   - "word continuations": after a letter, with the next non-empty line starting with a lowercase letter.

   | Corpus | Source file | Mark | Line ends | After a letter | Word continuations | Treatment |
   |---|---|---|---|---|---|---|
   | LAT-EBEN | `sources/ebendorfer/ebendorfer_chronica_austriae.txt` | `=` | 2 | 0 | 0 | both are "==============" header separator lines |
   | | | `–` en dash | 24 | 0 | 0 | punctuation; never a hyphen |
   | LAT-PICC | `sources/piccolomini/piccolomini_briefwechsel_vol1_1431_1445.txt` | `-` | 4,407 | 4,402 | 4,314 | rejoined by PHASE_810 already |
   | | | `—` em dash | 158 | 1 | 1 | punctuation; never a hyphen |
   | GER-BR1500 | `sources/brunschwig_1500/brunschwig_1500_corrected.txt` | `-` | 448 | 448 | 448 | rejoined by PHASE_810 already |
   | | | `=` | 459 | 459 | 458 | **the fault**. The 459th is a Roman numeral, "LX=" / "XXI", outside the corpus window |
   | ITA-DANTE | `sources/italian_german/dante_inferno.txt` | `-` | 2 | 1 | 1 | rejoined by PHASE_810 already |
   | | | `—` em dash | 2 | 2 | 2 | dialogue dashes ("cune—" / "augure"); never a hyphen |
   | LAT-691, ENG-691 | PHASE_691 JSONL | — | — | — | — | pre-tokenized a–z words; no token holds a mark |

   - **No other candidate mark** appears in any file: ¬, ⸗, U+2010, U+2011, soft hyphen, U+2E40, U+FE63, U+FF0D, tilde.
   - **GER-BR1500's `-` count** is 448, against E1's 838. E1 counted before the "--- Page n ---" markers were removed.
2. **PRIMARY: the in-place repair** (`data/`).
   - **Start.** PHASE_810's exact built GER-BR1500, with the lines, units, splits and order PHASE_819 scored.
   - **Mapping.** `build_corpora810.raw_lines` is reconstructed chunk by chunk and verified equal to the original.
     PHASE_810's 5,809 lines are verified equal to `raw_lines[2575 : 2575 + 5809]`.
   - **The move.** Take each raw line ending in `=` directly after a letter, whose next non-empty raw line starts with
     a letter. The first word of that next line (the continuation fragment) is appended to the last word of the `=`
     line.
   - **Line identity.** No line is merged, dropped or re-filtered; every line keeps its unit and split.
   - **Record** (`results/inplace_repair820.json`):
     - 459 breaks repaired in the source, **0 unmapped**, 0 chains;
     - **13 touch the corpus**: 11 with both lines in it, 2 with only the extended line, 0 with only the fragment
       line. The rest lie outside PHASE_810's run window: the median break is at chunk 22,535, and the window is
       chunks 3,763–13,157;
     - **23 of 5,809 lines change** (train 10, val 7, test 6). The repaired words: trucken, genant, tragent,
       getruncken (×2), zerbrichet, bestrichen, nyeren, iungen, verlurt, geleyt, genetzt, latinischer;
     - **0 lines emptied**, so nothing is excluded from scoring. Kept lines have at least 3 words and lose at most one
       fragment;
     - `data_ref/GER-BR1500.json` (the reference) is therefore a byte copy of PHASE_810's file.
   - **The other seven corpora** in `data/` are byte copies of PHASE_810's.
3. **DESCRIPTIVE: the re-drawn rebuild** (`data_redrawn/`). v1's build:
   - `build_corpora810.main()` with the rejoin class extended to the hyphen-type marks that have word continuations,
     `[\-¬=]\s*\n\s*`, via a proxy on that module's `re`. Dashes and the tilde are never added.
   - Substitutions (old → new pattern): LAT-EBEN 0 → 2 (the separators), LAT-PICC 4,407 → 4,407, GER-BR1500 448 → 907,
     ITA-DANTE 2 → 2.
   - Only GER-BR1500 changes. Its run window moves (start line 2,575 → 2,535), its blocks are cut afresh, and its test
     split is re-drawn: 27 of 520 test lines are shared. **Not attributable.**
4. **Identity** (sha256 against PHASE_810's `data/` and PHASE_819's locked `input_checksums819.json`):
   - VOY-ALL, VOY-ALL__B, LAT-691, ENG-691, LAT-EBEN, LAT-PICC and ITA-DANTE are identical in both `data/` and
     `data_redrawn/`;
   - GER-BR1500 differs in both.
5. **Committed.** `data*/` hold the corpora, regenerated deterministically by `build_corpora820.py` and checksummed at
   the lock. Committed alongside them: `build_report.json` (re-drawn), `results/build820_report.json` and
   `results/inplace_repair820.json`.

## 3. Statistic (PHASE_819's locked arm A; `scripts/common820.py`, `run820.py`)
- **Code.** `pos819.py` is imported from PHASE_819, never edited. Its sha256 must equal its value in PHASE_819's
  `input_checksums819.json`; the run refuses otherwise.
- **The only override.** `pos819.DATA810`, the corpus directory, is set to `data/` (`common820.use_data`). The
  reference and re-drawn GER-BR1500 are read from their folders and passed to `pos819.d_rot` directly.
- **Unchanged from PHASE_819:**
  - D_rot, R 10, the rotation seeds (819500), the bootstrap (2,000 unit draws; seed 819100);
  - the KMAX rule, the pair intervals, `call_a`, raw U, the masked variant, U_w20;
  - the stream descriptive, the like-for-like run, line lengths;
  - fidelity (totals only, KMAX 4).
- **Primary.** D_rot of all eight corpora from `data/`, with GER-BR1500 repaired in place.
- **Reference.** D_rot of the unrepaired GER-BR1500 (`data_ref/`). Its corpus name is the same, so the seeds and unit
  draws are the same.
- **Attribution (descriptive).** Δ_frag = D_rot(repaired) − D_rot(reference), with its interval from the paired draws.
  - The real terms share every unit draw.
  - The rotation offsets coincide on every unchanged line; numpy's bounded draws consume one word each, to within a
    ~1e-8 rejection chance.
  - Δ U_pool is reported the same way.
  - **Labels** (Δ is repaired minus unrepaired, `common820.attribution`):
    - "fragments were adding to D_rot" = Δ interval below 0;
    - "fragments were lowering D_rot" = above 0;
    - otherwise, "no detectable fragment contribution".
- **Reproduction check (confirmed by the coordinator).** The seven unchanged corpora, and the reference (nothing is
  excluded), must reproduce PHASE_819's `run819.json` to 1e-9: D_rot, its interval, U_pool, the rotated term,
  D_masked, D_rot(w20). If any fails, the call is DESCRIPTIVE.
  - The reference must reproduce PHASE_819's GER-BR1500 value of +0.259 exactly.
- **Environment.** PHASE_819's interpreter: `C:\Users\epilectrik\AppData\Local\Programs\Python\Python311\python.exe`
  (Python 3.11.4, numpy 1.26.3). The environment line is checksummed. CPU only.

## 4. Call and consequence
- **The call** is `call_a` (PHASE_819 §3.6) on the primary:
  - **SURVIVES** iff Voynich's D_rot interval lies above 0, all six pair intervals lie above 0, and VOY-ALL__B agrees
    in direction;
  - **NOT REPRODUCED (opposite sign)** iff Voynich's interval lies below 0;
  - **NOT REPRODUCED** iff, otherwise, Voynich's interval reaches 0 or its D_rot is at or below the largest NL D_rot;
  - **PARTIAL** otherwise.
- **What the call turns on.** The unchanged corpora reproduce PHASE_819:
  - Voynich +0.303 [+0.195, +0.382]; VOY-ALL__B +0.344;
  - five pair intervals above 0;
  - the largest unchanged NL point is ITA-DANTE's +0.062.

  So: **SURVIVES** iff the Voynich − GER-BR1500 (in place) pair interval lies above 0; **NOT REPRODUCED** iff the
  in-place GER-BR1500's D_rot ≥ +0.303; **PARTIAL** otherwise.
- **Consequence** (PHASE_819's pre-registered 3×2 table). Raw U does not hold whatever GER-BR1500 does, because the
  LAT-691 and ITA-DANTE pairs fail on unchanged data.
  - **SURVIVES × raw U fails:** "C2016 Tier 2, restated to the D_rot measurement only; the U figure stays Tier 3".
  - **PARTIAL or NOT REPRODUCED × raw U fails:** C2016 stays Tier 3 as a whole.

## 5. Gates (`scripts/cal820.py`, before the lock; `run820.py` refuses unless every gate passed)
| Gate | Pass rule |
|---|---|
| **G1 corpora** | (a) in `data/`, VOY-ALL, VOY-ALL__B, LAT-691, ENG-691, LAT-EBEN, LAT-PICC and ITA-DANTE are sha256-identical to PHASE_810's `data/` **and** to PHASE_819's `input_checksums819.json`, and GER-BR1500 differs from both; (b) the in-place GER-BR1500 has exactly PHASE_810's line count (5,809), units and splits, in order, differs from it on exactly the 23 recorded lines, and no line is emptied; `data_ref/GER-BR1500.json` is PHASE_810's file; (c) `build820_report.json` records the re-drawn pattern `[\-¬=]\s*\n\s*` |
| **G2 rotation null** | PHASE_819's gate A2 code (`pos819.gate_rotation_null`: rot0 seed 819600, R 10 rotations of rot0 seed 819700) on the in-place GER-BR1500: \|D_rot(rot0)\| ≤ 1.96 × the paired unit-bootstrap sd (one corpus, two-sided 0.05). Only D_rot and its interval are formed |
| **G3 fidelity** | PHASE_819's A1 code (totals only, KMAX 4): (k, β) equal, \|bits per letter − reference\| ≤ 1e-9, test letters equal, on the seven unchanged corpora (`entropy810.json`) and C2016's three scoring sets (`posthoc810_checks.json` R3) |

No gate is re-run with a new seed after a failure: a failure stops the phase for diagnosis.

## 6. Expected outcome (written before any run)
- **The repair is tiny where it matters.** It changes 23 of 5,809 lines, and only 6 of the 520 test lines that carry
  the D_rot estimate.
  - Even if every repaired edge letter had cost several bits more than other edge letters, the test-split edge bins
    hold about 1,600 letters each, so Δ_frag can be at most a few hundredths.
  - **Expected: Δ_frag ≈ 0** (|Δ| ≲ 0.02, interval covering 0, or narrowly excluding it with a negative sign).
- **Expected call: PARTIAL again** (roughly 90% or more).
  - PHASE_819's Voynich − GER-BR1500 pair was +0.044 [−0.140, +0.214]. Separation would need GER-BR1500's D_rot to fall
    by about 0.15.
  - SURVIVES and NOT REPRODUCED are each well under 10% on this reasoning.
- **What it would mean.** E1's fault was real but small in this corpus window. The PARTIAL would then rest on
  GER-BR1500's print lines, not on the hyphen fragments.

## 7. Pre-written readings
- **Applied to all:**
  - the call is applied as registered;
  - registry changes are made at bookkeeping with the user's word;
  - "the in-place GER-BR1500" always comes with "(23 lines repaired, 6 in the test split)";
  - LAT-EBEN, LAT-PICC and GER-BR1500 are named as arbitrary-cut print-line texts.
- **SURVIVES, with "fragments were adding to D_rot"** (Δ interval below 0).
  > "With GER-BR1500's 13 `=` hyphen breaks repaired in place (same lines, splits and seeds), Voynich's D_rot
  > (+0.303 [+0.195, +0.382]) is separated from all six NL texts (pair with GER-BR1500 [CI]). The line-end fragments
  > were carrying part of GER-BR1500's D_rot (Δ [CI])."

  - **Consequence:** C2016 Tier 2, restated to the D_rot measurement only; the U figure stays Tier 3.
  - **The note records** this phase, E1, PHASE_819's PARTIAL on the unrepaired build, and that GER-BR1500 keeps a
    D_rot of +X: a positive D_rot is not by itself Voynich-specific on this instrument (PHASE_819 W2).
- **SURVIVES, with no detectable fragment contribution** (Δ interval covering 0).
  > "The separation follows a change in GER-BR1500's D_rot (Δ [CI]) that is not distinguishable from zero; it is at the
  > margin."

  - **Consequence:** as registered (Tier 2, restated). The note states the margin.
- **PARTIAL again, Δ covering 0.**
  > "The build fault was not the cause: with GER-BR1500 repaired in place, Voynich's D_rot is still not separated from
  > it (pair [CI]), and the repair moved GER-BR1500's D_rot by Δ [CI]."

  - **Consequence:** C2016 stays Tier 3 as a whole. The D_rot route back stays open, now on the repaired text.
- **PARTIAL again, with "fragments were adding to D_rot".**
  > "The fragments were adding to GER-BR1500's D_rot (Δ [CI]), but not enough to explain the non-separation."

  - **Consequence:** C2016 stays Tier 3 as a whole.
- **NOT REPRODUCED** (the in-place GER-BR1500 at or above +0.303).
  > "With GER-BR1500 repaired in place, an arbitrary-cut print-line text's D_rot reaches Voynich's."

  - **Consequence:** C2016 stays Tier 3 as a whole, and the D_rot route back is weakened.
- **"Fragments were lowering D_rot"** (Δ interval above 0), under any call: stated as such; it does not change the
  call's reading.
- **LAT-EBEN (reproduction check).** LAT-EBEN is byte-identical (§2), so its D_rot must reproduce PHASE_819's +0.006
  exactly. Any difference is a reproduction failure (next item), never a build effect.
- **DESCRIPTIVE (reproduction failed).** The call is reported, not applied; no registry change; the drift is
  diagnosed.
- **Not scored (fidelity failed in the run).** No registry change; the diagnosis is logged.
- **The re-drawn rebuild (descriptive only).**
  - Its GER-BR1500 D_rot and its pair with Voynich are reported as "re-drawn split, not attributable".
  - They never enter the call, the attribution or a registry note.
- **Never:**
  - "the fault explained PHASE_819's PARTIAL" unless the call is SURVIVES and Δ's interval lies below 0;
  - "Voynich lines are uniquely structured";
  - any reading of the interpretive clauses.

## 8. Locked descriptives (same run; no call)
- **Every primary corpus:** U_pool, the rotated term, the bins, D_masked, D_rot(w20), k / β / KMAX.
- **The attribution:** Δ D_rot and Δ U_pool, with paired intervals.
- **The re-drawn GER-BR1500:** D_rot, and its pair with Voynich.
- **Stream-context D_rot** (pos819.STREAM_DESC, primary data). LAT-691 and ENG-691 are left out, as in PHASE_819.
- The like-for-like run, which reproduces PHASE_819 (unchanged data).
- Line lengths.

## 9. Exposure
- **Known before this phase** (`phases/PHASE_819_LM_PROBE_RETESTS/results/run819.json`). The unchanged corpora and the
  reference reproduce these exactly; they are not new information.

  | Corpus | D_rot [95%] | Bootstrap sd |
  |---|---|---|
  | VOY-ALL | +0.303 [+0.195, +0.382] | 0.047 |
  | VOY-ALL__B | +0.344 [+0.212, +0.402] | 0.050 |
  | LAT-691 | −0.049 [−0.181, +0.092] | 0.071 |
  | ENG-691 | −0.043 [−0.161, +0.083] | 0.062 |
  | LAT-EBEN | +0.006 [−0.127, +0.125] | 0.063 |
  | LAT-PICC | +0.021 [−0.087, +0.142] | 0.059 |
  | ITA-DANTE | +0.062 [−0.110, +0.230] | 0.086 |
  | GER-BR1500 (PHASE_810 build = the reference) | +0.259 [+0.112, +0.405] | 0.075 |

  - **Pair intervals:** the five not involving GER-BR1500 are known, and so is PHASE_819's Voynich − GER-BR1500 pair,
    +0.044 [−0.140, +0.214].
  - **Raw U does not hold.**
  - **Stream-context GER-BR1500:** +0.096 [−0.051, +0.251].
  - **Like-for-like:** not reproduced against Latin.
- **Computed by this phase before the lock:**
  - the scan, the builds and the repair record (§2; counts and identity, no bits);
  - **smokes** (letter-shuffled quarter corpora, R 2, CPU):
    - `cal820` smoke: G1 PASS (the in-place check included); G2 covered 0; G3 matched `entropy810.run`; 7 s;
    - `run820` smoke: every path ran, including the reference, the attribution (smoke Δ −0.012 [−0.027, +0.005]) and
      the re-drawn descriptive; 104 s. Its values rest on 6–7 test units and are not informative (D15).
- **New information from the run:**
  - the in-place GER-BR1500's D_rot;
  - the Voynich − GER-BR1500 (in place) pair;
  - Δ_frag;
  - the re-drawn GER-BR1500's D_rot (descriptive);
  - hence the call.

## 10. Procedure
1. Design audit (lean-expert) of this draft and the scripts.
2. Calibration (`cal820.py`): G1, G2, G3.
3. Smoke (`PHASE820_SMOKE=1 run820.py`). Any non-empty value selects it, harmlessly, because it writes separate files.
4. Lock: `run820.py --write-checksums`, commit, tag `phase820-lock`. The checksums cover:
   - this phase's scripts, this file, `cal820.json`, `build820_report.json` and `inplace_repair820.json`;
   - the corpora in `data/`, `data_ref/` and `data_redrawn/` (GER-BR1500 and `build_report.json`);
   - PHASE_810's GER-BR1500 and `build_report.json`;
   - `pos819.py` (and its match to the phase819-lock checksum), PHASE_819's `input_checksums819.json` and
     `run819.json`;
   - PHASE_810's `entropy810.py` / `.json`, `build_corpora810.py`, `diag810_p691.py` and `posthoc810_checks.py` /
     `.json`;
   - the four raw NL sources and PHASE_691's nine corpus files;
   - the environment line.
5. One run (`run820.py`). Raw results are committed, then a lean results check, then the write-up.

**Runtime and memory** (CPU, Idle priority; PHASE_819's measured cost is about 8.7 s per fit, and its arm A took
1,760 s):
- **`cal820.py`.** About 2 minutes: G2 is 11 fits; G3 about 20 s.
- **`run820.py`.** About 33 minutes: PHASE_819's arm A workload, plus 22 fits for the reference and the re-drawn
  GER-BR1500.
- **Peak memory.** About 3.2 GB RSS (PHASE_819's arm A peak: 3.15 GB).
- **Smokes.** 7 s and 104 s.

**Interruptions.** `run820.py` writes `run820.partial.json` after every corpus, and `run820.json` atomically after the
call and at the end. A cut-off run is renamed `run820_cutoff*` and repeated once with the same inputs; both records are
committed, and the renaming is logged.

## 11. Design questions: v1's, resolved, and what remains
1. **The repair was confounded with a re-draw. RESOLVED.** The primary is the in-place repair; the re-drawn build is a
   descriptive.
2. **Dashes are excluded from the rejoin class. CONFIRMED.**
3. **LAT-EBEN does not change. RESOLVED.** Its reading is a reproduction check. G2 no longer includes it.
4. **The reproduction check makes the call DESCRIPTIVE on a failure above 1e-9. CONFIRMED.** It now also covers the
   reference.
5. **Inherited scope. RECORDED.**
   - PHASE_810's own GER-BR1500 figures (C2015's demotion record) used the faulty build. With 23 of 5,809 lines
     affected, the fault's effect on them is presumably small, but they are not redone here.
   - PHASE_691's builder rejoins no hyphens and its sources are not recorded, so LAT-691 and ENG-691 are used as built:
     they are C2016's own corpora.
6. **A second re-draw. NOT NEEDED.** The primary keeps the split.
7. **Remaining. The attribution interval does not cover rotation draws.**
   - The real terms are paired exactly. The rotated terms are separate refits, with offsets aligned except on the
     changed lines.
   - The interval covers unit sampling only, so it may be slightly narrow.
8. **Remaining. The repair is small, so this phase mostly re-confirms PHASE_819.** With 6 test lines changed, PARTIAL
   again is the expected outcome (§6), and a SURVIVES would be at the margin. That is stated in advance so that
   neither outcome is over-read.
