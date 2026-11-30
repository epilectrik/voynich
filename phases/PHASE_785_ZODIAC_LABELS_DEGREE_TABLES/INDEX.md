# PHASE_785 — Zodiac figure labels against medieval per-degree tables

**Status:** COMPLETE (bookkeeping done in v7.47, 2026-11-30). Registered as C2100 (Tier 2). A lean-expert check of
the registry wording against the locked results was run before registration; where the row and this record
differ in wording, the row carries the corrected scope.

**Question.** Read one figure label per degree, are labels of degrees in the same category of a medieval degree
table more alike than labels of degrees in different categories? (A route to an external anchor: the categories
come from Alcabitius and Paulus Alexandrinus, not from the manuscript.)

**Lock.** Tag `phase785-lock` (bb86bf04). Pre-registration v2 after a lean-expert design audit (12 edits) and a
full calibration. ZL only; 298 slots, 290 readable labels, 10 signs.

## Verdict (locked rule)
**NOT DETECTED (bounded).** Omnibus p = 0.54 (one test, α = 0.01; 5,000 exchanges of table rows between signs; the
choice among eight tests and 16 reading conventions is inside the null).

| Table | Pair type | p | D (null mean) |
|---|---|---|---|
| masculine / feminine | within sign | 0.47 | +0.013 (+0.003) |
| masculine / feminine | across signs | 0.29 | +0.003 (0.000) |
| light / dark / smoky / void | within sign | 0.09 | +0.021 (+0.002) |
| light / dark / smoky / void | across signs | 0.54 | +0.009 (0.000) |
| Egyptian terms | within sign | 0.46 | +0.010 (+0.002) |
| Egyptian terms | across signs | 0.76 | +0.004 (+0.001) |
| faces | across signs | 0.78 | +0.003 (0.000) |
| monomoiria | across signs | 0.70 | +0.002 (0.000) |

The per-test values are descriptive and not individually protected. D is a difference of mean similarities on a
0–1 scale; the largest is 0.02.

## What the result bounds (from the calibration; see PRE_REGISTRATION.md)
Conditional on a code of a planted kind, read under one of the 16 conventions, detection was at least 55 of 60 for:
- an **ending code** (the label's last glyph unit set by the degree's category) on any of the five tables, carried by
  half the labels or more;
- a **sign-specific name code** (labels of same-category degrees within a sign are copies of the same few names) on
  masculine/feminine or light/dark, carried by half the labels or more; on the terms only if every label carries it;
- a **zodiac-wide name code** on any table at half the labels or more (mostly already excluded by C2090, since such
  codes force cross-sign recurrence far above the labels' 0.23).

Nothing is bounded at a quarter of the labels or below.

## Not excluded
Codes weaker than the bound; reading orders outside the 16 (other ring starts, signs read differently, figures that
skip or double degrees); other tables or other versions of these; a code the similarity measure does not see (word
order in two-word labels, the drawings); labels that name the figures with no reference to degree categories.

## Descriptive (no verdict)
- Other sources: masculine/feminine in Bonatti, Lilly, al-Biruni p 0.23–0.51; light/dark in Bonatti within 0.05,
  cross 0.65; Lilly 0.20 / 0.22; faces in Lilly 0.80. Bonatti and Lilly largely repeat Alcabitius.
- Sparse tables (Alcabitius): pitted 0.35 / 0.39; azemena 0.56 / 0.70; fortune 0.43 / 0.85.
- N2 normalisation: omnibus p 0.73.

## Calibration
All seven null cells passed (at most 4 calls in 400; pooled 22 / 2,800 = 0.79%), including the stress cells the
audit asked for (page palette, same-ruler palette, shared position forms).

## Deviations
- **The locked run crashed after its verdict.** `run785.py` printed the confirmatory result and nine descriptive
  rows, then failed in the last descriptive step (the N2 variant replaced `n1` by `n2`, which calls `n1`), before
  writing the results JSON. The run log was committed as it stood (1cd09584). `scripts/post785.py`, written
  afterwards, repeats the same steps with the same seed, asserts that every confirmatory and descriptive row equals
  the log, writes the JSON and computes the N2 variant correctly. No locked file was changed. The N2 figure is
  therefore post-lock; it is descriptive.
- The design audit changed the statistic before the lock (similarity blocks centred), the background vocabulary of
  the calibration (Currier A words in place of zodiac ring text) and the null-cell bar. All are in the audit record.

## Files
- `PRE_REGISTRATION.md` — design, calibration table, audit record.
- `scripts/zl785.py`, `cal785.py`, `run785.py`, `post785.py`; `scripts/audit/` (inventory, smoke test, audit scripts).
- `results/run_log.txt`, `phase785_results.json`, `post785_log.txt`, `cal785.json`, `cal785_log.txt`.
