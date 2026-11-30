# PHASE_790 — Is word order inside a Currier A line free? (exploratory)

**Status:** EXPLORATORY (2026-11-30). Not pre-registered, not locked. No constraint is registered or changed by this
phase (recorded in v7.47 as exploratory, no constraint row). A lean-expert rigor review was run and its corrections are applied below.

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

## 4. Audit of the eight scripts that share the loader

`scripts/cas_rerun790.py` re-runs each script's own `main()` with the loader replaced by one that reads the real folio
and line number; the scripts' writes are diverted (the CAS folder is unchanged). Output:
`results/cas_rerun790_stdout.txt` (committed result beside corrected result, key by key).

| Row | Registry statement | Committed (faulty grouping) | Corrected, the script's own verdict | Reading |
|---|---|---|---|---|
| C233 | LINE_ATOMIC, median 3 tokens/line, MI=0 | 9,016 "lines", median 1, MI 0.0 | 1,579 lines, median 7; verdict AMBIGUOUS | falls (and the script's MI function is not an MI) |
| C234 | POSITION_FREE, zero JS | JS 0.0 | JS 0.43; prefix-position chi² p < 10⁻⁶; verdict FIELD_STRUCTURED | falls |
| C235 | 8+ mutually exclusive markers | 0 co-occurrences in all pairs | no exclusion pair; 1,477 of 1,579 lines hold more than one marker; verdict UNSTRUCTURED | falls (the committed verdict was already WEAK_TAGGING) |
| C236 | FLAT, zero vocabulary overlap between markers | definitional under the grouping | no marker set is found, so the test does not run | falls |
| C237 | DATABASE_LIKE, TTR 0.137, 70.7% bigram reuse | key-value 52%, bigram reuse 51% | key-value 5%, bigram reuse 5%, TTR 0.302; verdict FREE_TEXT | falls |
| C238 | Global schema, local instantiation | verdict DOMAIN_LOCAL_SCHEMAS | verdict GLOBAL_SCHEMA_LOCAL_EMPHASIS | does not rest on its source either way: the corrected verdict only says the ten commonest word starts occur in every section |
| C239 | A/B separation designed, 25 of 112,733 cross-transitions | 25 of 34,640; 1,144 "mixed folios" | 25 of 34,640; 0 mixed folios | count unaffected but stale and near-definitional (language is assigned per folio) |
| C240 | NON_SEQUENTIAL_CATEGORICAL_REGISTRY | composite of C233–C237 | — | falls with its parts |

- `cas_ab_encapsulation_test.py` fails on real lines (division by zero); `cas_deep_structure_tests.py` changes
  throughout (entry length 1.3 → 7 words). No registry row was traced to either.
- These are the scripts' own heuristic verdicts (hand-set thresholds), shown to establish that the registered values
  came from the fault. The corrected verdicts are **not** findings: "FIELD_STRUCTURED" or "FREE_TEXT" would need their
  own tests.
- Reach: C233 is cited in 29 files under `context/`, C240 in 28, C234 in 18, C235 in 13, C239 in 10, C236 in 9,
  C237 in 6, C238 in 4. The CASC contract's guarantees LINE_ATOMIC, POSITION_FREE and FLAT cite them as provenance.
- Seen in passing, not audited: C256, C259, C263 and C264 are live Tier 2 rows about "blocks" and "repetitions",
  which C250 invalidated as a transcriber artifact.

## Open
- Done in v7.46 (2026-11-30): C233–C237 and C240 retracted, C238 demoted to Tier 3, C239 rescoped; the CASC
  contract and the citing documents annotated; tables and agents regenerated (1,899 live).
- A locked run for "A has word-junction coupling" (with uncertain spaces merged and position bands) before any
  constraint is registered.
- A's interior shortfall against the line above's first glyph.
- Audit of C235–C239 and of the two other scripts sharing the loader.

## Files
- `scripts/order790.py`, `scripts/displaced790.py`; `results/order790_stdout.txt`, `results/displaced790_stdout.txt`.
- `scripts/audit/` — the reviewer's check scripts and outputs.
