# PHASE_790 — Is word order inside a Currier A line free? (exploratory)

**Status:** EXPLORATORY (2026-11-30). Not pre-registered, not locked. No constraint is registered or changed by this
phase; **bookkeeping not done**. A lean-expert rigor review was run and its corrections are applied below.

**Why.** PHASE_789 left one reading open for Currier A: that a line avoids starting like the line above because the
writer brought another word of the same line to the front. That needs word order within a line to be free, which the
registry asserts (C234, "A = POSITION_FREE"). This phase checks that assertion and the reading.

## 1. C234 and its neighbours rest on a loader fault

- `phases/CAS_currier_a_schema/cas_phase2_fields.py` (C234) and `cas_phase1_atomicity.py` (C233) look up
  `header.index('folio')` and `header.index('line')`. The header fields are quoted and no column is called `line`, so
  both fall back to columns 1 and 2 (`complex_word`, `folio`). Their "lines" are one word repeated on one folio:
  9,016 groups, none holding more than one distinct word.
- C234's "zero JS divergence between positions" is therefore true by construction (identical counts at positions 1,
  2, 3; first entropy = last entropy to every digit). Re-running the functions today gives the same output.
- On real lines the same statistic is large (reviewer: first word against interior, 2-character starts, JS 0.167
  against 0.018 ± 0.002 under a within-line shuffle).
- Reviewer's triage of rows sourced "CAS": C233, C234, C235, C236 depend on the grouping; C240 is their composite;
  C237 is mixed (bigram reuse and key-value legs depend on it; TTR does not, and is stale); C238 and C239 need a
  separate check. Eight scripts in that folder share the loader line. Prose that leans on C234 (currier_a.md near
  lines 1106 and 1154, C2025, the CASC `POSITION_FREE` guarantee) needs annotating.
- This is a named method flaw. Withdrawing these rows needs no external test; it does **not** establish the opposite
  claims, which need their own locked runs.

## 2. Word order in A lines is not free

`scripts/order790.py`: real lines against the same lines with words shuffled (ZL, lines of 4+ words).

| Currier A | as run | reviewer, uncertain spaces merged |
|---|---|---|
| last unit of a word → first unit of the next, interior pairs | 0.191 against 0.054 bits, z +34 | excess +0.094 bits, z +22 |
| same, first word → second word (interior shuffled, first kept) | excess +0.105, z +9 | excess +0.071, z +6.4 |
| ordered word pairs that recur | 1,002 against 740 | mostly a consequence of the junction coupling (z +2.1 with junction glyphs held) |

- The script splits at commas (uncertain spaces); 7.5% of A's interior junctions are commas and about 30% of the
  excess comes from them. Quote the merged figures.
- First pair: present, and not distinguishable from the interior (difference −0.005, 95% −0.05 to +0.04). Not "as
  strong as".
- B for comparison: interior excess +0.250 as run, 0.200 merged (PHASE_761: 0.215 at definite spaces).

## 3. Was the avoided word moved inside the line?

`scripts/displaced790.py`: lower-line words starting like the line above, against line orders shuffled within the
paragraph (lower lines of 5+ words).

| position | Currier A | Currier B |
|---|---|---|
| word 1 | 32 against 102.6 | 119 against 188.2 |
| word 2 | 65 against 74.4 | 131 against 119.1 |
| any interior word | 241 against 272.5 ± 10.6 | 487 against 493.9 ± 12.5 |
| last word | 77 against 89.8 | 116 against 107.9 |

- Reviewer's plant (clashing first word exchanged with an interior word): a full exchange mechanism would add about
  +46 (A) and +41 (B) to the interior count. The count-matched null barely moves the figures.
- **B:** exchange within the line makes at most about 35–40% of the avoided clashes; it is not the main mechanism.
- **A:** no excess. A's interior is itself short (−28, z −2.9 under the matched null), which could hide exchanges, so
  the statement is "no excess", not "the avoided word is not in the line". The interior shortfall is a lead only
  (several positions looked at; position in paragraph not controlled).
- Not covered: a word pushed to the next line or after a drawing break; lower lines under 5 words.

## Open
- A locked run for "A has word-junction coupling" (with uncertain spaces merged and position bands) before any
  constraint is registered.
- A's interior shortfall against the line above's first glyph.
- Audit of C235–C239 and of the two other scripts sharing the loader.

## Files
- `scripts/order790.py`, `scripts/displaced790.py`; `results/order790_stdout.txt`, `results/displaced790_stdout.txt`.
- `scripts/audit/` — the reviewer's check scripts and outputs.
