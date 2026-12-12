# PHASE_816 — design notes (not a pre-registration)

**Origin.** The user's "carrier wave" idea (2026-12-11): a rule system that flows by its own rules, with a payload
"modulated" on its free choices (steganography; Trithemius's Polygraphia "Ave Maria" cipher, c. 1508: each message
letter selects a word from a table, the output reads as a prayer). The user authorized starting this phase straight
after PHASE_815 ("you can move into the next test immediately after this one is done", 2026-12-11).

**What is already tested (do not repeat):**
- PHASE_777 (C2095): one letter per word at a fixed glyph position (first/second unit; last units descriptive): no
  payload (bounded).
- PHASE_774 (C2091): whole-word code, one spelling per word: excluded for plaintexts with P5 >= 8.
- PHASE_775 (C2093): context-keyed cipher whose alphabet switches with the previous word's ending (K1, K2), by rank
  decoding under the exact edge-frame null: not PRESENT; power partial (8/12 keyed NL ciphers; 0/4 keyed B-like habit
  streams). Machinery: `phases/PHASE_775_BOUNDARY_KEY/scripts/key775.py` (Decoder, run, EF from ef774), `gen775.py`
  (keyed ciphers in B's forms).

**Untested forms this phase targets:**
1. **Position-keyed word tables** (Trithemius-style): the table used for a word depends on its place in the line. The
   same message written at another place gives different words, so PHASE_774's recurrence test cannot see it, and
   PHASE_775's keys (previous ending) are not the key. Such a scheme would itself create position-dependent vocabulary,
   B's strongest property (C956/C357; PHASE_764 line-position dependence far above gibberish).
   - Test: PHASE_775's rank decoding with position keys: KP = zone (first / last / other); KI = word index in the line
     (1..k, capped); KIxK1 = index x previous last glyph. Statistic S, EF null, key gain G = dS_K - dS_K0, as PHASE_775.
     EF keeps zone and edge glyphs; check whether it should also keep the word index (it must keep whatever the null
     must hold fixed, and destroy which token fills a keyed slot).
   - Calibration: keyed ciphers with position keys in B's forms (adapt gen775), NL plaintexts; no-key controls
     (B-fitted habit streams, position-dependent but message-free generators: e.g. PHASE_815's steered cipher without
     plaintext order? B_POS-type scrambles; PHASE_764 gibberish); thresholds and certification on disjoint segments
     before any B statistic; power map stated.
2. **Capacity** (descriptive bound): free entropy per word once the measured rules are accounted for: cross-validated
   conditional entropy H(word | zone, word index, previous ending (two units), line-start context, folio vocabulary)
   with a smoothed backoff model (folio-wise folds). Bits per word and per book; compared with the size a plausible
   payload would need (letters x ~4 bits). An upper bound on any payload of this family; not evidence of one.

**Discipline:** pre-registration, lean design audit, rule check on controls with expectations written first, confirmation
pass, lock, one run, raw commit, lean results check, write-up. Blind: no position-keyed statistic on B before the
lock. Echo-class: any statement linking a result to B carrying content needs the user's sign-off.
