# PHASE_817: lean-expert results check (PRE_REGISTRATION v2 §9 step 5)

**Scope.** Rigor and bookkeeping only. I did not judge whether anything fits an interpretation.

**What I read:**
- `PRE_REGISTRATION.md` (sha256 662bdb16…, equal to the checksum the locked run recorded);
- `results/run817_log.txt` (identical to `run817_stdout.txt`) and `results/run817.json`;
- `results/cert817_verdict.json` and its log, `results/design817_tables_log.txt` (design-role counts, for the pooled
  §6 numbers), `results/size817.json`;
- `results/audit/lean_design_audit_v1.md` and `lean_confirmation_pass.md`;
- `scripts/run817.py` and `scripts/rk817.py`;
- `git log`, the tag `phase817-lock` (4baff90d) and the raw-results commit ea89c998.

**Blindness.** I computed no statistic on Currier B or on transcriber F's text. I did not run `run817.py`.

**One check of my own, on control results only.** A short script (`checks/results/phat_ctrl.py`, written in the session scratchpad, preserved in the phase folder; `python -I`, single process)
read `cal817_cert.json`, the 178 certification NEG / CROSS runs, and nothing else. For each arm it gives:
- where the controls' P̂ falls;
- the controls' T quantiles;
- a recomputation of the parity reference.

The only data are the stored control `P_hat`, `T`, `p` and `z` fields. The results are quoted where used below (N5, D11).

---

## 1. Calls

**Lock checks** (`run817.json` → `provenance`). All pass:
- `git_head` = `lock_tag` = 4baff90d (`phase817-lock`);
- `checksum_file_present` true; `changed_since_lock_checksums` [] (27 files);
- `checksum_file_matches_tag` true; `tracked_inputs_match_tag` true;
- skeleton sha256 c64086f5… equals `locked_skeleton_sha256` (2,321 lines, 21,610 certain tokens).

**Run record.**
- `smoke` false; R 4,000; seed 817817817.
- Strata paragraph × class, as S0 chose by its tie rule (0/60 weak-key detections in both strata; both passed size).
- τ_T UP = max(3.998, 3.81) = 4.00 and UF = max(4.153, 4.09) = 4.15, both as §5 S0 step 4 defines them.
- α 0.0025, from the certification file.
- The raw commit ea89c998 adds only `run817.json`, `run817_log.txt` and `run817_stdout.txt`.
- There is no cut-off file, so the run was made once.

**S1.** Passed on both arms in the certification:
- UP: 0/178 detections; 0 runs at p ≤ 0.01; 5.6% at p ≤ 0.05; no family failed; B-like families at most 1/10.
- UF: 0/178; 0; 4.5%; none; at most 2/10.
- `call_available` is true on both arms.

**Calls (§4: PRESENT iff p ≤ α and T ≥ τ_T, with S1 passed).**

| Arm | Pairs | T | τ_T | p | α | p ≤ α | T ≥ τ_T | Call |
|---|---|---|---|---|---|---|---|---|
| UP (within paragraphs, P 5–40) | 4,481 | +2.430 | 4.00 | 0.229 | 0.0025 | no | no | **not PRESENT** |
| UF (within pages, P 5–120) | 23,330 | +3.088 | 4.15 | 0.114 | 0.0025 | no | no | **not PRESENT** |

Both conditions fail on both arms. So the calls depend on neither τ_T nor the Bonferroni split: neither arm reaches
p ≤ 0.05.

**Sensitivity labels (§5 S2, certification role).** UP certified 26/30, UF certified 16/18. The H–F point (λ 1, η 0.04)
is 0/2 per arm in this role. The smallest λ detected in ≥ 80% of runs is λ 1 at η 0, and no λ at η 0.04.

The run log's CALLS line quotes these certification-role numbers. The pooled §6 counts (design + certification), which
I re-derived from the two role logs, all match §6:
- UP 39/40 (P 5–24), 3/6 (P 32), 1/4 (P 40);
- UF 24/25 (P 12–96), 3/5 (P 120);
- UF on paragraph-restart keys 13/50;
- η 0.01: 0/4 on both arms; η 0.02: UP 1/4, UF 0/4; η 0.04: 0/4 on both arms;
- ε 0.05: 1/4; ε 0.1: 1/4; ε 0.2: 0/4; ε 0.3: 0/4;
- λ 0.2–0.5: 0/48 per arm at its own grid point;
- balanced: UP 0/4.

---

## 2. The result statement (§6 "not PRESENT", applied to both arms)

Use this text in the write-up and, condensed, in the registry. The quoted sentences are §6's locked text, verbatim. The
lines below the quote add only the locked numbers.

> **not PRESENT on UP and UF.**
>
> "Same-type pairs in B are not concentrated at multiples of any P in the arm's range beyond the intervening-length
> null and the τ_T floor. The test is sensitive to a running key only when every token is keyed and the count is kept
> exactly on H's word division."
>
> - **UP** (same-type pairs within paragraphs, P 5–40): T +2.43, p 0.229 (τ_T 4.00; α 0.0025). P̂ 40 is descriptive.
> - **UF** (same-type pairs within pages, P 5–120): T +3.09, p 0.114 (τ_T 4.15; α 0.0025). P̂ 116 is descriptive.
> - **Method.** Intervening-length null, line lengths permuted within paragraph × line class. One-sided max-T, R 4,000.
>   S1 passed on both arms (0 of 178 no-key certification runs detected per arm).
>
> **Measured sensitivity.** These counts are class / random carriers, design and certification roles pooled. §5 S2
> labels the certification role "certified", with UP 26/30 and UF 16/18.
> - UP (paragraph restarts, every token keyed, no slip): 39/40 at P 5–24, 3/6 at P 32, 1/4 at P 40.
> - UF (page or global restarts, every token keyed, no slip): 24/25 at P 12–96, 3/5 at P 120. Paragraph-restart keys
>   are UP's case; UF detected 13/50 of them.
>
> **Not detected:**
> - count slips at word boundaries: η 0.01 (UP 0/4, UF 0/4), η 0.02 (UP 1/4, UF 0/4) and η 0.04 (0/4 each). η 0.04 is
>   about the H–F disagreement on words per line (29% of B lines);
> - line-start slips: ε 0.05 and 0.1 (UP 1/4 each), ε 0.2 and 0.3 (0/4);
> - keys on part of the tokens: λ 0.2–0.5 at every η (0/48 per arm at its own grid point: P 24 with paragraph restarts
>   for UP, P 80 with page restarts for UF; 4 λ × 3 η × 4 runs). The λ boundary lies between 0.5 and 1 and is not
>   resolved. Keys that mark only some tokens (e.g. one per line) behave as small λ;
> - frequency-balanced tables (UP 0/4, P 24 with paragraph restarts; UF not tested in its scope).
>
> **What a negative does not cover.** A not-PRESENT says nothing about a running key whose count, as the scribe kept
> it, departs from H's word division at about one word boundary in a hundred or more. Given the H–F disagreement, that
> is the expected case for a key written on the scribe's own division.
>
> Never "B is not a carrier", "no running key", "no payload" or "no message".
>
> **Outside the test** (no carrier run):
> - P < 5. Not measured, rather than invisible: a key at P 2–4 would raise z at its multiples in range, and a period-2
>   alternation across line breaks would raise every even P;
> - P > 40 with paragraph restarts, and P > 120, which includes the literal Polygraphia;
> - counts restarting at every line (PHASE_816);
> - running line-count keys (invisible by construction: IL fixes line distance);
> - keys on glyphs, syllables or other units;
> - nulls that do not advance the counter;
> - disjoint tables at strong keying (§1, scoped out by C2085).

**§6 text that the outcome makes inapplicable** (do not carry it into the write-up as a reading):
- The whole "PRESENT on UP (or on both arms)" block. This includes:
  - its parity clause, whose reference numbers stay usable only to describe the §7.3 rank;
  - its list of non-message habits.
- The whole "PRESENT on UF only" block. This includes "§7 item 8 says which": the UF split now attributes nothing.
- §5 S3's "make the reading's non-message clause necessary". It is moot; the S3 detections are still reported in the
  power map (N2).

Every sentence of the not-PRESENT block applies. W7 records two places where its first sentence is approximate, both
in the conservative direction; keep the locked text and add the footnote there.

---

## 3. Locked descriptives (§7; no call on any of them)

| Item | Value | May read | May not read |
|---|---|---|---|
| UP profile, P̂ | P̂ 40, the top of UP's range; z +2.43; A 103 against a null mean of 89.3 (o/e 1.15) | The argmax of a profile that reached no call. In the 178 no-key controls, P̂ fell at UP's top P in 4 runs (uniform rate 4.9) and in UP's top tenth in 17 (17.8). An edge P̂ is therefore uninformative (my control-only check). | A period of 40 or "beyond 40". Do not link P̂ 40 to the weak sensitivity at P 40 (1/4) as a hint of an undetectable key. The o/e 1.15 is not an effect size: it is measured at the selected maximum, so it is inflated. |
| UF profile, P̂ | P̂ 116; z +3.09; A 177 against a null mean of 152.9 (o/e 1.16) | As for UP. Controls put P̂ in UF's top tenth in 20 of 178 runs (17.8). | A period of 116, or of 29 or 58. Do not read the o/e as above. |
| Harmonics and divisors (§7.2) | UP: 2P̂ and 3P̂ out of range; divisors 5 −0.56, 8 +1.19, 10 −0.12, 20 −0.73. UF: 2P̂ and 3P̂ out of range; divisors 29 −0.31, 58 +1.06 | Neither P̂ has divisor support in its own profile, and no harmonic is testable. | Do not borrow "harmonics" from the other arm. UF's z at P 40 (+2.71) and P 80 (+2.48) are not §7.2 quantities for UP's P̂ (W2). |
| Parity (§7.3) | UP: mean z on even P +0.216, on odd P −0.157, contrast −0.373; 56 of 178 controls at or below it, 122 at or above. UF: +0.208 and −0.212, contrast −0.420; 28 of 178 at or below, 150 at or above | Both arms lean toward even P. Both contrasts lie inside the control range (UP −1.77 to +1.77; UF −1.42 to +1.15), at about the 31st and 16th percentiles. The two arms are not independent (UF contains UP's pairs). The parity clause is not triggered: it belongs to a PRESENT. | A period-2 alternation, or its absence. The P < 5 sentence of §6 must not be set beside this tilt as a hint (W3). The zig-zag of adjacent z values is built into the neighbour contrast D(P) (confirmation pass, Q4) and is not read. |
| Minimum z (§7.3) | UP −1.87 at P 18; UF −3.03 at P 89 | Recorded. | The test is one-sided and no reference distribution was set for the minimum. UF's −3.03 sits next to +2.69 at P 88 (the contrast's zig-zag). It is not an "anti-period" or a deficit. |
| Decomposition, UP at P 40 (§7.4; R 2,000) | all z +2.38; same slot +2.03 (482 pairs); last–last +0.15 (48); other +1.78 (3,951); line distance 2: an **empty cell** (D 0 observed and in every replicate); distance 3 +0.60 (708); distance ≥ 4 +2.31 (2,688); without the top five types +1.94 (2,768); 1/(m − 1) weights +2.93; top-five share of the excess 0.40 | Arithmetic only. The excess at the selected P sits mostly in pairs ≥ 4 lines apart. The top five types hold 38% of the pairs and 0.40 of the excess, about their share of pairs. | Nothing about mechanism or artefact. These decompositions were built to diagnose a PRESENT, and with no call they diagnose nothing. The distance-2 "z 0.00" is not a null result: no distance-2 pair reaches gaps 39–41 (W1). The 0.40 is a ratio whose denominator is a chance-level excess (W9). The "all" z (+2.38) differs from the arm's +2.43 because of R and seed (N1). |
| Decomposition, UF at P 116 | all z +3.10; same slot +2.86 (2,675); last–last +0.63 (208); other +2.08 (20,447); distances 2 and 3: **empty cells**; distance ≥ 4 = all; without the top five +2.34 (15,393); 1/(m − 1) weights +0.41; top-five share 0.38 | As for UP. The top five hold 34% of UF's pairs. | As for UP. The two arms' 1/(m − 1) results move in opposite directions (+2.93 against +0.41), so neither "rare types carry it" nor "frequent types carry it" can be read. |
| Other strata, page × class (§7.5; R 2,000) | UP: T +2.43, p 0.232, P̂ 40, profile correlation +0.949. UF: T +2.26, p 0.724, P̂ 116, correlation +0.828 | The same data under a different null give the same P̂ and a correlated profile, as expected when the pairs are shared. Under page strata UF's max-T p moves from 0.11 to 0.72. The page strata carry their own τ_T (UP 3.81, UF 4.19); no call attaches. | "Robust across strata" as support for anything. The agreement of P̂ is not a replication. |
| Folio halves (§7.6; R 2,000) | Half 0: UP T +2.28, p 0.321, P̂ 17 (2,711 pairs); UF T +2.50, p 0.491, P̂ 70 (12,230). Half 1: UP T +2.74, p 0.114, P̂ 40 (1,770; o/e 1.41); UF T +2.53, p 0.483, P̂ 106 (11,100) | No half reaches α. P̂ differs between the halves in both arms. | The halves are **alternate folios** in order of first appearance (`gen816.halves`), not the first and second half of the book (W4). Half 1's P̂ 40 is not a replication of the full P̂ 40: half 1 holds 40% of the full UP pairs, and its o/e 1.41 is the maximum of a smaller sample. |
| Transcriber F (§7.7; R 2,000) | 2,271 lines (2,270 with an H key, 1 without); 455 of H's 462 paragraph openings present; 21,093 certain words. UP: T +1.39, p 0.933, P̂ 17. UF: **T +3.40, p 0.033, P̂ 68** (o/e 1.14) | Neither arm reaches α or τ_T, so there is no call. Exact wording for UF: see W3. | "Nominally significant", "suggestive", "a trend", "stronger on F", "F is closer to the scribe's count" or "F replicates H". F's UF P̂ (68) is not H's (116). F is a second reading of the same pages, not an independent sample. |
| UF split at P 116 (§7.8; R 2,000) | Same-paragraph pairs z +1.68 (D 6.0 against a null mean of 0.06; 4,481 pairs, equal to UP's set). Cross-paragraph pairs z +2.67 (D 26.5 against −4.13; 18,849 pairs) | Both subsets lie above their null means at the selected P. The cross-paragraph subset holds 81% of the pairs and 82% of D. | §6 used the split only to attribute a UF-only PRESENT, so here it attributes nothing. Never "the UF excess is cross-paragraph" or "a count continuous across paragraph breaks". The same-paragraph z at P 116 is not comparable with UP, whose range stops at 40. |

**Q4: is anything in the descriptives a pre-registered trigger?** No. I checked each of them:
- §6's parity clause is conditional on a PRESENT.
- §6's UF-only reading and its use of §7.8 are conditional on a PRESENT on UF.
- §5 S3 only makes the non-message clause necessary for a PRESENT.
- §7 states that its items carry no call.
- The F descriptive (§7.7) has no consequence attached. Neither has the other-strata descriptive (§7.5), even though
  its p moves from 0.11 to 0.72 on UF.
- No rule maps any descriptive value to a revision, a scope sentence or a follow-up.

Unlike PHASE_816 §8, this registration has no descriptive-triggered scope sentence.

---

## 4. Registry proposal (for the user's bookkeeping; I only propose)

**Recommendation: a new Tier-2 row** (a measurement; a pre-registered negative with scoped sensitivity). There are
three reasons:
1. It is a locked, size-certified test of a named rival class.
2. PHASE_816's analogous not-PRESENT was given a row (decided 2026-12-12).
3. A row is where the boundary between what was and was not covered can be stated. That boundary is needed so the
   STATUS_BRIEF "Untested" list stays accurate and the covered case is not re-tested.

**The risk is registry compression.** The in-scope class is narrow, and §6 itself says it excludes the expected case.
So the scope must sit in the row's headline, not only in its limits.

**A defensible alternative.** If the user judges that class too narrow to register, keep a phase record only, plus the
STATUS_BRIEF edit below. That is the user's decision.

**Proposed row text** (number: the next free one at bookkeeping, after the pending PHASE_808–816 rows):

> **Running-word-count (running-key) carrier test: not PRESENT within paragraphs (P 5–40) and within pages (P 5–120);
> sensitive only to keys on every token counted exactly on H's word division (PHASE_817; measurement; pre-registered,
> locked at phase817-lock).**
>
> A running-key carrier (after Trithemius's *Polygraphia*) picks each token from table (running word count) mod P, so
> same-type pairs fall at gaps that are multiples of P more often than chance.
> - **Statistic.** Same-type pairs of certain tokens in the same unit, in lines at least two apart. A(P) counts pairs at
>   gaps that are multiples of P; D(P) = A(P) − ½(A(P−1) + A(P+1)).
> - **Null.** Intervening-length resampling: line lengths permuted within paragraph × line class, chosen by a size gate
>   of 2,100 synthetic draws. Each pair's gap is recomputed; tokens, slots, line distances and own line lengths stay
>   fixed.
> - **Test.** z per P; T = max z; one-sided max-T p, R 4,000.
> - **Data.** H track, P text, line_key skeleton: 21,610 certain tokens, 2,321 lines. Uncertain words hold a count
>   position.
> - **Thresholds.** α 0.0025 per arm; T floors τ_T 4.00 (UP) and 4.15 (UF).
>
> **Calls.**
> - UP (within paragraphs): T +2.43, p 0.229. UF (within pages): T +3.09, p 0.114. Both not PRESENT.
> - Size passed on both arms: 0 of 178 no-key certification runs detected per arm.
>
> **Sensitivity.** Class / random letter carriers in B's place structure, design and certification roles pooled; the
> certification role's S2 label is "certified" (UP 26/30, UF 16/18).
> - Every token keyed, no slip: UP 39/40 at P 5–24, 3/6 at P 32, 1/4 at P 40. UF 24/25 at P 12–96, 3/5 at P 120.
> - Not detected:
>   - word-boundary count slips at η 0.01–0.04 (at most 1/4 per cell; η 0.04 is about the H–F disagreement on words per
>     line);
>   - line-start slips at ε ≥ 0.2 (0/4; ε 0.05 and 0.1 at 1/4);
>   - keys on part of the tokens, λ 0.2–0.5 (0/48 per arm; the boundary lies between 0.5 and 1 and is not resolved);
>   - frequency-balanced tables (UP 0/4).
> - No-message running-count habits were detected at the settings run (lag-24 copying at rate 0.1 and 12-position
>   records, 4/4 per arm), so a PRESENT would not have been a message.
>
> **Limits.**
> - It says nothing about a running key whose count, as the scribe kept it, departs from H's word division at about one
>   word boundary in a hundred or more. That is the expected case for a key written on the scribe's own division.
> - Outside the test:
>   - P < 5 (not measured);
>   - P > 40 with paragraph restarts;
>   - P > 120, including the literal Polygraphia (383 or 384 columns, not checked against the 1518 print);
>   - counts restarting at every line (PHASE_816);
>   - running line-count keys;
>   - keys on glyphs, syllables or other units;
>   - disjoint tables at strong keying (scoped out by C2085).
>
> **Descriptive** (no call). No locked descriptive reached α: the page strata, the alternate-folio halves, and
> transcriber F's transcription laid on H's paragraphs. Neither P̂ (UP 40, UF 116) has divisor or harmonic support.
>
> No exclusion claim. Never "B is not a carrier", "no running key", "no payload" or "no message".

Keep F's UF p 0.033 at P̂ 68, the UF split and the decompositions in the phase record, not in the row. A row is where a
descriptive is most likely to be read as a hint. This is the same reasoning PHASE_816 used to keep Q2 out of its row.

**Scope notes (proposed).**
- **PHASE_816's pending row** (C21xx; its Limits say "Not covered: … running-index keys"):
  > "[Scope (PHASE_817, C21yy): running-word-count keys at P 5–40 within paragraphs and P 5–120 within pages tested,
  > not PRESENT; sensitive only to keys on every token counted exactly on H's word division.]"
- **STATUS_BRIEF §4.** PHASE_816's proposed bullet keeps "running-index keys" under Untested. Replace that item with:
  > "Running-word-count keys: tested at P 5–40 within paragraphs and P 5–120 within pages, not PRESENT, sensitive only to
  > keys on every token counted exactly on H's word division (PHASE_817). Untested: such keys with count slips relative
  > to H's word division (the expected case for a key on the scribe's division), keys on part of the tokens, P < 5,
  > P > 120 (the literal Polygraphia) and running line-count keys."
  - The bullet says "not PRESENT, no exclusion claim".
- **No Tier-0 change.** A not-PRESENT at this sensitivity supports no generator clause.

---

## 5. Findings

### ERROR

**E1. §1's premise about the literal Polygraphia is false as written** (`PRE_REGISTRATION.md` §1, third sub-bullet).
- **The text.** "That cycle is longer than any page of B (median 290 positions), so the literal scheme is invisible to
  a within-page statistic."
- **Where it came from.** The design audit's D11 reasoned from the median page; a median does not bound "any page".
- **Registered token counts contradict it.** f111r has 614 tokens (C1945), f113r 518 (C1944) and f106v 449 (C1943). So
  some pages exceed a 383- or 384-word cycle, and on them a within-page statistic could hold pairs at that gap.
  - I did not recompute page lengths on the P-text skeleton, which may differ somewhat from those row counts.
- **No effect on any call or reading.** §6 places the literal scheme correctly ("P > 120, which includes the literal
  Polygraphia").
- **Fix in the write-up.** Say the literal cycle lies beyond both arms' P ranges. Do not say it is longer than every
  page. If page lengths are wanted, verify them on the skeleton.

No error was found in the calls, the lock checks, the gates as applied, or the code paths that produced the §7 numbers.
I checked:
- `call()`, `score()`, `decompose()` and `uf_split()`;
- the harmonic and divisor indexing;
- the parity reference, which I recomputed from the controls: UP mean −0.043, sd 0.678, range −1.77 to +1.77; UF
  −0.018, 0.446, −1.42 to +1.15, matching §6;
- the halves partition (pairs 2,711 + 1,770 = 4,481 and 12,230 + 11,100 = 23,330);
- the UF split sums (D 6.0 + 26.5 = 32.5, equal to the decomposition's "all").

### WORDING

**W1. "z +0.00" at line distances 2 (UP) and 2–3 (UF) are empty cells.**
- D_obs and every replicate are exactly 0: no pair at those line distances reaches the gaps at P̂ ± 1 (39–41; 115–117).
- `rk817.decompose` sets z to 0 when sd is 0.
- Write "no pairs at that distance reach the gap range", not "no excess at distance 2".
- They also bear on nothing in C2101's D2, which §8 mentions.

**W2. Do not read UF's z at P 40 (+2.71) and P 80 (+2.48) as support for UP's P̂ 40.** There are four reasons:
1. It is chosen after seeing the result.
2. §7.2 defines harmonics per arm at that arm's own P̂.
3. UF contains UP's pairs, so the two are not independent.
4. UF's 116-value profile has about ten |z| > 2, some of them in adjacent ± pairs that the contrast builds in.

The same holds for any pattern in the profile found after the fact. For example, UF's largest z values fall at 8, 40,
80, 88 and 116, all multiples of 4, but the multiples of 4 also include −0.85 (12), −1.14 (36), −1.20 (64) and −1.15
(112). P < 5 was not measured.

**W3. F's UF p 0.033, and the P < 5 sentence beside the parity tilt.**
- **Forking-path risk.**
  - Selective mention. F is one of eight descriptive max-T scans in §7: the other strata ×2, the halves ×4 and F ×2.
  - Post-hoc P. P̂ 68 was not specified in advance, so any later test aimed at P 68, or at F's UF arm, is selected from
    this result.
  - Juxtaposition. Setting F next to half 0's UF P̂ 70, or F's UP P̂ 17 next to H's second-largest UP z at P 17
    (+1.57), would read argmax coincidences in correlated data as agreement.
- **Required wording** (the numbers are all locked or recorded):
  > "On transcriber F's transcription (F's word division and uncertain words, H's paragraph layout; 2,271 lines, 21,093
  > certain words; R 2,000), UP gave T +1.39 (p 0.93, P̂ 17) and UF gave T +3.40 (p 0.033, P̂ 68). Neither reaches
  > α 0.0025 or τ_T, and neither carries a call. F's UF maximum is at a different P from H's (116), and F is a second
  > reading of the same pages, not an independent sample. One of the eight descriptive max-T scans in §7 falling at
  > p ≤ 0.05 is unremarkable under the null: at S0's per-scan rate (5.4% at p ≤ 0.05), the chance of at least one in
  > eight is about 0.36 if they were independent. They are not independent, so this figure is indicative only."
- **Optional additions, both conservative and from recorded numbers:**
  - "H's UF z at P 68 is +0.25";
  - "6 of the 178 no-key certification controls reached UF T ≥ 3.40" (from my control-only check).
- **Report it.** It was declared before the lock (§7.7), so omitting it would be selective. Report it in the
  descriptives table with the other seven scans, never alone and never in the result statement or the row.
- **Parity and the P < 5 sentence.** Do not place §6's P < 5 sentence ("a period-2 alternation … would raise every even
  P") next to B's even tilt as if one explained the other. The tilt lies inside the control range on both arms.

**W4. "Folio halves" are alternate folios.** They are assigned by order of first appearance (i mod 2, `gen816.py:290`),
as in PHASE_816, not the first and second half of the book. Say "alternate-folio halves".

**W5. Do not read agreement of P̂ across descriptives as replication.**
- UP P̂ 40 appears in the full run, the page strata and half 1; UP P̂ 17 in half 0 and in F; UF P̂ 116 under both
  strata.
- Each case reuses the same pairs (strata), takes a subset of them (half 1), or is a near-copy of the same text (F).

**W6. Keep the two sets of sensitivity numbers apart.**
- The CALLS line in the log gives certification-role figures: the H–F point [0, 2] and the smallest λ.
- §6's pooled counts give 0/4 at the H–F point per arm.
- Quote §6's pooled numbers in the result. Use "certified 26/30 / 16/18" only as the S2 label, with §6's qualifier.

**W7. The locked sentence "sensitive … only when every token is keyed and the count is kept exactly on H's word
division" is approximate, in the conservative direction.**
- Line-start slips at ε 0.02 were detected 4/4 (UP; §6 lists only the ε values not detected).
- λ between 0.5 and 1 was not run.
- Keep the sentence verbatim (it is locked). If wanted, add a footnote in the measured-sensitivity block: "ε 0.02:
  UP 4/4 detected; λ between 0.5 and 1 not run". Do not alter the quote.

**W8. o/e at P̂ (1.15, 1.16; half 1's 1.41) are not effect sizes.** They are taken at the selected maximum and are
biased upward.

**W9. The top-five "share of excess" (0.40, 0.38) is a ratio over a chance-level excess** (the
bootstrap-ratio-at-noise-floor prior). If it is reported, give it with the pair share (38%, 34%) and the two z values,
not as a property of B.

**W10. Status line.** `PRE_REGISTRATION.md`'s status still reads "PRE-REGISTRATION v2 … No statistic of B in its own
order has been computed".
- The write-up (INDEX.md) must state that the run was made at the tag. Do not edit the locked file.
- If a note is wanted, put it in INDEX.md, as PHASE_816 did.

**W11. Every statement of the result names each arm with its unit and range:** UP within paragraphs, P 5–40; UF within
pages, P 5–120. "B shows no periodicity" is wrong: P < 5 and P > 120 were not covered, and sensitivity is narrow.

### NOTE

**N1. The "all" z in the decomposition differs from the arm's z.** It is +2.38 against the UP arm's +2.43, and +3.10
against UF's +3.09. The decomposition used R 2,000 and seed + 20; the arm used R 4,000. Cite the arm's z for P̂ and the
decomposition's own "all" z next to its subsets.

**N2. S3 (POSNM) detections, pooled.**
- Lag-24 copier at rate 0.1: 4/4 on both arms.
- Constant-length records at 12: 4/4 on both arms.
- i.i.d. running-key letters: UP 3/4, UF 0/4.
- Report them in the power map. The not-PRESENT reading is silent on them. Do not extend the result to "B has no
  fixed-lag copying or record structure": only lag 24 at rate 0.1 and one record form were run, and count slips would
  dilute them too.

**N3. The parity tilt toward even P on both arms** is within the control range. The arms share pairs. A test of
period 2 to 4 needs carriers at P < 5 and its own controls, which means a new phase.

**N4. Provenance items from the confirmation pass**, for the write-up:
- No resume occurred, and no cut-off file exists (N5, N6).
- The B run depends only on hashed files: `gen816`, `rk817`, `voynich.py`, the transcript, and the verdict, size and
  certification files.
- The smoke switch fails safe (N7).

**N5. Edge location of P̂, from my control-only check.**
- UP: P̂ = 40 in 4 of 178 controls; top tenth 17 of 178 (uniform 17.8). Control T: median 2.08, 95th percentile 3.09,
  maximum 3.41.
- UF: top tenth 20 of 178. Control T: median 2.47, 95th percentile 3.34, maximum 3.79.
- These place B's T values inside the no-key range. This is post hoc and not a registered descriptive: use it, if at
  all, to support "uninformative", never as a new placement claim in the row.

**N6. Top-five order.** `top5_types` is listed in type-id order (`shedy, qokeedy, chedy, ol, qokain`), not by rank.
The same five types are used for both arms.

**N7. F's coverage differs from H's.**
- F lacks 51 of H's lines and, by the confirmation pass, one folio; it has 455 of H's 462 paragraphs.
- F has 112 blockers against H's 22.
- F's word division differs from H's on about 29% of lines.
- These are part of why F is a second reading, not a replicate.

---

## Would need a new phase (not computed here)

- F's or H's z profile compared across transcriptions at any P. F's profile was not stored: `run817.json` holds only
  F's T, p, P̂, pairs and o/e.
- Any test aimed at P 68, at F's UF arm, or at the multiples of 4 that W2 lists. Each would be partly unblinded and
  needs P fixed by an argument made before seeing the result.
- A running-key statistic tolerant of count slips: gap windows, or a count re-synchronised at line starts. Without it,
  §6's "expected case" (η ~ 0.04) cannot be reached.
- The λ boundary between 0.5 and 1.
- Carriers at P 2–4 and a pre-registered parity or period-2 test with its own controls.
- P > 120, and the literal 383/384 cycle on the few pages long enough to hold it (E1).
- Running line-count keys, which need a null that does not fix line distance.
- B's placement among no-key controls as a registered descriptive (N5 is post hoc).
- Halves by quire or hand instead of alternate folios.
- A UF split at P other than P̂, or attribution per paragraph.

**Verdict.**
- The calls were applied exactly as registered: **UP not PRESENT, UF not PRESENT**, S1 passed, every lock check True,
  run once.
- The §6 not-PRESENT reading applies verbatim on both arms; the PRESENT and UF-only readings do not apply.
- No descriptive triggers anything.
- One factual error in §1's premise (E1) does not touch the result.
- Wording items W1–W11 are to be adopted in the write-up.
- Registry: a Tier-2 row as proposed, or a phase record only, at the user's decision.
