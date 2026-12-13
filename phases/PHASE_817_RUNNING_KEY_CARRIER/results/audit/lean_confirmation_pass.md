# PHASE_817: lean-expert confirmation pass (PRE_REGISTRATION v2 §9 step 4)

**Scope.** I read the following:
- `PRE_REGISTRATION.md` v2, including the §9 "Interruptions" note;
- `results/audit/lean_design_audit_v1.md`;
- all six scripts (`rk817.py`, `gen817.py`, `cal817.py`, `size817.py`, `certify817.py`, `run817.py`) and the diff of commit
  0d0f3684;
- the S0, design, certification and smoke outputs, `checks/gencheck817.json`, and `git log` to c7465f75.

I checked rigor, bookkeeping and the match between code and registration only. I did not judge whether any result
fits an interpretation.

**Blindness.** I computed no pair, gap or periodicity statistic on Currier B or on transcriber F's text. I called
neither `rk817.score` nor `rk817.decompose` on any B or F lines, and did not run `run817.py`. My checks used three
sources:
1. The stored control results (`cal817_design.json`, `cal817_cert.json`) and the stored smoke result
   (`run817_smoke.json`, a within-folio shuffle).
2. Metadata counts from the transcript: per-transcriber row, line and paragraph-mark counts and the number of uncertain
   words, with no token identities. This is the same exposure class as design-audit E3.
3. `git`.

Each check is a single process at Idle priority. The scripts were written in the session scratchpad and are preserved in
`results/audit/checks/confirmation/`:
- `parity_ctrl.py`, `parity_fam.py`, `parity_pool.py`: parity contrasts of the control z profiles;
- `recheck_s1s2.py`: an independent recomputation of S1 and S2;
- `fmeta.py`: H and F transcript metadata.

Severity:
- **BLOCKING**: fix before the lock.
- **NON-BLOCKING**: fix before the lock if cheap; it does not change a call.
- **NOTE**: record in the write-up.

---

## Answers to the seven questions (summary)

| Q | Answer |
|---|---|
| 1. run817 vs §4 / §6 / §7, lock checks | §4 calls are exact. §7 items 1–6 are exact. **§7 item 7 (F transcription) is not "scored the same way"** (B1), and it is the one code path the smoke never ran. The lock checks are sound, with one trap: the log file is opened before the checks (N1). |
| 2. certify817 vs §5 | Applied as written. My independent recomputation matches every S1 and S2 number in both roles. No departure changes an outcome; three definitional choices are listed in the NOTES. |
| 3. S0 | Applied correctly. Both strata pass. Power is 0/60 for both strata, so the tie rule chose paragraph. τ_T UP = max(3.998, 3.81) = 4.00 and UF = max(4.153, 4.09) = 4.15. |
| 4. Smoke parity alternation | Not a threat to the size of the call (details below). Add a parity clause to the PRESENT reading and a control reference for §7.3 (N3). |
| 5. §6 not-PRESENT scope | **Too broad as worded** (B2). The UF-only PRESENT wording also makes an unsupported attribution (B3). Exact replacement text is below. |
| 6. Interruption handling | Sound. No partial record can be read as a result. There are two weak points: guard coverage (N5) and the early log file (N1). |
| 7. Other | B1–B3 and N1–N7 below. |

---

## BLOCKING

### B1. The F-transcription descriptive (§7.7) runs without paragraphs, and the smoke never exercised it
- **Where.**
  - `run817.py:108–127` (`f_skeleton`): line type 'H' comes from `t.par_initial` on F's own rows.
  - `run817.py:243–249`: the F run happens only when `not SMOKE`.
- **Fact** (`fmeta.py`, metadata only):

  | | B P-text lines | Lines with par_initial | Uncertain words |
  |---|---|---|---|
  | H track | 2,321 | 461 | 22 |
  | F track | 2,271 | **0** | 112 |

  - 2,270 of F's 2,271 line keys are also H's line keys.
  - 454 of H's 461 paragraph-initial lines exist in F.
- **Consequences.**
  - Every F line is typed 'B', so `rk817.layout` opens paragraphs only at page changes.
  - On F, UP therefore becomes a within-page arm with P 5–40.
  - The paragraph × class strata collapse to page × (first, last, interior line of the page).
  - That is not "scored the same way" (§7.7), and the departure would be locked in.
  - Separately, `PHASE817_SMOKE=1` skips this path, so it is the only part of the locked run that has never executed. A
    crash there would come after B's calls are logged and before the JSON is written. The run-once guard would then
    refuse a repeat, and §9 has no rule for that case.
- **Fix (in `run817.py` only; `rk817.py` is unchanged).**
  1. Give F the paragraph layout of H's lines, matched by line key. F's own word division and blockers are kept.
  2. Log the counts: F lines; lines with an H key (2,270); H paragraph-initial lines present in F (454 of 461), with the
     other 7 paragraphs opened at their first line present in F.
  3. Extend the smoke so it builds the F skeleton, shuffles F's tokens within each folio, scores that shuffle at
     R 2,000 under the chosen strata, and logs T, p, the number of lines and the number of paragraphs. This adds no
     statistic of F.

  ```python
  def f_skeleton(sk_h):
      import rk817 as RK
      import gen816 as GN
      _, par_h, _ = RK.layout(sk_h['lines'], GN.ef_groups(sk_h))
      hpar = {k: int(par_h[i]) for i, k in enumerate(sk_h['keys'])}      # H paragraph id per line_key
      ...                                                                # build lines, fol as now (F track, P placement)
      keys, groups, prev_f, prev_p, n_nokey = list(lines), [], None, None, 0
      for k in keys:
          p = hpar.get(k)
          if p is None:
              p, n_nokey = prev_p, n_nokey + 1                           # no H line: stays in the preceding paragraph
          opens = fol[k] != prev_f or p != prev_p
          groups.append(f'{fol[k]}|{"H" if opens else "B"}')
          prev_f, prev_p = fol[k], p
      return [lines[k] for k in keys], groups, n_nokey
  ```
- **Optional (NON-BLOCKING).** Write `run817.json` atomically right after the calls, then rewrite it at the end with
  the descriptives. A crash in a descriptive could then never leave a scored B without a JSON. If you adopt this, update
  the §9 Interruptions note, which says the JSON is written "only at the end".

### B2. The §6 not-PRESENT wording overstates sensitivity (`PRE_REGISTRATION.md:217–232`)
- **Measured power, design and certification pooled** (`recheck_s1s2.py`; it matches `certify817.py`):

  | Carrier | Detected |
  |---|---|
  | UP, paragraph restart, λ 1, η 0, ε 0 | 39/40 at P 5–24; **3/6 at P 32; 1/4 at P 40** |
  | UF, page or global restart, λ 1, η 0, ε 0 | 24/25 at P 12–96; **3/5 at P 120** |
  | UF, paragraph restart (not in UF's scope) | 13/50 |
  | Boundary slips, λ 1 (UP P 24 / UF P 80) | **η 0.01: 0/4, 0/4; η 0.02: 1/4, 0/4; η 0.04: 0/4, 0/4** |
  | Line-start slips (UP, P 24) | ε 0.02: 4/4; ε 0.05: 1/4; ε 0.1: 1/4; ε 0.2 and 0.3: 0/4 |
  | λ 0.2–0.5, any η | 0/4 per cell, each arm |
  | Frequency-balanced (`balanced`) | 0/4 per arm |

- **Problem.** The pre-written sentence leans on three parameterized phrases: "certified", "beyond the measured η" and
  "λ below the measured boundary".
  - With these numbers, a reader would take "the measured η" to be 0.04, the top of the grid. In fact detection is
    already gone at η 0.01, about one count slip per 100 word boundaries.
  - "Certified" (26/30 and 16/18) hides the fall-off at the top of each arm's range.
  - "λ below the measured boundary" hides that the boundary was never resolved: it lies somewhere between 0.5 and 1.
  - This is exactly the over-reading that design audit D1 was BLOCKING to prevent.
- **Fix.** Replace the not-PRESENT bullet (lines 217–232) with the text below. The §5 rule and the S2 label are
  unchanged.

> - **not PRESENT (arm X).**
>   > "Same-type pairs in B are not concentrated at multiples of any P in the arm's range beyond the intervening-length
>   > null and the τ_T floor. The test is sensitive to a running key only when every token is keyed and the count is
>   > kept exactly on H's word division."
>
>   - **Measured sensitivity** (class / random carriers, design and certification roles pooled; §5 S2 labels the
>     certification role "certified", UP 26/30 and UF 16/18):
>     - UP (paragraph restarts, every token keyed, no slip): 39/40 at P 5–24, 3/6 at P 32, 1/4 at P 40.
>     - UF (page or global restarts, every token keyed, no slip): 24/25 at P 12–96, 3/5 at P 120. Paragraph-restart
>       keys are UP's case (UF detected 13/50).
>   - **Not detected:**
>     - count slips at word boundaries: η 0.01 (UP 0/4, UF 0/4), η 0.02 (UP 1/4, UF 0/4) and η 0.04 (0/4 each). η 0.04
>       is about the H–F disagreement on words per line (29% of B lines);
>     - line-start slips: ε 0.05 and 0.1 (UP 1/4 each), ε 0.2 and 0.3 (0/4);
>     - keys on part of the tokens: λ 0.2–0.5 at every η (0/4 per cell, each arm); the λ boundary lies between 0.5 and
>       1 and is not resolved. Keys that mark only some tokens (e.g. one per line) behave as small λ;
>     - frequency-balanced tables (0/4 per arm).
>   - So a not-PRESENT says nothing about a running key whose count, as the scribe kept it, departs from H's word
>     division at about one word boundary in a hundred or more. Given the H–F disagreement, that is the expected case
>     for a key written on the scribe's own division.
>   - Never "B is not a carrier", "no running key", "no payload" or "no message".
>   - **Outside the test** (no carrier run):
>     - P < 5. A key at P 2–4 would raise z at its multiples in range, and a period-2 alternation across line breaks
>       would raise every even P, but no carrier at P < 5 was run;
>     - P > 40 with paragraph restarts, and P > 120, which includes the literal Polygraphia;
>     - counts restarting at every line (PHASE_816);
>     - running line-count keys (invisible by construction: IL fixes line distance);
>     - keys on glyphs, syllables or other units;
>     - nulls that do not advance the counter;
>     - disjoint tables at strong keying (§1, scoped out by C2085).

### B3. The §6 "PRESENT on UF only" wording attributes the excess without support (`PRE_REGISTRATION.md:212–216`)
- **Problem.**
  - UF holds UP's within-paragraph pairs too. A within-paragraph key at P 41–120 is visible to UF and invisible to UP,
    because UP's range stops at 40.
  - No control covers this case: no paragraph-restart carrier has P > 40.
  - No §7 descriptive separates same-paragraph from cross-paragraph pairs.
  - So "the excess lives in pairs across paragraphs" is unsupported as worded.
- **Fix, required.** Reword as follows:

> - **PRESENT on UF only.**
>   > "Same-type pairs within pages fall at gaps that are multiples of P̂ more often than the intervening-length null
>   > allows (z, p, τ_T) and more than the certified no-key controls do (named); the within-paragraph arm (P 5–40) does
>   > not detect it."
>
>   - The excess lies either in pairs across paragraphs of a page (a count, or a habit, continuous across paragraph
>     breaks) or in pairs within paragraphs at P̂ > 40, which UP's range does not cover. §7 item 8 says which; neither
>     is read without it.
>   - The same non-message clause applies, and UP's not-PRESENT is stated with it.

- **Fix, recommended.** Add §7 item 8:
  > "**UF split at P̂** (R 2,000): z of D(P̂) over UF's same-paragraph pairs and over its cross-paragraph pairs."
  - Implement it in `run817.py` with `RK._gaps`, `RK._permute_lengths` and `RK._count_at`.
  - Use weights `B['same_par']` and `~B['same_par']`, seed SEED + 50, under the chosen strata.
  - Do not edit `rk817.py`: its `score()` produced the control results.

---

## NON-BLOCKING

- **N1. The log is opened before the lock checks** (`run817.py:157–159` against `168–178`).
  - A failed lock check (tag missing, checksum mismatch) exits after `run817_log.txt` has been created empty.
  - The run-once guard at line 157 then refuses the legitimate run.
  - Fix: run `provenance()` and the lock checks before opening the log, or make the guard ignore an empty log.
- **N2. Belt-and-braces checks in `run817.py:179–185`.** Add:
  - `cert['role'] == 'cert'`;
  - `cert['tau_T'] == sz['tau_T']`;
  - every row of `cal817_cert.json` has `res[arm]['R'] == 4000` and `strata ==` the chosen strata.

  All of these hold now: in `parity_ctrl.py`, 0 of 588 rows mismatch and every status is 'ok'. Both files are
  checksummed at the lock, so this only guards the guard.
- **N3. Parity clause and reference (Q4).** Add to the "PRESENT on UP (or on both arms)" bullet:
  > "If the z profile is raised on all even P (or all odd P) rather than at P̂ and its multiples and divisors, the
  > excess is a gap-parity effect (a period-2 alternation, or its opposite) and P̂ is not read as a period (§7 items
  > 2–3). Reference for the parity contrast (mean z on odd P minus mean z on even P) over the 178 certification NEG /
  > CROSS runs: UP mean −0.04, sd 0.68, range −1.77 to +1.77; UF mean −0.02, sd 0.45, range −1.42 to +1.15."

  Add to §7 item 3: "and B's rank on the parity contrast among those 178 runs".
- **N4.** The "P < 5" wording is folded into the B2 text: "not measured", not "invisible".
- **N5. Provenance and resume-guard coverage** (`cal817.py:254–267, 294–295`; `run817.py:56–67`).
  - Only modules imported by the main process are hashed.
  - Not hashed: worker-only modules (`cal816.text_corpus`, `lsq812`, the PHASE_779 MIN-D and PHASE_815 cipher modules)
    and data files (`external/phase813_gen/*.jsonl`, the text corpora, the plaintexts).
  - No resume happened: each role has one start with 0 carried, and no "resumed" line. Each control result therefore
    comes from one code version.
  - The B run itself depends only on hashed files: `gen816` (b_skeleton, ef_groups), `rk817`, `voynich.py` and the
    transcript.
  - Record this in the write-up. In later phases, hash the modules the workers load.
- **N6. "Repeated once" is not enforced in code.** The §9 cut-off procedure relies on a manual rename to
  `run817_cutoff_log.txt`. Record any rename in the write-up.
- **N7. Smoke switch** (`run817.py:36`). Any non-empty `PHASE817_SMOKE`, including "0", selects the smoke. That fails in
  the safe direction; note it in the run instructions.

## NOTES (record in the write-up; no change)

**Choices the v2 text leaves open, resolved in code:**
- **S0 "detections"** (`size817.py:178`) are UP p ≤ 0.0025 without τ_T. τ_T is defined only after the strata choice,
  so this is the only computable reading. Both strata scored 0, and the tie rule chose paragraph.
- **S1 "family"** (`certify817.py:31–34`) is defined in code as unit|key, plus the plant for MIN-D. `text`, `timm813`
  (all three ensembles), `K1`/`K2` and `naibbe` are pooled across plaintexts or ensembles. That is stricter than
  per-member.
- **The B-like MIN-D family** is plain R2L (10 draws); the plant variants are separate families.
- **The smallest-λ table** has n = 2 per role in each λ < 1 cell, so "≥ 80%" means 2/2. The λ 1, η 0 cell has 6 runs
  (UP P 24) and 4 runs (UF P 80) in the certification. The H–F point is (0, 2) per role on each arm.
- **The movable rule** dropped no scramble: shares are 0.99995 (section × type), 0.9992 (folio) and 0.9842 (folio ×
  length bin).
- **Pair kinds in the decomposition** (`rk817.py:256`): last–last takes priority, so a pair whose two tokens are both
  line-final and in the same slot counts as last–last. The three kinds partition the pairs.

**τ_T:**
- It was set from R 400 draws, while the certification and B use R 4,000. Null sds are noisier at R 400, so τ_T is if
  anything slightly conservative.
- It was load-bearing in design:
  - `timm813 ts_position` reached p = 0.0025 ≤ α on UP with T 3.76 < 4.00;
  - `mind R2L P11` reached T 4.11 on UF (p 0.0045).
- The largest NEG / CROSS T was 3.41 (UP) and 3.79 (UF) in the certification, and 3.76 / 4.11 in design.

**Other strata.** The §7.5 page-strata descriptive would carry its own τ_T (UP 3.81, UF 4.19 from `size817.json`). No
call attaches to it.

**Smoke exposure.** The smoke exposes B's folio-level type frequencies (the top-5 types), a marginal already used by
the carriers. It exposes no order.

---

## Q4 in detail: the smoke's UF parity alternation
- **The smoke** (within-folio shuffle of B; paragraph strata; R 4,000):
  - UF mean z: −0.593 on even P, +0.590 on odd P, a contrast of +1.18. UP's contrast is +0.45.
  - UF T 2.53, p 0.47. UP T 1.59, p 0.84.
- **Controls** (cert NEG / CROSS, n 178, paragraph strata, R 4,000; design NEG similar):

  | Arm | Contrast mean | sd | Range | Smoke's rank |
  |---|---|---|---|---|
  | UF | −0.02 | 0.45 | −1.42 to +1.15 | 1st of 179 (+1.18) |
  | UP | −0.04 | 0.68 | −1.77 to +1.77 | 42nd of 179 |

- **Not systematic.** The control contrasts centre on 0 in both roles. The closest analogue to the smoke, `scramble |
  folio` (B's tokens permuted within folio × KIL place), has mean −0.18 (design) and −0.25 (certification), with a
  maximum of +0.29. The alternation is one extreme draw of a single component: the neighbour contrast D(P) makes an
  observed-vs-null parity imbalance load on every P at once with alternating sign. It is not a skeleton artefact that
  every token set on B's skeleton carries.
- **Size of the call.**
  - The call's p is a max-T over the whole profile, scored against replicate maxima. S0 (2,100 draws in B's skeleton)
    and S1 (178 runs, 0 detections, 0 at p ≤ 0.01) measured its size on runs whose parity contrasts span the same range
    (up to +1.15 on UF).
  - The control runs with the largest contrasts reached T ≤ 3.8, below τ_T.
  - So the alternation does not threaten the size of the call.
- **What it does threaten is the reading of a PRESENT.**
  - A period-2 key (P < 5, never run) raises every even P. Its opposite raises every odd P.
  - Either way P̂ is not a period. §7.3 records the contrast, but the reading has no clause for it. N3 supplies one.

## Q6 in detail: interruption handling
- **Sound.** No partial record can be read as a result.
  - `size817.py` refuses to start over a final file (148–149) and writes `size817.json` only at the end, atomically
    (198–199).
  - `cal817.py` refuses to overwrite a final file (280–281).
    - Its partial file holds only finished, status-ok rows (300, 328–335).
    - A failing control is fatal and is not stored (328–330).
    - The final file is written only when the row set equals the spec list (336–338).
  - `certify817.py` refuses a file whose rows differ from the spec list (63–67).
  - `run817.py` reads only `cert817_verdict.json`, which only `certify817.py` writes.
- **Weak points.** N5 (the guard hashes only main-process modules) and N1 (the early log file).

---

**Verdict: FIX FIRST: B1 (F-transcription layout and its smoke path), B2 (§6 not-PRESENT replacement text), B3 (§6
UF-only wording; §7 item 8 recommended).**
- N1–N3 are cheap and best done in the same pre-lock commit.
- **Then:**
  1. Record the pre-lock changes in the PRE_REGISTRATION status line: readings tightened, §7 item 7 implemented as
     registered, item 8 added; no rule or threshold changed.
  2. Re-run `PHASE817_SMOKE=1 run817.py`; it must now complete the F path.
  3. Write `--write-checksums`, commit, and tag `phase817-lock`.

---

## Addendum (2026-12-13): verification of commit c31b52e0

**Scope.**
- I read `git diff b96b4876 c31b52e0` for `PRE_REGISTRATION.md` and `scripts/run817.py`.
- I read the new smoke log and JSON, and compared them with `run817_smoke_v1.json`.
- Same limits as before: read-only, no statistic of B or F in their own order, no commit. My one new check counts the
  λ < 1 runs from the stored control results (scratchpad `lamcount.py`, Idle, single process).

**Implemented correctly.**
- **B1.** `f_skeleton(sk_h)` (`run817.py:112`) gives F's lines H's paragraph layout by line key. An F line with no H key
  inherits the preceding paragraph. The smoke now scores a within-folio shuffle of F under the chosen strata.
  - Counts: 2,271 lines; 2,270 with an H key; 1 without.
  - 455 of H's 462 paragraph openings are present in F (462 includes the one page-start paragraph), giving 455 F
    paragraphs. The 7 absent openings therefore belong to paragraphs with no line in F (F covers 79 of the 80 folios).
- **B3.** `uf_split` (`run817.py:150`) uses only the rk817 kernels, so `rk817.py` is unedited. Its same-paragraph and
  cross-paragraph pairs (4,310 + 19,568 in the smoke) sum to UF's 23,878. Seed SEED + 50, R 2,000, chosen strata. The
  §6 UF-only wording and §7 item 8 are as proposed.
- **N1.** The lock checks and the N2 checks run before the log is opened (`run817.py:229–254`).
- **N2.** Present (`run817.py:247–252`).
- **N3.** The parity clause and reference match my numbers. The rank is logged as controls at or above and at or below.
- **Early JSON (§9).**
  - The calls are written atomically before any descriptive (`run817.py:302`) and again at the end (`:340`).
  - The run-once guard covers the JSON and the log.
  - The §9 note now names `run817_cutoff.json`.
- **Smoke.** The calls and every arm's T, p and z profile are identical to smoke v1.
- **B2.** All pooled counts match mine except the denominator below.

**To fix before the lock** (wording only; no code change and no smoke re-run; write the checksums after the edit, since
`PRE_REGISTRATION.md` is a checksummed input):
1. **`PRE_REGISTRATION.md:249`: "0/96 runs per arm" doubles the denominator.**
   - Each arm's 96 runs include the 48 at the other arm's grid point, which that arm is not built to see:
     - a P 80 page key lies outside UP's range;
     - a P 24 paragraph-restart key is UP's case, not UF's (UF detects paragraph-restart keys 13/50).
   - Replace with: "λ 0.2–0.5 at every η (0/48 per arm at its own grid point: P 24 with paragraph restarts for UP, P 80
     with page restarts for UF; 4 λ × 3 η × 4 runs)". Verified: 0/48 and 0/96 on each arm.
2. **`PRE_REGISTRATION.md:251`: "frequency-balanced tables (0/4 per arm)".** This is my own wording error from B2. The
   balanced carriers are P 24 with paragraph restarts only, so UF's 0/4 lies outside UF's scope.
   - Replace with: "frequency-balanced tables (UP 0/4, P 24 with paragraph restarts; UF not tested in its scope)".

**NOTE (no fix needed).** The skeleton-checksum check (`run817.py:262`) still runs after the log is opened. In practice
it cannot fire on its own, because the transcript and `gen816.py` are already checksummed by the earlier lock checks.

**Verdict: FIX FIRST (items 1 and 2, two one-line edits in `PRE_REGISTRATION.md`), then write the checksums, commit and
tag. With those edits: READY TO LOCK.**
