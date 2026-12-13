# PHASE_820 — Does Voynich's D_rot separate from GER-BR1500 once that corpus's detected line-end word breaks are repaired in place? (C2016, corrected re-test)

**Status:** PRE-REGISTRATION v3 (2026-12-13), not locked. It answers the lean-expert design audit of v2
(`results/audit/lean_design_audit_v1.md`, D1–D10, verdict REVISE); dispositions are at the end.
- **v3.** The primary repairs every detected line-end word break in place on PHASE_810's exact lines, under a
  pre-registered rule: the `=`-marked breaks, plus the audit's lexical join rule for unmarked breaks.
  - The rule is applied symmetrically to every raw-text NL corpus.
  - v2's marked-only repair (23 lines) and v1's re-drawn rebuild are descriptives.
- **Blindness.** No D_rot, U or per-position bit has been computed by this phase on any real corpus: repaired,
  unrepaired, marked-only or re-drawn.
- **What has been computed** (text only):
  - the source scan, the lexical census and its recall;
  - a 50-flag manual precision sample;
  - the repairs and their records;
  - the Voynich flag count against its null;
  - zero-bit integrity checks;
  - smokes on letter-shuffled quarter corpora (§9).
- **Origin.** The PHASE_819 results check (E1) found that PHASE_810's builder misses GER-BR1500's `=` line-end
  hyphens. The PHASE_820 design audit (D1) then found that most of that source's line-end word breaks carry no mark at
  all.
- **PHASE_819's call stands as recorded (PARTIAL).** This phase is a new measurement.
- **Design.** Fixed by the user and the coordinator (v1–v3, 2026-12-13). Points still open are in §11.

## 1. Question and scope
- **Q.** GER-BR1500 is replaced by its in-place repaired version: every line, unit, split and seed is kept, and every
  detected line-end word break is joined. Every other corpus is unchanged. Under these conditions, does PHASE_819's
  locked arm A separate Voynich's D_rot from all six NL texts?
- **Attribution (descriptive).** Repaired minus unrepaired GER-BR1500's D_rot, with its refit component and the model
  selection record.
- **Scope.**
  - Arm A only; statistic, seeds, intervals and call are PHASE_819's (locked `pos819.py`).
  - C2016's raw-U and like-for-like layers are as PHASE_819 left them: raw U does not hold, because of LAT-691 and
    ITA-DANTE as well as GER-BR1500.
  - **Not tested:**
    - unrepaired residual breaks (§2.5);
    - the builder's line-merge convention (D5);
    - GER-BR1500's other build properties (D6, §11);
    - out-of-window breaks.

## 2. Data (`scripts/build_corpora820.py`, `repair820.py`, `precision820.py`)
1. **Mark scan** (unchanged from v2; after the build's page-marker removal):
   - **GER-BR1500:** `-` 448 line ends (all 448 continue the word); `=` 459 (458 continue in lowercase, the 459th is a
     Roman numeral outside the window).
   - **LAT-PICC:** `-` 4,407 (4,314 continue).
   - **ITA-DANTE:** `-` 2 (1 continues).
   - **LAT-EBEN:** `=` 2, both header separator lines.
   - **Dashes are punctuation and are never treated as hyphens:** LAT-EBEN 24 en dashes; LAT-PICC 158 em dashes;
     ITA-DANTE 2 em dashes.
   - **Not applicable:** LAT-691 and ENG-691 are pre-tokenized, with random line order.
2. **The repair rule (pre-registered).** It works on raw print lines: the source's non-empty lines after page-marker
   removal.
   - **Marked class.** A line ending in `=` directly after a letter, whose next non-empty line starts with a letter.
     PHASE_810's builder already joins the `-` and `¬` breaks.
   - **Lexical class.** The design audit's rule, copied exactly from its `chk_unmarked_raw.py` (`repair820.py`). Line i
     must end in a letter, with l = its last token and f = the first token of line i+1. The pair is flagged iff:
     - `len(f) ≥ 2`;
     - f never occurs inside a line (not at either edge) anywhere in the source;
     - l+f occurs inside lines at least twice.
   - **The move.** A flagged or marked pair moves f onto the end of l, in place on PHASE_810's built lines. No line is
     merged, dropped or re-filtered; every line keeps its unit and split. Chains pass the fragment on.
   - **Mapping.** PHASE_810's lines are verified equal to `raw_lines[run_start : run_start + n]`.
3. **Symmetric application, by corpus:**

   | Corpus | Unmarked letter-final line ends flagged (source) | Recall on its own marked breaks | Lines changed in the corpus |
   |---|---|---|---|
   | GER-BR1500 | 1,762 of 19,518 | 378 / 907 = 0.417 (`=` 195/459, `-` 183/448) | **765 of 5,809** (train 621, val 79, **test 65 of 540**, in 17 of 27 test units) |
   | LAT-EBEN | 1 of 13,227 (outside the window) | no marked breaks | 0 |
   | LAT-PICC | 0 of 13,431 | 1,480 / 4,384 = 0.338 | 0 |
   | ITA-DANTE | 0 of 5,096 | 0 / 1 | 0 |
   | VOY-ALL (target; not repaired) | descriptive: **0 of 4,675** consecutive within-folio pairs; null (line order permuted within folio, 1,000 draws) mean 0.20, sd 0.42 | — | — |
   | LAT-691, ENG-691 | not applicable (no source adjacency) | — | — |

   - **GER-BR1500's repairs touching the corpus:** 445 breaks (13 marked, 432 lexical).
     - The record has 0 unmapped breaks and 0 chains.
     - **0 lines emptied**, so nothing is excluded, and the reference is PHASE_810's file.
     - Letters go 170,523 → 170,552. The +29 comes from fragments moved in from lines outside the corpus.
4. **Precision.** 50 of the 1,762 GER-BR1500 lexical flags, drawn with seed 820500, were each judged against the raw
   source lines (`results/precision820_judgements.json`):
   - 49 are word breaks ("schedlich", "distillieren", "getruncken", "kriechen", "capitel", …);
   - 1 is a probable split compound ("milch | roum", joined form attested);
   - 0 are not breaks;
   - **precision 0.98 strict, 1.00 inclusive.**
5. **Residual estimate.** This assumes the rule's recall on marked breaks (0.417) transfers to unmarked ones.
   - Of the 432 lexical repairs in the window, an estimated 423 are true breaks, against about 1,015 true unmarked
     breaks in the window.
   - **About 592 unrepaired breaks remain.**
   - About 8.5% of changed lines are test lines, so roughly 50 residual test-line fragments.
6. **Folders and records.**
   - `data/` is the primary: PHASE_810's corpora, with GER-BR1500 repaired; the others are byte copies.
   - `data_ref/` holds the unrepaired GER-BR1500, PHASE_810's file.
   - `data_marked/` holds v2's marked-only repair (23 lines; descriptive).
   - `data_redrawn/` holds v1's re-drawn rebuild (descriptive; test split re-drawn, 27 of its 520 test lines shared;
     not attributable).
   - **Not committed (D9).** The corpus files are git-ignored. `results/data_manifest820.json` records their sha256,
     and `build_corpora820.py` regenerates them deterministically.
   - **Records:** `results/build820_report.json` (scan, census, recall, repair records, identity) and
     `results/inplace_repair820.json` (every changed line, before and after, and every move).
7. **Not PHASE_810's convention (D5).** PHASE_810's builder joins `-` breaks by deleting the newline, so it merges two
   print lines into one corpus line. The in-place repair keeps both lines, which is right for attribution at fixed lines
   but is not what the builder would have produced.

## 3. Statistic (PHASE_819's locked arm A; `common820.py`, `run820.py`)
- **Code and override.** `pos819.py` is imported unedited; its sha256 equals its phase819-lock checksum. The only
  override is its corpus directory, set to `data/`. Every quantity is PHASE_819's: D_rot (R 10, seeds 819500 and
  819100), the KMAX rule, the pair intervals, `call_a`, raw U and the descriptives.
- **Primary.** D_rot of the eight corpora in `data/`.
- **Reference.** D_rot of the unrepaired GER-BR1500 (`data_ref/`), with the same name, seeds and unit draws.
- **Reproduction check (run-time).** The seven unchanged corpora and the reference must reproduce PHASE_819's
  `run819.json` to 1e-9. If not, the call is DESCRIPTIVE.
- **Attribution (descriptive; D3).**
  - **Point value:** Δ = D_rot(repaired) − D_rot(reference), with Δ U_pool beside it.
  - **Paired-draw spread** (the same unit draws), reported as a spread and not as a test.
  - **Refit component.** A mirror of `d_rot`'s fits, using pos819's own functions and seeds, keeps per-unit bin sums.
    The mirror must reproduce both D_rot values to 1e-12.
    - The component is Δ restricted to the 10 test units with no changed test line, where the only difference is the
      refit and selection.
  - **Selection record.** (K, β, KMAX) for the real fit and the 10 rotations, reference against repaired.
  - **Rule.** A change in GER-BR1500's D_rot, or in the call, is attributed to fragment content only if no fit's (K, β,
    KMAX) differs **and** |refit component| ≤ |Δ| / 2. Otherwise every reading names model selection, or the refit, as
    a route beside fragment content.
- **Environment.** PHASE_819's interpreter (Python 3.11.4, numpy 1.26.3), checksummed. CPU only.

## 4. Call and consequence
- **The call** is `call_a` (PHASE_819 §3.6) on the primary.
  - The unchanged corpora reproduce PHASE_819: Voynich +0.303 [+0.195, +0.382], VOY-ALL__B +0.344, five pair intervals
    above 0, and the largest unchanged NL point ITA-DANTE's +0.062. So the call turns on the repaired GER-BR1500:
    - **SURVIVES** iff the Voynich − GER-BR1500 pair interval lies above 0;
    - **NOT REPRODUCED** iff its D_rot ≥ +0.303;
    - **PARTIAL** otherwise.
- **Consequence** (PHASE_819's pre-registered 3×2 table). Raw U does not hold.
  - **SURVIVES:** "C2016 Tier 2, restated to the D_rot measurement only; the U figure stays Tier 3".
  - **PARTIAL or NOT REPRODUCED:** C2016 stays Tier 3 as a whole.

## 5. Gates (`cal820.py`, before the lock; `run820.py` refuses unless every gate passed)
| Gate | Pass rule |
|---|---|
| **G1 corpora** (zero-bit) | In `data/`, VOY-ALL, VOY-ALL__B, LAT-691, ENG-691, LAT-EBEN, LAT-PICC and ITA-DANTE are sha256-identical to PHASE_810's `data/` and to PHASE_819's `input_checksums819.json`, and GER-BR1500 differs. The repaired GER-BR1500 has PHASE_810's line count (5,809), units and splits in order, and equals PHASE_810's lines with exactly the recorded moves applied (765 lines changed, 65 in test, none emptied). The marked-only descriptive is checked the same way (23 lines). `data_ref/` is PHASE_810's file. Under the locked rotation seeds (819500, r 0–9) and G2's rot0 seed, the reference and repaired offsets agree on every line whose word count is unchanged. The manifest matches. pos819.py matches its lock. The re-drawn pattern is `[\-¬=]\s*\n\s*` |
| **G2 rotation null** | PHASE_819's gate A2 code on the repaired GER-BR1500: \|D_rot(rot0)\| ≤ **2.69** × the paired unit-bootstrap sd (PHASE_819's own rule; D2) |
| **G3 fidelity** | PHASE_819's A1 code (totals only, KMAX 4) is exact on the seven unchanged corpora and the three R3 sets |
| **G4 quality** | The precision sample is complete: 50 rows, matching the seeded draw, every row judged. Recall per corpus, precision, the residual estimate and the Voynich descriptive are recorded. No threshold applies to the values |

**Pre-lock status of the zero-bit checks:**
- G1: replay exact; offsets aligned on 59,576 line-seed checks with 0 mismatches; manifest of 25 files.
- G4: complete.

No gate is re-run with a new seed after a failure.

## 6. Expected outcome (written before any run)
- **Size of the repair.** It changes 65 of the 540 test lines (in 17 of 27 test units) and 700 train and validation
  lines, so it reaches the D_rot estimate and the fit alike.
- **Direction: not predicted.**
  - Fragments sit at line edges in the real lines and move inward under rotation.
  - Frequent fragments ("getrun" + end of line, line start + "cken") may be cheap at the edges for this n-gram,
    because it learns them from training. Rare fragments are costly.
  - The refit can also change (K, β, KMAX).
- **Residual.** About 592 breaks remain unrepaired.
- **Expectation.** GER-BR1500's D_rot moves by more than v2's marked-only repair would, sign unknown.
  - **PARTIAL again** is the more likely outcome, roughly 70%: separation needs a fall of about 0.15.
  - **SURVIVES** roughly 25%; **NOT REPRODUCED** roughly 5%.
  - These odds are rough.

## 7. Pre-written readings (narrowed per D4)
- **Applied to all:**
  - the call is applied as registered; registry changes are made at bookkeeping with the user's word;
  - LAT-EBEN, LAT-PICC and GER-BR1500 are named as arbitrary-cut print-line texts;
  - a change in the call can come from the repaired fragments or from a change in model selection. The §3 rule decides
    which routes the reading names.
- **SURVIVES.**
  > "After repairing the detected line-end word breaks in GER-BR1500 (765 lines in place; about 592 estimated breaks
  > remain), Voynich's D_rot exceeds every NL text (pair with GER-BR1500 [CI])."

  - **Consequence:** C2016 Tier 2, restated to the D_rot measurement only; the U figure stays Tier 3.
  - **The note records:**
    - this phase, E1 and D1;
    - PHASE_819's PARTIAL on the unrepaired build;
    - GER-BR1500's remaining D_rot (a positive D_rot is not by itself Voynich-specific, PHASE_819 W2);
    - the attribution, with the routes the §3 rule names.
- **PARTIAL again.**
  > "The repair did not remove the gap: with GER-BR1500's detected breaks repaired in place, Voynich's D_rot is still
  > not separated from it (pair [CI]). Residual fragments (estimated 592) are not excluded as a cause."

  - **Consequence:** C2016 stays Tier 3 as a whole. The D_rot route back stays open.
- **NOT REPRODUCED.**
  > "After repairing the detected line-end word breaks, an arbitrary-cut print-line text's D_rot reaches Voynich's."

  - **Consequence:** C2016 stays Tier 3 as a whole; the D_rot route back is weakened. Residual fragments are named.
- **Attribution sentences.**
  - "The repair moved GER-BR1500's D_rot by Δ (refit component R; selection changed: yes or no)."
  - "The fragments were carrying part of it" only under the §3 rule (no selection change, and |R| ≤ |Δ|/2).
- **LAT-EBEN (reproduction check).** LAT-EBEN is byte-identical, so its D_rot must reproduce +0.006 exactly; any
  difference is a reproduction failure.
- **DESCRIPTIVE (reproduction failed):** no registry change; diagnose.
- **Not scored (fidelity failed):** no registry change.
- **Descriptives** (never in the call or a registry note):
  - the marked-only repair and its Δ;
  - the re-drawn rebuild, labelled "re-drawn, not attributable";
  - the Voynich flag count.
- **Never:**
  - "the build fault was not the cause";
  - "GER-BR1500's gap is its print lines";
  - "Voynich lines are uniquely structured".

## 8. Locked descriptives (same run; no call)
- **Every primary corpus:** U_pool, the rotated term, the bins, D_masked, D_rot(w20), k / β / KMAX.
- **The attribution** (§3), including the mirror's values.
- **The marked-only and re-drawn GER-BR1500:** D_rot and pair with Voynich, with the marked-only Δ and selection.
- **Stream-context D_rot** on primary data, the like-for-like run, and line lengths.

## 9. Exposure
- **Known before this phase** (PHASE_819 `run819.json`).
  - **D_rot [95%] by corpus:**
    - VOY-ALL +0.303 [+0.195, +0.382]; VOY-ALL__B +0.344 [+0.212, +0.402];
    - LAT-691 −0.049; ENG-691 −0.043; LAT-EBEN +0.006; LAT-PICC +0.021; ITA-DANTE +0.062;
    - GER-BR1500 (the reference) +0.259 [+0.112, +0.405], sd 0.075.
  - **Pairs:** Voynich − GER-BR1500 +0.044 [−0.140, +0.214]; the other five pairs lie above 0.
  - **Raw U does not hold.**
  - **GER-BR1500 stream:** +0.096.
- **PHASE_819's gate A2 on the unrepaired GER-BR1500 (D2):** D_rot(rot0) −0.1373, sd 0.0710, |z| 1.93. It passed
  under PHASE_819's z of 2.69, which G2 now uses.
- **Text counts known before the lock** (the audit and this phase):
  - the scan;
  - the lexical census (1,762 flags; recall 0.417);
  - in v2, all six changed test lines sat in blk0087 (D3);
  - D6's properties (WOODCUT, labels, numerals, brackets);
  - the precision judgements, the residual estimate and the Voynich count (§2).
- **Smokes** (letter-shuffled quarter corpora, R 2, CPU), re-run on the final scripts (D8):
  - `cal820` smoke: all four gates passed, 12 s.
  - `run820` smoke: every path ran, including the mirror (which reproduced `d_rot` exactly), the marked-only and
    re-drawn descriptives; 110 s. Its values rest on 6–7 test units and are not informative.
  - v2's smokes had run on an earlier `common820.py`, as D8 noted.
- **New from the run:**
  - the repaired GER-BR1500's D_rot;
  - its pair with Voynich, and hence the call;
  - the attribution;
  - the descriptives.

## 10. Procedure
1. Confirmation pass (lean-expert) on v3.
2. Calibration: `cal820.py` (G1–G4).
3. Smoke: `PHASE820_SMOKE=1 run820.py`.
4. Lock: `run820.py --write-checksums`, commit, tag `phase820-lock`. The checksums cover:
   - the scripts, this file, `cal820.json`, the build, repair and precision records, and the manifest;
   - every corpus file in `data*/` used;
   - PHASE_810's GER-BR1500 and build report;
   - pos819.py and its lock match, and PHASE_819's checksums and `run819.json`;
   - PHASE_810's scripts and JSON, the four raw sources and PHASE_691's nine files;
   - the environment.
5. One run, then raw results committed, then a lean results check, then the write-up.

**Runtime and memory** (CPU, Idle priority; about 8.7 s per fit, from PHASE_819):
- **`cal820.py`.** About 2–3 minutes: G2's 11 fits, plus about 25 s for G3 and G4.
- **`run820.py`.** About 35 minutes, roughly 212 fits:
  - 88 primary;
  - 11 reference, 22 mirror, 11 marked-only and 11 re-drawn;
  - 66 stream;
  - like-for-like and fidelity.
- **Peak memory.** About 3.2 GB.

**Interruptions.** The run writes `run820.partial.json` after every corpus, and `run820.json` atomically after the call
and at the end. A cut-off run is renamed and repeated once; both records are committed.

## 11. Open points
1. **Recall transfer.** The residual estimate assumes that the recall measured on marked breaks applies to unmarked
   ones.
2. **The rule's limits.** It misses breaks whose second piece also occurs as a word, and short fragments (len(f) < 2).
   The residual reading names them.
3. **Untested properties of GER-BR1500 (D6):**
   - 258 English "[WOODCUT: …]" descriptions, giving 110 corpus lines (10 in test);
   - 12.6% of test lines begin with a one-letter list label;
   - 28 test lines begin with "lot" after a numeral split;
   - LAT-PICC and LAT-EBEN have bracketed apparatus.
4. **Precision judged by the drafting model,** not blind. Every judgement and its context is recorded for review.

## Design audit of v2: disposition (`results/audit/lean_design_audit_v1.md`)
| Item | Severity | Disposition |
|---|---|---|
| D1 most breaks unmarked | BLOCKING | Adopted (b): the lexical rule copied exactly, applied to every raw-text NL corpus with counts, recall measured, precision sampled (50) and residual estimated; title, §1, §2, §6, §7 and G1 revised |
| D2 G2 knife edge | BLOCKING | Adopted: z 2.69 (PHASE_819's rule); −0.137 / \|z\| 1.93 disclosed (§9) |
| D3 attribution is not a sampling statement | SHOULD-FIX | Adopted: point Δ, paired-draw spread, refit component on unchanged units (mirror, checked), selection record, and the §3 rule |
| D4 counts and readings | SHOULD-FIX | Adopted: 540 test lines; readings narrowed as the coordinator specified; "never" list revised |
| D5 not the builder's convention | NOTE | Recorded (§2.7) |
| D6 other GER-BR1500 properties | NOTE | Recorded as untested (§11.3) |
| D7 repair correct; content invariant | NOTE | Adopted: the replay invariant in G1 |
| D8 smokes on old scripts; offset assertion | NOTE | Adopted: both smokes re-run on the final scripts; offset alignment in G1 |
| D9 corpora git-ignored | NOTE | Adopted: manifest plus deterministic rebuild (§2.6) |
| D10 call and lock sound | NOTE | No change |
