# PHASE_816 — Is Currier B a position-keyed carrier? (rank decoding with position keys)

**Status:** PRE-REGISTRATION v0 (2026-12-12, draft written during oracle-c2's overnight HOLD; no computation yet). Not
audited, not locked. No position-keyed statistic has been computed on Currier B.

## 1. Question and origin
- **Origin.** The user's "carrier wave" idea (2026-12-11): a rule system that flows by its own rules, with a payload
  "modulated" on its free choices. The historical model is steganographic: Trithemius's *Polygraphia* (c. 1508, printed
  1518), whose "Ave Maria" cipher writes each message letter as a word chosen from a table, so that the output reads
  as a Latin prayer. The user authorized this phase to follow PHASE_815 directly (2026-12-11).
- **Already tested (narrower forms):** a letter per word at a fixed glyph position (PHASE_777, C2095: none); a word code
  with one spelling per word (PHASE_774, C2091: excluded for repetitive plaintexts); a cipher keyed by the previous
  word's ending (PHASE_775, C2093: not present, power partial).
- **Untested, and targeted here:** tables keyed by the word's **place in the line**. The same message at another place
  gives other words, so PHASE_774's recurrence test cannot see it, and PHASE_775's keys are the wrong key. Such a scheme
  would itself create position-dependent vocabulary, B's strongest property (C956, C357; PHASE_764).
- **Q1 (confirmatory).** Does ranking B's words within their place in the line realign a hidden order (key gain G above
  the certified threshold under PHASE_775's exact edge-frame null)?
- **Q2 (descriptive).** Capacity: how many bits per word remain free once the measured rules are accounted for (an
  upper bound on any payload of this family).

## 2. Method (`scripts/key816.py`)
PHASE_775's rank decoding, statistic, null and key gain, with position keys: KZ (zone), KI (slot index 0..10, pooled
beyond), KIL (slot index with the last slot of a line as its own context); K0 global ranks as the reference. The EF null
keeps every position's place (positions do not move) and destroys which token fills a keyed place.

## 3. Calibration plan (before any B statistic; `scripts/gen816.py`)
- **Positive controls:** position-keyed carriers in B's forms (B's per-place token lists), hidden units = plaintext
  words or letters (Trithemius), keys KZ / KI / KIL, homophones 1 and 2, PHASE_774/775's plaintexts (NT Latin and
  others, Mesue pharmacy, Codicillus recipes), segments disjoint between design and certification.
- **Their shuffled-plaintext twins** (same tables, no message order).
- **No-message controls with position dependence:** PHASE_774/775's no-message generators; B-fitted position-aware
  chains; PHASE_815's steered verbose cipher with shuffled chunks (position-dependent vocabulary, junction coupling, no
  order); within-place scrambles of B.
- Thresholds from design controls; certification on disjoint segments with criteria fixed first; power map stated
  (which carriers are detected, at what plaintext order index O).

## 4. Readings (to be written in v1)
PRESENT / not PRESENT per key, never an exclusion; scope by the power map; capacity as a bound. Any statement linking a
result to B carrying content is echo-class and needs the user's sign-off.
