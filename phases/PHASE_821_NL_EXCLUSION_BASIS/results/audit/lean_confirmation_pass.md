# PHASE_821 pre-registration v2.2: lean-expert confirmation pass (2026-12-13)

**Verdict: FIX FIRST.** There are five BLOCKING items. Each is a few code lines or a wording change; none touches the
statistic, the panel or N. Once they are in, and the smokes have been re-run, a diff check is enough to freeze. The
SHOULD items also belong before the freeze, because after it every change is a declared deviation.

**Scope.** I read the following:
- PRE_REGISTRATION v2.2 and my design audit v1;
- CORPUS_SPEC;
- the build report (md, plus the metadata fields of the json);
- `g821.py`, `units821.py`, `cal821.py` and `run821.py`;
- the retention and unit code in `common821.py` and `report821.py`;
- the `core782` helpers;
- the synthetic smoke outputs.

I computed nothing on any NL text or on B. (My agent definition forbids reading files. I read only this phase's files
and code, and no interpretive documents, because the task cannot be done otherwise.)

**Design audit v1: all of D1–D20 landed, with these exceptions.**
- D2: the wording of (a) was changed in v2.1, and the change is declared.
- D4: PYTHONHASHSEED is not in effect (S1).
- D8: the split-boundary variant was not built (S5).
- D12: the punctuation-kept variant was not built (S5).
- D13: the ZL hash is not yet in the hash file (S2).
- D14: there is no damped re-solve (S6).
- D16: distinct pages per half are not logged (S4).

---

## BLOCKING

### B1. The C3 code check at p = 1.0 fails by construction on case-kept verse, and its failure stops the phase
- **The code.** `cal821.py` line 210 sets `p1_all = False` if any arm (init, fin or both) misses 80% at p = 1.0.
  `all_gates_pass` needs `p1_all`, and the guard in `run821` then refuses.
- **The reason.**
  - In F069 every line-initial letter is a capital (CORPUS_SPEC 2.1). Its line-initial forms are therefore already a
    one-to-one variant of each word that occurs only at the line start.
  - Planting w^I renames those types and adds no information. Frequencies and band assignments stay the same, so the
    planted e_init equals the unplanted one in distribution.
  - The rate of exceeding the unplanted 97.5th percentile will then be near 2.5%, not 80%.
  - Havelok is partly saturated in the same way (LAEME: capitals "mostly only at the beginnings of lines"), and so is
    Runtinger's line-initial "It̄".
- **What this is.** A ceiling, not a code fault. The synthetic smoke has no case, so it cannot show it.
- **Fix.**
  - `cal821.py` line 210 becomes `if arm_name == 'both' and rates['1.0'] < 0.8: p1_all = False`.
  - §6 C3 reads: "Code check: at p = 1.0 the both arm is detected in every text. Init and fin rates are reported. A
    single-edge arm may miss where the source already marks that edge (line-initial majuscules, line-end fillers)."
  - §6 also states what the code already does: a failed code check (C1, C2, or C3 on the both arm) stops the phase
    before B, and the text currently calls only C4 a gate.

### B2. Analysable tokens: the engine counts unreadable tokens, but §4.4 and the build do not
- **The build.** The build defines analysable tokens as the non-null tokens of retained lines (`report821`,
  CORPUS_SPEC 1.3), and N = 1,800 comes from that count.
- **The engine.** In `g821`, the window sizes in `draw_window`, the counter `tot` in `resample_half` and `n_tokens` all
  use `len(ln)`, which counts `None`.
  - So windows and halves stop short of N and N/2 analysable tokens by the share of null tokens.
  - B loses more than the NL texts, because its `?` tokens and `@nnn;` codes become `None`.
  - The effect is small, but it is systematic and B-specific, and it could move a z that sits on the threshold.
- **Fix.** Count `sum(t is not None for t in ln)` in all three places, then re-run the smokes. The alternative of
  amending §4.4 to "tokens, unreadable included" is possible, but the code fix is better.

### B3. B lines with an uncertain edge reading are kept; NL lines with one are dropped
- **The rule.** §3 drops a line whose first or last token is "unreadable or uncertain".
- **NL side.** The NL builders set `unreadable_edge` for uncertain edge tokens (`common821.make_line` and `_edge`).
- **B side.** `core782._clean_zl` resolves ZL's alternative readings `[a:b]` to the first reading and sets no flag.
  `units821` sets `unreadable_edge` only for `None`. So B keeps lines that the rule drops.
- **Fix: choose one before the freeze.**
  - (a) In `units821`, set `unreadable_edge` when the raw body's first or last token holds an alternative reading
    `[...:...]`. This matches the NL rule.
  - (b) Amend §3: "B: an alternative reading [a:b] is resolved to its first reading, as in PHASE_782, and is not
    treated as uncertain. Edge noise is checked by the ZL–H agreeing-edge variant." This costs nothing.

### B4. The "(fragile)" qualifier is computed wrongly
- **The rule.** Under §7, if any robustness setting changes the label, "(fragile)" is registered.
- **The code.** `run821` line 376 flags fragile only when the nine grid labels disagree among themselves. It never
  compares them with the decisive label.
- **Why that matters.** The grid runs at R = 200 with arm 200, so even its default cell (SD 1, X 0.6) is a different
  and noisier estimate. Two errors are then possible:
  - a miss, when the grid is unanimous but differs from the decisive label;
  - a false flag, from Monte Carlo noise alone.
- **Fix.**
  - Run the grid at R_MAIN with `arm=CAL.ARM['main']`. The default cell then reproduces the decisive summaries; assert
    that it does.
  - Set `desc['fragile'] = any(v['label']['overall'] != lab['overall'] for v in grid.values())`.
  - Write into §7: "R = 1,000, the decisive seeds."
  - If compute is a concern, keep R = 200 but compare every cell with the R = 200 default cell, and say so in §7.

### B5. §8 does not state the P5 composition, which bounds what an OUTSIDE adds beyond C2091
- **The facts.**
  - 14 of the 20 texts are phrase-repeating, including all 5 texts of class N.
  - The P5 < 8 texts are 6 verse texts in 3 languages: Italian 3, Latin 2, Middle Dutch 1. Rule (b) on that subset is
    therefore report-only (§1).
  - No text in the panel is non-phrase-repeating prose.
- **Why it matters.** §1 names "P5 < 8 and non-topical text" as the open part. As §8 is written, an OUTSIDE would
  restate C132 without saying any of this, so it would overstate the coverage of exactly the open part.
- **Fix.**
  - Add to the §8 OUTSIDE "states" list: "P5: [k] of [n] texts are phrase-repeating. The P5 < 8 texts are 6 verse
    texts in 3 languages; (b) was not required on them (§1); the panel holds no P5 < 8 prose."
  - In C132's restated scope, add: "for text with P5 < 8, the basis is verse only."

---

## Answers to the five questions

### 1. Does the code conform to the pre-registration?
- **§3.** It conforms: `g821.retain` is the same as `report821.retained`. Exception: B3.
- **§4.** It conforms, with the exceptions B2 and S4:
  - the identity vocabulary includes ties, and f* is the largest frequency that reaches X;
  - features are ordered by (frequency, first occurrence), so they are invariant under any one-to-one map;
  - features are rebuilt per replicate from both halves;
  - the null is permuted per line before resampling, and the real and null copies share the draws;
  - pages alternate between the halves;
  - 20-line pseudo-pages are applied per window;
  - the whole-text rule holds (see N3);
  - seeds are `SeedSequence([idx, rep, arm])`, with B at 0 and disjoint arms;
  - R = 1,000, and percentiles are linear.
- **§5.** It conforms:
  - (a) is the z-test with v_floor, the panel median of replicate variances per statistic, applied on the text side
    only, with a strict > 1.96;
  - (b) is the REML model with class as fixed effect and language as random effect, on the linear scale, with
    t(0.99, I − 2);
  - callability is 5 texts in 3 languages;
  - INSIDE is judged on G_edge only;
  - label precedence and BELOW are as written.
- **§6.** It conforms, except B1:
  - C1 and C2 are as written, and C2 is bit-identical;
  - C3 has three arms, R = 200, p80, p_B and the full-rule check;
  - C4 runs on the case-folded, fillers-dropped variant, comparing L with the three pure run-on text_ids.
- **§7.** It conforms, except B4 and S5.
- **The guard.** It is correct, and S2 and S3 would strengthen it.

### 2. Is the v2.1 difference test valid?
- **Valid.** Under H0 (μ_B ≤ μ_j for some j), P(min z > 1.96) ≤ P(z_j > 1.96) ≤ 2.5%. That is the intersection-union
  size, and no correction is needed. OUTSIDE adds further conjunctions on top of it.
- **What the level rests on.** It rests on replicate variance standing in for each estimate's sampling variance.
  - v_floor covers the small texts that are used whole, whose page bootstrap understates that variance.
  - B's variance includes window heterogeneity, which is conservative.
- **Implementation.** Correct.
- **As a change before the freeze.** Acceptable:
  - it was decided on synthetic plants only, before any NL or B statistic was computed;
  - it is declared, with its reason;
  - non-overlap is kept as a descriptive report.
- **Caveat.** It makes (a) easier to pass than non-overlap did. (b) still needs B's 2.5th percentile above the bound.

### 3. Are the build judgement calls defensible, and is the word-division rule applied consistently?
**(1) and (2) are consistent with each other under the documentation rule.**
- **cremma-medieval states that whole transcriptions use lexical spacing**, for members it does not identify. That
  places it with RASAM (spacing set by the transcribers) and Serrure ("vaak onduidelijk"), so it fails. Using the
  Bodmer data as evidence would break the rule.
- **VDS §17 is a local fallback** for occasional ambiguous spaces. It is the same kind of statement as the CATMuS
  guidelines' "when unclear … modernized conventions" and HSMS 3.221.
  - A strict reading that fails VDS would have to fail every CATMuS-guideline and HSMS text as well: 8 decisive texts.
  - So the "vds_strict_fail" sensitivity row is not a coherent alternative.
  - The adopted reading is the consistent one, and it is declared, with zero margin.
- **The line between VDS and Serrure** ("in several places" against "often") is one of degree. Write it into §2 (S8).
- **Other judgements.** The other eight are sound; see N7 on the HSMS prose lines.
- **An unlisted, load-bearing call.** Syriac passes only because its documentation is silent (S8).

### 4. Which panel facts must be declared at the freeze?
**Already declared in v2.2:** 20 texts in 10 languages; class L 15/8; class N 5/4; a gate with no margin; P5 < 8 at 6/3,
report-only.

**Still to declare:**
- **Class L** is all verse.
- **Class N:**
  - it sits at the callability minimum (5 texts);
  - it includes two unvowelled abjads with no case;
  - Kaufmann keeps its line-end fillers;
  - 2 of its 5 texts are out of period (Kaufmann and Syriac).
- **Prose.** Latin-script prose occurs only in German and Middle Low German. French and Latin are verse only.
- **Period.** 18 of 20 texts are flagged in period, with Erec and Havelok at the edge.
- **Small texts.** The five smallest texts (1,862–3,400 tokens) are all verse and have no window variance.
- **Coverage of §8.** §8 covers the verse share, Latin as verse only, Latin-script prose only in German and Middle Low
  German, and the period mix. It misses P5 (B5) and the class-N items (S10).

### 5. What else must change before the freeze tag?
B1–B5; then S1–S11; then re-run both smokes; then commit with the hashes.

---

## SHOULD
- **S1. PYTHONHASHSEED is not in effect.** `os.environ.setdefault` after the interpreter starts affects only child
  processes.
  - I found no dependence on hash order, and the fidelity check would catch one, but §4.2 claims the seed is fixed.
  - Fix: at the top of `cal821` and `run821`, `if sys.flags.hash_randomization: os.environ['PYTHONHASHSEED'] = '0';
    os.execv(sys.executable, [sys.executable] + sys.argv)`.
- **S2. Integrity checks.**
  - `cal821` (non-smoke) should refuse to run unless:
    - the tag `phase821-freeze` exists;
    - `cal821.json` does not exist yet;
    - every built JSON matches `build821_hashes.json`.
  - `run821` should also check that `ZL_official.txt` matches its hash, and that `cal821.json` and `scripts/` are
    unchanged since the lock tag (`git diff --quiet phase821-lock -- …`).
  - Add `ZL_official.txt` to the hash file; §2 requires it and it is missing. Do the same for `B_ZL.json`, or delete
    that file.
- **S3. A crash would block the descriptives.** The guard refuses once `run821.json` exists, so a crash during the
  descriptives would block them for good.
  - Write the decisive part to `run821_decisive.json` (guarded, run once).
  - Run the descriptives as a second invocation that reads that file and never recomputes B's decisive summary.
- **S4. Logging (§4.4).** Add to each replicate record the window (its first and last page) and the pages per half
  (`len(idx_a)`, `len(idx_b)`, and the distinct units drawn).
- **S5. §7 variants.**
  - Built lines carry `flags.split_end`, so "lines beside flagged split boundaries dropped" can be implemented for
    marked splits: drop the line with the flag and the next text line. `run821`'s note "no per-line split flags" is
    wrong. Lexical splits have no per-line flag; say so.
  - "Punctuation kept" needs a rebuild. Build it, or declare it dropped in §1 and §7.
- **S6. Newton.** §4.3 says a damped re-solve is done; `fit()` only logs non-convergence. Amend the text to "per-feature
  backtracking; non-convergence logged", or implement the re-solve.
- **S7. Descriptive labels that make an INSIDE readable.** These cannot change the call. Compute the §5 labels also:
  - (i) on the case-folded, fillers-dropped panel. F069's and Havelok's line-initial majuscules, and Kaufmann's
    fillers, are likely to set INSIDE_L and INSIDE_N.
  - (ii) under the alternate judgement readings: Penn 909 and Bodmer 168 admitted, or VDS removed.
- **S8. Write the operative word-division line into §2.**
  - It reads: "A stated local fallback for occasional ambiguous spaces passes (CATMuS, HSMS 3.221, VDS §17). A
    statement that a whole transcription is lexically or transcriber-segmented fails, as does a statement that word
    division is generally unclear. Silence passes."
  - Add an eleventh judgement call: **Syriac passes on silence.**
    - Its spaces come from a Kraken pre-transcription corrected by participants, in a connected script like RASAM's.
    - Without it, class N would have 4 texts and so could not be called, and C4's run-on group would have 2.
- **S9. Clean-up at the freeze.**
  - Mark as superseded: the 22-text table, the "Vanden Stock (15) … verified before the freeze" bullet, and
    "Decisive panel, v2: 22 texts".
  - §6 C4: "(5, 6, 22, and 15 if it is run-on)" becomes the three text_ids.
  - §9: "22 texts" becomes 20.
  - Update INDEX.md, which is stale: it still describes scoping v2 and the 23-text v1 panel, and says "decisive
    restricted to P5 < 8".
- **S10. Further additions to §8.**
  - The class-specific row should give the n and I of its class.
  - Add the class-N composition, the gate's zero margin and its dependence on judgement 2, and the documentation-based
    word-division criterion.
  - Under "OUTSIDE FOR CLASS c", name the other class with its label (INSIDE or UNRESOLVED), not just "open".
- **S11.** In §6, state that the feasibility re-check is a re-count only, since nothing can be removed.

## NOTE
- **N1. Unreadable tokens in the null.** The null permutes unreadable tokens along with the rest, so a `None` can land
  on an edge, where its event is unscored. The effect is tiny and works against texts with many null tokens (B).
  Permuting only the readable slots would avoid it; this is optional.
- **N2.** The ZL–H agreeing-edge variant aligns lines by index within a folio. Drift would drop too many lines. It is
  descriptive.
- **N3. Two definitions to state.**
  - BELOW is judged on G_edge.
  - "N + one page" means N plus the first page's tokens, as coded (a text is used whole when only start 0 is
    feasible).
- **N4.** The P5 threshold is scaled linearly for short texts (four thresholds fall below 1). That is crude, but it
  governs only a report-only subset.
- **N5. Period.** Erec (1285–1315) and Havelok (c. 1300–1325) are flagged in period. Class N has 3 of its 5 texts in
  period.
- **N6. Full-rule power in the smoke.** In the synthetic smoke (R = 60), the full-rule power check read UNRESOLVED in
  5 of 5 runs even at p = 0.4. The v2.1 rationale concerns (a) alone; (b) or the Ĝ conjunct may bind. Calibration will
  report this, and it removes nothing.
- **N7.** The HSMS L texts keep some prose lines (judgement 6). Report the line counts per text at the freeze.

---

## Diff check (f0b1938f)

**Verdict: one remaining blocker (D1, one line), then READY TO FREEZE.** I read `git diff 7b2d02fa f0b1938f` for this
phase: PRE_REGISTRATION, INDEX, `g821`, `units821`, `cal821`, `run821` and the hash file. I computed nothing on NL or B.

### BLOCKING items B1–B5
- **B1: fixed.** `cal821` gates on the both arm only, and §6 says a failed code check (C1, C2, or C3 on the both arm)
  stops the phase before B.
- **B2: fixed.** `n_read()` is used in `draw_window`, `resample_half`, `n_tokens` and the per-replicate token logs, and
  §4.4 defines analysable tokens as readable tokens everywhere.
- **B3: fixed, option (a).** `units821._alt_edge` flags an alternative reading `[a:b]` in the first or last
  '.'-delimited word, and sets `unreadable_edge`. §3 records this.
- **B4: implemented as the alternative I offered, but that alternative has a hole (D1 below).**
- **B5: fixed.** The P5 composition is in the §8 OUTSIDE row, and C132's restated scope now says "for text with
  P5 < 8, the basis is verse only".

### D1 (BLOCKING, my omission in the B4 alternative)
- **The hole.** `fragile` compares every cell only with the R = 200 default cell.
  - If the default cell itself differs from the decisive R = 1,000 label, the decisive label is registered without
    "(fragile)", although no robustness cell reproduces it. That is exactly the near-threshold case.
  - The mismatch is reported (`default_cell_matches_decisive`) but does not set the qualifier.
- **Fix.**
  - In `run821.descriptives`: `desc['fragile'] = any(v['label']['overall'] != lab['overall'] for v in grid.values())`.
    Comparing with the decisive label is equivalent to "default ≠ decisive, or any cell ≠ default".
  - In §7: "If any cell's label, the default cell's included, differs from the decisive label, the decisive label is
    registered with '(fragile)'."
  - R = 200 and the decisive seed arms can stay.

### SHOULD and NOTE items
All are applied or declared, except as listed below.

- **S1, PYTHONHASHSEED: applied with `os.execv`. SHOULD (operational).**
  - On Windows, `os.execv` starts a new process and the original exits at once with code 0. A caller (shell,
    coordinator, Idle-priority launcher) then sees "finished, success" while the run is still going; guard refusals
    and crashes show only in the child's output; and a priority change applied by PID hits the exited parent.
  - Safer: `if sys.flags.hash_randomization: sys.exit('run with PYTHONHASHSEED=0')`, and launch with the variable set.
    Alternatively, `subprocess.run([sys.executable] + sys.argv, env=...)` followed by `sys.exit(returncode)`.
- **S2, integrity guards: applied.** Hash keys resolve as `data/built/...`, and `B_ZL.json` is gone.
  - SHOULD: add `git diff --quiet phase821-freeze -- scripts PRE_REGISTRATION.md` to the guard in `cal821`. As it
    stands, no guard catches a change made between the freeze and the lock, because `run821` checks only against the
    lock tag.
- **S5: applied.** The split-boundary variant uses `split_end`, and punctuation-kept is declared dropped in §1.
  - SHOULD: §7's "NL variants" line still lists "punctuation kept"; strike it.
- **N7: declared in §7 under "Other reports", but nothing produces it.** `run821` has no HSMS prose count, and
  CORPUS_SPEC is unchanged. SHOULD: put the counts per text into CORPUS_SPEC at the freeze (counts only), or drop the
  item from §7.
- **S3, S6, S7, S9, S10, S11, N1, N3: applied as specified.** S7's alternates-admitted label picks up Penn 909 and
  Bodmer 168 (status `decisive`, not in `decisive_final`).
- **S8: applied in §2 of the pre-registration.** NOTE: CORPUS_SPEC §4 still lists ten judgement calls. Add the
  eleventh (Syriac) there for completeness.
- **S4: partly applied.** The window and the units available per half are logged; the distinct units actually drawn are
  not. NOTE only.
- **NOTE: the "143 lines" wording in §3 needs a clarification.** 143 B lines carry the flag. The retained set drops from
  1,301 to 1,235 lines (66 lines), because many flagged lines were already dropped for other reasons. Reword to "143
  lines flagged; 66 retained lines removed".
- **NOTE: an `_alt_edge` edge case.** An alternative reading whose brackets span a '.' word separator would not be
  detected at the edge. It is rare and conservative only in the sense of keeping a few lines.
- **NOTE: housekeeping.** The old `results/run821_smoke.json` (pre-split format) is stale; delete it or ignore it.
