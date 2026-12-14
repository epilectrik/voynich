# PHASE_822 pre-registration v2.1: lean-expert confirmation pass (2026-12-13)

**Verdict: FIX FIRST.** Two BLOCKING items, both small, and no redesign:
- B1 is a code trap on the decisive path: a crash, or a failed fidelity check, before B is loaded blocks the run for
  good.
- B2 is an internal contradiction between §9 and §§1–2.

The SHOULD items are cheap, and each would be a declared deviation after the freeze. The statistic, the null, the
rules, the labels, the size and selection logic, the guards and the A1–A7 amendments are otherwise sound and match the
text (list at the end).

**Scope.** I read the following:
- PRE_REGISTRATION v2.1, INDEX, CORPUS_SPEC_S (grep), `build822_report.md` and the metadata fields of
  `build822_report.json` and `build821_report.json`;
- `g822.py`, `cal822.py`, `run822.py` and `freeze822.py` in full;
- PHASE_821: `units821.build_b`; `g821.py`, compared by AST with g822's shared functions; `run821.py` imports and the
  descriptive helpers; PRE_REGISTRATION §3;
- the smoke outputs and my v1 design audit.

My agent definition forbids file reading. I read only these phase files and no interpretive documents, because a code
audit cannot be done otherwise.

Nothing was computed on any NL text or on B. Synthetic checks only (PYTHONHASHSEED=0, at most 4 workers), all in the
scratchpad; no repository file other than this report was written:
- (a) AGH with 20, 40, 100 and 200 nodes at ŝ on case-kept synthetic texts;
- (b) the smoke host power with and without the P5 subset rule;
- (c) `run822.py --smoke --desc`, re-run from the final code on a scratch copy.

---

## BLOCKING

### B1. run822: a crash or a fidelity failure before B is loaded blocks the decisive run permanently
- **Where:**
  - `run822.py:63`: `DECISIVE_OUT` includes `run822_log.txt`;
  - `:85`: `guard()` → `exposure_guard(DECISIVE_OUT)` refuses if any of them exists;
  - `:161`: the log is opened with `'w'` right after the guard;
  - `:176`: the NL fidelity recompute follows (about 42,000 replicates, 20–30 min, §10);
  - `:192–194`: a fidelity failure writes `run822_decisive.json` and exits.
- **The defect.** Any crash, kill, sleep or out-of-memory during the fidelity step leaves `run822_log.txt`, and every
  later run is refused. So does a fidelity failure, since it writes `run822_decisive.json` before B is loaded.
  - B is never touched in either case, so a re-run would expose nothing.
  - There is no restart path in run822, and §8 declares none.
  - This is the one place where the phase can stop for good for a non-substantive reason.
  - The fidelity check also requires bit-exact reproduction (`< 1e-12`) with no record of the numpy, scipy and Python
    versions. An environment change between calibration and run would fail it, and under the current code that
    failure is final.
- **Fix.**
  1. The exposure check of the decisive invocation guards only the B-touching outputs:
     `('run822_decisive.json', 'run822_B_reps.jsonl')`.
  2. Open `run822_log.txt` with `'a'` and write a "(re)start" line.
  3. On a fidelity failure, write `run822_fidelity_failure.json` (not the decisive file) and exit.
  4. In `cal822.json` record `sys.version`, `numpy.__version__` and `scipy.__version__`. run822 asserts them before
     the fidelity step, and refuses with a message naming the versions to restore.
  5. Declare in §8: "A crash or a fidelity failure before B is loaded may be re-run (B is not loaded). Once
     `run822_B_reps.jsonl` exists, there is no re-run."

### B2. §9 contradicts §1 and §2 for labels the code can output
`g822.overall_label` (`g822.py:592–609`) can return the following, and §9 (lines 216–241) does not handle them
consistently:
- **"OUTSIDE FOR CLASS N"** (N alone, or N with no other class). §9 would write a Tier-2 row and record in C132's
  annotation a "scoped re-establishment for the classes called". But §1 says N "covers nothing in the open part beyond
  C2091".
- **"OUTSIDE FOR CLASS c; INSIDE S".** §9 says the annotation names "any INSIDE class". §2 says "INSIDE_S is reported,
  never registered".
- **Overall "INSIDE" where S is the only INSIDE class.** §9 records "a measurement row records the placement" without
  qualification, which registers an INSIDE_S.

**Fix (text only; optionally mirror it in `overall_label`'s display string):**
- **(a) N.** An N-only OUTSIDE gives a measurement row and no change to C132's annotation. When N is called with L or
  S, the annotation's coverage is that of L or S (§1).
- **(b) INSIDE_S** appears in the row as "S: INSIDE (reported only; uninterpretable, rejoin artefact §2)". It is never
  named in C132's annotation.
- **(c) INSIDE carried only by S** is treated as UNRESOLVED for every registry purpose. The row reports the raw S
  label.
- Add to §9: "an OUTSIDE FOR CLASS c is compatible with B being an NL text of a class not named". A1's per-class logic
  depends on this scoping (see Notes).

---

## SHOULD

### S1. The model-based size check cannot fail by construction, and its draws are under-dispersed
- **The draws.** `g822.py:647–648` draws new texts from N(μ̂_c, τ̂² + σ̂²). But the REML puts each text's replicate
  variance s²_ij into the median's error term (`V = τ²ZZ' + diag(σ² + s²)`). So σ̂² is net of s², and on the smoke it
  is about 3e-19 in the P5 model, with τ̂² about 5e-19 in the main model. The draws are then narrower than the observed
  medians, and the reported cross and union shares are understated (the smoke gives 0.0 everywhere).
- **The check is vacuous.** Even with the REML's own predictive for an observed median, N(μ̂, τ̂² + σ̂² + v):
  - P(x − 1.96√v > μ̂ + t√(A + c)) ≤ P(Z > 1.645) = 0.05 for every rule, because t ≥ 1.645 for any df and
    1.96√v + t√A ≥ 1.645√(A + v);
  - with the draws as coded, it is ≤ P(Z > t).
  - So the "≤ 0.05" gate can never bind. The only empirical size control is the leave-one-out (LOO) check, and for
    class N that is 0 of 5 held-out texts.
- **Fix.**
  - Draw from N(μ̂_c, τ̂² + σ̂² + v), so that the reported shares are honest.
  - Declare in §6 that the model-based check is a consistency check that cannot exceed 0.05 under the fitted normal
    model, not evidence of size.
  - State that size for each class rests on the LOO (n = 15, 5 and 11 trials).

### S2. The P5 subset rule binds the label but enters neither power nor selection
- **The defect.**
  - Selection (`cal822.py:489–516`) picks the most stringent rule with main-panel power ≥ 0.80.
  - The P5 subset model has I = 5 languages and K = 2 classes, so df = 3: t99 = 4.54 and t95 = 2.35, against
    df ≈ 7 (3.00 and 1.89) on the main panel.
  - So the selection can choose R1 for L or S when R1's subset version has little power, while R2′ or R3′ (also
    size-controlled) would pass both conjuncts. The label would then be UNRESOLVED for a design reason.
  - §9 would also state a "measured power" that excludes the binding conjunct.
  - A5 declares the rule conservative. That is true for size, but it defeats the purpose of D1/D2's power selection.
  - On the smoke, the effect is nil: hosts planted at p ≥ 0.4 lie far above the bound, and the subset falls below
    10 texts once a host is removed. That is no evidence for the real panel, where it stays at 12 texts in 5
    languages.
- **Fix (no new replicates; evaluation only).**
  - For every host and level, compute full-label power: the main rule and the subset rule, with the host removed from
    the subset if it belongs to it.
  - Report it. Preferably also select on it for L and S. If you keep main-panel selection, have §9 state the
    full-label power.

### S3. The S sensitivity panel likely holds a text below N, and the treatment is undeclared
- **The estimate.** From `build822_report.json`, `ren_nd_apok_tf` has 2,499 analysable tokens, 305 retained lines and
  59 retained lines ending in a rejoined split.
  - Dropping those lines and the line after each (`cal822.py:114–130`) leaves an estimated 1,500–1,650 readable
    tokens, below N = 1,800. The others are at or above about 3,000 by the same estimate.
- **What the code does.** It falls through `draw_window` to whole-text resampling, with no window variation and
  slightly more duplication. It does not crash, and `diag.share_whole_text` records it.
- **Why it matters.** The S agreement is decisive, and this is not stated.
- **Fix.**
  - Count each S variant's readable tokens now. This is a structure count, like A6; I did not compute it, per my
    constraints.
  - Declare in §2 or §6: "S variants below N are resampled from the whole text, as for any text with one feasible
    window (§5)". Alternatively, drop them from the sensitivity panel.
  - I recommend keeping them, so the two S panels differ only by the rejoin artefact.

### S4. Duplication under unit resampling, and the D8 decomposition counts duplicates
- **The mechanism.**
  - The window holds about N tokens, and units are drawn with replacement until N, so about a third of every sample
    is repeated units (smoke: units median 14, distinct 9).
  - A duplicated edge hapax becomes a count-2 type at the edge twice. The null pairing keeps e centred under H0, as I
    checked in v1.
  - Under H1, duplication turns an edge-hapax excess (the C803-like component, §0) into apparent type consistency.
    G_EB's frequency-class component is therefore amplified, and B's anticipated direction more so.
- **The bug.** `_Fit.free` (`g822.py:190`) and `per_text_stats` (`run822.py:229–239`) use counts in the resampled
  sample. So "types with count ≥ 2" (D8) includes duplicated hapaxes, and "hapax share" is the post-duplication share.
  The D8 decomposition then does not separate frequency class from type identity, as intended.
- **Fix.**
  - For the descriptives, take min_count, types per N and hapax share from the window, before resampling (or from
    distinct (unit, line) occurrences).
  - Add one sentence to §0/§4 declaring the duplication effect.

### S5. B's replicate variance is not floored, and the bound's size safety depends on it
- **The defect.** `rule_parts` (`g822.py:484–486`) uses B's own `var` in z and B's raw 2.5th percentile in the bound
  test; panel texts get `max(var_j, v_floor)`.
  - Because REML attributes s² to the medians (S1), size near the nominal level holds only if var_B is comparable to
    the panel's replicate variances.
  - If B's replicate SD were well below v_floor (B is small, at about 6 windows' worth of text), z and lo both favour
    OUTSIDE.
- **Fix.** Either floor B as the texts are floored (z with max(var_B, v_floor), and lo′ = median − 1.96·√max(var_B,
  v_floor) for the bound test), or report var_B / v_floor in `run822_decisive.json` and the §9 row, and declare the
  condition.

### S6. The run guard does not cover PRE_REGISTRATION.md or tag ancestry
- **The defect.** `run822.py:92–97` diffs the scripts, `cal822.json`, the reps file and the freeze hashes against
  `phase822-lock`. It does not check PRE_REGISTRATION.md against `phase822-freeze`, nor that `phase822-freeze` is an
  ancestor of `phase822-lock`. §8 does not list them either.
- **Fix.** Add `git diff --quiet phase822-freeze -- PRE_REGISTRATION.md` and
  `git merge-base --is-ancestor phase822-freeze phase822-lock`. Under the same lock, `--desc` should also check that
  the scripts are unchanged since the lock (`run822.py:249–257`).

### S7. A P5 subset model error makes the subset rule apply to N
- **The defect.** `g822.py:559`: `p5_req = p5['required'] and (p5c is not None or 'error' in p5)`. If the subset REML
  raises, N is required and fails, so N could not be OUTSIDE because of a model error in a subset that holds no N
  text.
- **Fix.** Require it only for classes present in the subset (compute the subset's classes before the `try`). Treat an
  error as failing those classes.

### S8. B on PHASE_821's G_edge is given "labels with 821 rules"
- **The defect.** `run822.py:409–417`. PHASE_821's instrument failed its code check C3 (no positional power), so
  labels under its rules mean nothing. They invite misreading in an output file.
- **Fix.** Report B's G_edge summary and its rank among PHASE_821's panel medians only, or tag the field
  "uncalibrated (PHASE_821 C3 failed)".

---

## NOTES
- **A1 (own-class size; overall OUTSIDE requires every class callable and OUTSIDE): sound.**
  - A text of class c′ ≠ c labelled OUTSIDE_c makes a true statement under the null "B is NL of class c". v2's
    family-wise count conflated "not of class c" with a false alarm, and with the declared spread it would have made
    N and S uncallable.
  - The bound argument is right. An NL text of class c can read overall OUTSIDE only by reading OUTSIDE_c, so the
    false rate is at most the largest own-class size. The `overall_cfg == 0` assertion is a tautology given
    selection, and correct.
  - **The own-class LOO can still fail.** Under R3′ the held-out class maximum has z_min > 0 automatically, so the
    check reduces to "its 2.5th percentile above the class's 95% bound computed without it". It bites exactly at the
    class maxima D1 targeted.
  - **What A1 changes.** D1's guarantee against a unioned reading of partial labels now rests on §9 scoping (B2's last
    bullet), not on a gate. N's size evidence is thin (0 of 5), and the model check is vacuous (S1).
  - Requiring N for the overall label adds no coverage (§1). "OUTSIDE" and "OUTSIDE FOR CLASS L+S" carry the same
    scoped content.
- **A2 (C5 on the Laplace objective at 1e-4; g at 1e-3): sound and adequately declared.**
  - The optimiser maximises the Laplace objective; g is a plug-in AGH evaluation at ŝ, so a fine grid's ±0.01 in log
    s moves g without any optimiser fault.
  - Smoke: shortfall ≤ 5e-10 and g differences ≤ 1.4e-5.
  - Residual risk: a near-tie between two modes of the objective in a few of the 240 checked fits. It is low, and it
    is what C5 is for.
- **A3–A7: sound.**
  - **A5** verified from the build reports. The L P5 < 8 texts are petrarchive, dante, teseida (Italian), vds (Middle
    Dutch), medea and ovid (Latin). The S P5 < 8 texts are 7, in Middle Dutch, German and Middle Low German. That
    makes 13 texts in 5 languages; N has none. State the subset's df = 3 in §7.
  - **A6 wording.** `g821.retain` counts all tokens (11,796), so 11,770 must have come from `g822.retain` or a separate
    None count. Say which. A wrong constant would stop the run after B is loaded.
- **C6 is not a trap.** On case-kept synthetic texts with ŝ up to about 3.4 (log s 1.22), AGH with 20, 40, 100 and 200
  nodes agree within 1.2e-5 bits per token per target. The heavy-tail error I worried about appears only at
  ŝ ≫ 10.
- **The low-power fallback.** Power at p = 1.0 is about 1 for every rule, so the fallback always selects R1 if its LOO
  size is 0 (smoke: L and N chose R1 though R3′ had p = 0.4 power of 0.50 and 0.78). Say "fallback = R1, flagged" in
  §6.
- **§5 wording.** Resampling is of units (pages or 20-line blocks) with replacement, cut at line boundaries. "Resampling
  with replacement, whole lines" reads as line resampling.
- **At the freeze,** change the status line ("DRAFT v2.1 … Not frozen") before tagging.
- **The S arms differ** (main 0, sens 4), so noise alone can make the two S panels disagree near the bound. That is
  conservative (it can only yield UNRESOLVED) and acceptable.
- **The descriptive smoke reproduces** the committed `run822_smoke_desc.json` exactly (runtime excluded) when re-run
  from the final code on a scratch copy.

---

## Verified correct
- **§4 engine.**
  - Offset logit(1/n_read) = log(1/(n − 1)).
  - The Laplace term F − ½ log(1 + s²H).
  - AGH nodes b = mode + √2·sc·x, sc = (H + 1/s²)^−½, log weights + x², the normal prior term.
  - g = max(·, 0)·log₂e / n_scored, with ŝ = 0 recorded on truncation.
  - H_base, and Ĝ = G/H_base.
  - The grid −5..3 in steps of 0.5; the upward extension to 8 (logged as hit3 and cap); 14 golden-section steps on
    [k−1, k+1]; Newton warm starts with per-type backtracking.
  - Per-replicate logs: iterations, |grad|, boundary flags, ŝ real and null, window, units.
- **Null and plants.** The null permutes each line before resampling, with paired picks; plants are applied before the
  null. Map-invariant row keys (bit packing checked).
- **Inherited functions.** Retention is identical to g821 except for the readable count. `draw_window`, `as_units`,
  `permute_line` and `n_read` are AST-identical.
- **Seeds and determinism.** Seed arms are disjoint; B is index 0; alternates are 801+; mc2 shares the main seeds by
  design. Results are keyed by job id, gz files are written in task order, so worker count does not matter.
- **REML.** The REML objective is correct: ½(log|V| + log|X′V⁻¹X| + y′Py), class fixed, language random. The
  new-language predictive SD is √(τ² + σ² + cov_cc) with t(q, I − K).
- **Rules and labels.**
  - z_j uses max(var_j, v_floor), with v_floor the median replicate variance of the texts judged against.
  - Linear 2.5, 50 and 97.5 percentiles.
  - R1 ⊂ R2′ ⊂ R3′ as specified. OUTSIDE implies B's median above every class median, so the OUTSIDE/INSIDE
    assertion cannot fire.
  - BELOW precedence; non-callable → UNRESOLVED; the S agreement; the overall label per A1; low-power flags carried.
- **Size, power and selection.** Own-class LOO on G and Ĝ, an upper bound for the full label. Selection runs most
  stringent first with the p = 1.0 fallback. Hosts are at or below the class median, at least 3, with three plant
  levels and three seeds at R = 200.
- **Gates.**
  - C1, C2, C5 and C6 run on the three texts by retained tokens; C5/C6 replicates reproduce the main ones.
  - P1 holds.
  - C4's margin is 2 × the larger median replicate SD, with e_init and e_fin recorded.
  - Feasibility includes a callable class.
- **Panel metadata.** The fields exist for all 31 texts (class, language, p5, hand, genre; S lacks compilation, as
  A7 says). Class minimums are met: L has 15 texts, 8 languages and 8 hosts; N has 5, 4 and 3; S has 11, 5 and 6. The
  freeze lists equal §2.
- **Guards.**
  - The freeze guard checks the tag, cal822.json, the diffs of scripts, PRE_REGISTRATION and the hash file, untracked
    files in scripts/ (`__pycache__` is ignored at the root) and the hashes, including every built JSON.
  - The run guard checks the lock tag, a non-smoke calibration with all gates passed, the lock diffs, the hashes, the
    exposure guard, the B counts asserted after loading, and that B is loaded only via `units821.build_b`.
    `cal822`/`g822` never import a B loader.
- **cal822 restart.** One restart, with the same seeds, reusing finished tasks; partial lines are skipped; host tasks
  are resumed. The smoke-only hooks are refused outside smoke.

---

## Diff check (e0bbd744)

**Verdict: FREEZE.** Every BLOCKING and SHOULD item, and the notes, landed as specified. I found no new defect that
needs a fix before the freeze. Three optional notes follow at the end.

**What I did.** I read `git diff 1bd8470e e0bbd744` for PRE_REGISTRATION.md, INDEX.md and `scripts/`, and checked the
code against the v2.2 text. Synthetic checks only, on scratch copies; no repository file other than this report was
written:
- `run822.py --smoke` (decisive) and `--smoke --desc`, re-run from the committed code and the committed
  `cal822_smoke.json`. Both reproduce the committed smoke outputs exactly (runtime excluded), and
  `run822_smoke_B_reps.jsonl` is byte-identical.
- Unit checks of the S5 floor, the S7 error path and the B2 registry view on the smoke panel.

I did not re-run the workers 1-versus-4 comparison; I rely on the coordinator's report for it. Nothing was computed on
any NL text or on B.

| Item | Landed | Check |
|---|---|---|
| **B1** | yes | `DECISIVE_OUT` holds only `run822_decisive.json` and `run822_B_reps.jsonl`. The log is opened with `'a'` and gets a restart line; the committed smoke log shows two appended runs. A fidelity failure goes to `run822_fidelity_failure.json`, and the decisive file is not written. `env_check` (Python, numpy, scipy) runs after the guard and before the fidelity step, and `cal822.json` records `env`. §8 declares a re-run before B, and none once either B output exists. |
| **B2** | yes | §9 covers an N-only OUTSIDE (no C132 change), INSIDE_S (row only, never annotated), an INSIDE carried only by S (UNRESOLVED for the registry), and the scoping sentence. `g822.place` writes `registry`: S INSIDE → UNRESOLVED, `overall_label` recomputed, BELOW kept, `c132_coverage_classes` from L and S only. Unit check: {L OUTSIDE, N OUTSIDE, S INSIDE} gives the raw label "OUTSIDE FOR CLASS L+N; INSIDE S" and the registry label "OUTSIDE FOR CLASS L+N". |
| **S1** | yes | The draws use √(τ̂² + σ̂² + v), and §6 declares a consistency check that cannot exceed 0.05, with size resting on the leave-one-out (15, 5 and 11 trials). Smoke model sizes are now 0.0001–0.0017, not 0. |
| **S2** | yes | The host loop calls `G.p5_subset(bs, rest, {c: {'rule': r}})`, with `rest` excluding the host, and applies the subset rule only when it is required and c is present. Full-label power is in `pooled` and drives `select_rules`; main-only power is in `pooled_main_rule_only`. Correct: in the real subset, removing any one host leaves 12 texts in 5 languages (Middle Dutch and Latin each keep a second text), so the rule stays required for every L and S host, as for B. Subset models are cached per `rest`, so the cost is negligible. Smoke: full and main-only power are equal, as in my earlier check. |
| **S3** | yes | §2 and §5 declare that `ren_nd_apok_tf` (1,645 tokens) is resampled from the whole text and kept. That matches the code path (`draw_window` falls back to the whole text). |
| **S4** | yes | `replicate` counts the window after the plant and before resampling. The null shares that eligibility, which is correct because the permutation keeps each line's multiset. `gains` maps `eligible` to first-occurrence order (`dict.fromkeys`), with an assertion on nt, and stays map-invariant. With min_count = 1 nothing changes: the smoke G values are unchanged and C2 is still identical. `per_text_stats` uses window counts and also reports the share inside the duplicated sample. §0 and §5 declare the duplication. |
| **S5** | yes | `rule_parts` uses max(var_B, v_floor) in z. When floored, lo and hi are widened to at least median ∓ 1.96√v_floor for the bound, INSIDE and BELOW tests; otherwise B's own percentiles are kept. var_B, v_floor and the flag are reported. The floor also applies to the leave-one-out texts, hosts and the P5 subset (with the subset's v_floor), which is right: the leave-one-out then rehearses exactly the rule B faces. Unit check: var_B = 1e-6 is floored and lo moved to median − 1.96√v_floor. |
| **S6** | yes | `lock_guard_extra` checks that the freeze tag exists, that `merge-base --is-ancestor phase822-freeze phase822-lock` holds, and the PRE_REGISTRATION diff against the freeze. `--desc` checks scripts, `cal822.json` and the freeze hashes against the lock, then runs `lock_guard_extra` and `check_hashes`. |
| **S7** | yes | `p5_req = required and c in classes_present`. Unit check with a forced subset-model error: L and S fail (UNRESOLVED), and N stays OUTSIDE with `p5_required` False. |
| **S8** | yes | B on G_edge is reported as its summary and its rank among PHASE_821's medians, tagged uncalibrated, with no labels. |
| **Notes** | yes | §5 unit-resampling wording; subset df 3 stated; "fallback usually R1"; A6 provenance (the non-null tokens of `g821.retain`'s output, asserted through `g822.retain`). The status line is to change at the freeze. |

**New defects:** none blocking. Three optional notes:
- The `--desc` lock diff (`run822.py:282`) does not list `cal822_reps.jsonl.gz`, which the descriptives read (D8
  all-types, per-text window counts). The decisive guard has already verified it against the lock. Adding it is
  cosmetic.
- **A narrow post-B window.** If `G.place` raised after `run822_B_reps.jsonl` is written (`run822.py`, between the B
  replicates and the decisive JSON), no re-run is allowed, and there is no path to label from the stored B replicates.
  `place` is exercised by both smokes and is deterministic, so the risk is low. Optionally, declare that labels may be
  computed from an existing B replicate file without reloading B.
- The run log and `lab_summary` show only the raw labels; the registry view is in `decision.registry`. Optionally log
  the registry label too.

**At the freeze:** change the status line in PRE_REGISTRATION.md before committing and tagging. After the tag,
`freeze_guard` diffs that file against `phase822-freeze`, so any later edit would block the calibration.
