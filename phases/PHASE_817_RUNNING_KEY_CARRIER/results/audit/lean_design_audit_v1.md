# PHASE_817 — lean-expert design audit of pre-registration v1 (commit a7e53d40)

**Scope.** The design of `PRE_REGISTRATION.md` v1 and `scripts/rk817.py`, `gen817.py` and `cal817.py`, read against
PHASE_816's conventions (`INDEX.md`, `PRE_REGISTRATION.md` §3, §6 and the audit dispositions, `gen816.py`).

**Blindness.** No pair, gap or periodicity statistic was computed on Currier B's tokens. `cal817.py`'s main was not run.
The checks below use only:
- B's skeleton: line lengths, the certain-slot mask, page and paragraph layout. B's tokens were dropped after loading.
- Per-line word counts of the transcribers, with no token identities.
- Synthetic tokens laid into B's skeleton.

**Compute hold.** A compute hold stopped this audit part-way (coordinator message). Each number below is marked
**[complete]** (its run finished) or **[not run]**. The missing checks are written out as proposed commands in §P.
The scripts and raw logs are in `results/audit/checks/`:
- `synth_run_complete.log`: the complete synthetic size run.
- `run2_partial.log`: the skeleton check, the transcriber check and the weak-key runs, all complete.
  - The paragraph-strata `iid` size run was suspended by the coordinator and never finished; it is not used.
  - The background loop then started the paragraph-strata `slot`, `palette` and `lenvocab` runs anyway, during the
    hold (about 01:03–01:07). Starting them was against the hold, caused by the loop continuing after its suspended
    process ended; it was not a new launch. They finished (30 draws each), and their numbers are reported in E4b.

Severity: **BLOCKING** (fix before any control is scored); **SHOULD-FIX** (fix before the certification, or the
reading overclaims); **NOTE**.

---

## Evidence gathered for this audit

**E1. B's skeleton** [complete; `checks/skel_stats.py`, output recorded here]
- 2,321 lines, 21,632 positions (21,610 certain), 80 pages and 462 paragraphs. The 462 paragraphs are 461 H lines plus
  one paragraph that opens at a page start.
- Classes: 462 F, 459 L and 1,400 I lines. The page × class null has 240 strata; 19 lines sit in strata of size 1.
- Line length: mean 9.32, sd 2.48, median 10, range 1–16. A paragraph has a median of 4 lines and 37 positions.
- Paragraphs by number of interior lines: 0 (67), 1 (125), 2 (85), 3 (57), 4 (44), 5+ (84).
- Residual line length (minus its page × class mean), lag-1 correlation:

  | Pairs of consecutive lines | Correlation | Null (page × class permutation) |
  |---|---|---|
  | Same paragraph | 0.379 (n 1,859) | −0.028, sd 0.028 |
  | Same page | 0.317 (n 2,241) | — |
  | Interior–interior, same paragraph | **0.516** (n 1,005) | — |

- Within page × I strata, 0.477 of the length variance lies between paragraphs.
- Consecutive same-paragraph lines:
  - equal length 0.206, against 0.172 under the null (sd 0.008);
  - equal parity 0.498, against 0.499 (sd 0.011): no parity effect.

**E2. The association the IL null breaks** [complete; `checks/skel_stats2.py`]
- Over triples a, a+1, a+2 in one paragraph, corr(own L_a, intervening L_{a+1}):
  - observed **+0.726** (n 1,400);
  - +0.477 (sd 0.018) when the intervening length is permuted within page × class (the null as written);
  - +0.681 (sd 0.013) when it is permuted within paragraph × class.
- Consecutive interior lines of equal length: 0.259 observed, against 0.203 (sd 0.011) under page × class and 0.237
  (sd 0.010) under paragraph × class.
- Interior lines in paragraph × I strata of size ≥ 2: 0.911.

**E3. Transcriber disagreement on words per line** [complete; `checks/seg_noise.py`]
- B P-text lines matched by (folio, line, placement); word counts compared with H's:

  | Track | Lines in common | Count differs on | \|Δ\| 0 / 1 / 2 / 3+ | Mean Δ |
  |---|---|---|---|---|
  | F | 2,270 | **0.294** | 1,602 / 537 / 93 / 38 | −0.04 |
  | C | 1,067 | 0.371 | | −0.32 |
  | V | 719 | 0.403 | | +0.52 |
  | T | 565 | 0.407 | | −0.44 |
  | G | 342 | 0.325 | | +0.05 |
  | U | 271 | 0.336 | | +0.16 |

- H and F differ by about 0.37 words per line, roughly 0.04 per word boundary. That is a lower bound, because a split
  and a merge inside one line cancel in the count.

**E4. Size of the IL null under synthetic no-key vocabularies in B's skeleton** [complete; 30 draws per generator,
R 200; `checks/synth_null.py`]
- Base: Zipf(1.05) over 3,000 types. Generators:

  | Generator | Construction |
  |---|---|
  | slot | 50% of tokens from a 50-type vocabulary per exact slot 0–10 plus the last slot |
  | edge | 60% of first and last tokens from a 30-type vocabulary each |
  | palette | 50% from a 40-type palette per paragraph |
  | lenvocab | 50% from a 60-type vocabulary per own line-length bin (≤ 7, 8–9, 10–11, ≥ 12) |
  | palslot | 35% palette plus 35% slot |
  | iid | no extra structure |

- These dependences are much stronger per type than B's.
- Results:

  | Generator | UP p ≤ .05 | UP p ≤ .01 | UF p ≤ .05 | UF p ≤ .01 | Largest mean z (P), UP / UF |
  |---|---|---|---|---|---|
  | iid | 1/30 | 0 | 2/30 | 0 | +0.42 (21) / +0.49 (49) |
  | slot | 3/30 | 0 | 1/30 | 0 | +0.58 (35) / +0.74 (51) |
  | edge | 0 | 0 | 1/30 | 0 | +0.55 (20) / +0.49 (80) |
  | palette | 2/30 | 1/30 | 4/30 | 2/30 | +0.35 (35) / +0.46 (37) |
  | lenvocab | 4/30 | 2/30 | 0 | 0 | +0.45 (37) / +0.65 (90) |
  | palslot | 2/30 | 1/30 | 2/30 | 0 | +0.29 (38) / +0.53 (16) |

- Pooled: p ≤ 0.05 in 22 of 360 arm-runs (6.1%), p ≤ 0.01 in 6 of 360 (1.7%). This matches the hotness of §2's i.i.d.
  check (5.3–6.2% and 1.3–1.5%).
- With 30 draws, the SE of a mean z is 0.18, so the largest per-P means are what noise gives across 36–116 periods.
  The even − odd difference in mean z is at most 0.14.
- No per-P bias is detected at these strengths.

**E4b. The same generators under the paragraph × class null** [complete; run during the hold, see above; 30 draws,
R 200; `checks/synth_null_par.py`]

| Generator | UP p ≤ .05 | UP p ≤ .01 | UF p ≤ .05 | UF p ≤ .01 | Largest mean z (P), UP / UF |
|---|---|---|---|---|---|
| slot | 3/30 | 0 | 3/30 | 2/30 | +0.65 (32) / +0.82 (64) |
| palette | 2/30 | 1/30 | 2/30 | 0 | +0.38 (14) / +0.45 (66) |
| lenvocab | 2/30 | 1/30 | 4/30 | 0 | +0.41 (23) / +0.52 (90) |

- Pooled over these three generators:
  - paragraph × class: p ≤ 0.05 in 16 of 180 arm-runs (8.9%), p ≤ 0.01 in 4 of 180 (2.2%);
  - page × class (E4, same generators): 14 of 180 (7.8%) and 5 of 180 (2.8%).
- At these strengths the paragraph strata bring no size advantage; both are mildly hot.
- The largest single mean, +0.82 at P 64 (slot, UF; P 63 is the minimum, −0.73), exceeds what independent noise gives
  over 116 periods (about +0.5). The contrast makes neighbouring P anti-correlated, which allows larger paired swings.
  Not pursued; noted for D10's even/odd descriptive.

**E5. Weak synthetic keys** [complete; 20 draws, R 200]
- Construction: P 24, paragraph restart, a random 26-class hash of the 3,000 types per table, letters at English
  frequencies; λ = 0.05 and 0.10 of the certain tokens keyed.
- Not detected under either strata choice (UP p ≤ 0.05 in 1 of 20).
  - Under page × class, the largest mean z falls at P 11 (λ 0.05) and P 30 (λ 0.10).
  - Under paragraph × class (λ 0.10), the largest mean z (+0.62) falls at P 24 itself, 2.8 SE of a 20-draw mean.
- The pair count of a keyed pair grows as λ², so from §2's z of 50–150 at λ = 1, a rough expectation is z of 0.5–1.5 at
  λ 0.1, 2–6 at 0.2 and 4.5–13 at 0.3. This is an extrapolation, not a measurement (§P).

**[not run]**
- The size of the paragraph-strata null on iid, edge and palslot.
- The power comparison of the two strata at λ 0.2–0.4.

---

## Items

### D1 — BLOCKING — The counter-noise model misses the transcription's word division (E3)
- **The problem.**
  - Slips in `gen817.counters` happen only at line starts, at ε ≤ 0.1 per line.
  - The running count is measured on H's word division. H and F disagree on the word count of 29% of B lines
    (others 33–41%; about 0.04 count differences per boundary).
  - If the scribe's division differs from H's at even half that rate, a keyed pair two lines apart keeps its gap only
    about half the time.
  - Within-line splits and merges also shift the pair's own partial counts (L_a − s and s'). The line-start model never
    produces that.
  - A shifted pair at m = 1 lands exactly on P ± 1 and subtracts from D(P).
- **Consequence.** The operating point that matters for B lies outside the ε grid. A not-PRESENT would cite a
  "certified" sensitivity (λ 1, ε 0) that no transcribed running key can reach.
- **Fix.**
  1. Add a boundary-level noise model, η per word boundary. At each boundary inside a counting unit, with probability η
     the count shifts by ±1 from that point on (a merge or a split). Use η ∈ {0.01, 0.02, 0.04}; 0.04 is about the H–F
     disagreement.
  2. Extend line-start slips to ε ∈ {0.1, 0.2, 0.3}.
  3. Put the H–F-matched point into S2's power map and into §6's not-PRESENT wording: "a key written on the scribe's
     division is measured through H's division, which differs from F's on 29% of lines; at η = 0.04 the detection rate
     is …".
  4. Consider a locked descriptive (§7): the same statistic on F's word division. It is a second B run, so declare it
     in §7 before the lock.

### D2 — SHOULD-FIX — Power falls as λ², and the grid has no boundary (E5)
- λ 0.1 is invisible, and λ ∈ {0.5, 0.75, 1} are probably all detected, so the power map will show no edge.
- S2's in-scope class (λ 1, ε 0) is detected trivially. The meaningful sensitivity is where detection falls below 0.8.
- **Fix.**
  - Use λ ∈ {0.2, 0.3, 0.4, 0.5}, crossed with D1's η, on two plaintexts at P 24 for UP and P 80 for UF.
  - State the smallest λ detected at ≥ 0.8 in §5 and §6.
  - Add to §6's scope: keys that mark only some tokens (one per line, or only some slots) behave as small λ.

### D3 — SHOULD-FIX — The IL null's premise is false as worded; no distortion seen at the strengths tried (E1, E2, E4)
- **The claims.** §1 says nothing in B's known structure is known to see the intervening counts. §2 says "nothing in a
  pair's two tokens sees the lines between them".
- **Why they are false.** In B's skeleton:
  - a pair's own line length predicts the intervening length (corr +0.73);
  - interior lines are serially correlated (0.52);
  - equal-length neighbours are in excess (0.259 against 0.203).

  A token that depends on its own line or paragraph is therefore associated with the intervening count. In B such
  dependence is documented: last-slot vocabulary (C1486, C1427), composition drifting with line length (C2112),
  paragraph composition (C1811), line homogeneity (C1214).
- **What the null does.** The page × class null keeps the page-level part of that association (+0.48) and drops the
  rest. Paragraph × class keeps most of it (+0.68).
- **Measured effect.** At strengths well above B's (E4), the null's size matches the i.i.d. check. No per-P bias or
  even/odd artefact is detected.
- **Fix.**
  1. Reword §1 and §2: the null assumes that, given each token's own line and slot, its identity is independent of how
     the intervening lengths are arranged. State B's skeleton coupling and E4's check.
  2. Run the paragraph × class null (`checks/synth_null_par.py`; for UP, interior lines of size-≥ 2 strata cover
     0.911) beside page × class in design. E4b shows no size advantage for it at these strengths, so the choice rests
     on power (§P, P2) and on keeping more of the length association. Either:
     - choose one by a rule fixed before the design run; or
     - make the second a locked concordance descriptive.
  3. Add the NEGs of D7(a)–(c), which carry this mechanism at B's own coupling.
  4. Add the D10 descriptives that would expose a skeleton artefact in a PRESENT.

### D4 — SHOULD-FIX — The max-T inflation in the tail is unmeasured, and S1 cannot detect it
- **The tail.** Inflation grows toward the tail: about 1.1–1.2× at 0.05 and 1.3–1.7× at 0.01 (§2, E4). At α 0.0025 it
  is unknown. Halving α assumes it stays ≤ 2×.
- **S1's power.** With about 131 NEG and CROSS runs per arm, S1's α clause (≤ 2 runs) passes:
  - with probability about 0.97 under 2× inflation;
  - about 0.86 under 4×.

  The 10% clause at 0.05 flags only a true rate above about 9%. The runs share B's skeleton, so their errors are
  correlated.
- **Fix.** Add a size gate S0, fixed before the design run.
  1. Draw ≥ 2,000 synthetic no-key token sets in B's skeleton (E4's generator mixture), R ≥ 400, and record T.
  2. Set τ_T = max(99.75th percentile of T, Gaussian Bonferroni z*), with z* 3.81 for UP (36 periods) and 4.09 for UF
     (116 periods).
  3. PRESENT requires p ≤ α **and** T ≥ τ_T, as in PHASE_816's G ≥ τ and p ≤ α.

  Bonferroni on per-P z alone is a fallback. Per-P z is calibrated to 0.1%. Check D's null for skew and discreteness at
  the top of UF's range first: few multiples fit a page there, and `n_P_zero_sd` is recorded.

  Also tighten S1:
  - p ≤ 0.01 in at most 4 of the ~131 runs (binomial P(≥ 5) ≈ 0.01 at nominal);
  - for the most B-like families (MIN-D R2L, poschain KBL order 2, register KBL, D7's new NEGs), ≥ 10 design draws each,
    with a per-family check of p ≤ 0.05.

### D5 — SHOULD-FIX — §1's tabula-recta reasoning cites the wrong property
- A progressive shift c_i = p_i + i (mod N) preserves the dependence between adjacent symbols: it moves into their
  differences. So the coupling of C1212 and C2082 does not exclude it.
- What a full-cycle shift flattens is the glyph unigram distribution, and every per-position glyph distribution. B's
  are strongly non-uniform; cite that (e.g. C956's position-dependent forms, or the glyph frequency skew) instead.
- Separate the two forms:
  - a letter-level running shift is outside a word-count statistic;
  - a word-level shift (every glyph of word n shifted by n mod N) makes type identity depend on n mod N. That is a
    table form with N tables and is inside this test when N ∈ 5–120. Say so rather than scoping it out.
- This is a scoping inference, not a hidden verdict, once corrected.

### D6 — NOTE — §1's disjoint-table scoping (C2085)
- The argument is sound for strong keying. With slips only at line starts, a disjoint key gives no identical
  within-line neighbours. Their expectation under a within-line shuffle is positive, so B's chance-level repeats
  (log O/E +0.03) exclude it.
- It does not exclude weak keying: most slots free, or fewer identical neighbours within C2085's uncertainty.
- Write "excluded at strong keying (λ near 1) by C2085; weak disjoint keying not tested".

### D7 — SHOULD-FIX — Controls missing for the mechanisms that could fool this null
Existing coverage of slot dependence on B's skeleton: poschain and register KI / KB / KBL, place scrambles,
place-keyed CROSS carriers, MIN-D. The place-keyed KI h 1 carriers (26 types per slot) are the strongest
skeleton-coupling stress test in the set. Missing:
- **(a) Length chain.** A cross-fitted chain on B's skeleton with context (own line-length bin, KIL place, line class),
  drawn from the other folio half: line-length-dependent vocabulary with B's own autocorrelated lengths, no key.
- **(b) Paragraph register by length.** Paragraphs get a latent register by their mean line length (quantile bins, other
  half), and tokens come by register × KIL place: paragraph-level vocabulary tied to paragraph length (C2112), no key.
- **(c) Scrambles that keep the last slot.**
  - `place_scramble` is called with its default key 'KI' (`cal817.py` line 175), which pools slots ≥ 10 and does not
    keep the last slot. B's line-final vocabulary is lost.
  - Add KIL scrambles at folio level, and (folio, length bin, KIL) scrambles.
  - Report movability, and drop a scramble whose movable share is < 0.9: tokens in size-1 cells are B's own tokens in
    B's order, an exposure.
- **(d) A constant-length-record POSNM** (expected PRESENT): every k-th running position drawn from a small
  record-initial vocabulary. It supports §6's clause on formulaic records (D8).
- **(e)** The η, ε and λ grids of D1 and D2.
- **(f) Restart × arm confusion.** Within a paragraph, page- and global-restart carriers have the same gaps as
  paragraph-restart ones, so UP should detect them for P ≤ 40. Report the restart × arm table (as PHASE_816's R4).

Coverage that is correct:
- NEG and CROSS otherwise follow PHASE_816 and add Timm's own generator.
- POS class/random is a fair model of a modulated carrier: B's place lists, type frequencies modulated by 26·f(u).
- The table form is a fair Polygraphia-like stress case.

### D8 — SHOULD-FIX — §6's PRESENT wording overclaims
- The opening clause, "Token identity in Currier B depends on the exact running word count", reads PRESENT as a
  mechanism. Reword as a measurement: "same-type pairs fall at multiples of P̂ beyond the IL null (z, p, τ_T) and
  beyond the certified NEGs (named)".
- Extend the no-message clause, which is good as far as it goes:
  - formulaic records of near-constant word count with recurring record-initial words;
  - re-lineation from an exemplar whose lines held a regular word count;
  - the skeleton coupling of D3, unless D10's descriptives exclude it.
- PRESENT is a statement about H's word division.
- Give the wording for a PRESENT on UF only.

### D9 — SHOULD-FIX — §6's not-PRESENT scope is incomplete
Add:
- **Running line-count keys** (table = line index mod P): invisible by construction, because IL fixes line distance.
- Keys counting other units (glyphs, syllables, lines).
- λ below the measured boundary (D2).
- Segmentation noise at the H–F level (D1).
- P < 5, which includes a period-2 alternation continuing across line breaks.
- P > 120, which includes the literal Polygraphia (D11).

The frequency-balanced blind spot is framed correctly: equal type marginals per table are invisible to any same-type
pair statistic, except through plaintext repetition. Add that this is the form an encoder imitating a natural surface
would most likely produce.

### D10 — SHOULD-FIX — §7 needs descriptives that expose a skeleton artefact or a few-type artefact in a PRESENT
Add to the locked descriptives:
1. z(P̂) decomposed by pair kind: same slot from start, last–last, other.
2. Contributions by line distance d (2, 3, ≥ 4).
3. The share of D(P̂) carried by the 5 most frequent types. Pairs weight a type with m tokens by m(m − 1)/2, so a few
   hyper-frequent types dominate. Also D(P̂) with per-type weights 1/(m − 1).
4. Mean z on even P against odd P, and the two-sided minimum z.
5. The second-strata z profile (D3).
6. The F-division run, if adopted (D1).

### D11 — SHOULD-FIX — The literal Polygraphia is outside the arms
- Book I's Ave Maria scheme runs through several hundred word tables in sequence. I recall 384; **check this against
  the source**, per the project's quote-verification rule.
- With P above a page's length (median 290 positions), no table recurs within a page, and UF stops at 120. The literal
  scheme is therefore invisible.
- §1 should say the test covers short-cycle analogues (P ≤ 40 per paragraph, ≤ 120 per page), not the Ave Maria tables
  as printed.

### D12 — NOTE — Excluding same-line and adjacent-line pairs is correct
- Their gaps are the same in every replicate, so they add the same amount to D_obs and every D_r and cancel from z
  exactly.
- State the consequences: all power comes from pairs ≥ 2 lines apart, and the o/e at P̂ excludes these pairs on both
  sides.

### D13 — NOTE — The neighbour contrast is adequate
- D(P) removes the smooth 1/P trend of A(P) and smooth gap structure to first order. The null mean removes the rest of
  the expectation.
- A key at P lifts its divisors and multiples (24 → 12, 8, 6, 48), so P̂ may be a harmonic. §7's harmonics cover this;
  add divisors.
- One-sided is right for a key.

### D14 — NOTE — Arms and multiple testing
- UF contains UP's pairs, so Bonferroni over the two arms is conservative. That is fine.
- The P ranges are reasonable for counts that restart per paragraph or per page.
- R 4,000 resolves α 0.0025: at most 9 replicate maxima may reach T.

### D15 — NOTE — Code review (rk817 / gen817 / cal817)
**Verified correct:**
- The gap formula: base = L_a − s_a + s_b, plus a prefix sum over lines a+1 … b−1 of the permuted lengths.
- Pairs are built per (page, type), with b − a ≥ 2; the UP mask is par[a] = par[b].
- Strata are page × class; their lengths are permuted; the own lengths stay in base.
- The contrast indices: A from P_lo − 1 to P_hi + 1, so P 5 uses A(4) and UF uses A(121).
- z, T_r and p: one-sided, with each replicate's maximum scored against the same mean and sd.
- Paragraph detection is the same in `rk817.layout` and `gen817.counters` (an H line or a page change).
- Uncertain words count as positions in both the carrier and the statistic.
- The slip logic, the lag copier's index (run[−k] is position n − k), and seed separation across roles (817,000,000
  and 817,500,000 bases, ≤ 170 specs).
- Plaintext ranges are disjoint between design and certification for every text, letters and words. segment_stream's
  n is B's 21,610 certain slots, which matches `letter_ranges`.

**Fixes:**
- `gen817.b_marginals` caches under the constant key 'm', not by skeleton. A call with another skeleton would silently
  return B's marginals. Key the cache by id(sk) and the place key.
- `running_key` consumes the letter on a free slot. Fine, but the docstring's "no letter used" should say "the letter is
  dropped".
- `cal817` uses the four texts in both roles (PHASE_816 used them in design only). Naibbe and the PHASE_815 cipher use
  the same plaintexts in both roles. Declare that certification is not independent for those runs.
- `assert lines != sk['lines']` is a weak guard for scrambles: add a movability check (D7c).
- `run817.py` and `certify817.py` do not exist yet. They need the confirmation pass, including errors being fatal and
  the lock checks of PHASE_816 (S10).
- The M1 and Timm controls run on PHASE_775's (folio, line) skeleton, which merges 11 reused line keys. Their layout
  differs slightly from B's line_key skeleton. Acceptable; declare it.

### D16 — NOTE — §8 exposure
Record the design-stage facts this audit computed: E1–E3, which are skeleton and word-count properties with no token
identities, and the synthetic results E4–E5.

Also list a known B fact that touches same-slot pairs at line distances 2–3: C2101's D2 (nothing detected two or three
lines back for line-initial glyphs, bounded).

### D17 — NOTE — Procedure
- Log each design-stage revision made after an S1 failure (§5), and cap their number. The certification role must stay
  untouched by them.
- Each of D1–D4 and D7 adds controls or rules. Fix them all before the first design run, so that no rule is chosen
  after control results are read.

---

## §P — Checks not run because of the compute hold (exact commands; scripts in `results/audit/checks/`)
Run from `phases/PHASE_817_RUNNING_KEY_CARRIER/results/audit/checks/`, single process, at Idle priority. Each run takes
about 3–4 s per draw at R 200. Outputs: `synth_*.json`, `synthpar_*.json` and stdout.

```bash
# P1. Size of the paragraph x class variant of the IL null (D3) on the generators not yet run (slot, palette and
#     lenvocab are done: E4b, run2_partial.log); compare with synth_run_complete.log (page x class)
for g in iid edge palslot; do python synth_null_par.py $g 30 200 1; done > par_size.log 2>&1
# P2. Power of the two strata on weak synthetic keys (D2, D3): lambda 0.2 / 0.3 / 0.4, P 24, paragraph restart
for g in key20 key30 key40; do python synth_null.py $g 20 200 3; python synth_null_par.py $g 20 200 3; done > power.log 2>&1
```

- Readout for P1: p ≤ 0.05 and p ≤ 0.01 rates per arm, and the largest per-P mean z, against E4.
- Readout for P2: per draw, whether p ≤ 0.0025 holds and whether P̂ ∈ {24, 12, 48}, under each strata choice.
- The scratchpad loop has ended. It finished slot, palette and lenvocab during the hold (disclosed above); nothing of
  this audit is still running.
- D4's S0 gate is a phase step (≥ 2,000 draws), not an audit check.
