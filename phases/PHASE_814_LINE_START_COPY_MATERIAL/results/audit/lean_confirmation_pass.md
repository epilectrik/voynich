# PHASE_814 lean-expert confirmation pass (v2, commit 3232b37d, before the lock)

**Scope:** check that v2 addresses design-audit items D1–D14, and look for new blocking items. Rigor, statistics,
nulls, power, blindness, wording. No reading of meaning.

## What I read
- `PRE_REGISTRATION.md` v2.
- `git diff ee3c06f0 3232b37d -- scripts/lsq814.py`.
- `scripts/run814.py`, `scripts/cal814.py`.
- `results/cal814_log.txt`, `results/audit/test814_log.txt`, `results/audit/smoke_run814_log.txt`.

## What I ran (Idle priority; nothing committed)
- `scripts/audit/lean814_fixed.py` (log `results/audit/lean814_fixed_log.txt`): a composition count of the scored
  pairs that the B_POS base cannot move. It computes no kin values.
- From the committed `results/cal814.json` rows: reference centres and the placement boundaries of the run's rule.
- A one-off count of two-word interior lines in the last-word guard population. Result: 0 of 568.

No kin statistic was computed on B's real first- or last-word order, or on PHASE_813's run members.

## Verdict
**Not ready to lock until E1 is fixed.** E1 is a text fix to the blindness record, not a design defect.

The statistical design of v2 is sound, and every D item is addressed (E9). E2, E4 and E5 are cheap and should be
done before the checksums are written.

---

## Items

### E1 — BLOCKING (text only). The not-blind paragraph is stale, and the forking-path record omits what the redefinition did
- Section 2 still reads: "In the v1 rule check an excess of about +0.020 lay at the copy reference's lower boundary".
- Under v2 the rule-check references (R 1,000) give the following boundaries:
  - B is outside NOCOPY above only for an excess above **+0.034**, the 5th-largest member.
  - B is outside COPY_C below for any excess under **+0.038**, the 5th-smallest member.
- Consequences:
  - NOT SEPARATED is empty.
  - The main reading is in effect a single threshold near +0.035, between the 40-copy world's median (+0.029) and the
    80-copy world's (+0.058).
  - An excess of about +0.020, the value C2102 anticipates, lies inside NOCOPY's band (q95 +0.022) and reads plain
    **GLYPH-LEVEL**.
- So the D1 redefinition moved the anticipated value from a boundary in v1 to a GLYPH-LEVEL reading in v2. The change
  was made for a stated calibration reason (D1). The record must still state its effect, because GLYPH-LEVEL is the
  reading that carries an implication about aligned copying.
- **Fix.**
  1. Replace the v1 sentence with the v2 boundaries above.
  2. Add to the forking-path record: "Under v2's references the anticipated excess reads GLYPH-LEVEL; under v1's it lay
     at the boundary."
  3. Add to section 7 that GLYPH-LEVEL was the anticipated outcome before the run. Its informative content is the
     threshold: B's likeness below what roughly 40–80 aligned copies with the authors' kin distribution would leave.
     The "Not covered" counts (40 copies: GLYPH-LEVEL in 0.620 of worlds) belong in the same sentence, not in a later
     list.
  4. State this to the user at the write-up.

### E2 — SHOULD-FIX. NOCOPY-type draws carry B's real kin on pairs B_POS cannot move; "position leakage" is mislabelled
- Of B's scored off pairs, **42 of 435 at lag 1 and 21 of 314 at lag 2** have both lines immovable under the
  interior-only exchange but movable under X, through lines 2, 3 and n. Another 27 and 30 are immovable under both.
  Every NOCOPY-type draw keeps B's real kin on these pairs. That covers REF_NOCOPY, W_NOCOPY, the base of every COPY
  plant, and my design audit's checks C2 and lean814_bpos.
- **Consequences.**
  - The quantity called "position leakage of X" is not pure edge donation. It is the NOCOPY coset mean minus X's null
    mean, and it mixes edge donation with B's real adjacency on those pairs. Its size is my audit's −0.0044 ± 0.0016
    (R 100), or more accurately **REF_NOCOPY mean −0.0015 ± 0.0005 at R 1,000**.
  - A small part of B's real KOFF has therefore been exposed through the design checks: at most about 0.1 of B's null
    SD (0.016).
  - The decision is not affected. B and every NOCOPY member share these pairs exactly, so B's placement against NOCOPY
    is an exact randomization test under interior-only exchangeability, which is a useful property. COPY_C shares them
    too, except where a copy overwrites a line.
- **Fix.**
  1. In sections 2 and 4.2, replace "biases KOFF by about −0.004" and "position leakage" with the coset description
     and the R 1,000 value.
  2. Qualify "never computed on B's real order": every B_POS draw contains B's real kin on 42 + 21 scored pairs, as a
     constant common to B and the NOCOPY members.
  3. State the exact-test property of the NOCOPY placement in section 5.2.

### E3 — NOTE. The missed W_GLYPH expectation comes from the audit's estimate, not the design
- The expectation (GLYPH 0.005–0.01 above NOCOPY) was taken from my D3/D4 estimate. That estimate was an R 100 mean
  (−0.0044), about 1.8 standard errors from the R 1,000 value (−0.0015), and it mixed two components (E2).
- Observed: W_GLYPH −0.0006, REF_NOCOPY −0.0015.
- **Fix.** Say so in the recorded miss.

### E4 — SHOULD-FIX. v2's library breaks the design-audit scripts the pre-registration cites
- `L.plant` was removed, so `lean814_pool.py` now fails.
- `L._choose_copy` changed its signature, and the new version reads its third argument as a dictionary of word types
  by glyph. `lean814_checks.py` and `lean814_bpos.py` pass the whole lexicon dictionary there, so they now **silently
  place zero copies**.
- The old v1 `_choose_copy` (`lsq814.py` line 291) is still present, shadowed by line 322.
- **Fix.**
  1. Delete the dead definition.
  2. Either add a header note to each `lean814_*` script that its logged numbers came from `lsq814.py` at ee3c06f0, or
     adapt the calls (`lex['types']`, `make_plant`).
  3. Do this before `--write-checksums`, since those scripts are checksummed. The new `lean814_fixed.py` is in the same
     folder; keep or move it.

### E5 — SHOULD-FIX. Realised copy kin is quoted but not measured in the run
- Section 7 states "realised mean kin about 0.77", a value from the v1 audit on the GLYPH base.
- **Fix.** Have `make_plant` record the kin of each placed copy to its source. Log the mean per copy reference
  (COPY_C, COPY_C_START, COPY_CELLRATE), and quote the run's value in the reading.

### E6 — NOTE. The last-word guard has an anticipated direction
- C2112 (terminal-suffix share falls through paragraph bodies) predicts some adjacent-line likeness in last words, so
  a firing guard indicates drift in line endings, not necessarily in first words.
- It qualifies only copy-type readings, which E1 makes unlikely, and its value on B has not been seen: the v2 smoke
  scrambles positions 0 and −1 with seed base 8140, as I confirmed.
- There are no two-word interior lines (0 of 568), so junction coupling between the first and last word does not
  apply.
- **Fix.** One sentence in section 4.1.

### E7 — NOTE. The COPY_C count mapping is the conservative one; say so
- COPY_C uses the copier's number of changed-glyph copies (117) on B's 435 pairs, a rate of 0.27.
- On its own glyph sequence the copier made those 117 copies on about 223 off pairs (0.52). A share-based mapping
  would place about 228 copies in B and separate the references further.
- The chosen mapping is conservative for GLYPH-LEVEL. Section 4.3 says "same number" but not that this is the weaker
  of the two choices.

### E8 — NOTE. G3 shares its source with the design inputs
- The positive control (KOFF z +5.87) uses the same timing members that supply COPY_RATE and the kin targets. It shows
  that KOFF detects the authors' copies. It does not check the calibration. This is appropriate as it stands.

### E9 — NOTE. Checks that pass
Status of each design-audit item:
- **D1:** COPY_C at 117.15 of 435 (rate 0.26931), recomputed in the run from checksummed inputs. COPY_CELLRATE is
  honestly described. "At the link's own rate" is gone.
- **D2:** the third-word guard is disclosed and retired. The smoke scrambles first and last words (`exchange_once`,
  positions (0, −1)). Smoke seeds use base 8140 and the run's use 814. The smoke log shows only scrambled values.
- **D3/D4:** NOCOPY (the B_POS base) is primary, and T7 confirms that only interior first words move, within glyph.
  The drift clause is attached to the copy-type readings in code (`qualifiable`).
- **D5:** `main_reading` implements the tail forms as tabled in section 5.3.
- **D6:** the operating characteristics use the run's own `label1` and `main_reading` against R 1,000 references on
  seeds disjoint from the run's. G1–G3 pass: G1 +0.0564 against +0.0221; G2 0.015 and 0.000; G3 +5.87.
- **D7/D8/D9/D11:** the wording, the COPY_C_START rule, the K1OFF concordance and the Q2 caveats are present and
  computed as stated.
- **D10:** the additions are present, apart from the stale sentence in E1.
- **D12:** the timing file is in `input_files()`. The skeleton hash is asserted. `run814.py` refuses any argument other
  than `--write-checksums`.
- **D13/D14:** tests T1–T7 pass, and the Tier-0 question is put to the user.

### E10 — NOTE. Tier 0, after E1
- Keep D14's recommendation, and add one point: the anticipated reading is GLYPH-LEVEL, which bounds only copy counts
  above about 40–80. No reading of this phase should join the basis of the Tier-0 negative clause.
