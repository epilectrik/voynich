# PHASE_816 confirmation pass (lean-expert), before the smoke and the lock

Read only inside the phase directory, plus fit815.json and the modules it could touch. No interpretive files read. Nothing computed on B.

**Verified**
- derive816.py implements §4, and every §5 value matches thresholds816.json.
- certify816.py implements §6:
  - scope includes O ≥ O_S;
  - the R2 set has 114 runs (92 NEG, 12 TWIN, 10 CROSS);
  - it refuses on errors.
- Every §6.1 number matches the two JSON files.
- run816 `call()` applies §6 and §7, and it refuses as §10.6 requires.
- Scripts are unchanged from 160d2f02 to HEAD, except that q2 was added.
- Provenance: fit815.json is the only input that differs between the design and certification records. No module run in the certification reads it. The committed fit815.json (3d0427f2) still holds the pinned, verified values.
- q2 follows §8 and E3. Vocabulary, counts and EM weights come from training folds only; Witten–Bell has no tuned parameter. No leakage found.

**BLOCKING (for the lock; the smoke can proceed)**
- **B1, PRE_REGISTRATION.md:315–321.** "Certified threshold", "Certified class … O ≥ O_S" and "arms KZ, KB, KBL" are false after §6.1. Replace the opening sentence and the "Certified class" bullet; keep the other bullets.
  > **not PRESENT on KZ and KBL.** "Ranking within the place in the line (zone, KZ; slot band with the last slot as its own context, KBL) does not realign order among tokens that share their edges, zone, place context and folio × line type above the design threshold τ. Its sensitivity was measured, not certified. KZ detected 5 of 8 in-scope word carriers (detected at O 0.099–0.298; missed at O 0.092, 0.045 and 0.036). KBL detected 14 of 16 (it missed both Turkish carriers, O 0.036)."
  > - **Measured class.** Word units, one spelling per place, aligned tables, keys in TARGET. Carriers like the missed ones are not covered, although their O is above O_S. Keyed habit streams (O 0.047–0.053): 0 of 4 on KZ and KBL.
  > - **KB** is reported without a call. Its G, p and ordered index are not compared with τ_KB, α or δ_KB.
- **B2, :326–330.** Replace with:
  > **PRESENT on KZ or KBL.** Report the arm, the measured rate (KZ 5/8, KBL 14/16) and the arm's R4 column. Say that no lag wording exists (δ is undefined on both arms).
  > - KZ also fired on 2 of 9 KBL-keyed and 1 of 9 KIL-keyed carriers.
  > - KBL cannot tell band, slot and slot-with-last keying apart. Report that the no-message MIN-D R2L draw read PRESENT on KB (G +0.00389) and reached +0.00249 on KBL (τ 0.00271), level with a folio-slot scramble (+0.00248). A KBL G below +0.00389 is within the range no-message controls reached on the band arms.
  > - PHASE_815's zone-steered cipher fired neither arm.

**SHOULD-FIX**
- **S1, §4:187.** The text says "KBL ← KIL", but derive816.py:40, §3:133 and §5's count of 6 use KIL and KBL. Replace with "KBL ← KIL, KBL."
- **S2, §6.1:267–268.** The Turkish explanation is untested: TUR has 5,895 units, fewer than LAT_rec's 7,186, which KBL detected. Replace with: "Its rank recovery is the lowest of the nine texts (0.24–0.47); why is not tested."
- **S3, run816.py:194.** It records `lag_wording_certified` True for KB. Use `cert['arms'][a]['lag_wording'] and cert['arms'][a]['call_available']`, and attach the arm's R4 column to `res['calls'][a]`.
- **S4, Q2 lock coverage.**
  - q2_816.py itself is checksummed. Its run-time inputs are not: mind779.py, fidelity779.json, ctl786.py and ls786.py. Add them to `input_files()`.
  - q2 `--all` does not check itself against the lock. Make it refuse unless sha256(q2_816.py) equals the checksum recorded in run816.json and `provenance.lock_tag` is set.
- **S5.** Run `q2_816.py --controls` before the lock. It scores no B, so a crash found now never forces an edit to a locked file.
- **S6, §7:333–334.**
  - :333: append "(not available in this run)".
  - :334: change "arms KI and KIL" to "arm KB (after certification), arms KI and KIL".

**NOTE**
- §6:253: a blank line separates the R4 row from its table.
- Line 3 still says v1.
- §6.1:270: both misses also fail α (p 0.022 and 0.004).
- §6.1:275: that twin's p (0.001) is below α, so KZ's specificity rests on τ.
- §6.1:295: h 4 is omitted (3–4 of 4).
- Q2's novel rate r̂ is estimated with three training folds and applied with four. It overstates the novel rate slightly, so the flag bits are biased upward, equally for every corpus.
- run816 has no guard against a second non-smoke run. The asserts at :167 and :170 vanish under `-O`.
- cal816's provenance hashes the modules but not the plaintext data files.
- `results/cal816_design_stdout.txt` is untracked.
