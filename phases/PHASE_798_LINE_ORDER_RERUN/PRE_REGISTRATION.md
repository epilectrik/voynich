# PHASE_798 — Pre-registration: the registered scripts re-run with line order corrected

**Status:** v3, locked at `phase798-lock` (lean-expert design audit applied: 14 required edits; leg map, evaluator and
arm A/C runs added before the lock). Arm B runs after the lock.

## Question
PHASE_797 found that the scripts behind 28 live rows order line ids as text ('10' before '2'), which scrambles
adjacent-line pairs, first and last lines, line positions and paragraph splits. Does correcting the order change what
those rows register?

## Design: same code, same data, one change
- **Worktree per commit.** Each script runs in a detached git worktree at the last commit that changed it (every
  committed results file was committed at that commit), so library, parser, class maps and inputs are as registered.
  The transcript `data/transcriptions/interlinear_full_words.txt` is the same blob at every target commit; all 103
  line ids match `^\d+[A-Za-z]*$`; none has three digits.
- **Arm A (registered order):** the transcript as is. Must reproduce the registered values.
- **Arm C (string change, order unchanged):** every `line_number` prefixed with '0' ('1' → '01', '10' → '010', '9a'
  → '09a'). Text order is unchanged and `int()` gives the same values, but every id string differs, so C reproduces
  B's `'01' != '1'` effect and any dependence on string hashing.
- **Arm B (numeric order):** every `line_number` zero-padded to two digits ('1' → '01', '9a' → '09a'). Text order
  of the padded ids equals (number, letter) order, so each script's own sort gives true line order.
- Checks (`run798.py --check`): in B and C only `line_number` changes; in all 227 folios B's text order equals
  (number, letter) order and C's equals the original text order. The unpadded text order is wrong in 186 folios.
- **Determinism.** A `sitecustomize.py` seeds `random` and the legacy `numpy.random` state to 0, and
  `PYTHONHASHSEED=0`. Every target seeds its own generator (42, 99 or 123) or draws none; none uses
  `default_rng()`. The arms do not draw the same numbers for the same units: when line order, paragraphs or pairs
  change, the seed is consumed in a different order and over a different number of units, so permutation p values
  differ by Monte Carlo error as well as by order (rule 3).
- **Opened-file log.** The same `sitecustomize` logs every file opened. An arm is valid only if the log exists, the
  transcript opened is the worktree's own copy, and no file under `C:/git/voynich` (an old copy of the repository that
  still exists) or the main repository is opened. Non-transcript inputs are listed per script and classed as (a) a
  token- or type-level map, (b) an upstream product held fixed in both arms (verdicts are conditional on these), or
  (c) a target's own product, which must be chained.
- **Chain for C1400.** C1400's two scripts read P510's `paragraph_program_typing.json`, built under text order, and
  attach labels by `(folio, par_idx)`. C1400 therefore runs as a chain (P510 → Phase 512 script) within each arm, in
  the same worktree with no reset between. Arm A must reproduce the committed `paragraph_labels` exactly (every
  `folio`, `par_idx`, `cluster`); otherwise C1400 is NOT REPRODUCED. If arm B's P510 `best_k` differs from arm A's,
  every C1400 leg whose statistic depends on zone identity is NOT EVALUABLE; legs that use zones only as a
  categorical target (accuracy, chi-square) or as a filter are evaluable.
- **Minimal patches, recorded.** Three scripts hard-code `C:/git/voynich`; in the worktree that string is replaced by
  the worktree path in every arm. No other edit.
- **Library literal, declared.** `scripts/voynich.py` (fb4dd2ae and later) sets `is_header=(line_id == '1')` in
  `BFolioDecoder.analyze_line`. C1387's script reaches it but consumes only `suffix_mode` and `section`; arm C
  verifies this. Because the script swallows decoder exceptions, the number of lines with a suffix mode must be equal
  in A, B and C.
- **Working directory.** Arm A tries the repository root, then the script's folder; arms B and C use the cwd under
  which arm A succeeded, with no fallback.
- **Output capture.** After the worktree is prepared and two seconds have passed, every file written (by mtime) is
  copied out; identity with the committed version is recorded. An arm counts as RUN only if rc = 0 and every output
  file named for the script in the leg map was written during that attempt; otherwise NOT RUN.

## Leg map (locked with this document: `results/leg_map798.json`)
Each (row, leg) entry gives the script and commit; an output locator (JSON path or stdout regex); the registered
value quoted verbatim with its source (INDEX row or claim file); its precision; the decision criterion and its source
(a script verdict field, else a criterion stated in the row, else none); the kind (deterministic, or Monte Carlo with
N); whether PHASE_797 found the leg order-dependent or order-free; and the rule combining legs into the row verdict.
Invariant fields (tokens loaded, distinct (folio, line) keys, folios; for builders that split sorted lines at
`par_initial` or gallows-initial lines, the total paragraph count before any length filter, which is invariant
because every folio's first line is the same in both orders; for the suffix-mode scripts, paragraphs and body-line
count) are marked where a script outputs them and must be identical in A, B and C, or arm B is NOT EVALUABLE for that
script. The leg map is built from the registered rows and arm A's outputs before the lock.

## Arm C comparison (before the lock)
Every leaf of every JSON output and every stdout line, excluding lines matching the timing regex
`(seconds|elapsed|built in|\d+\.\d+s\b)`, is compared between A and C. A field that differs is NOT EVALUABLE in arm
B; a leg whose decision field differs is NOT EVALUABLE. The list of non-evaluable fields is fixed at the lock, before
arm B runs.

## Targets (28 rows, 21 scripts)
| Rows | Script | Commit |
|---|---|---|
| C963 | LINE_CONTROL_BLOCK_GRAMMAR/08_paragraph_line_progression.py; PARAGRAPH_STATE_COLLAPSE/01_vocabulary_entropy_collapse.py, 03_suffix_entropy_collapse.py | 58a13b4c; 2600640b |
| C1393 | GLOSS_PREDICTION_TESTS/terminal_head_carryover.py | 0b87a4ed |
| C1396 | PREP_PREFIX_PROFILING/prep_prefix_profiling.py | 8d6fff2c |
| C1375 | HEBREW_CIPHER_CROSS_VALIDATION/hebrew_cipher_cross_validation.py | e7675910 |
| C1031 | FL_CROSS_LINE_CONTINUITY/fl_cross_line.py | 47b1a719 |
| C1206 | I_ATOM_CHARACTERIZATION/i_atom_test.py | 7632de67 |
| C1342–C1346 | SUFFIX_MODE_CONTEXT/suffix_mode_context.py | 21d488dc |
| C1338–C1341 | SUFFIX_MODE_ASSIGNMENT/suffix_mode_assignment.py | 21d488dc |
| C1402, C1403 | STATE_C_CONVERGENCE_REVISIT/state_c_revisit.py | 11a2a3e0 |
| C1212 | CROSS_TOKEN_CHAINING/chaining_test.py | 4ee639d5 |
| C1120, C1121 | LIFECYCLE_DOMAIN_TEST/lifecycle_domain_test.py | fe940d58 |
| C1398 | PARAGRAPH_PROGRAM_TYPING/paragraph_program_typing.py | 402c5df9 |
| C1200 | ATOM_EXTENSIBILITY/order_carryover_test.py | 6c7f043b |
| C690, C691 | A_RECORD_B_FILTERING/instance_trace_analysis.py | d51d6942 |
| C1400 | PARAGRAPH_STATE_DEPENDENT_ORDERING/state_dependent_ordering.py, thermal_disambiguation.py (each chained after P510) | 639a025f |
| C894 | BRUNSCHWIG_CLOSED_LOOP_DIMENSIONS/c894_reverification.py | 76eaf155 |
| C833 | A_RECORD_B_ROUTING_TOPOLOGY/t13_ri_position.py | d51d6942 |
| C1387 | R_ATOM_SEMANTIC_DEEP_DIVE/p_r10_cycling_correlation.py | 0b87a4ed |

`paragraph_type_spatial_analysis.py` (C894) is dropped: it computes no registered C894 statistic and does not run
from its phase folder. Rows whose registered legs are not all covered get no row-level ORDER-ROBUST: C963 (scripts 02
and 04–07 not run), C833 (its headline 1.85× comes from t15). C1212's registered z = 20.3 must be located in an
output, or that leg is SOURCE MISMATCH.

## Decision rules (fixed at the lock)
1. **Replication (arm A), per leg, against the registered value in the leg map.** REPRODUCED: equal after rounding to
   the decimals the row shows, or differing by at most one unit in the last shown digit (reported as such); counts
   exact; stated inequalities ('p < 0.001') satisfied. NOT REPRODUCED: otherwise; arm B is reported and no order
   verdict is given. SOURCE MISMATCH: arm A reproduces the script's committed output, but the registered value is not
   that output; no order verdict. A byte-identical committed file establishes only the file's values, not the row's.
2. **Order verdict, per leg:** ORDER-ROBUST, ORDER-SENSITIVE, SEED-UNCERTAIN, DESCRIPTIVE ONLY, NOT EVALUABLE, NOT
   REPRODUCED, NOT RUN.
   - ORDER-SENSITIVE: the leg's decision, under the leg-map criterion, differs between A and B; or, for a leg the row
     registers as a nonzero effect, the B effect has the opposite sign. Sign is not a criterion for legs registered as
     null.
   - ORDER-ROBUST: same decision and, for nonzero effects, same sign.
   - DESCRIPTIVE ONLY: the leg has no decision criterion; A and B values are reported.
   - If B returns an insufficiency label (INSUFFICIENT_DATA, NO_DATA) or crashes: NOT EVALUABLE or NOT RUN.
3. **SEED-UNCERTAIN:** the decision comes from a Monte Carlo p value with N draws, it flips, and the A or B p lies
   within 2·√(α(1−α)/N) of α.
4. **Row:** ORDER-SENSITIVE if any evaluable leg is. ORDER-ROBUST only if every registered leg is covered, reproduced,
   evaluable and robust. Otherwise PARTIAL, naming the legs. No criterion may be introduced after the lock.

## What this does and does not settle
- It isolates the line-order fault. B values are the old scripts' own statistics under numeric order, semantic faults
  included (for example C1375's built-in result, C1340/C1341 labels built from the compared suffixes, C1346's
  operator-precedence bug, pseudo-replicated chi-square). They are not replacement values and are not registered.
- An ORDER-SENSITIVE leg means the registered verdict depended on scrambled units; it is not a new finding in either
  direction, and a positive B value needs its own locked test with a proper null. An ORDER-ROBUST row is not thereby
  validated. Each verdict is printed beside the row's PHASE_797 S-codes.
- Verdicts are conditional on upstream inputs held fixed (class b above).
- No corpus-level tally ("k of 28 rows survive").
- PHASE_797's read-only numeric-order reconstructions used today's library; differences from arm B are descriptive
  only. **Partly unblinded:** PHASE_797 already computed numeric-order values for C1206, C894, C1387, C833 and
  C1342–C1346 with today's library.
- Registry changes follow only on the user's word ("include bookkeeping").

## Limits
- The scripts' own statistics and thresholds are kept as they were; nothing here judges them.
- Arm B is (number, letter-suffix) order, not file order. They differ for B text only on f66r (file order puts lines
  9, 23, 27 last) and for A text on f88v, f89r1, f101v2.
- Parser and library are those of each script's commit; values may differ from today's parser.

## v3: before the lock (arms A and C run; arm B not run)
**Arms A and C.** All 21 targets ran (rc 0) in both arms; every arm passes the open-file gate (the gate first
compared unexpanded 8.3 short paths and was fixed to compare `os.path.realpath` on both sides; recomputed from the
logged opens with `run798.py --regate`, no rerun). The C1400 chain reproduces the committed P510 `paragraph_labels`
exactly (264 labels) in both chained runs, best_k 4.

**Arm C against A** (`results/armC_diff798.json`): identical except `/meta/runtime_s` (a timing field) and C690/C691's
printed record ids ('f32v:11' → 'f32v:011'), which are labels, not values. No computed value changes: padding has no
side effect on any output. In particular the library's `is_header=(line_id == '1')` (false for every line in C)
changes nothing in C1387's outputs.

**Leg map** (`results/leg_map798.json`; 424 entries over 28 rows, built from the registered rows and arms A and C by
five reviewers who did not run or compute anything in numeric order; brief `results/legmap/BRIEF.md`).
- Replication in arm A: every covered leg is REPRODUCED or REPRODUCED_LAST_DIGIT except: NOT_REPRODUCED C1375 T2 z
  (registered −15.5 from an earlier commit's run; arm A −14.915; the field depends on set iteration under string
  hashing, decision unchanged), C1387 n (registered 77, arm A 66; rho and p reproduce) and C1387's "holds within
  section" reading; SOURCE_MISMATCH: C1212 MEDIAL→MEDIAL "lowest z" (rank 8 of 9), C1393 "resets at line boundary"
  (the script's own reset test prints NOT CONSISTENT), C1375's "3/7" tally (the e7675910 script gives 4/8), C1200's
  reset verdict (the script says STRONGER_WITHIN), C894's pre-reverification INDEX values, C833's t13 counts (claim
  1.71×, committed output 2.04×). These legs get no order verdict.
- Coverage: rows with legs produced by scripts outside the targets are partial and cannot be ORDER-ROBUST: C963,
  C1031, C1206, C1339, C1341, C1342, C1346, C1375, C1387, C1393, C1396, C691, C833, C894.
- C1212's z = 20.3 is located (`/T5b_shuffle_control/terminal_x_initial/z` = 20.27).
- Knife edges noted before B: C1341 accuracy 0.7997 against the script's 0.80 PASS cut (verdict MIXED); C1375's T2
  ratio 0.7963 against 0.80.
- C1120 script note: `'LIFECYCLE_SIGNAL'` is a substring of `REVERSE_LIFECYCLE_SIGNAL` (line 846), so a significant
  negative T1 would count as lifecycle support; the script's own logic is applied as written.

**Evaluator** (`scripts/eval798.py`; locked). It applies rules 1–4 leg by leg. Coded criteria for the 17
row-criterion legs are in `ROW_RULES` (each from the leg map's quoted source). Script-verdict legs compare the
verdict value in A and B. Guards:
- **C1398 zones:** arm-B zones are matched to arm-A zones by the permutation maximising the summed Pearson r of the
  k centroids, each feature standardised across the 2k centroids of both arms; a different best_k, or a matched pair
  with r < 0.5, makes that zone's legs NOT EVALUABLE; a signature leg asks whether the named feature is in the matched
  zone's enriched list.
- **C1400:** legs that depend on zone identity (T4, T7, T8 and the 0/8 composite) are NOT EVALUABLE if P510's best_k
  differs between arms.
- **C690/C691:** if the 8 selected A records differ between arms (line-id padding stripped), the per-record pairing
  legs are NOT EVALUABLE (the records are picked through a text sort of (folio, line)).
- **Invariants:** any difference among A, B and C makes every leg of that script NOT EVALUABLE. C1387's
  lines-with-a-mode invariant has no printed value and is recorded as unchecked (arm C covers the literal).
- **Row labels:** as rule 4; a row whose evaluable legs are all descriptive is DESCRIPTIVE ONLY, not ORDER-ROBUST.
- **Self-test:** with arm C standing in for B (C equals A), every evaluable leg is ORDER-ROBUST or DESCRIPTIVE ONLY and
  no invariant fails (`results/eval798_selftest.json`).

**Not separately audited:** the leg map's choices (which values are legs, which criterion) were made by the
reviewers from the registered text, blind to arm B, and are fixed here; no second audit of the map was run.

## Revision record
- v1 (draft): two arms; padding-invariance check by judgement.
- v2: lean-expert design audit, 14 required edits applied: C1400 chain (1); arm C replaces the judgement check (2);
  opened-file log and validity gate (3); output capture after prepare (4); fixed cwd for B and C (5); leg map (6);
  replication rule per leg with SOURCE MISMATCH (7); order labels and row rule (8); determinism text corrected (9);
  library literal declared (10); invariants (11); numeric vs file order (12); what B values are and are not (13);
  target count 21 and coverage notes (14).
- v3: arms A and C run; open-file gate path comparison fixed; leg map (424 entries) and evaluator added and self-tested
  with arm C; C1398 zone matching, C690/C691 record guard and the DESCRIPTIVE ONLY row label specified; locked.

## Machinery check
- v1 dry run, arm A only: `fl_cross_line.py` (C1031) at 47b1a719 rewrote its committed results byte for byte (29 s).

## Files
- `scripts/run798.py` (worktrees, transforms, arms, chain, open-file log, capture), `results/check798.json`,
  `results/runs/<script>__<commit>/arm{A,B,C}/` with stdout, stderr and openlog per arm, `results/runs/run798_log.json`,
  `results/leg_map798.json`, `results/armC_diff798.json`.
