# PHASE_817 — Does a Currier B token depend on its running word count? (a running-key carrier test)

**Status:** PRE-REGISTRATION v2 (2026-12-13). Answers the lean-expert design audit of v1
(`results/audit/lean_design_audit_v1.md`, D1–D17; dispositions at the end).
- **v1 (commit a7e53d40).** The draft audited.
- **v2 pre-lock changes (2026-12-13),** after S0, the design and certification roles and the lean-expert confirmation
  pass (`results/audit/lean_confirmation_pass.md`):
  - readings tightened: §6 not-PRESENT replaced with the measured sensitivity (B2), UF-only reworded (B3), parity clause
    added (N3);
  - §7 item 7 implemented as registered, with H's paragraph layout on F's lines (B1);
  - §7 item 8 added, and B's parity rank added to item 3;
  - the run817 JSON is written after the calls (§9).
  - No rule, threshold, statistic, null or control changed. No statistic of B in its own order has been computed.
- **Blindness.** Currier B's token order has not been scored by any statistic of this phase. The audit's checks used B's
  skeleton, the transcribers' word counts per line and synthetic tokens only (§8).
- **Compute hold.** During the audit, a coordinator's hold arrived (2026-12-13, about 01:01). The audit's loop ran three
  more synthetic checks between about 01:03 and 01:07, which the audit records in E4b. They held no B token.

## 1. Question, origin and scope
- **Origin.** This is the user's carrier-wave idea, as in PHASE_816: a rule system with a payload modulated on its free
  choices, after Trithemius's *Polygraphia*.
  - PHASE_816 tested tables keyed by place in the line and found them not PRESENT at measured sensitivity.
  - Its limits named, as untested, a table chosen by a running count that does not restart at every line.
  - The user asked for this test on 2026-12-13 ("yeah set up 817").
- **The historical scheme and what is tested.** In the *Polygraphia*, Book I (the "Ave Maria" tables), each message
  letter is written as a word from the next column in a fixed sequence of 24-word columns.
  - Book I has 383 columns by Hermes's count (CEUR-WS Vol-3313, paper 7), or 384, the commonly cited figure. Not checked
    against the 1518 print.
  - That cycle is longer than any page of B (median 290 positions), so the literal scheme is invisible to a within-page
    statistic.
  - This phase tests short-cycle analogues: P 5–40 within paragraphs and P 5–120 within pages (design audit D11).
- **Signature.** Let table c = (running word count) mod P. Two occurrences of one type then share a table more often
  than chance, so same-type pairs fall at gaps that are multiples of P more often than chance.
  - For tokens in lines a < b, the gap is (L_a − s) + Σ_{a<k<b} L_k + s'. It depends on the exact lengths of the lines
    between them.
  - B's skeleton couples line lengths: neighbouring lines are serially correlated, and a pair's own line length
    predicts the length between them (audit E1, E2).
  - A token whose identity depends on its own line or paragraph is therefore associated with the intervening count
    through the skeleton. The null below is built and checked for that (§2, §5 S0; D3).
- **Q (confirmatory).** Are B's same-type pairs concentrated at multiples of a period P, beyond the intervening-length
  null and beyond the certified no-key controls? Two arms: within paragraphs (UP, P 5–40) and within pages (UF, P 5–120).

**Scoped out at design (no new B measurement):**
- **Disjoint tables, at strong keying (λ near 1).** Each type sits in one table, with P ≥ 2.
  - Within a counting unit, this forbids same-type pairs at any gap that is not a multiple of P, gap 1 included.
  - B's identical adjacent repeats are at chance (C2085, log O/E +0.03; C2083's P2), and most adjacent pairs lie in one
    line, so strong disjoint keying is excluded.
  - Weak disjoint keying (most slots free) is not tested (design audit D6).
- **Trithemius's tabula recta at the letter level.** A running shift of each letter by its index works inside words.
  It is outside a word-count statistic and is not tested.
  - A full-cycle shift flattens the glyph unigram distribution and every per-position glyph distribution. B's are
    strongly non-uniform.
  - A **word-level** shift (every glyph of word n shifted by n mod N) makes type identity depend on n mod N. That is a
    table form with N tables, and it is inside this test for N in 5–120 (design audit D5).
- **Place keys** (the count restarts at every line) were PHASE_816's test.

## 2. Statistic and null (`scripts/rk817.py`)
- **Units and layout.** B's P-text skeleton as in PHASE_816:
  - H track, P placement;
  - uncertain words are blockers that still hold a count position;
  - lines are keyed by line_key, in transcript order;
  - 2,321 lines, 21,632 positions, 21,610 certain.

  A paragraph opens at a line holding a paragraph-initial token, or at a page change. Line classes: F (first line of a
  paragraph), L (last line of a paragraph of two or more lines), I (interior).
- **Pairs.** Same-type pairs of certain tokens (exact string) in the same unit, in lines **at least two apart**.
  - Pairs in one line or in adjacent lines have no intervening line. Their gap is identical in every replicate, so
    they cancel from z exactly and are left out.
  - All power therefore comes from pairs at least two lines apart. A and the o/e exclude the other pairs on both sides
    (D12).
- **Definitions.**
  - **H(g)** = pairs at gap g;
  - **A(P)** = Σ_{m≥1} H(mP);
  - **D(P)** = A(P) − ½(A(P−1) + A(P+1)). This neighbour contrast cancels smooth gap structure (drift, burstiness,
    line-length regularity) to first order.
- **Null IL (intervening-length resampling).** Each replicate permutes line lengths within strata and recomputes every
  pair's gap with the permuted lengths in place of the intervening lines' own. The pair set, each token's line and
  slot, the pair's line distance and its own line lengths stay fixed.
  - **Strata:** page × class or paragraph × class, chosen by S0's rule (§5) before any control is scored.
  - **Assumption:** given each token's own line and slot, its identity is independent of how the intervening lengths
    are arranged.
  - The paragraph strata keep more of the skeleton's length coupling: corr(own L, intervening L) is +0.73 observed,
    +0.48 under page strata and +0.68 under paragraph strata (D3).
- **z(P)** = (D_obs(P) − mean_r D_r(P)) / sd_r D_r(P).
- **T** = max_P z(P) over the arm's range.
- **p** = (1 + #{r : T_r ≥ T_obs}) / (R + 1), with each replicate's own maximum T_r scored against the same mean and sd.
  One-sided.
- **τ_T** (S0, §5): an absolute floor on T, because the replicate p runs slightly hot.
- **R.** 2,000 in the design calibration; 4,000 in the certification and on B.
- **Code checks already run (synthetic tokens in B's skeleton; no control, no B).**
  - **600 i.i.d. Zipf draws (R 400).** Per-P z has mean within ±0.15 and sd 0.98. Per-P rates at the 5%, 1% and 0.1%
    levels are 5.1–5.2%, 1.0–1.1% and 0.11–0.12%.
  - **Max-T p.** p ≤ 0.05 in 5.3% (UP) and 6.2% (UF); p ≤ 0.2 in 22.8% and 24.2%; p ≤ 0.01 in 1.5% and 1.3%.
  - **Design audit E4 (six generators with slot-, edge-, palette- and line-length-dependent vocabulary, much stronger
    per type than B's; 30 draws each, R 200, page strata).** p ≤ 0.05 in 6.1% and p ≤ 0.01 in 1.7% of arm-runs. No
    per-P bias, and no even/odd artefact.
  - **E4b (paragraph strata, three of the generators).** 8.9% and 2.2%, against 7.8% and 2.8% under page strata.
  - **E5.** Weak keys (λ 0.05 and 0.10 at P 24) are not detected.

## 3. Controls (`scripts/gen817.py`, `scripts/cal817.py`; Currier B is never scored)
All controls are laid into B's skeleton unless they bring their own:
- texts;
- PHASE_779's MIN-D;
- PHASE_775's (folio, line) skeleton for M1 and the Timm port (11 merged line keys, declared);
- PHASE_812's skeleton for PHASE_813's Timm members.

**POS: running-key letter carriers** (`gen817.running_key`).
- **Units.** Hidden units are a plaintext's letters, one per certain slot (PHASE_816's letter stream). A counter runs
  over every word position and restarts at each paragraph, at each page, or never. The slot table is c = n mod P.
- **class / random** (the carrier wave). Each table hashes B's vocabulary into 26 letter classes at random. A slot with
  letter u takes a token from B's list at its exact slot, restricted to class u under its table, with B's place counts
  as weights. Type frequency is modulated by the table, by 26·f(u); the place structure is B's own.
- **class / balanced** (the declared blind spot). Each letter class carries B mass in proportion to the letter's
  frequency, so type frequencies do not depend on the table. It is expected not to be detected.
  - Equal type marginals per table are invisible to any same-type pair statistic, except through plaintext repetition.
  - This is the form an encoder imitating a natural surface would most likely produce (D9).
- **table** (Polygraphia-like). Each table holds 26 letters × h distinct words drawn from B's global list by frequency;
  no place structure. h ∈ {1, 8, 32}.
- **Counter noise (D1).** These model the scribe's count measured through H's word division.
  - Boundary slips: at each word boundary, with probability η the count shifts by ±1 for the rest of the unit;
    η ∈ {0.01, 0.02, 0.04}. η 0.04 is about the H–F disagreement on words per line (29% of B lines; audit E3).
  - Line-start slips: ε ∈ {0.02, 0.05, 0.1, 0.2, 0.3}.
- **Keyed fraction (D2).** λ ∈ {0.2, 0.3, 0.4, 0.5} crossed with η ∈ {0, 0.02, 0.04}. Each slot is free with probability
  1 − λ (a token from B's place list; the letter is dropped; the counter still advances).
- **Periods and restarts.**

  | Arm scope | Restart | Design P | Certification P |
  |---|---|---|---|
  | UP | paragraph | 5, 8, 12, 24, 40 | 6, 10, 16, 24, 32 |
  | UF | page | 24, 60, 96 | 48, 80, 120 |
  | UF | global | 24, 96 | 48, 120 |

  - **λ × η grid:** at P 24 (paragraph restart) and P 80 (page restart).
  - **Restart × arm (D7 f):** page and global restarts at P 12 (design) and P 16 (certification).
- **POSNM: running-count dependence without a message (expected PRESENT).**
  - class / random with an i.i.d. letter stream;
  - a lag-k copier: a habit3 stream with each certain token replaced, with probability 0.1, by the token 24 positions
    earlier in the running count;
  - constant-length records: every 12th running position from a five-type record-initial vocabulary (D7 d).

**CROSS: message present, no running key** (expected not PRESENT):
- PHASE_816's place-keyed carriers: letters keyed KI, KB or KZ (h 1 and 8), and words keyed KI or KB (h 1);
- PHASE_775's K1 and K2 keyed ciphers and the plain codebook;
- Naibbe GV1;
- PHASE_815's cipher in real order, with full and with junction-only steering.

**NEG: no message** (expected not PRESENT).
- **PHASE_816's NEG set:**
  - habit chains; M1; the Timm port;
  - position chains of orders 1 and 2, keyed KI, KB or KBL;
  - line-register plants;
  - MIN-D variants, and MIN-D with the P1, P2, P10, P7 and P11 plants;
  - PHASE_815's cipher with shuffled letters;
  - four texts with their own line breaks.
- **Timm & Schinner's own generator:** PHASE_813's stored members (ts_page, ts_position, ts_align100; five each).
- **New in v2 (D7):**
  - **length chain:** cross-fitted, by own line-length bin × KIL place × line class;
  - **paragraph register by mean line length:** cross-fitted, by register × KIL place;
  - **scrambles that keep the last slot:** (section × line type, KIL), (folio, KIL) and (folio, line-length bin, KIL).
    A scramble whose movable share is under 0.9 is dropped from S1, and listed.
- **B-like families, 10 draws each per role:** MIN-D R2L, poschain order 2 KBL, register KBL, the length chain and the
  paragraph register.

**Roles.** Design and certification use disjoint plaintext ranges and fresh seeds, and the run refuses overlapping
ranges.
- The four letter texts appear in both roles, at disjoint ranges.
- Naibbe and PHASE_815's cipher use the same plaintexts in both roles, so their certification runs are not independent
  of the design (declared).

## 4. Calls (`scripts/run817.py`)
- **α = 0.0025 per arm** (family 0.005, Bonferroni over UP and UF; UF contains UP's pairs, so this is conservative).
- **PRESENT** on an arm if p ≤ α **and** T ≥ τ_T, and the arm passed S1.
- **not PRESENT** otherwise, if the arm passed S1. Its sensitivity is stated per §5.
- **DESCRIPTIVE** (no call) if the arm failed S1.

## 5. Gates and certification (rules fixed here, before any control is scored)
- **S0, the size gate and the strata choice** (`scripts/size817.py`; synthetic tokens in B's skeleton only).
  1. **Draws.** 350 draws for each of audit E4's six generators (2,100 draws) and 20 draws for each weak key (λ 0.2,
     0.3, 0.4 at P 24). R 400, scored under both strata.
  2. **Size.** A strata passes if, pooled over generators and arms, p ≤ 0.05 holds in ≤ 7.5% and p ≤ 0.01 in ≤ 2.5% of
     arm-runs.
  3. **Choice.** Among passing strata, the one with more UP detections on the weak keys; a tie goes to paragraph ×
     class. If neither passes, the phase stops for a redesign.
  4. **Floor.** τ_T per arm = max(99.75th percentile of T over the size draws, Gaussian Bonferroni z*: 3.81 UP, 4.09 UF).

  The other strata is reported on B as a locked descriptive (§7).
- **S1 (size on controls), per arm, over the NEG and CROSS runs.**
  - At most 2 detections (p ≤ α and T ≥ τ_T).
  - At most 4 runs with p ≤ 0.01.
  - At most 10% of runs with p ≤ 0.05.
  - No family with two runs at p ≤ 0.01.
  - Each B-like family (10 draws) has at most 3 runs at p ≤ 0.05.

  A failure in the design role leads to a logged design revision; at most two revisions are allowed, and the
  certification role is untouched by them. A failure in the certification makes the arm DESCRIPTIVE.
- **S2 (sensitivity), per arm.**
  - **In-scope class:** class / random letter carriers with λ 1, η 0, ε 0, P in the arm's range, and restart paragraph
    (UP) or page / global (UF).
  - **Certified** if the detection rate is ≥ 0.8; otherwise **measured**, with the rate stated.
  - **Also stated:**
    - the H–F-matched point (λ 1, η 0.04);
    - the smallest λ detected in ≥ 80% of runs, at η 0 and at η 0.04 (P 24 paragraph for UP, P 80 page for UF);
    - the restart × arm table;
    - the full power map.
- **S3.** The POSNM detections, recorded. They make the reading's non-message clause necessary.

## 6. Pre-written readings
- **PRESENT on UP (or on both arms), P̂ descriptive.**
  > "In H's word division, same-type pairs of Currier B fall at gaps that are multiples of P̂ more often than the
  > intervening-length null allows (z, p, τ_T) and more than the certified no-key controls do (named)."

  - **Parity clause** (confirmation pass N3). Sometimes the z profile is raised on all even P (or all odd P) rather
    than at P̂ and its multiples and divisors. Then the excess is a gap-parity effect: a period-2 alternation, or its
    opposite. P̂ is not read as a period (§7 items 2–3).
    - The parity contrast is mean z on odd P minus mean z on even P.
    - Its reference is the 178 certification NEG / CROSS runs: UP mean −0.04, sd 0.68, range −1.77 to +1.77; UF mean
      −0.02, sd 0.45, range −1.42 to +1.15.
  - A running-key carrier makes this signal. Running-count habits without a message make it too:
    - fixed-lag copying in running text;
    - a cycle that does not reset at line breaks;
    - formulaic records of near-constant word count with recurring record-initial words;
    - re-lineation from an exemplar whose lines held a regular word count;
    - the skeleton's length coupling, unless §7's decompositions exclude it.
  - So PRESENT is not a message, not a decipherment and not a cipher. Any mechanism reading is echo-class and needs the
    user's sign-off.
- **PRESENT on UF only** (confirmation pass B3).
  > "Same-type pairs within pages fall at gaps that are multiples of P̂ more often than the intervening-length null
  > allows (z, p, τ_T) and more than the certified no-key controls do (named). The within-paragraph arm (P 5–40) does
  > not detect it."

  - The excess lies in one of two places, and §7 item 8 says which; neither is read without it:
    - in pairs across paragraphs of a page: a count, or a habit, continuous across paragraph breaks;
    - in pairs within paragraphs at P̂ > 40, which UP's range does not cover.
  - The same non-message clause applies, and UP's not-PRESENT is stated with it.
- **not PRESENT (arm X)** (confirmation pass B2; the §5 rule and the S2 label are unchanged).
  > "Same-type pairs in B are not concentrated at multiples of any P in the arm's range beyond the intervening-length
  > null and the τ_T floor. The test is sensitive to a running key only when every token is keyed and the count is
  > kept exactly on H's word division."

  - **Measured sensitivity.** These counts are class / random carriers, design and certification roles pooled. §5 S2
    labels the certification role "certified", with UP 26/30 and UF 16/18.
    - UP (paragraph restarts, every token keyed, no slip): 39/40 at P 5–24, 3/6 at P 32, 1/4 at P 40.
    - UF (page or global restarts, every token keyed, no slip): 24/25 at P 12–96, 3/5 at P 120. Paragraph-restart keys
      are UP's case; UF detected 13/50 of them.
  - **Not detected:**
    - count slips at word boundaries: η 0.01 (UP 0/4, UF 0/4), η 0.02 (UP 1/4, UF 0/4) and η 0.04 (0/4 each). η 0.04 is
      about the H–F disagreement on words per line (29% of B lines);
    - line-start slips: ε 0.05 and 0.1 (UP 1/4 each), ε 0.2 and 0.3 (0/4);
    - keys on part of the tokens: λ 0.2–0.5 at every η (0/48 per arm at its own grid point: P 24 with paragraph restarts for UP, P 80 with
      page restarts for UF; 4 λ × 3 η × 4 runs). The λ boundary lies between 0.5 and 1 and
      is not resolved. Keys that mark only some tokens (e.g. one per line) behave as small λ;
    - frequency-balanced tables (UP 0/4, P 24 with paragraph restarts; UF not tested in its scope).
  - **What a negative does not cover.** A not-PRESENT says nothing about a running key whose count, as the scribe kept
    it, departs from H's word division at about one word boundary in a hundred or more. Given the H–F disagreement,
    that is the expected case for a key written on the scribe's own division.
  - Never "B is not a carrier", "no running key", "no payload" or "no message".
  - Outside the test (no carrier run):
    - P < 5. Not measured, rather than invisible: a key at P 2–4 would raise z at its multiples in range, and a period-2
      alternation across line breaks would raise every even P;
    - P > 40 with paragraph restarts, and P > 120, which includes the literal Polygraphia;
    - counts restarting at every line (PHASE_816);
    - running line-count keys (invisible by construction: IL fixes line distance);
    - keys on glyphs, syllables or other units;
    - nulls that do not advance the counter;
    - disjoint tables at strong keying (§1, scoped out by C2085).

## 7. Locked descriptives on B (same run; no call)
1. **Profile.** The z(P) profile of each arm, P̂, and the observed / null-mean A at P̂.
2. **Harmonics and divisors.** z at 2P̂ and 3P̂ (when in range), and at the divisors of P̂ that are ≥ 5 (D13).
3. **Parity.** Mean z on even P and on odd P, and the two-sided minimum z with its P. Also B's rank on the parity
   contrast (mean z on odd P minus mean z on even P) among the 178 certification NEG / CROSS runs (confirmation pass
   N3).
4. **Decomposition of D(P̂)** (R 2,000, D10):
   - by pair kind: same slot from the line start, last slot to last slot, other;
   - by line distance: 2, 3, ≥ 4;
   - without the five most paired types, and the top five's share of the excess;
   - with per-pair weights 1/(m − 1), where m is the type's tokens on the page.
5. **The other strata's profile** (R 2,000): T, p, P̂, and the correlation of the z profiles.
6. **Folio halves** (by order of first appearance, as in PHASE_816): T, p and P̂ per half (R 2,000).
7. **Transcriber F's transcription** (D1), scored the same way (R 2,000): T, p, P̂. It is a second view of B, declared
   here before the lock.
   - F's rows carry no paragraph marks. F's lines therefore take the paragraph layout of H's lines, matched by line key
     (confirmation pass B1); F's word division and uncertain words are kept.
   - An F line with no H key stays in the preceding paragraph. The log gives the counts.
8. **UF split at P̂** (R 2,000; confirmation pass B3): z of D(P̂) over UF's same-paragraph pairs and over its
   cross-paragraph pairs, under the chosen strata.

## 8. Exposure and blindness
- **Skeleton and marginals.** B's skeleton (positions, line lengths, paragraph and line classes) fed the code checks
  and the carriers. B's per-place and global token counts feed the carriers: a position marginal, the exposure class of
  PHASES 775 and 816.
- **Design-stage facts (audit E1–E3).** These are skeleton and word-count properties, with no token identities:
  - 462 paragraphs; F/L/I classes 462/459/1,400 lines;
  - line length mean 9.32, sd 2.48;
  - residual line length, lag-1 correlation within paragraphs 0.38 (interior lines 0.52);
  - corr(own L, intervening L) +0.73;
  - H–F word count disagreement on 29.4% of lines.
- **Synthetic results.** E4, E4b and E5 (§2).
- **Known B facts used at design:**
  - C2085's adjacent-repeat rate (registered);
  - B's skeleton sizes;
  - C2101's D2 (nothing detected two or three lines back for line-initial glyphs, bounded), which touches same-slot
    pairs at line distances 2–3 (D16).
- **Not computed.** No pair, gap or periodicity statistic has been computed on B's tokens.

## 9. Procedure
1. S0 (`size817.py`), after the coordinator's hold is cleared.
2. Design calibration (`cal817.py design`), then the design tables (`certify817.py design`). If S1 fails, a logged
   revision follows (at most two).
3. Certification (`cal817.py cert`); `certify817.py cert` applies S1 and S2 mechanically.
4. Confirmation pass (lean-expert), smoke (`PHASE817_SMOKE=1 run817.py`), lock (tag `phase817-lock`, input checksums).
5. One run on B (`run817.py`). Raw results are committed, then a lean results check, then the write-up.

Interruptions (added 2026-12-13, before any run, for a scheduled power-off; no rule above changes). Every run is
seeded per draw or per control, so a repeat computes the same numbers.
- `size817.py` keeps its interim rows in `size817_rows.partial.json` and writes `size817.json` only at the end
  (atomically). A cut-off run is rerun whole; it refuses to start over a completed `size817.json`.
- `cal817.py` keeps finished controls in `cal817_<role>.partial.json` with a guard (input-file hashes, strata, tau_T,
  R, the spec list). A restart with an identical guard resumes and appends to the log with a "resumed" line; a
  different guard starts afresh. `cal817_<role>.json` is written only when every control has finished, and
  `certify817.py` refuses a file whose runs differ from the spec list.
- `run817.py` (the locked run) writes its JSON atomically right after the calls, then again at the end with the
  descriptives (confirmation pass, optional item under B1). If it is cut off, the partial log and any JSON are kept as
  `run817_cutoff_log.txt` and `run817_cutoff.json`. The run is then repeated once with the same inputs and seeds, and
  both records are committed.

## Design audit of v1: disposition (`results/audit/lean_design_audit_v1.md`)
| Item | Severity | Disposition |
|---|---|---|
| D1 counter noise misses the transcription's word division | BLOCKING | Adopted. η grid {0.01, 0.02, 0.04}; ε to 0.3; H–F point in S2 and §6; F-transcription descriptive in §7 |
| D2 power falls as λ², no boundary | SHOULD-FIX | Adopted. λ {0.2–0.5} × η {0, 0.02, 0.04} at P 24 / P 80; smallest λ ≥ 0.8 stated |
| D3 null premise false as worded | SHOULD-FIX | Adopted. §1–§2 reworded; both strata, chosen by S0's rule; D7 controls; other strata a §7 descriptive |
| D4 max-T inflation unmeasured; S1 weak | SHOULD-FIX | Adopted. S0 gate (2,100 draws) and τ_T floor; S1 tightened (p ≤ 0.01 ≤ 4; B-like families × 10) |
| D5 tabula-recta reasoning | SHOULD-FIX | Adopted (§1) |
| D6 disjoint-table wording | NOTE | Adopted (§1) |
| D7 missing controls | SHOULD-FIX | Adopted: length chain, paragraph register by length, KIL scrambles with movability rule, record POSNM, η / ε / λ grids, restart × arm table |
| D8 PRESENT wording | SHOULD-FIX | Adopted (§6), with the UF-only wording |
| D9 not-PRESENT scope | SHOULD-FIX | Adopted (§6) |
| D10 artefact descriptives | SHOULD-FIX | Adopted (§7 items 3–7) |
| D11 literal Polygraphia outside the arms | SHOULD-FIX | Adopted (§1). Column count: Hermes 383 / commonly 384; not checked against the 1518 print |
| D12 excluded pairs | NOTE | Consequences stated (§2) |
| D13 neighbour contrast; harmonics | NOTE | Divisors added (§7) |
| D14 arms and multiple testing | NOTE | Noted (§4) |
| D15 code review | NOTE | Fixed: b_marginals cache keyed by skeleton; free-slot docstring; scramble movability; run817 and certify817 written (to the confirmation pass); skeleton and plaintext declarations (§3) |
| D16 exposure | NOTE | Adopted (§8) |
| D17 procedure | NOTE | Revision log and cap (§5); every fix made before the first design run |

## Confirmation pass: disposition (`results/audit/lean_confirmation_pass.md`; checks in `results/audit/checks/confirmation/`)
| Item | Severity | Disposition |
|---|---|---|
| B1 F transcription without paragraphs; F path never smoked | BLOCKING | Fixed: F lines take H's paragraph layout by line key (§7 item 7). The smoke now scores a within-folio shuffle of F |
| B2 not-PRESENT wording overstates sensitivity | BLOCKING | Replaced with the measured sensitivity (§6); pooled counts recomputed independently from `cal817_design.json` and `cal817_cert.json` |
| B3 UF-only wording attributes the excess | BLOCKING | Reworded (§6); §7 item 8 (UF split) added |
| N1 log opened before the lock checks | NON-BLOCKING | Fixed: lock checks run before the log is opened |
| N2 extra consistency checks | NON-BLOCKING | Added: certification role, τ_T, R and strata of every certification row |
| N3 parity clause and reference | NON-BLOCKING | Added (§6, §7 item 3) |
| N4 P < 5 wording | NON-BLOCKING | Folded into §6 |
| N5 provenance and resume-guard coverage | NON-BLOCKING | Recorded for the write-up; no resume occurred (one start per role, 0 carried) |
| N6 "repeated once" not enforced in code | NON-BLOCKING | Recorded; any rename is reported in the write-up |
| N7 any non-empty PHASE817_SMOKE selects the smoke | NON-BLOCKING | Recorded (fails safe) |
| Optional: JSON after the calls | NON-BLOCKING | Adopted (§9) |
| NOTES (definitional choices, τ_T, other-strata τ_T, smoke exposure) | NOTE | For the write-up |
| Addendum (re-check of the fixes, c31b52e0): λ denominator; balanced scope | Wording | Fixed (§6): 0/48 per arm at its own grid point; balanced UP 0/4, UF not tested in its scope. Verdict after the edits: READY TO LOCK |
