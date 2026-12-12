# PHASE_814 lean-expert design audit (before the lock)

**Audited:** pre-registration v1 and scripts at commit ee3c06f0. **Date:** 2026-12-11.
**Scope:** rigor, statistics, null choice, power, blindness, wording, tier. No reading of meaning.

## What I read
- `PRE_REGISTRATION.md`, `scripts/lsq814.py`, `scripts/run814.py`, `scripts/cal814.py`, `scripts/audit/test814.py`.
- `results/cal814_log.txt`, `results/audit/test814_log.txt`, `results/audit/smoke_run814_log.txt` and
  `smoke_run814.json`.
- For reference: `ls787.py` (units, kin, exchange null), `lsq812.py` (paragraphs, build, place), `lsq813.py`
  (measure, cells), `PHASE_813.../results/run813.json`.
- I read no interpretive-layer document.

## What I ran (Idle priority; nothing committed)
All scripts are in `scripts/audit/`, and their logs are in `results/audit/`. None computes a kin statistic on B's real
start-word order or on PHASE_813's run members (0–999). The scripts use plants, scrambled B draws, composition counts
and glyph-level cell tables (B's cells are committed in run813.json).

| Script | What it does |
|---|---|
| `lean814_posrate.py` | null distribution of the positive-part sum of off-diagonal FK cell excess, Σ max(0, O − E), under PHASE_813's own start-glyph null (exact813, 1,000 draws) |
| `lean814_checks.py` | C1: exchange-class sizes. C2: position leakage of X, measured on B_POS (B with interior first words exchanged only among interior lines; edge lines keep theirs). C3: realised copy kin; copies restricted to line-start types. C4: the copier's realised changed-glyph copy count (timing members 5000–5039, composition only); copy plants at other counts |
| `lean814_pool.py` | (a) the interior-only exchange pool on plants; (b) main-reading rates of the decision rule, from the rule check's own rows (leave-one-out) |
| `lean814_bpos.py` | references built on B_POS: B_POS alone and B_POS with copies at three counts |
| `lean814_comp.py` | composition: lag-1 off pairs that fall in one FK cell |

## Verdict
**NOT READY TO LOCK. Two findings are blocking (D1, D2).**
- D1: the primary copy reference, COPY_LT, does not represent what the pre-registration says it does ("B's link at
  its own rate"). About three quarters of its copies correspond to sampling noise in B's cell table.
- D2: the scrambled smoke computed the guard (KOFF_W3) on B's real third words. The locked run's guard value is
  therefore already known: it does not fire.

The code is otherwise correct as far as I checked (D13). The remaining findings are SHOULD-FIX or NOTE.

---

## Findings

### D1 — BLOCKING. COPY_LT's copy count is mostly sampling noise; "at the link's own rate" is wrong
- The per-cell rate is (O − E)⁺ / O, so COPY_LT places Σ(O − E)⁺ = 81.8 copies in expectation (realised median 80).
- Under PHASE_813's own null on B's start-glyph sequences (exact813.null_index_hybrid, 1,000 draws, leave-one-out
  means), the same positive-part sum is **59.6 ± 5.3** (q95 68.5). B's 81.4 is above all 1,000 draws. B's link is
  real, but about 60 of the 80 copies would be placed even if B had **no link at all**: on null draws the plant
  procedure places 59.7 copies (`lean814_posrate_log.txt`). The excess beyond noise is about 22.
- The pre-registration's own table lists eight cells that sum to 40.3. The other 41.5 is spread over 41 cells with
  small positive excess, which is what noise looks like.
- The copier whose fired implication this phase follows (ts_align100, timing members 5000–5039) made **117
  changed-glyph aligned copies per member on interior–interior lag-1 pairs** (134.8 including the line 3 → 4 pair;
  realised aligned share 0.72 × glyph changed 0.34 ≈ 0.245 of interior lines).
- So COPY_LT is neither of the two defensible anchors. It is about 3.6 times the beyond-noise count and about two
  thirds of the copier's own count. KOFF excess on plants (R = 100, audit seeds):

  | Copy reference | Copies | KOFF excess median [q05, q95] |
  |---|---|---|
  | COPY_LT at rate × 0.27 (≈ beyond-noise count) | 21 | +0.016 [−0.010, +0.035] (not separable from GLYPH, q95 +0.021) |
  | COPY_LT_HALF (rule check) | 40 | +0.029 [+0.005, +0.054] |
  | COPY_LT | 79–80 | +0.058 [+0.037, +0.081] |
  | B_POS + copies at the copier's count (117/435 per off pair) | 118 | +0.077 [+0.053, +0.102] |

- **Fix.**
  1. Define the primary copy reference by a rule stated without reference to B's start words. The natural rule is the
     changed-glyph aligned-copy count of the authors' copier at the setting that reproduced the link on G2/ASYM
     (ts_align100), measured on the timing members, per scored interior lag-1 pair, and placed on B's FK-off pairs. In
     B that is 117 copies, a flat rate of about 0.27, or the copier's own realised cell distribution.
  2. Commit that number before the lock.
  3. Keep the present construction as a secondary under an honest name (for example COPY_CELLRATE), described as
     "copies at per-cell rates from B's raw positive cell excess; about 60 of its 80 copies are what sampling noise
     alone produces".
  4. Report a curve over copy counts (about 22, 40, 80, 117) so the reading can state the smallest count that B is
     separated from.
  5. Delete every "at the link's own rate". The design cannot identify the minimal number of copies that would make
     B's link: a copier with ideally targeted rewrites might need only about 22, and there KOFF has no power.
- **Forking-path note.** This change is made after the rule check, with C2102's direction known (D10). It moves
  COPY_LT's lower boundary. Record in section 2 that the reference count was redefined after the design audit, for
  the reason above and before any B statistic. If the author prefers to keep COPY_LT as primary, the readings in
  section 7 must be rewritten to describe it as above. The design cannot keep its current wording.

### D2 — BLOCKING. The smoke exposed the guard on B's real third words; the locked guard is determined
- `run814.exchange_once` scrambles only `body[i][0]` (first words). The smoke then ran `L.measure(pB, ...,
  guard=True)`, so KOFF_W3 was computed on **B's real third-word order**. It is in the committed
  `smoke_run814_log.txt` and `smoke_run814.json`: record (5,000 draws) obs −0.0002, null −0.0044 ± 0.0134, excess
  +0.0041, **z +0.31, p2 0.751, does not fire**. The placement reference gives z +0.24.
- The smoke used the run's seeds (`[814, 99, 0]`, `[814, 99, 1]`). The scrambled first-word blocks have the same
  scoreable slots, labels and class order, so they consume the RNG identically. The locked run will therefore
  reproduce this guard value exactly.
- The pre-registration's blindness record (section 2) does not mention this, and section 5.1 treats the guard as
  blind.
- **Fix.**
  1. Disclose the value in section 2.
  2. Either state that the guard is known, cannot fire, and qualifies nothing, or pre-register a new guard on a word
     position that has never been scored. The last word is one option, exchanged among lines whose last words share
     their first glyph. The second word is a poorer choice: junction coupling (C2106/C1212) ties it to the first
     word, so a firing would be ambiguous between drift and copying.
  3. Change the smoke so that it scrambles every position the run scores, or skips the guard, and give the smoke
     seeds disjoint from the run's.

### D3 — SHOULD-FIX. X's pool lets edge lines leak position effects into interior slots; "exact" is overstated
- The pool is lines 2..n, but scored pairs are interior only (lines 4..n−1). Of 569 scoreable interior lines, 433
  have a same-glyph partner in the pool and 378 among interior lines only. The edge lines (2, 3, n) donate words into
  interior slots under X.
- B_POS isolates this: interior words are exchanged among themselves only and edge lines keep their real words, so
  there is no interior adjacency structure. KOFF excess under X on B_POS is **−0.0044 ± 0.0016** (R 100); K1OFF
  −0.0029 ± 0.0009; KALL −0.0033; K1DIAG +0.0148. So B's excess carries a downward position bias of about 0.3 of B's
  null SD (0.0157). The plants do not carry it, because GLYPH replaces edge lines too.
- An interior-only pool removes the leakage but fails the power gate on plants (GLYPH q95 +0.0217, COPY_LT q05
  +0.0211; 378 exchangeable lines).
- **Fix.** Keep the lines 2..n pool and build the references on B_POS (D4). They then carry the same leakage, and
  the gate holds: B_POS q95 +0.0192, B_POS + COPY_LT q05 +0.0323. Reword section 4.2: X is exact for exchangeability
  of first words given their glyph among lines 2..n of a paragraph, not for "unrelated to its neighbours" among
  interior lines. Report the B_POS bias.

### D4 — SHOULD-FIX. GLYPH is not B-like beyond the glyph sequence
- GLYPH draws from a global token pool. It has none of B's paragraph vocabulary, none of B's edge-line structure
  (D3) and none of B's drift.
- Effects on the comparison:
  - Paragraph vocabulary cancels under X.
  - Edge structure biases B down by about 0.004 (anti-conservative for GLYPH-LEVEL and UNLIKE).
  - First-word drift would bias B up (conservative for GLYPH-LEVEL, anti-conservative for COPY-LEVEL, BETWEEN and
    ABOVE COPY). The only drift guard is now known and flat at third words (D2).
- Centres: GLYPH +0.001, B_POS −0.006.
- **Fix.**
  1. Use B_POS as the no-copy reference, and B_POS with copies as the copy references (`lean814_bpos_log.txt`). This
     keeps B's own words, paragraph vocabulary and edge lines, and destroys only interior order. Its observed values
     are scrambled draws and do not reveal B's KOFF.
  2. Keep GLYPH as a secondary.
  3. Add to COPY-LEVEL, BETWEEN and ABOVE COPY a pre-written clause: "first-word drift along the paragraph is not
     excluded".

### D5 — SHOULD-FIX. GLYPH-LEVEL and COPY-LEVEL admit tail placements that contradict their sentences
- GLYPH-LEVEL requires only that GLYPH is "not outside", which includes TAIL (B high, above GLYPH's q95). Its
  sentence "no more alike than a glyph-level link makes them" is then false.
- In the same way, COPY-LEVEL admits COPY_LT TAIL (B low), which contradicts "at the level of" copies.
- In the rule-check rows this happens to about 5% of GLYPH-world and 5% of COPY_LT-world outcomes.
- **Fix.** Require REPRODUCED for the "level" sentence. Otherwise give a qualified sub-reading, for example
  "GLYPH-LEVEL (B in GLYPH's upper tail)", with its own sentence.

### D6 — SHOULD-FIX. The decision rule's operating characteristics are not stated; extend the rule check
Treating each rule-check member as "B" against the rule-check references (R 200, leave-one-out, "outside" = beyond
all members):

| World | GLYPH-LEVEL | COPY-LEVEL | NOT SEPARATED | other |
|---|---|---|---|---|
| GLYPH | 0.81 (0.05 in GLYPH's upper tail) | 0.005 | 0.18 | UNLIKE 0.005 |
| B_EXCH | 0.80 | 0 | 0.21 | |
| COPY_LT | 0.005 | 0.74 | 0.25 | ABOVE COPY 0.005 |
| COPY_LT_HALF | **0.13** | 0.15 | 0.72 | |
| COPY_T60 | 0.02 | 0.26 | 0.72 | |

- So a GLYPH-LEVEL reading does not exclude copies at half the reference count: one half-count world in eight reads
  GLYPH-LEVEL.
- If B's excess is near C2102's ZL value (about +0.020), it sits at COPY_LT's lower 0.5% boundary (+0.0185 in the
  rule check). The outcome would then turn on noise near the threshold.
- **Fix.**
  1. Add this table to `cal814` for the new primary references (D1, D4), at the run's threshold of at most 4 of
     1,000.
  2. Gate on it, not only on q05 against q95.
  3. Add to the rule check:
     - B_POS-based references;
     - the copier-count reference;
     - the beyond-noise point (about 22 copies);
     - a positive control: KOFF on ts_align100 timing members (the authors' actual copies, in their own vocabulary;
       not run members 0–999), with ts_page timing members as the matching control.
  4. State the half-count false-GLYPH-LEVEL rate in the GLYPH-LEVEL implication.

### D7 — SHOULD-FIX. Reading and implication wording claims more than the plant delivers
- **"B's linked start pairs"**: KOFF uses all 435 lag-1 interior pairs with different first glyphs. The link is a
  redistribution among them, of which only about 22 pairs' worth of positive excess is beyond noise (D1). Say "B's
  interior start pairs with different first glyphs (the pairs the link is measured on)".
- **"Modified as the authors' rules modify them" / "at the authors' modification level, or closer"**: B's vocabulary
  cannot reach the targets. Realised copy kin is 0.77 for COPY_LT against the authors' 0.84 (0.72 with line-start
  types). The plant's copies are less alike than the authors'. Say "copies with the authors' kin distribution as far
  as B's vocabulary allows (realised mean 0.77)".
- **The paired PHASE_813/814 sentence** ("B's linked pairs lack the likeness aligned copies leave") must name the
  copy count and kind tested.
- **The GLYPH-LEVEL implication** must also name what it does not cover:
  - fewer copies (D6);
  - heavier rewriting;
  - copies from other words of the line above;
  - copies that coin words B does not use.

### D8 — SHOULD-FIX. The copy lexicon is a free choice with a visible effect
- With candidates restricted to B's line-start types, COPY_LT's KOFF median falls from +0.058 to +0.048 and realised
  kin from 0.77 to 0.72. GLYPH draws token-weighted line-start words; copies draw type-uniform from all positions.
- **Fix.** Pre-register which pool is primary and why. All types sit closer to the authors' kin targets; start types
  sit closer to B's line-start vocabulary. Report the other as a sensitivity check under a pre-written rule. If it
  changes the main reading, say so.

### D9 — NOTE. K1OFF is drift-conservative in one direction
- Drift can only raise K1OFF, so for statements of the form "B is below copies", K1OFF is conservative.
- It also separates better: in the rule check, COPY_LT q05 +0.042 against GLYPH q95 +0.016, compared with KOFF's
  +0.037 against +0.021. Its position bias is −0.003 (D3).
- One option is K1OFF as a co-primary for the GLYPH-LEVEL direction only. This is optional. Decide it before the
  lock, with this rationale, not after.

### D10 — SHOULD-FIX. Blindness record: add what the smoke exposed and what the prior implies
Add to section 2:
1. The guard value (D2).
2. B's X-orbit null for KOFF (null mean +0.0067 ± 0.0157). It comes from the smoke, and the run will reproduce it
   with the same seeds. It is harmless, but it is exposed.
3. The Q2 values for **all five** ensembles. The smoke printed them from the committed tables (B r −0.079, −0.046,
   +0.044, +0.021, +0.015; n ≤ B 314, 261, 122, 9, 0 of 1,000). The draft mentions only ts_align100.
4. A plain statement that the confirmatory call is not blind in direction (C2102: ZL all lines, excess about +0.020,
   z +2.61). By D6, a value of that size lies at the COPY_LT boundary.

### D11 — NOTE. Q2 is honestly placed as post hoc and descriptive; add two caveats
- B's off-diagonal cell vector is noise-dominated (positive part 81.4 against a null of 59.6 ± 5.3).
- ts_align100 members have 176–276 off-diagonal FK pairs against B's 448, so their noise levels differ from B's.
  (The direction favours B correlating better under a shared process, so B's low r is not explained by noise.)
- The run log prints a placement-style "n ≤ B". Label that line "descriptive, post hoc, seen before the lock".

### D12 — NOTE. Provenance gaps
- The authors' kin-target file (`external/phase813_gen/timing_run813_ts_align100.jsonl`) is hashed into the results
  but is not in the lock checksums, so it could change between lock and run unnoticed.
- The skeleton (from the transcript) is not verified.
- **Fix.**
  1. Add the timing file to `input_files()`.
  2. Assert `T.skeleton_sha256(sk) == run813['skeleton_sha256']`.
  3. `input_files()` globs `scripts/audit/*.py`, so the `lean814_*.py` scripts written for this audit will enter the
     checksums. Keep or move them before `--write-checksums`.

### D13 — NOTE. Code checks that pass
- T1–T6 pass, and `kin_stats` indexing is correct: `K[P[:, ia], P[:, ib]]` scores the words placed at the slots.
- `exchange_draws` gives uniform within-class permutations, with row 0 the identity.
- Plants keep B's glyph sequence and start codes.
- No lag-1 off pair falls in a single FK cell (0 of 435), so KOFF's off pairs and the copy-eligible pairs coincide.
- `main_reading` matches the table in section 5.3. The guard logic matches section 5.1. Generated-file and per-member
  hashes are verified against run813.json, as the smoke showed.
- The PHASE_813 cells count 494 pairs, including unscoreable starts, against 480 scoreable pairs here. The rates
  transfer as proportions; minor.
- Copy chains (copying an already copied word) are realistic and lower KOFF slightly; keep them.

### D14 — NOTE. Tier 0
- Putting the Tier-0 question to the user is correct.
- The lean recommendation: no reading of this phase alone should join the basis of the Tier-0 negative clause.
  - The reference is a plant in B's vocabulary, not a generator.
  - The copy count is a design parameter (D1), and fewer copies are read GLYPH-LEVEL at a measurable rate (D6).
  - The call is not blind in direction (D10), and the guard is known (D2).
- If GLYPH-LEVEL results, the row should be a scoped Tier-2 measurement cross-referenced to PHASE_811, PHASE_813,
  C2102 and C2077, as section 7 already proposes. Any link between likeness and generation mechanism needs human
  sign-off.
