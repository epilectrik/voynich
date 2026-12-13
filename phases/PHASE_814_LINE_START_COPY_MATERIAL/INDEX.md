# PHASE_814 — Do the start pairs that carry Currier B's line-start link share word material with the line above, as copies would?

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). Registered as C2118 (Tier 2; reading GLYPH-LEVEL, anticipated). Cross-references on C2115 and C2117; notes on C2102 and C2077. Tier 0 unchanged (no change was decided). The status lines below are as recorded at the run.

**Status:** RUN (2026-12-11). Written up after a lean-expert results check (`results/audit/lean_results_check.md`,
findings 1–13, all adopted). Bookkeeping awaits the user's word.
- **Lock.** Tag `phase814-lock` (d2095811), pre-registration v3 after a lean-expert design audit (D1–D14, 2 blocking)
  and a confirmation pass (E1–E10, 1 blocking, text only). The rule check v2 was re-run on the final code and
  reproduced exactly; its gates G1–G3 passed.
- **Run.** Once, at the tag commit itself (463 s, 4 workers, Idle priority). All 26 input checksums unchanged; the
  skeleton and PHASE_813's generated files verified against `run813.json`. Raw results committed before this write-up
  (d9c8e325).
- **Origin.** PHASE_813's fired implication (G2/ASYM alone do not separate B from aligned copying). The user agreed to
  a follow-up on the glyph-pair pattern ("yes continue", 2026-12-11). Because that pattern had already been seen
  (PHASE_813's results check) and depends on the authors' rewrite rules, the confirmatory question was moved to
  likeness beneath the first glyph, which is generic to copying the start above; the glyph-pair comparison is
  reported here as descriptive and post hoc (Q2).
- **Blindness.** Not blind in direction: C2102 (PHASE_787) had found a small likeness beneath the first glyph on ZL,
  all lines. The reading GLYPH-LEVEL was anticipated before the run (PRE_REGISTRATION §2, confirmation pass E1). What
  was exposed before the lock is listed in §2: the retired third-word guard, B's real kin on 63 scored pairs that the
  no-copy reference cannot move (a constant shared by B and every no-copy member), B's X-orbit nulls, and Q2.

## Question

PHASE_811 found that the first glyph of an interior line in Currier B depends on the first glyph of the line above.
PHASE_813 found that Timm & Schinner's released generator, with the start of the line above offered at every line
start, reproduces that link on first glyphs (G2/ASYM). A link made by copying the word above and changing its first
glyph also leaves the rest of the lower word like the upper one (`qokeedy` above, `okeedy` or `chkeedy` below).

Are B's interior start pairs with different first glyphs (the pairs the link is measured on) more alike beneath their
first glyph than in a no-copy version of B, and as alike as with copies of the start above?

## Design (PRE_REGISTRATION §4–5)

- **Likeness:** PHASE_787's kin (1 − edit distance / longer length on glyph units, with one leading unit ignorable).
- **Primary statistic, KOFF:** mean kin over lag-1 interior pairs whose first glyphs differ, minus the same at lag 2.
- **Null X** (PHASE_787's exchange null): first words exchanged among lines 2..n of the paragraph that share their
  first glyph. The start-glyph sequence, and with it the link, is held fixed.
- **Primary references** (1,000 members each; both keep B's glyph sequence, so their G2/ASYM equal B's):
  - **NOCOPY:** B with its interior first words permuted within glyph among the interior lines; every other word is
    B's. B's rank among its members is an exact randomization test of exchangeability (results check finding 9).
  - **COPY_C:** NOCOPY plus copies of the start above on each such pair with probability 117.15 / 435 = 0.269, the
    changed-glyph aligned-copy count of the released generator at its aligned stress setting (PHASE_813 timing
    members). Each copy is the B word type with the lower glyph whose kin to the upper word is closest to a draw from
    the authors' copy-kin distribution.
- **Main reading** from B's labels against COPY_C and NOCOPY (§5.3). The pre-run rule check put the decision near an
  excess of +0.035.

## Result: GLYPH-LEVEL (the reading anticipated before the run)

> "B's interior start pairs with different first glyphs (the pairs the link is measured on) are no more alike beneath
> their first glyph than in a no-copy version of B with B's own link, words and paragraphs, and less alike than with
> copies of the start above at the authors' copier's count (117 of 435 pairs), with the authors' kin distribution as
> far as B's vocabulary allows (realised mean kin 0.777) (B below all 1,000 COPY_C members). In the rule check, the
> decision falls near an excess of +0.035: copies on 80 pairs read GLYPH-LEVEL in 0.045 of worlds, on 40 pairs in
> 0.620, on 22 pairs in 0.915. So B's likeness lies below what roughly 40 to 80 copies with the authors' kin
> distribution would leave, and fewer copies are not excluded."

| Item | Value |
|---|---|
| Population | H skeleton, interior lines 4..n−1 of 82 paragraphs of 7+ lines; 435 lag-1 and 314 lag-2 pairs with different first glyphs |
| B, KOFF (placement reference, 1,000 draws) | excess −0.0004, z −0.03 |
| B's own test (record, 5,000 draws) | excess −0.0002, z −0.02, p2 0.997: **NOT DETECTED** |
| NOCOPY (primary) | REPRODUCED; members' median −0.0016 [q05 −0.0239, q95 +0.0228]; 477 of 1,000 at or above B; p2 0.955 |
| COPY_C (primary) | NOT REPRODUCED (B below); members' median +0.0821 [q05 +0.0569, q95 +0.1030], minimum +0.0353; 0 of 1,000 at or below B; copies median 117; realised copy kin 0.777 against the authors' 0.840 |
| Last-word guard KOFF_WL | excess −0.0103, z −0.77, p2 0.44: does not fire |
| Lexicon sensitivity | COPY_C_START (line-start types; realised kin 0.727): B below all 1,000 (median +0.0727); reading GLYPH-LEVEL: **not lexicon-sensitive** |
| K1OFF concordance | B +0.0071; NOCOPY in band; COPY_C B below all 1,000 (minimum +0.0533); reading GLYPH-LEVEL: **concordant** |

- **Not borderline.** B sits at the no-copy centre. Against the run's own references, B would have been outside
  NOCOPY above only above +0.031, and is outside COPY_C below anywhere under +0.042; B is 0.042 below that boundary,
  about 2.9 NOCOPY SDs (descriptive; the pre-run boundary +0.035 stands as written).
- **Lower than the direction prior.** The reading is the anticipated one; the value is not: B's KOFF excess (−0.0004)
  is lower than the small positive value the direction prior suggested.
- **Beside C2102** (compare excess with excess): on H interior lines, the statistic of C2102's form (KALL) has excess
  +0.012 (z +0.8, not significant), the same sign as C2102's +0.020 on ZL, all lines. The primary KOFF, on pairs with
  different first glyphs, has excess −0.0004. The populations, transcriptions and pair sets differ, so this is not a
  re-test of C2102.
- **Implication** (pre-written). "B's line-start link is not accompanied by the likeness that copies of the line
  above's first word leave at the copier's count and kin. This bears on aligned copying as the source of PHASE_811's
  link."
- **Also not covered** (pre-written): heavier rewriting (copies at the copier's count with kin 0.60 read GLYPH-LEVEL
  in 0.090 of worlds); copies from other words of the line above; copies that coin words B does not use.
- **With PHASE_813** (pre-written): "On first glyphs (G2/ASYM) B's link does not separate B from aligned copying
  (PHASE_813). On the words beneath the first glyph, B's interior start pairs lack the likeness that copies of the
  start above leave at the authors' copier's count and kin (PHASE_814)." PHASE_813's fired implication stands as
  written for G2 and ASYM.
- **Every reading:** "This is a measurement of likeness beneath the first glyph. It is not evidence about what
  produced B, and supports no reading of the link as a message, plan or operational structure."

## Secondary results (descriptive; they do not change the main reading)

**The generator itself** (PHASE_813's members, scored on their own words):

| Ensemble | KOFF label | B against members (KOFF) | K1OFF label | Members' aligned copies (median), copy kin |
|---|---|---|---|---|
| ts_page | REPRODUCED | median +0.0001 [−0.0231, +0.0231]; 513 at or above B | REPRODUCED | 0 |
| ts_position | REPRODUCED | median +0.0046 [−0.0180, +0.0252]; 646 at or above | REPRODUCED | 0 |
| ts_align25 | REPRODUCED | median +0.0233 [−0.0008, +0.0467]; 52 at or below B (lower band edge) | REPRODUCED | 31, 0.837 |
| ts_align50 | NOT REPRODUCED (B below) | median +0.0463 [+0.0205, +0.0718]; 1 of 1,000 at or below B, p2 0.004 | NOT REPRODUCED | 64, 0.837 |
| ts_align100 | NOT REPRODUCED (B below) | median +0.1013 [+0.0744, +0.1276]; 0 at or below | NOT REPRODUCED | 136, 0.834 |

- The released generator with the start of the line above offered at every line start (ts_align100, the setting that
  reproduced B's link on G2/ASYM in PHASE_813) leaves likeness beneath the first glyph that B lacks: B below all 1,000
  members on KOFF and K1OFF. At p 0.50, B lies below all but one of 1,000 on KOFF and all 1,000 on K1OFF. At p 0.25
  and in the released settings, B is in band.
- Caveats: secondary; the vocabulary is not B's; each member has its own glyph sequence; fewer lag-1 off pairs than
  B's 435; members' G2/ASYM, cells and source shares were known before the lock (their KOFF was not).

**Other references.** GLYPH: REPRODUCED (B at the centre). COPY_CELLRATE (copies at per-cell rates from B's raw
positive cell excess; about 60 of its 80 copies are what sampling noise alone produces): B below all 1,000. KALL and
K1OFF are in band against every no-copy reference and outside (B below) against the copy plants, ts_align50 and
ts_align100. K1DIAG (lag-1 pairs with the same first glyph, 45 pairs; descriptive): excess +0.048, z +1.38, in band
against all five plants; of the 15 secondary placements against references without copies, none is outside and one
has p2 ≤ 0.05 (ts_page K1DIAG, 0.036; about 0.75 expected by chance). No reading.

**The redefinition after the design audit** (post hoc remark, not a second reading). Section 2 recorded that D1's
redefinition moved an excess of C2102's size from v1's boundary into GLYPH-LEVEL. At the observed value it did not
decide the outcome: B is also in GLYPH's band and below all 1,000 COPY_CELLRATE members, which gives GLYPH-LEVEL
under the same rule.

## Q2 — the glyph-pair pattern (descriptive, post hoc, seen before the lock)

From PHASE_813's committed tables: B's correlation with each ensemble's mean off-diagonal cell excess, against
members' leave-one-out correlations.

| Ensemble | B r | Members' median r [q05, q95] | Members at or below B |
|---|---|---|---|
| ts_page | −0.079 | +0.021 [−0.297, +0.316] | 314 of 1,000 |
| ts_position | −0.046 | +0.067 [−0.230, +0.358] | 261 |
| ts_align25 | +0.044 | +0.252 [−0.044, +0.519] | 122 |
| ts_align50 | +0.021 | +0.451 [+0.157, +0.681] | 9 |
| ts_align100 | +0.015 | +0.742 [+0.570, +0.851] | 0 |

Caveats: B's off-diagonal cell vector is noise-dominated (positive part 81.4 against 59.6 ± 5.3 under PHASE_813's
null; the pre-registration also quotes 81.8, the plant's expected copy count); members have 176–276 off-diagonal pairs
against B's 448, a direction that favours B correlating better under a shared process. Q2 never qualifies Q1.

## Rule check (pre-lock; PRE_REGISTRATION §6)

References R = 1,000, worlds R = 200, on seeds other than the run's; expectations written first.
- **Gates:** G1 COPY_C q05 +0.0564 > NOCOPY q95 +0.0221; G2 copy-type readings in the no-copy world 0.015, glyph-type
  readings in the COPY_C world 0.000; G3 the authors' own copies (ts_align100 timing members) detected, median KOFF z
  +5.87. All pass.
- **Expectations:** met in every world but one. W_GLYPH was expected 0.005–0.01 above REF_NOCOPY and is about 0.001
  above; the expectation came from a noisy R 100 audit estimate (confirmation pass E3).
- v1's rule check (GLYPH-based plants) is kept in `results/audit/cal814_v1*`.

## What this does not show

- **No exclusion.** Not "copying excluded", "aligned copying ruled out" or any form of it. Fewer copies, heavier
  rewriting, copies from other words of the line above or from further up, and copies that coin words B does not use
  are not covered.
- **GLYPH-LEVEL is the name of a placement outcome**, not a mechanism: not "B's link is made at the glyph level".
- **PHASE_813 is not reversed.** Its fired implication stands for G2 and ASYM.
- **COPY_C is not the copier.** It is a plant in B's vocabulary at the copier's count (realised kin 0.777 against
  0.840). Only the secondary ts_align100 placement is the copier itself.
- **No copy count, share or rate for B.** B's value placed against the rule-check worlds (post hoc) is not used to
  shrink the "not covered" list; "fewer copies are not excluded" stands.
- **ts_align50 is not excluded**, and B is not beyond every ts_align50 member on KOFF.
- **C2102** is neither replicated nor contradicted; nothing is said about where its likeness lies.
- **The guard** is reported, not read: its not firing does not show "no drift".
- **Q2** is not evidence.
- **Tier 0:** no support for the Tier-0 negative clause.
- **No mechanism, message, plan or operational reading.**

## Registry entry (decided 2026-12-11 under the user's 2026-12-10 delegation; entered at the next bookkeeping)

**New Tier-2 row** (measurement). It relates no feature to a referent. Only the pre-written implication wording is
registered.

> **On Currier B's interior start pairs with different first glyphs, the first words are no more alike beneath their
> first glyph than in a no-copy version of B with B's own link, words and paragraphs, and less alike than with copies
> of the start above at the authors' copier's count (PHASE_814; measurement; pre-registered, locked at
> phase814-lock; rule checked on B-derived plants, gates G1–G3 passed; not blind in direction (C2102); the reading
> GLYPH-LEVEL was anticipated).**
>
> **Population and statistic.** H skeleton, P placement, paragraphs of 7 or more lines, interior lines 4..n−1 (82
> paragraphs; 435 lag-1 and 314 lag-2 pairs whose first glyphs differ). Likeness is PHASE_787's kin. KOFF is mean kin
> at lag 1 minus lag 2. The null X exchanges the first words of lines 2..n among lines with the same first glyph, so
> the start-glyph sequence, and with it PHASE_811's link, is held fixed.
>
> **B.** KOFF excess −0.0002 (z −0.02, p2 0.997; 5,000 draws): NOT DETECTED.
>
> **References.**
> - No-copy reference: B with its interior first words permuted within glyph among the interior lines, an exact
>   randomization test. B in band (−0.0004 against members' median −0.0016 [q05 −0.024, q95 +0.023]).
> - Copy reference: the no-copy version with each such pair made a copy of the start above with probability 117.15 /
>   435 = 0.269, the changed-glyph aligned-copy count of Timm & Schinner's released generator at its aligned stress
>   setting (PHASE_813). Copy kin drawn toward the generator's distribution (realised mean 0.777 against 0.840). B
>   below all 1,000 members (median +0.082 [+0.057, +0.103]).
> - The same reading with copies from B's line-start types (realised kin 0.727), and on lag 1 alone (K1OFF). The
>   last-word guard did not fire (z −0.77).
>
> **Bound (rule check).** Copies on 80 pairs read GLYPH-LEVEL in 0.045 of worlds, on 40 in 0.620, on 22 in 0.915;
> copies at the copier's count with kin 0.60 in 0.090.
>
> **Secondary.** The released generator with the start above offered at every line start: B below all 1,000 members
> (ts_align100), and all but one at p 0.50. At p 0.25 and in the released settings, B is in band.
>
> **Scope.** Not covered: fewer copies, heavier rewriting, copies from other words of the line above or from further
> up, and copies that coin words B does not use. H interior lines only. The references are plants in B's vocabulary;
> no copying rate is estimated and no generator is excluded. C2077 is not re-tested. On first glyphs (G2/ASYM) B's
> link does not separate B from aligned copying (PHASE_813), and that implication stands. This is a measurement of
> likeness beneath the first glyph; it is not evidence about what produced B, and supports no message, plan or
> operational reading.

**Cross-reference on PHASE_811's and PHASE_813's rows** (when registered):

> [PHASE_814 (C2xxx): On first glyphs (G2/ASYM) B's link does not separate B from aligned copying (PHASE_813). On the
> words beneath the first glyph, B's interior start pairs lack the likeness that copies of the start above leave at
> the authors' copier's count and kin (117 of 435 pairs; realised kin 0.777; B below all 1,000 plant members). Fewer
> copies, heavier rewriting and other copy sources are not covered. PHASE_813's fired implication stands as written
> for G2 and ASYM.]

**Note on C2102:**

> [PHASE_814 (C2xxx): on H interior lines, the statistic of this row's form (KALL) has excess +0.012 (z +0.8, not
> significant). On pairs with different first glyphs (KOFF) it is −0.0004. The transcription, lines and pairs differ;
> this is not a re-test of this row.]

**Note on C2077:**

> [PHASE_814 (C2xxx): at line starts only, B's interior first words are less alike beneath the first glyph than
> plants with copies of the start above at the released generator's aligned-copy count (B below all 1,000). It
> re-tests neither K2 nor K4, and adds no kill to this row.]

**Tier 0 (the user's decision).** The design audit (D14), the confirmation pass (E10) and the results check all
recommend no change to the Tier-0 sentence or its basis: the bound comes from the rule's power on plants, the
references are plants, the copy count is a design parameter, and the call was not blind in direction. No change is
made unless the user decides otherwise.

## Files

- `PRE_REGISTRATION.md`: the locked design (v3).
- `scripts/lsq814.py` (library; its docstring still describes the v1 plants and was not edited after the lock),
  `scripts/run814.py` (the run), `scripts/cal814.py` (the rule check).
- `scripts/audit/`: `test814.py` (T1–T7); the design audit's `lean814_*` checks (three pinned to ee3c06f0);
  `lean814_fixed.py` (confirmation pass); `lean814_results_check.py` (added after the run).
- `results/run814.json`, `run814_members.json`, `run814_log.txt`: the locked run. `results/cal814*`: rule check v2
  (re-run on the final code; runtime 192 s in the committed log, 202 s in the first v2 run).
  `results/input_checksums814.json`: the lock checksums.
- `results/audit/`: `lean_design_audit.md`, `lean_confirmation_pass.md`, `lean_results_check.md` with their logs;
  rule check v1; smoke outputs; `run814_stdout.txt`.
