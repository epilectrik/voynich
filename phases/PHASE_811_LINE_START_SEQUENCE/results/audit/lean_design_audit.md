# PHASE_811 — lean-expert design audit (before the lock)

**Scope.** `PRE_REGISTRATION.md` (draft), `scripts/lsq811.py`, `scripts/cal811.py`, `scripts/run811.py`,
`scripts/audit/*.py`, `results/cal811_log.txt` / `cal811.json` (partial: B C0, C1, C2 and C3 ε 0.5 when this was
written; see the addendum at the end), C2101–C2105 and C2112, `PHASE_786/INDEX.md`, `PHASE_788/scripts/ls788.py`.

**What this audit ran.** Two scratch scripts, on null-resampled B only (each base is one draw of N, so the real order
never enters): the IPF convergence check, the size of G2/ASYM under H0-like processes that are not draws of N, and
C1 power for letter maps that reproduce B's same-start deficit. No real-order statistic was computed;
`run811.py` was not run; the `transitions` values in `phase786_results.json` were not opened.

**What this audit has seen (disclosure).** While checking the unblinding declarations, the auditor read
`PHASE_788/results/phase788_log.txt` lines 14–27 and 41–52. These lines print, for ZL A and ZL B, the start
distribution of interior lines that follow a `t`, `k`, `p` or `f` start. They include B's `t`↔`p` look-alike cells
(see D1). The auditor saw only the masked layout of PHASE_786's printed tables (digits replaced), not their values.
D2's recommendation (demote T5) rests on the exposure itself, not on what the exposed cells show.

## Summary

| Item | Severity | Topic |
|---|---|---|
| D1 | **blocking** | §2 unblinding declaration incomplete: PHASE_786 printed full tables to its log; PHASE_788 printed B rows `t`, `p`, `k` (with the `t`↔`p` look-alike cells) |
| D2 | **blocking** | T5 is not blind in either language: demote to descriptive |
| D3 | should-fix | T1-B: label "partly not blind"; human decides whether it stays confirmatory |
| D4 | should-fix | Reading "T1 detected, no direction → idea 1 not supported" is an asymmetric update |
| D5 | should-fix | EXCLUDED wording overreaches: the bound is full plants only; add frac 0.75 and unify the thresholds |
| D6 | should-fix | Add an idea-1-faithful map family (maps that reproduce B's deficit); audit check: power holds |
| D7 | should-fix | C0 only certifies the sampler; add H0' size cells; ASYM is sensitive to interior-end position effects |
| D8 | should-fix | Name C2102 (first words alike beneath the first glyph) as a non-message route to T1 |
| D9 | should-fix | C2 text is wrong (1.2×, not 1.4×) and C2 plants remove the avoidance |
| D10 | should-fix | A is substantially unblinded; no A reading is pre-written |
| D11 | should-fix | A T5/LOOK low is also what letter-stream plants give; the Idea 5 reading must say so; drop "30%" |
| D12 | minor | Unreadable starts move in the null |
| D13 | minor | Provenance and labels in run811 |
| D14 | minor | `plant_reversible` docstring is wrong |
| D15 | minor | LOOKALIKE set inconsistent for benched gallows |
| D16 | minor | `planted_same_over_sum_p2` mixes planted and unplanted paragraphs; uses a global Σp² |
| D17 | info | Code checks that passed (IPF, sampler exactness, tables, p-values, `describe()`) |
| D18 | minor | Rejection sampler can be very slow on strongly clustered plants (calibration only) |

---

## D1 — blocking — §2 "Not blind" is incomplete and partly wrong

**Reason.**
- §2 says PHASE_786's full tables are "stored in `phase786_results.json` (key `transitions`)" and that the session
  has not opened their values. They were also **printed in full** to `PHASE_786/results/phase786_log.txt` and
  `phase786_stdout.txt` when PHASE_786 ran:
  - "T ZL A observed/expected, rows = line above", 8 × 8, labels o d y q sh s t ch;
  - "T ZL B observed/expected", 8 × 8, labels d y q s o t sh l.
  - The human may have read them then. Masked check: `grep -n 'line above -> line below' phase786_log.txt`.
- §2 says "Q1 and Q5 in B are blind apart from `q`→`sh`". **Not so.** PHASE_788's run log printed the full
  successor distributions of interior lines (index ≥ 2, predecessor line 3 or later) after a `t`, `k`, `p` or `f`
  start. They appear in `phase788_log.txt` (ZL A lines 14–27, ZL B 41–52, and the H equivalents) and are stored in
  `phase788_results.json` (key `after_gallows`).
  - These are the `t`, `p` and `k` rows of B's table and the `t`, `k`, `p` and `f` rows of A's. The table overlaps
    this phase's interior table largely. It adds the line 3 → line 4 pairs and the pairs of interiors shorter than 3
    lines (which this phase drops).
  - In B they cover up to 79 transitions (`t` 56, `p` 22, `k` 1), about 14% of the table.
  - C2104's registry row publishes one cell: B, interior lines after `t`, `o` 3 of 56.
  - The B rows contain the `t`→`p` and `p`→`t` cells. Under shuffles these carry 3.2 of LOOK's 5.9 expected
    look-alike pairs in B, so **Q5 in B is not blind.**
- The audit's own exposure (header) should be recorded too.

**Proposed edit (§2, replace the "Not blind." block).**
```
- **Not blind.**
  - PHASE_786 printed its line-above → line-below observed/expected tables (lines 2..n, unconditioned shuffles) in
    full to `PHASE_786/results/phase786_log.txt` and `phase786_stdout.txt` (A: o d y q sh s t ch; B: d y q s o t sh
    l) and stored them in `phase786_results.json` (key `transitions`). Its INDEX quotes A `ch`→`sh` 0.40,
    `sh`→`ch` 0.21, `q`→`t` 0.20, `t`→`q` 0.39, `q`→`ch` 2.2, `t`→`ch` 2.3, `o`→`q` 1.9 and B `q`→`sh` 2.7. The
    drafting session has not read the tables; the human may have seen them when PHASE_786 ran.
  - PHASE_788 printed (`phase788_log.txt`, ZL A lines 14–27, ZL B lines 41–52, H likewise; `phase788_results.json`
    key `after_gallows`) the full start distributions of interior lines that follow a line (line 3 or later)
    starting with `t`, `k`, `p` or `f`: the `t`, `p`, `k` rows of B's table (up to 79 transitions, about 14%) and
    the `t`, `k`, `p`, `f` rows of A's, on a set that adds line 3 → line 4 pairs and short interiors to this phase's. C2104
    publishes B `t`→`o` (3 of 56). The B rows contain the `t`↔`p` look-alike cells, which carry 3.2 of the 5.9
    look-alike pairs expected in B.
  - The lean-expert design audit read those PHASE_788 rows (not PHASE_786's tables).
  - Consequences: Q5 is not blind in either language (T5 is descriptive, §5); Q1 in B is partly not blind (T1-B,
    §5 and D3 of the audit); Q1 in A is largely not blind (§5).
```
Also correct §1/§2's statement "Q1 and Q5 in B are blind apart from `q`→`sh`".

## D2 — blocking — T5 must be descriptive

**Reason.**
- After D1, the dominant component of B's LOOK (the gallows `t`/`p` cells) was printed before the lock. A's `ch`/`sh`
  cells were printed in PHASE_786's INDEX, and A's gallows cells in PHASE_788's log. T5's outcome is therefore
  partly foreseeable in both languages.
- It is also low-powered by design (about 6 expected pairs) and confounded by word family (§7 already says so).
- Letter-stream plants lower LOOK too (D11), so even a clean T5 would not be specific to idea 5.
- A secondary test that is not blind, low-powered and non-specific should carry no call.

**Proposed edits.**
- §5 table: change the T5 row to `| T5 | B | LOOK (low) | — | descriptive (not blind; §2) |`, and T5-A likewise.
- §5 Calls: delete the T5 call. Add: "LOOK is reported as observed / null mean and one-sided p_low; no call. The C4
  bound states what a look-alike avoidance of strength w would have produced."
- §1 Q5: add "(descriptive in this phase: not blind, §2)".
- §7 Idea 5: replace both bullets with:
  ```
  - LOOK is descriptive (§2: the look-alike cells were printed before the lock in both languages). The observed
    ratio and p_low are reported beside the C4 family. A low LOOK would fit a visual rule, avoidance of a word family
    (ch/sh, the gallows) and a letter stream mapped onto the starts (C1: Italian full plants, look ratio 0.66). A
    LOOK at its null mean would sit against the C4 cells it falls outside. Neither moves idea 5 at this phase.
  ```
- `run811.py`, `call()`: remove the `'T5'` key, or rename it `'LOOK_descriptive'` with the p only.

## D3 — should-fix — T1-B: declare it partly not blind and let the human decide its role

**Reason.**
- After D1, three rows of B's interior table (up to about 14% of its transitions) were printed in a committed log,
  and one of their cells is in the registry. The full lines-2..n O/E table was printed in PHASE_786's log.
- For idea 1, the decisive branch is NOT DETECTED (→ EXCLUDED). The human should judge, from the logs and not from
  the drafting session, whether that exposure made a NOT DETECTED more or less foreseeable.
- Under the Verdict Gate this is a labelling and bookkeeping matter, not a design flaw. The test itself is sound
  (D7, D17).

**Proposed edit (§5, the T1 row role).** `confirmatory (Q1); partly not blind (§2), role confirmed by the user
before the lock`. Add to the header: "T1-B is confirmatory only with the user's sign-off on §2's exposure."

## D4 — should-fix — the "T1 DETECTED, T1-dir NOT DETECTED" reading is an asymmetric update

**Reason.**
- §7 says this outcome means idea 1 "is **not supported**".
- C1 (n 100, α 0.01) puts ASYM's power at full plants at 0.60 (Latin), 0.62 (Italian), 0.78 (English) and 0.99
  (German). The audit's avoidance-matched maps (D6) give 0.62–1.00.
- So under a full Latin or Italian message, about 38–40% of replicates give exactly "T1 fires, ASYM does not".
- Under C3 ε 0.5 the same outcome has probability about 0.44 (G2 0.445, ASYM 0.010).
- The outcome barely discriminates, so calling it evidence against idea 1 is the asymmetric-update pattern.
- In addition, every branch of §7 is either negative or neutral for idea 1. That is acceptable for a kill test, but it
  should be said, so that no reader treats the DIRECTIONAL branch as weak support.

**Proposed edits (§7, Idea 1).**
- Replace the second bullet with:
  ```
  - **T1 DETECTED, T1-dir NOT DETECTED:** sequential dependence beyond the avoidance, with no detected direction.
    This does not separate idea 1 from time-symmetric processes (C3) or from C2102-type neighbour likeness (D8):
    under full letter-stream plants ASYM misses 1–40% of the time (C1), under C3 it misses by design. Idea 1 is
    neither supported nor excluded by this outcome.
  ```
- Add after the Idea 1 bullets: "No outcome of this phase supports idea 1; the phase can only exclude it (in the
  form and fraction planted) or leave it untested."

## D5 — should-fix — EXCLUDED overreaches; the bound sits between fractions 0.5 and 1.0

**Reason.**
- The full-plant power at α 0.01 is 0.98 (Latin), 1.00 (German), 0.99 (Italian) and 0.97 (English), so the
  EXCLUDED condition (≥ 0.90 in all four) will be met.
- At fraction 0.5 the power is 0.23 / 0.50 / 0.27 / 0.25.
- So the "smallest fraction detected ≥ 80% in every language" is 1.0 on the current grid: only a message running
  through essentially every interior would be excluded. A message confined to half the paragraphs (one section, say)
  is missed 50–77% of the time.
- "EXCLUDED in B" without the fraction would be read as general.
- Two thresholds (0.90 for the word, 0.80 for the bound) are also one too many.

**Proposed edits.**
- `cal811.py`: `FRACS = (1.0, 0.75, 0.5, 0.25)` for B (and `(1.0, 0.75, 0.5)` for A).
- §6 C1: list fractions 1.0, 0.75, 0.5, 0.25.
- §7 first bullet, replace with:
  ```
  - **T1 NOT DETECTED:** let f* be the smallest planted fraction whose power (α 0.01) is at least 0.80 in all four
    languages (C1, and C1b, D6 of the audit). If f* exists, a one-letter-per-line message in the interior line starts,
    of the kind planted (a continuous letter stream mapped many-to-one onto the start glyphs), present in at least
    a fraction f* of B's paragraph interiors, is **EXCLUDED**; a message in fewer paragraphs is not excluded. If no
    fraction reaches 0.80, the call is NOT DETECTED (unpowered).
  ```
- §8: add "a message present in fewer than f* of the paragraphs (for example in one section only)".

## D6 — should-fix — add an idea-1-faithful map family (C1b)

**Reason.**
- Idea 1 claims that C2101's avoidance *is* the doubled-letter rarity of the stream. The greedy maps do not reproduce
  B's deficit:
  - the audit measured the mapped-stream same-glyph ratio, over 1,000 greedy maps per language at jitter 0.3, at a
    median of 0.76 (Latin), 0.81 (German), 0.85 (Italian) and 0.82 (English), 5–95% 0.57–1.02;
  - C1's own `planted_same_over_sum_p2` at full plants is 0.73–0.83;
  - B's interior ratio is 0.60 (C2103 S, 95% 0.465–0.732).
- The null conditions on each paragraph's count, so this changes power only through the off-diagonal structure, but
  the plant family should contain the maps idea 1 actually implies.
- **Audit check** (`mapfair811.py`, scratchpad; null-resampled B; NNULL 300; n 40 per language). Maps whose mapped
  stream has a same ratio of 0.50–0.70 (Latin 799, German 451, Italian 439, English 453 of 3,000 greedy maps at
  jitter 0.3 / 1.0 / 2.0) give, at full plants:

  | Language | G2 power (α 0.01) | ASYM power (α 0.01) | median z (G2) |
  |---|---|---|---|
  | Latin | 1.00 | 0.62 | +7.2 |
  | German | 1.00 | 1.00 | +12.4 |
  | Italian | 1.00 | 0.78 | +9.7 |
  | English | 0.95 | 0.85 | +8.3 |

  The EXCLUDED branch is robust to this; register it.

**Proposed edits.**
- `cal811.py`: add C1b. Draw greedy maps with jitter cycling 0.3 / 1.0 / 2.0 and keep a map only if the same ratio of
  the mapped stream (first 60,000 letters; `mean(m[1:] == m[:-1]) / Σp²`) lies in 0.465–0.732 (B's interior
  interval). Run fractions 1.0, 0.75 and 0.5 with n 100.
- §6: add "C1b: as C1, with maps restricted to those whose mapped stream reproduces B's interior same-start ratio
  (0.465–0.732, C2103)."
- §7 (D5's text): f* is taken over C1 and C1b together (the smaller power governs).

## D7 — should-fix — C0 certifies the sampler, not the null's adequacy; add H0' size cells

**Reason.**
- C0's data are a draw of N, so C0 can only fail through sampler or p-value bugs (it passed: G2 0.005/0.040, ASYM
  0.010/0.048, LOOK 0.018 at 0.05, n 400).
- The validity question for "beyond the avoidance" is whether processes with no off-diagonal rule, but not of N's
  form, fool G2 or ASYM. The audit ran three such H0' families (`h0prime811.py`, scratchpad; null-resampled B bases;
  NNULL 300; n 200 each). Rejection at α 0.01 / 0.05:

  | H0' process (no adjacency rule beyond the stated one) | G2 | ASYM |
  |---|---|---|
  | glyph-specific avoidance, arrangements ∝ Π_g λ_g^(same pairs of g), λ = B's published ratios (q .30, ch .05, o .50, d .67, y .73, t .74, s .98, rest .65; same-start mean 63.7) | 0.010 / 0.045 | 0.000 / 0.025 |
  | same, exaggerated (q .10, ch .02, o .20, t .5, s 1.6, sh/l 1.2, d/y 1.0) | 0.015 / 0.060 | 0.010 / 0.075 |
  | interior-end position effect: first interior line drawn with C2104's line-3 ratios, last interior line with the last-line ratios | 0.010 / 0.055 | 0.015 / 0.040 |
  | same, ratios cubed (about 3× in log) | 0.005 / 0.075 | **0.050 / 0.160** |

- Reading:
  - Conditioning only on the per-paragraph *total* same-start count is adequate for G2 even when the avoidance is
    glyph-specific (C2101's by-glyph ratios), which answers the main validity question.
  - G2 is also robust to position effects at the interior's ends.
  - **ASYM is not**: a strong difference between the first and last interior lines gives it a size of 5% at α 0.01.
    PHASE_788 found no depth effect in B's interior (F, smallest p 0.24), but the line before last was not tested
    on its own.
- **Other pooling.** Blanking OTHER→OTHER and pooling 9 starts into OTHER is harmless for size (both observed and
  null are scored the same way).
- **Unreadable starts.** See D12.

**Proposed edits.**
- `cal811.py`: add `B C0b avoidance λ` (both λ sets) and `B C0c interior ends` (ratios ^1 and ^3), n 200, as in
  `h0prime811.py`. Copy the two generators into `lsq811.py` (`plant_glyph_avoid`, `plant_interior_ends`).
- §6: "C0 certifies the sampler and p-values only (its data are a draw of N). C0b and C0c measure size under H0
  processes of another form: glyph-specific avoidance and position effects at the interior's ends."
- §7, DIRECTIONAL bullet, add to the alternatives: "position effects at the interior's ends (C0c: ASYM size 0.05 at
  α 0.01 when the first and last interior lines differ about 3× more than lines 3 and n do)".
- `run811.py` and §5 descriptive row: add ASYM_trim, ASYM over pairs that touch neither the first nor the last
  interior slot, in both observed and null. Read it only if T1-dir fires.

## D8 — should-fix — C2102's neighbour likeness is a known non-message route to T1

**Reason.**
- C2102 (Tier 2; B, z +2.61, fragile): first words of neighbouring lines are more alike beneath their first glyph.
- Pairs such as `chedy`/`shedy`, `qokeedy`/`okeedy` or `daiin`/`saiin` on adjacent lines raise particular
  off-diagonal cells (the substitution pairs, including the look-alike `ch`/`sh`). That is G2 dependence with no
  message.
- §7 lists drift and ordered composition but not this.

**Proposed edits.**
- §2: extend the C2102/C2105 bullet with "a direct route to off-diagonal dependence between starts (substitution
  pairs)".
- §7: add C2102-type likeness to the alternatives in both DETECTED bullets.
- `run811.py` descriptive: count the adjacent interior pairs whose first words are identical after their first glyph
  unit (observed against N's mean), and give G2 and ASYM recomputed with those pairs removed, in both observed and
  null. Descriptive, no call.

## D9 — should-fix — C2 description and construction

**Reason.**
- §6 says the realised RMS slope at γ 2.5 and 5 is "about 1.4× and 2×" B's observed value. The calibration gives
  0.040 and 0.065 against 0.033: **1.2× and 2.0×**.
- `plant_drift` sorts a null base by noisy keys. That removes the avoidance: the same-start mean is 93.6 and 96.9,
  against B's 55. So C2 tests drift without avoidance.
- G2 holds (0.000 and 0.010 at α 0.01). ASYM reaches 0.035 at γ 5, which the DIRECTIONAL reading should quote.

**Proposed edits.**
- §6 C2: "realised RMS slope 0.040 and 0.065 (1.2× and 2.0× B's 0.033; under within-paragraph shuffles the mean is
  0.027 and the 95th percentile 0.044). The plants do not keep the avoidance (same-start mean about 94 against 55)."
- Optional: add γ 7.5. Better, draw drift inside N's constraint set: a Metropolis chain of swaps that keep
  `same_adj`, tilted by exp(γ · slope[g] · depth), as in `plant_lookalike_avoid`.
- §7 DIRECTIONAL: "ASYM size under C2 drift at 2× the observed slope: 0.035 at α 0.01."

## D10 — should-fix — Currier A: largely not blind, and no reading is pre-written

**Reason.**
- A's lines-2..n O/E table was printed in full (D1), with large published departures (`q`→`t` 0.20, `t`→`ch` 2.3,
  `q`→`ch` 2.2). A's gallows rows were printed in PHASE_788's log.
- A T1-A detection is therefore foreseeable and carries nothing. A NOT DETECTED in A would be the only informative
  outcome, and then only at A's own C1 power (pending in the calibration).
- §7 has no A reading, which invites a post-hoc one: for example, "the acrostic is in A" if B is NOT DETECTED and A
  is DETECTED.

**Proposed edits.**
- §5 table: T1-A and T1-dir-A become `descriptive (largely not blind, §2)`. No calls in A.
- §7: add
  ```
  **Currier A (descriptive).** A's table was printed before the lock (§2), so an A dependence is foreseeable and is
  not read for either idea. Only an A result without dependence, at A's C1 power, is noted, as a bound of the same
  form as B's.
  ```
- `run811.py`: produce calls for `ZL_B` only. For the other keys store the statistics without a `calls` entry.

## D11 — should-fix — LOOK is lowered by letter streams; drop the numeric prior

**Reason.**
- C1 full plants lower LOOK: the median look ratio is 0.66 for Italian (T5 rejection 0.18 at 0.05), 0.86 for English
  and 0.91 for Latin.
- A many-to-one map that sends frequent letter neighbours to different glyphs can thin look-alike neighbours. So a
  low LOOK is not specific to a visual rule.
- "Idea 5's 30% is not moved much" quotes a same-model speculative prior in a pre-registration; it should not anchor
  any reading.

**Proposed edit.** Fold this into D2's §7 Idea 5 text (already included there) and delete the "30%" sentence.

## D12 — minor — unreadable starts move in the null

**Reason.** `-1` lines are permuted with the rest, so a null draw can lose a different number of readable pairs than
the observed order. B has 568 adjacent pairs and 564 readable, so at most 4 pairs and 2–4 lines are involved. The
test stays exact under an exchangeable H0 but not under "unreadable lines sit where damage is". The effect is
negligible.

**Proposed edit (optional).** In `null_orders`, permute only readable positions among readable slots. Keep `-1` slots
fixed, so every draw has the observed readable-pair count. If not adopted, add one line to §4: "Unreadable starts
(at most 4 pairs in B) move with their lines in N."

## D13 — minor — provenance and labels in `run811.py`

**Proposed edits.**
- Store the sha256 of `data/transcriptions/reference/ZL_official.txt` and of the H source file, `git rev-parse HEAD`
  and the lock tag in `run811.json`, as PHASE_788 did.
- §4 says N_B4 is "reported only if T1 fires", but `run811.py` computes and logs it always. Write "computed always;
  read only if T1 fires".
- With D10, store calls for `ZL_B` only.

## D14 — minor — `plant_reversible` docstring

**Reason.** The docstring says the chain runs "over the paragraph's own glyph multiset approximately". The code draws
every paragraph from the pooled π, which removes between-paragraph composition differences, and the planted
same-start mean is 84 against B's 55. G2's power under C3 is still correct as a demonstration, but the description
is wrong.

**Proposed edit.** Docstring: "each interior is redrawn as a stationary reversible chain over the pooled interior
start marginal (paragraph composition not kept)". In §6 C3, add "(paragraph composition not kept)".

## D15 — minor — LOOKALIKE set inconsistency

**Reason.** Any two plain gallows are look-alike, but among the benched gallows only `cth`/`ckh` and `cph`/`cfh` are.
By the same shape rule, every pair of benched gallows should count (`cth`/`cph`, `ckh`/`cfh` and so on). The counts are
about 0, so the effect is negligible, but the set is meant to be fixed by shape before the lock.

**Proposed edit.** `LOOKALIKE = ({'ch','sh'},) + pairs(GALLOWS) + pairs(('cth','ckh','cph','cfh'))`. Update §4 to
match.

## D16 — minor — `planted_same_over_sum_p2`

**Reason.** It divides the pooled same-start rate by a *global* Σp² and, at fraction < 1, mixes planted and unplanted
paragraphs. It is therefore not comparable with C2101/C2103's within-paragraph ratios (0.60 in B's interior).

**Proposed edit.** Compute it on the planted paragraphs only, with `ls788.exact_parts` (Σ c(c−1)/m per paragraph),
and report it beside B's 0.60 (0.465–0.732).

## D17 — information — checks that passed

- **IPF / G2.** On 200 null tables from a null-resampled B, row residuals are below 1e-13 after 50 iterations.
  G2 is identical (difference below 6e-13) at 50, 200 and 2,000 iterations. Observed and null are scored the same
  way despite the batch-global stopping rule. The exact-QI smoke gives G2 ≈ 0.
- **Sampler.** The keys `blk*2 + U[0,1)` give a uniform permutation inside each block. Acceptance on the same-start
  count is exact rejection sampling, and the adaptive batch size does not bias it (draws are i.i.d.). Uniform over
  index permutations is uniform over distinct sequences, since each sequence has the same number of index
  pre-images. The conditional set always contains the observed order, so `run811` cannot stall on the real counts
  (the calibration used the same counts).
- **ASYM under N.** N is invariant under reversal, so null tables are symmetric in expectation. C0 and C3 confirm its
  size (0.010 and 0.010 at α 0.01).
- **Tables and p-values.** `tables()` row indexing and `to_table_codes()` pooling are correct. The p-values are
  (1 + #)/(n + 1), with ≤ for LOOK (discrete, conservative: C0 LOOK 0.018 at 0.05).
- **`describe()`.** The look-cell loop counts directed a→b on raw codes, in observed and null, correctly. No bug.
- **Multiple testing.** With D2 and D10, there is one confirmatory test (T1-B, α 0.01), one gated characterisation
  (T1-dir, α 0.01, read only if T1 fires), and everything else descriptive. That is adequate; no correction is
  needed.

---

## D18 — minor — rejection-sampler runtime on strongly clustered plants

**Reason.**
- B's longest interior has 26 lines. A plant that puts most of a long interior into one contiguous run, as C3 with a
  large self-weight in R can, has an exact acceptance as low as about 1e-5. Cells then take minutes per replicate.
- The audit sampled 60 C3 ε 1.0 replicates: the worst paragraph's acceptance had quantiles 0.0007 (minimum), 0.0012
  (5%) and 0.024 (median). Over 200 replicates, worse tails are likely.
- When the audit ended, `B C3 reversible eps 1.0` had run more than 10 CPU-minutes, against 41 s for ε 0.5. The
  process was still at full single-core load, so this is slow, not hung.
- `run811` is unaffected: the real counts are the ones the calibration's C0 base already uses.

**Proposed edit.** In `null_orders`, track accepted/proposed per paragraph. If the estimated acceptance falls below
1e-5 after 10^6 proposals, log the paragraph and switch it to an exact enumeration. Alternatively, skip the replicate
and count the skips in the cell. Report skips in `cal811.json`.

---

## Addendum — calibration status when the audit ended

`results/cal811_log.txt` was re-read at the end of the audit. It still ends at `B C3 reversible eps 0.5`;
`B C3 eps 1.0` was running (D18). Not yet available: B C3 ε 1.0, B C4 (LOOK power), and every A cell (C0, C1, C4).
Before the lock, check:

1. **A C0 size and A C1 power at fractions 1.0, 0.5 (0.75 per D5).** Needed for D10's "A NOT DETECTED at A's power"
   sentence. If A's full-plant power is below 0.80, state "A: unpowered, descriptive".
2. **B C3 ε 1.0.** ASYM should keep its size (about 0.01 at α 0.01). If it does not, the T1-dir reading needs the same
   caveat as D7's interior ends.
3. **B and A C4.** LOOK is descriptive under D2, so C4 only describes what a look-alike avoidance of strength w would
   produce. No threshold depends on it.
4. **The cells this audit proposes:** C0b and C0c (D7), C1b (D6), frac 0.75 (D5). The audit's scratch numbers
   (D6, D7) are indicative (n 40–200, NNULL 300); rerun them in `cal811.py` at the phase's settings before the
   §6 tables are filled.

The scratch scripts used here are `h0prime811.py`, `mapfair811.py`, `acc811.py` and `acc811b.py`, in the session
scratchpad (`C:\Users\EPILEC~1\AppData\Local\Temp\claude\157221c08219ed8f\07456414-9a20-4b3e-a016-e12d400193fc\scratchpad\`).
They read the transcript only through `Q.resample_null`, through the pooled interior start marginal and the
unreadable-line mask (`plant_reversible`), or through published ratios and marginals (C2101 by-glyph, C2104 position
marginals).

---

## Confirmation pass (pre-registration v3, before the lock)

**Scope and blind rule.** Read: `PRE_REGISTRATION.md` v3, `lsq811.py`, `cal811.py`, `run811.py`, the new audit
scripts, `cal811_log.txt` and `cal811.json`. The §6 tables were checked number by number against the log and the
JSON, C5 included; all match except the rounding noted in E6. One new scratch check (`acc811c.py`) measured the
primary N's per-paragraph acceptance on null-resampled bases. That acceptance depends only on the multiset, the
unreadable slots and the published same-start count, so it carries no new order information. No real-order statistic
was computed and `run811.py` was not run.

**Verdict: nothing blocks the lock.** D1–D18 landed as described in §10. The D6 deviation is correct and better than
the audit's version: B's 0.60 is a within-paragraph exact-expectation ratio, so the chunked metric is the comparable
one. The global Σp² metric understates the ratio for natural text, whose short windows repeat letters less than i.i.d.
draws.

| Item | Severity | Finding and edit |
|---|---|---|
| E1 | should-fix | **ALIKE counts identical first words too** (same start, same tail; these are diagonal pairs). G2_NA and ASYM_NA are unaffected, because the diagonal is blanked or unused, but the ALIKE count mixes whole-word repeats (13 in B lines 2..n, PHASE_786 D3) with C2102-type substitutions. Edit: report ALIKE_DIFF (different readable starts) and ALIKE_SAME separately; keep G2_NA/ASYM_NA as they are. Also state in §4 that ALIKE cannot see `q`/`o` alternation (`qokeedy`/`okeedy`: `q` is its own unit, so the tails differ), the largest start pair in B; optionally add a variant that drops a leading `o` from the tails of `q`-starts. |
| E2 | should-fix | **§2 smoke exposure, one consequence missing.** H B is a second reading of the same pages as ZL B, so its printed real-order ALIKE (12 against 15.16) makes ZL B's ALIKE largely foreseeable. Add: "ZL B's ALIKE is therefore not blind in effect (H B, same pages)." Also declare `inv811.py`'s block-4 conditional acceptance on the real interiors (min / 5% / median). It is a function of the real order's block composition, not an off-diagonal statistic. |
| E3 | should-fix | **§7, the descriptive companions.** State their power so that neither their silence nor their firing re-attributes T1 or T1-dir after the fact. Add to both DETECTED bullets: "ASYM_TRIM (power at full plants 0.28–0.84), G2_NA, ASYM_NA and N_B4 (uncalibrated) are descriptive. A companion that does not fire does not attribute the dependence to the alternative it controls; a companion that fires does not support a message." |
| E4 | minor | **run811 robustness.** The primary N is safe: minimum per-paragraph acceptance 0.0090 (ZL B), 0.0076 (ZL A), 0.038 (H B), 0.0082 (H A), so 5,000 draws need at most about 0.7·10⁶ proposals, under `MAX_PROPOSALS` 2·10⁶. N_B4's acceptance depends on the real block composition and was not checked blind; a `SlowSampler` there would abort the run before ZL B's result is written. Edit: write ZL B's N result before computing N_B4, and wrap the N_B4 call in `try/except Q.SlowSampler`, recording `'N_B4': 'skipped (SlowSampler)'`. Optionally make `run811` stop if `lock_tag` is empty. |
| E5 | minor | **§6 wording.** (a) "'T1 fires, no direction' happens in up to 43% of replicates": 43% is ASYM's miss rate; the joint rate is about 39–43% (G2 0.96, ASYM 0.57). Write "about 40%" or record the joint rate in `cal811`. (b) Note that C1b plants sit at 0.67–0.70, in the upper part of B's interval (B 0.60), because the filter keeps the lower tail of greedy maps. (c) ASYM_TRIM 0.030 at α 0.01 under C2 γ 10 (0.005 at γ 15, not monotone): note it as probably Monte Carlo noise. |
| E6 | minor | §6 rounding: C0b λ2 LOOK is 0.015, printed as 0.01. §7: now that §6 is filled, state "f\* = 1.0 (B; A likewise)" in the T1 NOT DETECTED bullet, so that the reading cannot later be re-read at another fraction. |
| E7 | info | **Checks passed.** `evaluate()` stacking: the observed order is row 0 of the index stack, scored by the same code as the nulls, with p = (1 + #null ≥ obs)/(n + 1). Every row has the same unreadable slots (D12), so pair totals match. The D12 sampler is exact: within-block uniform permutation of readable lines over readable slots, by block-ordered keys, then rejection on the count. Tails alignment holds by construction (`start_seqs` keeps one entry per line, and empty H words give −1 for both start and tail); the length assert is adequate (optionally also assert that the first unit matches the start code). ASYM_TRIM masks are right (for m = 3 a paragraph contributes nothing). C2 now keeps the avoidance (same-start 55). The guard skip counts are small (at most 4 of 200). |

Note (2026-12-13): the session scratchpad was removed after a PC restart. The audit scripts cited above are in the repo at `scripts/audit/`: rc811_a1.py to rc811_a8.py (a1.py to a8.py; imports repointed from the scratchpad to their own folder) and acc811.py, acc811b.py, acc811c.py, h0prime811.py, mapfair811.py (copied unchanged).
