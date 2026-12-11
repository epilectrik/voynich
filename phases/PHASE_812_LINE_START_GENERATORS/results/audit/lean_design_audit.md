# PHASE_812 — lean-expert design audit (pre-lock)

Reviewer: lean-expert. My context is constraints, statistics and discipline priors only; I carry no interpretive
layer. I read the files the request named: the draft pre-registration, `lsq812.py`, `run812.py`, `cal812.py`,
`smoke812.py`, PHASE_811 (INDEX, `lsq811.py`), `ctl786.py`, the generator code (`naibbe_harness.py`, `grille778.py`,
`run778.variants`, `mind779.generate_mh`, `naibbe.py` globals) and PHASE_786's INDEX table.

## Blindness record for this audit

No statistic was computed on an unscrambled generated member. The checks ran on two kinds of input:
- **Currier B** on the skeleton (already exposed);
- **members scrambled** with `ctl786.scramble`, 2–3 per ensemble. Only null-scale quantities were read from these.

Scripts: `scripts/audit/lean812_scale_check.py`, `lean812_k_demo.py`, `lean812_para_rule.py`. Each can be repeated
after the lock.

**New exposures (add to §2).** These are composition and null-scale facts, not order statistics:
- members' table size K and interior start inventories (Timm: `o`, `p`, `q`, `k` lead; grilles and Naibbe: `o`, `q`
  lead);
- pair counts;
- null means and null sds of G2 and ASYM;
- scrambled z, which are null-like and were not recorded.

## Findings

### D1 — BLOCKING: z is not on a common scale across corpora, and the bias is largest in the one informative ensemble

**Problem.** Each corpus pools glyphs with fewer than 15 interior starts into OTHER. So K, and with it the df and
null sd of G2 and ASYM, vary by corpus and by member.

| Corpus | K | G2 null sd | ASYM null sd |
|---|---|---|---|
| B | 11 | 13.3 | 6.6–7.4 |
| Scrambled Timm members | 12–16 | 15.1–20.2 | 7.9–9.7 |
| Scrambled STEELMAN members | 11–12 | up to 18 | — |
| Scrambled minimal device | 9–11 | 11.4–13.5 | — |

- **Size of the bias.** A Timm member with exactly B's excess deviance (78 units) would score a G2 z about 25–35%
  below B's, and an ASYM z up to about 40% below.
- **Direction of the bias.** It pushes toward "B above the ensemble", i.e. NOT REPRODUCED. Timm is the only ensemble
  with a plausible start-linking mechanism (D10), so this is the ensemble where it matters.
- **Spread.** The member-to-member variation in K (12–16 within Timm) also widens the spread with coding noise.
- **The conditioning is right.** Conditioning on each corpus's own same-start count, with the diagonal blanked, is
  the correct comparison for "beyond each corpus's own diagonal". The fault is the coding, not the null.

**Evidence on B** (`lean812_k_demo.py`). The same start sequences with 15% of starts replaced by rare letters give:
- K 13, G2 z 5.29 against 5.87, although the excess is essentially unchanged (77 against 78);
- with K fixed at 11: z 5.75.

**Fix.**
- **Primary coding.** Code every corpus with its 10 most frequent interior start glyphs plus OTHER, so K = 11 = B's K.
  B's coding is unchanged: same 10 glyphs, z 5.87 in both codings.
- **What the fix does.** Under this coding, scrambled Timm members have a G2 null sd of 12.8–12.9 and an ASYM null sd
  of 6.7–6.9, which is B's scale.
- **Scope.** Apply the same coding to G2L2, ASYM_TRIM and X_*.
- **Descriptive records.** Keep the ≥15-rule z and the excess deviance (obs − null mean; n is fixed at about 494
  pairs).
- **Label rule.** If the label under the fixed-K coding differs from the label under the ≥15 coding, report
  "SCALE-DEPENDENT" (treated as TAIL), never NOT REPRODUCED.
- **Recalibration.** Re-run cal812 under the new coding.

### D2 — BLOCKING: overshoot is not separated, in the code or in the readings

**Problem.**
- `label()` returns NOT REPRODUCED whenever p2 ≤ 0.01, whichever side B is on. `run812` never records "overshoots".
- §7's across-ensemble reading, "All seven NOT REPRODUCED → the dependence lies outside every rival generator
  tested", is false if any ensemble overshoots: an overshooting generator produces the dependence, more strongly.
- A mixed outcome is possible: G2 overshoot with B above on ASYM.
- Overshoot is plausible here. The reset grilles already show a same-start excess (PHASE_786: 1.08–1.24), which
  indicates start-to-start coupling (D10).

**Fix.**
- **Labels carry a direction per statistic:**
  - NOT REPRODUCED (B above);
  - NOT REPRODUCED (overshoot);
  - NOT REPRODUCED (mixed);
  - TAIL (B high / B low / mixed).
- **Readings.**
  - Overshoot: "this generator produces start-to-start dependence stronger than B's".
  - The "outside every rival" sentence applies only if every ensemble is B-above.
- **Code.** Implement the direction in `label()`.

### D3 — SHOULD-FIX: the pre-written readings overreach in four places

- **(a) "Without composed content" is wrong for Naibbe.** Naibbe enciphers a Latin recipe plaintext. §1 and the
  REPRODUCED reading should name the property per ensemble ("no line-level rule linking starts") rather than
  "no composed content".
- **(b) "A second line-start discriminator, beside C2101's avoidance".**
  - All seven ensembles are already outside on the same-start ratio (PHASE_786, B below all members).
  - The new statistic adds no exclusion, and it is not shown to be independent of the avoidance: a generator with no
    line-start mechanism fails both.
  - Write instead: "B is outside this generator on both line-start measures; their independence is not tested."
- **(c) The NOT REPRODUCED wording.** "B outside its 1,000 members" is inaccurate. At R = 1,000 the rule fires with up
  to 4 members beyond B (min(n≥B, n≤B) ≤ 4). Say "beyond all but at most 4 of 1,000".
- **(d) REPRODUCED matches magnitude on two omnibus statistics, not B's cell pattern.**
  - The inventories differ (Timm's starts are led by `o` and `p`, B's by `q`, `s`, `d`).
  - Say "at B's magnitude (G2 z, ASYM z); the pattern of cells is not compared".
  - Optionally add a descriptive pattern correlation over shared glyphs. It would be partly pre-exposed (the `q`
    row).

**The C2096 stance ("changes no label") is right.**
- It matches C2096's own text ("adding discriminators to re-decide PHASE_778 is not allowed") and the
  non-exclusion-is-a-label prior.
- Keep it, and add: "reported beside C2096 as a descriptive fact, not a re-decision; NOT EXCLUDED remains not
  evidence of generation."
- Also cite B's skeleton values (G2 z 5.95, ASYM z 3.15), not ZL's 6.38 and 3.76, wherever B's position is stated.

### D4 — BLOCKING: the rule check does not exercise the parts of the rule that will decide the informative ensembles

**Problem.**
- NEG and POS share B's inventory, composition and K, so neither touches D1.
- POS varies only through the null draws, and NEG is null-like. Neither reaches:
  - the TAIL region;
  - overshoot;
  - the confinement qualifier (the pre-reg says so);
  - lag 2 or drift (D5);
  - SlowSampler skips;
  - a copy mechanism.
- At R = 200 the rule fires only if B is beyond all 200 members (p2 0.00995). NEG passed on that knife edge, which is
  not the operating point of R = 1,000.

**Fix.** Before the lock, build a B-derived plant family, with each expected label written before it is run:
- **(i) Dilution ladder.** Each paragraph's interior is order-shuffled with probability 1 − f, for f = 0.25, 0.5 and
  0.75. Expected: TAIL, moving to NOT REPRODUCED (B above). This documents the rule's resolution.
- **(ii) Copy-above plant.** With probability π, the start of line N+1 is replaced by a word drawn uniformly from line
  N (Timm-like). Expected: X_W2_S and X_L_S are raised, and "differs in confinement" must fire.
- **(iii) Overshoot plant.** A first-order chain fitted to B, unshrunk (PHASE_811's M1, G2 z about 11.6). Expected:
  NOT REPRODUCED (overshoot).
- **(iv) Inventory-inflation plant.** A fraction of starts is replaced by rare letters. This checks the D1 coding.

Build the plants from B, not from the Timm port. A port with start-copying at small π is the Timm ensemble, and
measuring it would unblind that ensemble. Run cal at R = 1,000, or state the R = 200 operating point.

### D5 — SHOULD-FIX: the qualifiers omit two parts of PHASE_811's finding, and drift is not covered

**Problem.** §1 defines the finding as dependence, direction, confinement and no lag 2. B is also drift-robust
(N_B4 z 6.00). The Timm port predicts two routes to B's magnitude that are not B's:
- copy chains (N+1 copies N, which copied N−1), which give G2L2 above 0;
- folio-stream drift (70% of source picks are uniform over the growing folio stream), which gives a G2 excess under
  N.

**Fix.**
- **New qualifiers** for REPRODUCED and TAIL, each at p2 ≤ 0.01:
  - "differs at lag 2" (G2L2);
  - "differs under N_B4" (`size = BLOCK_ROBUST`, 500 draws, G2 and ASYM);
  - "differs at the interior ends" (ASYM_TRIM).
- **False flags.** State the per-ensemble false-flag rate: about 1% per qualifier statistic, about 6–7% for the full
  set.

### D6 — SHOULD-FIX: three pre-registered rules are not in the code

**Problem.**
- `run812`/`label()` never applies the >5% UNRESOLVED rule.
- They never write "overshoots" (D2) and never compute the confinement qualifier. The placements are logged, but the
  rule is left to hand application after the run.
- `place()` silently drops non-finite member z, while `n_members` still counts those members.
- `pairs_range` raises an error if every member of an ensemble is skipped.

**Fix.** Implement every label and qualifier in `lsq812`. Count non-finite z with the skips toward UNRESOLVED. Guard
the empty case.

### D7 — SHOULD-FIX: SlowSampler skips are not missing at random

**Problem.**
- A member is skipped when one of its paragraphs has an extreme same-start count, the kind of member most likely to
  carry strong coupling (the reset grilles' exposed same-start excess). Dropping them shifts the ensemble toward "B
  above".
- Near p2 = 0.01, 5% of skips (50 members) is more than enough to flip a label.

**Fix.**
- Retry a skipped member with a higher proposal cap (for example 20 M) before skipping it.
- Then apply a bound: recompute each label with every remaining skip counted on the side that would undo it. If the
  label changes, it is UNRESOLVED.

### D8 — SHOULD-FIX: provenance does not cover the generators

**Problem.** Hashes cover only `lsq812`, `run812`, `lsq811`, `ctl786`, `ls786`, `ls788` and the H file. Missing:
- generator code: `naibbe_harness.py`, `external/naibbe-cipher/naibbe.py` and `references/naibbe_tables.csv`, the
  P-REC plaintext source, `grille778.py`, `run778.py`, `mind779.py`, `panel_stats.py`;
- fit and parameter files: `fit778.json` (the grille configurations are read from it at run time),
  `variant_bands778.json`, `fidelity779.json`, `p1_generator_fit.json`;
- `scripts/voynich.py`, which builds the skeleton and changed at v7.50.

The run checks that the tag exists but not that these files are unchanged since the tag. The working tree is dirty
elsewhere.

`mind779.py` and `naibbe_harness.py` hard-code `ROOT = C:/git/voynich`. This is a junction to this clone, so the
results are unaffected, but record real paths.

**Fix.**
- Hash all the files above.
- Refuse to run unless `git diff --quiet phase812-lock -- <those paths>` holds.

### D9 — SHOULD-FIX: the run path itself has never been run

**Problem.**
- `smoke812` ran in one process. The locked run uses 6 spawn workers, whose import state differs: in a worker,
  `mind779` and `naibbe_harness` insert `C:/git/voynich` at the front of `sys.path`, so `grille778` and
  `scripts.voynich` can load through the junction.
- Any exception other than SlowSampler aborts the whole run (`imap_unordered` re-raises it), and the run cannot
  resume.
- `member_lines`' assertion cannot catch over-long generator output, because `on_skeleton` truncates to the
  skeleton's length.

**Fix.**
- **Pool smoke.** Run a Pool smoke of `run812` itself (`ALLOW_UNLOCKED` plus a SCRAMBLE switch that scrambles each
  member before `measure`; at least 12 members per ensemble, spread across workers). It should check:
  - that the same seed gives the same scrambled member in two workers;
  - the time per ensemble (the minimal device's Metropolis sampler at 10 sweeps).
- **Alignment assertion.** Assert that the raw generator output has the skeleton's line count and that every line has
  the same length and `None` positions as `sk['lines']`.
- **Per-member errors.** Record a per-member exception as an 'error', counted toward UNRESOLVED.

### D10 — NOTE: five of the seven ensembles are null-like by construction; say so and use them as pipeline checks

From the code:

| Ensemble | Why null-like |
|---|---|
| Naibbe stream | consecutive starts are about 9 cipher tokens apart |
| Minimal device | no term couples slot 0 to the line above; body lines are exchangeable within page × line type, so it is close to N itself; only residual drift from the depleting sequential start can enter |
| EXTENDED continue, STEELMAN | start cells are about 10 columns apart; the chain links only consecutive row-major cells, so it can show at most X_L_S |
| EXTENDED reset | per-folio table, R = 80, about 28 lines per folio, few revisits |

- **Consequence.** With B's G2 z at about 6, NOT REPRODUCED is nearly certain for these five. It restates PHASE_811
  against N, so they must not count as five independent results.
- **Pre-register a pipeline check.** If any of the five has a member median |G2 z| or |ASYM z| above 2, stop and
  report an artefact before reading the others.
- **The informative ensembles are Timm and PUBLISHED reset.**
  - In PUBLISHED reset, the start word uses the root cell C[r + o1]. When o1 = δ + o1′ (o1 runs 1–4, δ 1–3),
    consecutive starts share a root cell. This fits the exposed same-start excess of 1.08–1.24.
  - The reset walk only moves down. So §2's expectation "no direction" for the reset grilles does not follow from the
    mechanics.

### D11 — SHOULD-FIX: the Timm port may lack the mechanism most relevant here

**Problem.**
- The port draws its source uniformly from the line above (25%) or from the folio stream (70%).
- If Timm & Schinner's algorithm prefers sources near the target's position (vertical alignment), starts copying
  starts is exactly the mechanism under test, and the port omits it.
- I have not verified the original description.
- The port also seeds each folio's first line with B's real heads. This is why `p` ranks second among Timm's interior
  starts.

**Fix.**
- Check the original.
- If its copying is position-aware, add a pre-registered variant (source position near the target, parameter from
  the published description, not fitted to line starts). Otherwise state in §7/§8 that the Timm label is the port's,
  and that position-aware copying is untested.

### D12 — NOTE: data-handling checks on B pass

- **Paragraph rules.** The skeleton rule against `load_h`: 0 lines follow a `par_final` line without
  `par_initial`, and 0 placement changes occur without `par_initial`. The only difference is the 7 paragraphs that
  contain merged lines:

  | Rule | Paragraphs | Interiors | Interior lines | G2 z | ASYM z |
  |---|---|---|---|---|---|
  | Skeleton | 455 | 82 | 579 | 5.95 | 3.15 |
  | `load_h` | 462 | 84 | 590 | 6.39 | 3.42 |

  Both rows use the same seed and 500 draws.
- **Unreadable starts.** B's are 3 blockers (2 interior), with no `@` starts. Every generator keeps `None` at
  blockers by construction (`pour`, the Timm port, the grille, the minimal device's slots). The blanking code is
  redundant but harmless.
- **X_*.** Sending unseen glyphs to OTHER is fine. The X tables carry a large OTHER row with the diagonal included,
  and their values differ from PHASE_811's rc811_a6. They are descriptive only.
- **Identity with `lsq811.evaluate`, seeds, and determinism.** The identity holds (`measure` consumes the RNG exactly
  as `evaluate` does). Seeds are independent across workers (`default_rng([812, e, m])`; generator seeds are unique
  for m < 10,000). Naibbe's global `random` is reseeded per member, so its output is deterministic.

### D13 — NOTE: cal812 bookkeeping

- NEG and POS both use `default_rng([8120, len(nm)])` = [8120, 3]. Use distinct seeds.
- The R = 200 operating point is covered in D4.

### D14 — NOTE: error-rate statement

- Correct as written: at most 0.02 per ensemble (union bound; each statistic about 10/1,001), and 0.14 across seven
  under exchangeability.
- Add the qualifier false-flag rates (D5).
- Add that REPRODUCED is a weak label: about 0.8 probability for a B exchangeable with the members.

## Required before the lock

D1, D2 and D4. Fix them in the code and the readings, then re-run cal812 with the plants of D4 and the fixed coding
of D1.
