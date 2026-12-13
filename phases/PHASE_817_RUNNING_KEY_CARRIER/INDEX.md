# PHASE_817 — Does a Currier B token depend on its running word count? (a running-key carrier test)

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). Registered as C2121 (Tier 2; the scope in the headline). Scope note on C2120; STATUS_BRIEF §4 running-word-count entry. Transcriber F's UF result, the UF split and the decompositions stay in this record, not in the row. Tier 0 unchanged. The status lines below are as recorded at the run.

**Status:** RUN (2026-12-13). Written up after a lean-expert results check (`results/audit/lean_results_check.md`: one
ERROR in the premise, E1; wording W1–W11; notes N1–N7; all adopted). Bookkeeping awaits the user's word.

- **Lock.** Tag `phase817-lock` (4baff90d): pre-registration v2 with its pre-lock changes, 27 input checksums and B's
  skeleton sha256. Before the lock:
  - a lean-expert design audit of v1 (D1–D17, one blocking item; v2 answers it);
  - S0, the size gate and strata choice;
  - the design role (S1 passed, no revision), then the certification (311 runs, 0 errors);
  - a lean-expert confirmation pass (FIX FIRST: B1–B3), the fixes, a re-check (two wording edits, then READY TO
    LOCK), and the smoke.
- **Run.** Once, at the tag, with every lock check True: checksums unchanged, the checksum file equal to the tagged
  copy, tracked inputs equal to the tag, B's skeleton matching. Single process, Idle priority, 12 s. Raw results were
  committed before this write-up (ea89c998).
  - No cut-off occurred: no `run817_cutoff*` file, and no calibration resume (one start per role, 0 carried).
  - The pre-registration's status line still reads "PRE-REGISTRATION v2 … not computed". It is a locked input and is
    not edited; this note records that the run was made at the tag (results check W10).
- **Origin.** The user's carrier-wave idea, continued from PHASE_816 (2026-12-12): a rule system with a payload
  modulated on its free choices, as in Trithemius's *Polygraphia* Book I. PHASE_816 tested tables keyed by place in the
  line. This phase tests tables keyed by the running word count.
- **Compute holds.** The phase ran under a coordinator's schedule:
  - the design audit's script loop made three synthetic checks during a hold (2026-12-13, about 01:03–01:07), recorded
    in the pre-registration's status and in audit E4b;
  - every later run started after the hold was released for this session (06:35);
  - every run was safe to cut off (§9 "Interruptions", added before any run).

## Question

A running-key carrier picks each token from table (running word count) mod P. Same-type tokens then fall at gaps that
are multiples of P more often than chance. Does Currier B show that, within paragraphs (P 5–40) or within pages
(P 5–120)?

Trithemius's own Ave Maria tables cycle through 383 or 384 word columns (Hermes, CEUR-WS Vol-3313 paper 7; 383 there,
384 as commonly cited, not checked against the 1518 print). That cycle lies beyond both arms' P ranges. So the phase
tests short-cycle analogues of the scheme, not the literal scheme.

**Correction of the pre-registration's premise (results check E1).** §1 says the literal cycle "is longer than any page
of B (median 290 positions)". That is false. On the P-text skeleton:
- 25 of B's 80 pages hold at least 384 word positions;
- the longest is f111r with 615 (f108v 566, f111v 561, f103r 525, f113r 518);
- the median is 289.5.

So a within-page statistic at P 383/384 is possible on those pages. The literal scheme is outside this test because
of the P ranges, not because of page length. No call or reading depends on the premise: §6 already lists "P > 120,
which includes the literal Polygraphia" as outside the test.

## Design (PRE_REGISTRATION §2–§5)

- **Pairs.** Same-type pairs of certain tokens in the same unit, in lines at least two apart. The units are:
  - UP: the paragraph, P 5–40;
  - UF: the page, P 5–120.
- **Gap.** gap = (L_a − s) + Σ intervening line lengths + s', the running-count distance between the two tokens.
  Uncertain words hold a count position.
- **Statistic.**
  - H(g) is the histogram of gaps, and A(P) = Σ_m H(mP).
  - D(P) = A(P) − ½(A(P−1) + A(P+1)) is the neighbour contrast.
  - z(P) is taken against the null, and T = max z. The p value is one-sided, from replicate maxima, with R 4,000.
- **Null.** Intervening-length resampling: line lengths permuted within paragraph × line class (first, last, interior),
  and each pair's gap recomputed. Tokens, slots, line distances and the pair's own line lengths stay fixed. S0 chose
  the strata (below).
- **Call (§4).** PRESENT iff p ≤ α 0.0025 and T ≥ τ_T, on an arm that passed S1.
- **Controls (§3; B is never scored).**
  - POS: running-key letter carriers in B's place structure. Class / random hash, table forms (h 1, 8, 32), restarts
    (paragraph, page, global), boundary slips η, line-start slips ε, keyed fraction λ, and frequency-balanced tables.
  - POSNM: no-message running-count habits (i.i.d. letters on the key, a lag-24 copier at rate 0.1, 12-position
    records). These are expected PRESENT.
  - CROSS: message carriers without a running key (place-keyed carriers, the K1 / K2 ciphers, a codebook, Naibbe,
    PHASE_815's cipher).
  - NEG: no-message generators, including Timm's own generator members and the B-like families at 10 draws each.

## Gates

| Gate | Result |
|---|---|
| S0, size and strata choice (`size817.py`; 2,100 synthetic draws in B's skeleton plus 60 weak-key draws, R 400) | Both strata pass size. Pooled over generators and arms: page p ≤ .05 5.8%, p ≤ .01 1.4%; paragraph 5.4%, 1.1%. The weak keys (20 / 30 / 40% keyed) were detected 0 times in either strata, so the tie rule chose paragraph × class. τ_T is UP 4.00 and UF 4.15 (the 99.75th percentile of T, above the Gaussian Bonferroni floor). |
| Design role (`cal817.py design`, 277 runs, R 2,000) | S1 passed on both arms: 0/160 detections; UP p ≤ .01 in 4 runs (the limit is 4), p ≤ .05 in 8.7%; UF 4 runs, 6.9%. No revision. S2: UP 17/20, UF 11/12. |
| Certification (`cal817.py cert`, 311 runs, R 4,000) | **S1 passed on both arms:** 0/178 detections, 0 runs at p ≤ .01; p ≤ .05 in 5.6% (UP) and 4.5% (UF); no family failed; B-like families at most 1/10 (UP) and 2/10 (UF). **S2 certified:** UP 26/30, UF 16/18. Not detected: λ ≤ 0.5, and η ≥ 0.01 at λ 1. |
| Smoke (`PHASE817_SMOKE=1`, within-folio shuffles of B and F) | Every code path ran, including F on H's paragraph layout and the UF split. Both arms not PRESENT on the shuffle. The calls are identical across the two smoke runs. |

## Result (§6 "not PRESENT", applied to both arms; the quoted text is locked)

> **not PRESENT on UP and UF.**
>
> "Same-type pairs in B are not concentrated at multiples of any P in the arm's range beyond the intervening-length
> null and the τ_T floor. The test is sensitive to a running key only when every token is keyed and the count is kept
> exactly on H's word division."

| Arm | Pairs | T | τ_T | p | Call |
|---|---|---|---|---|---|
| UP (same-type pairs within paragraphs, P 5–40) | 4,481 | +2.43 | 4.00 | 0.229 | **not PRESENT** |
| UF (same-type pairs within pages, P 5–120) | 23,330 | +3.09 | 4.15 | 0.114 | **not PRESENT** |

- Both conditions fail on both arms, so neither τ_T nor the α split decides the call; neither arm reaches p ≤ 0.05.
- P̂ (UP 40, UF 116) is descriptive.
- **Method.** Line lengths were permuted within paragraph × line class; the test is one-sided max-T with R 4,000. S1
  passed on both arms.

**Measured sensitivity.** These counts are class / random carriers, design and certification roles pooled. §5 S2
labels the certification role "certified", with UP 26/30 and UF 16/18.
- UP (paragraph restarts, every token keyed, no slip): 39/40 at P 5–24, 3/6 at P 32, 1/4 at P 40.
- UF (page or global restarts, every token keyed, no slip): 24/25 at P 12–96, 3/5 at P 120. Paragraph-restart keys are
  UP's case; UF detected 13/50 of them.
- Line-start slips at ε 0.02 were detected 4/4 (UP). λ between 0.5 and 1 was not run (results check W7; the locked
  sentence above is approximate in the conservative direction).

**Not detected:**
- count slips at word boundaries: η 0.01 (UP 0/4, UF 0/4), η 0.02 (UP 1/4, UF 0/4) and η 0.04 (0/4 each). η 0.04 is
  about the H–F disagreement on words per line (29% of B lines);
- line-start slips: ε 0.05 and 0.1 (UP 1/4 each), ε 0.2 and 0.3 (0/4);
- keys on part of the tokens: λ 0.2–0.5 at every η (0/48 per arm at its own grid point: P 24 with paragraph restarts for
  UP, P 80 with page restarts for UF; 4 λ × 3 η × 4 runs). The λ boundary lies between 0.5 and 1 and is not resolved.
  Keys that mark only some tokens (e.g. one per line) behave as small λ;
- frequency-balanced tables (UP 0/4, P 24 with paragraph restarts; UF not tested in its scope).

**What a negative does not cover.** A not-PRESENT says nothing about a running key whose count, as the scribe kept it,
departs from H's word division at about one word boundary in a hundred or more. Given the H–F disagreement, that is the
expected case for a key written on the scribe's own division.

Never "B is not a carrier", "no running key", "no payload", "no message" or "B shows no periodicity" (W11).

**Outside the test** (no carrier run):
- P < 5. Not measured, rather than invisible: a key at P 2–4 would raise z at its multiples in range, and a period-2
  alternation across line breaks would raise every even P;
- P > 40 with paragraph restarts, and P > 120, which includes the literal Polygraphia;
- counts restarting at every line (PHASE_816);
- running line-count keys (invisible by construction: IL fixes line distance);
- keys on glyphs, syllables or other units;
- nulls that do not advance the counter;
- disjoint tables at strong keying (§1, scoped out by C2085).

**No-message habits (S3, power map; the not-PRESENT reading is silent on them).**
- Detected at the settings run: the lag-24 copier at rate 0.1 (4/4 per arm) and 12-position records (4/4 per arm).
- i.i.d. letters on the key: UP 3/4, UF 0/4.
- Do not extend the result to "B has no fixed-lag copying or record structure". Only one setting of each was run, and
  count slips would dilute them too (N2).

## Locked descriptives (§7; no call on any of them; none is a pre-registered trigger)

| Item | Value | May read | May not read |
|---|---|---|---|
| UP profile | P̂ 40, the top of UP's range; z +2.43; A 103 against a null mean of 89.3 | The argmax of a profile with no call. In the 178 no-key controls P̂ fell at UP's top P in 4 runs (uniform 4.9), so an edge P̂ is uninformative (control-only check, N5). | A period of 40 or "beyond 40", or a hint of a key at P 40, where sensitivity is 1/4. The o/e at P̂ (1.15) is taken at the selected maximum and is not an effect size (W8). |
| UF profile | P̂ 116; z +3.09; A 177 against a null mean of 152.9 | As for UP. | A period of 116, 58 or 29. |
| Harmonics and divisors (§7.2) | UP: 2P̂ and 3P̂ out of range; divisors 5 −0.56, 8 +1.19, 10 −0.12, 20 −0.73. UF: out of range; divisors 29 −0.31, 58 +1.06 | Neither P̂ has divisor support, and no harmonic is testable. | UF's z at P 40 (+2.71) and P 80 (+2.48) as harmonics of UP's P̂. That would be post hoc and on shared pairs. The same holds for any pattern found after the fact, such as multiples of 4 (W2). |
| Parity (§7.3) | UP: mean z even +0.216, odd −0.157, contrast (odd − even) −0.373; 56 of 178 controls at or below, 122 at or above. UF: +0.208, −0.212, −0.420; 28 at or below, 150 at or above | Both arms lean toward even P. Both contrasts lie inside the control range (UP −1.77 to +1.77; UF −1.42 to +1.15). The arms share pairs. | A period-2 alternation, or its absence. Do not set §6's P < 5 sentence beside this tilt (W3). |
| Minimum z (§7.3) | UP −1.87 at P 18; UF −3.03 at P 89 | Recorded. | An "anti-period" or a deficit: the test is one-sided, and UF's −3.03 sits beside +2.69 at P 88 (the contrast's zig-zag). |
| Decomposition at P̂ (§7.4; R 2,000) | UP at P 40: all +2.38; same slot +2.03 (482 pairs); last–last +0.15 (48); other +1.78 (3,951); distance 3 +0.60 (708); distance ≥ 4 +2.31 (2,688); without the top five types +1.94; 1/(m − 1) weights +2.93. UF at P 116: all +3.10; same slot +2.86 (2,675); last–last +0.63 (208); other +2.08 (20,447); distance ≥ 4 = all; without the top five +2.34; 1/(m − 1) +0.41 | Arithmetic only. At the selected P the excess sits mostly in pairs at least 4 lines apart. | Mechanism or artefact: these decompositions diagnose a PRESENT and here diagnose nothing. At line distance 2 (UP) and 2–3 (UF), no pairs reach the gap range: these are empty cells, not null results (W1). The top-five share of the excess (0.40, 0.38) is a ratio over a chance-level excess; the top five hold 38% and 34% of the pairs (W9). The arms' 1/(m − 1) results move in opposite directions. "All" differs from the arm's z by R and seed (N1). |
| Other strata, page × class (§7.5; R 2,000) | UP: T +2.43, p 0.232, P̂ 40, profile correlation +0.949. UF: T +2.26, p 0.724, P̂ 116, +0.828 | The same pairs under another null give a correlated profile. | "Robust across strata", or agreement of P̂ as a replication (W5). |
| Alternate-folio halves (§7.6; R 2,000) | Half 0: UP T +2.28, p 0.321, P̂ 17; UF T +2.50, p 0.491, P̂ 70. Half 1: UP T +2.74, p 0.114, P̂ 40; UF T +2.53, p 0.483, P̂ 106 | No half reaches α. P̂ differs between the halves in both arms. | The halves alternate folios in order of first appearance; they are not the first and second half of the book (W4). Half 1's P̂ 40 is not a replication: it uses a subset of the same pairs. |
| Transcriber F (§7.7; R 2,000) | F's word division and uncertain words on H's paragraph layout: 2,271 lines (2,270 with an H key), 455 of H's 462 paragraph openings, 21,093 certain words. UP: T +1.39, p 0.93, P̂ 17. UF: T +3.40, p 0.033, P̂ 68 | See the wording below the table. | "Nominally significant", "suggestive", "a trend", "stronger on F", "F is closer to the scribe's count" or "F replicates H". |
| UF split at P̂ 116 (§7.8; R 2,000) | Same-paragraph pairs z +1.68 (D 6.0 against a null mean of 0.06; 4,481 pairs, equal to UP's set). Cross-paragraph pairs z +2.67 (D 26.5 against −4.13; 18,849 pairs) | Both subsets lie above their null means at the selected P. The cross-paragraph subset holds 81% of the pairs. | §6 uses the split only to attribute a UF-only PRESENT, so here it attributes nothing. Never "the UF excess is cross-paragraph". |

**Transcriber F, the required wording (W3).** "On transcriber F's transcription (F's word division and uncertain words,
H's paragraph layout; 2,271 lines, 21,093 certain words; R 2,000), UP gave T +1.39 (p 0.93, P̂ 17) and UF gave T +3.40
(p 0.033, P̂ 68). Neither reaches α 0.0025 or τ_T, and neither carries a call. F's UF maximum is at a different P from
H's (116), and F is a second reading of the same pages, not an independent sample. One of the eight descriptive max-T
scans in §7 falling at p ≤ 0.05 is unremarkable under the null: at S0's per-scan rate (5.4% at p ≤ 0.05), the chance of
at least one in eight is about 0.36 if they were independent. They are not independent, so this figure is indicative
only." H's UF z at P 68 is +0.25. 6 of the 178 no-key certification controls reached UF T ≥ 3.40.

**Placement among the controls** (post hoc, control-only; not a registered descriptive; N5). No-key certification
controls:
- UP T: median 2.08, 95th percentile 3.09, maximum 3.41. B's 2.43 lies inside.
- UF T: median 2.47, 95th percentile 3.34, maximum 3.79. B's 3.09 lies inside.

This supports "uninformative" only.

## Registry decision (delegated to Claude 2026-12-10; applied at bookkeeping on the user's word)

**A new Tier-2 row** (measurement; pre-registered negative with scoped sensitivity), following PHASE_816's precedent.
The scope sits in the headline, so that registry compression cannot drop it.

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
>   - P > 120, including the literal Polygraphia (383 or 384 columns, not checked against the 1518 print), which fits
>     within 25 of B's 80 pages;
>   - counts restarting at every line (PHASE_816);
>   - running line-count keys;
>   - keys on glyphs, syllables or other units;
>   - disjoint tables at strong keying (scoped out by C2085).
>
> **Descriptive** (no call). No locked descriptive reached α: the page strata, the alternate-folio halves, and
> transcriber F's transcription laid on H's paragraphs. Neither P̂ (UP 40, UF 116) has divisor or harmonic support.
>
> No exclusion claim. Never "B is not a carrier", "no running key", "no payload" or "no message".

- **Kept out of the row:** F's UF p 0.033, the UF split and the decompositions stay in this phase record, for the same
  reason PHASE_816 kept Q2 out of its row.
- **Scope notes.**
  - On PHASE_816's pending row, whose Limits say "Not covered: … running-index keys": "[Scope (PHASE_817, C21yy):
    running-word-count keys at P 5–40 within paragraphs and P 5–120 within pages tested, not PRESENT; sensitive only to
    keys on every token counted exactly on H's word division.]"
  - STATUS_BRIEF §4 (replacing "running-index keys" under Untested): "Running-word-count keys: tested at P 5–40 within
    paragraphs and P 5–120 within pages, not PRESENT, sensitive only to keys on every token counted exactly on H's word
    division (PHASE_817). Untested: such keys with count slips relative to H's word division (the expected case for a
    key on the scribe's division), keys on part of the tokens, P < 5, P > 120 (the literal Polygraphia) and running
    line-count keys." Not PRESENT; no exclusion claim.
- **No Tier-0 change.** A not-PRESENT at this sensitivity supports no generator clause.

## Notes for the record

- **Provenance (confirmation pass N5–N7).**
  - The calibration's resume guard hashed only modules loaded by the main process. No resume occurred, so every control
    result comes from one code version.
  - The B run depends only on checksummed files: `gen816`, `rk817`, `voynich.py`, the transcript, and the verdict, size
    and certification files.
  - Any non-empty `PHASE817_SMOKE` selects the smoke, which fails safe.
- **Choices the v2 text left open, resolved in code** (confirmation pass NOTES):
  - S0 "detections" are UP p ≤ 0.0025 without τ_T. τ_T is defined only after the strata choice.
  - An S1 "family" is unit|key, plus the plant for MIN-D.
  - The smallest-λ cells have n 2 per role.
  - The movable rule dropped no scramble: shares 0.99995, 0.9992 and 0.9842.
- **τ_T was load-bearing in design.** `timm813 ts_position` reached p 0.0025 on UP with T 3.76 < 4.00. `mind R2L P11`
  reached T 4.11 on UF (p 0.0045).
- **The smoke's UF parity contrast** (+1.18 on a within-folio shuffle of B) ranked above all 178 certification controls.
  The confirmation pass judged it one extreme draw (controls centre on 0; Q4). B's own contrasts (−0.37, −0.42) lie
  inside the control range.

## Would need a new phase (not computed here; results check)

- A running-key statistic tolerant of count slips: gap windows, or a count re-synchronised at line starts. Without it,
  §6's "expected case" (η about 0.04) cannot be reached. This is the main open item for the carrier idea.
- The λ boundary between 0.5 and 1.
- P > 120, and the literal 383/384 cycle on the 25 pages long enough to hold it.
- Carriers at P 2–4, and a pre-registered parity or period-2 test with its own controls.
- Running line-count keys, which need a null that does not fix line distance.
- Any test aimed at P 68, at F's UF arm, or at the multiples of 4. Each would be partly unblinded and needs P fixed by
  an argument made before seeing the result.
- F's and H's z profiles compared across transcriptions (F's profile was not stored).
- Halves by quire or hand instead of alternate folios; B's placement among no-key controls as a registered descriptive.

## Scripts and runtimes

| Script | Role | Runtime |
|---|---|---|
| `scripts/rk817.py` | statistic, null, decomposition (library) | — |
| `scripts/gen817.py` | running-key carriers, POSNM, new NEG generators (library) | — |
| `scripts/checks/gencheck817.py` | pre-run generator check (no scoring of B) | about 1 min |
| `scripts/size817.py` | S0, the size gate and strata choice | 799 s (4 workers) |
| `scripts/cal817.py design` / `cert` | calibration roles | 361 s / 409 s (4 workers) |
| `scripts/certify817.py design` / `cert` | design tables, certification verdict | seconds |
| `PHASE817_SMOKE=1 scripts/run817.py` | smoke (within-folio shuffles of B and F) | 11 s (v1), 13 s |
| `scripts/run817.py` | the locked run on B | 12 s |

## Files

- `PRE_REGISTRATION.md` (locked at `phase817-lock`), with the design-audit and confirmation-pass disposition tables.
- `results/size817*.json` and `_log.txt`; `results/cal817_{design,cert}*`; `results/design817_tables*`;
  `results/cert817_verdict*`; `results/run817_smoke*` (v1 and the final smoke); `results/run817*` (the locked run);
  `results/input_checksums817.json`; `results/checks/gencheck817.json`.
- `results/audit/`:
  - `lean_design_audit_v1.md` (checks in `checks/`);
  - `lean_confirmation_pass.md`, with its addendum (checks in `checks/confirmation/`);
  - `lean_results_check.md`.
