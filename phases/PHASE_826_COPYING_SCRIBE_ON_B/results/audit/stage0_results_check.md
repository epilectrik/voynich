# PHASE_826 — stage 0 (Q2) results check

**Verdict: ACCEPT WITH EDITS.** The label NOT REPRODUCED OVER HIS RANGES for R follows from the frozen rule and reproduces.
No fault was found that could have produced it wrongly. The edits (section 5) concern the wording only.

**Reviewer:** a general-purpose agent (same model family), not the lean-expert. This clears rigor and bookkeeping only. Exclusion
wording needs the user's sign-off. 2026-12-23.

**Blindness kept.** The sealed file was not opened, and no sealed value was seen in the public JSON, logs or INDEX. None of his 19
metrics, line-start statistics, near-copy counts or type counts was computed on B. Section 4 uses the previous word's length as
a stratum on B; only the resulting R was printed.

## 1. Freeze and order
- All 18 frozen files match their hashes. The code tag matches in the freeze, all three gates and every cache record.
- The gate results in `stage0_826.json` equal the frozen `gates826A.json`.
- Commit 5b38c423 is at 19:06:00. The run starts at 19:07:06 and B is measured at 20:03:51, after all candidates. No earlier
  measurement of B's R appears in the logs or files. This rests on local times: no remote branch holds the commit yet.
- Reference, G3 and G4 texts date from 2026-12-21, before the freeze, as section 9 plans.
- The run rewrote the frozen `parameter_sets_826.json` with identical content. The candidate stage paused for about 33 minutes
  (19:18 to 19:51). Neither affects results, because every text has its own seed.

## 2. Recomputed from the caches (own label code)
Caches are complete: 1,000, 400, 1,800, 200 and 1,700 records, no duplicates, one code tag, right constants. The candidate
choice, all four labels and the G3 rates match, as does R's G4 power at rates 0.04, 0.06 and 0.08.

| Statistic | B | reference max (z) | envelope max (scored) | candidate max | smallest z | label |
|---|---|---|---|---|---|---|
| **R** | 0.0173 | 0.0060 (8.8) | 0.0076 (200) | 0.0124 | 3.75 | **NOT REPRODUCED OVER HIS RANGES** |
| R_nr | 0.0183 | 0.0075 (8.6) | 0.0063 (149) | 0.0128 | 3.89 | same |
| R_x30 | 0.0168 | 0.0125 (4.0) | 0.0102 (145) | 0.01677 | 2.33 | QUESTIONABLE |
| R_xv | 0.552 | 0.479 (4.2) | 0.418 (200) | 0.488 | 3.16 | same as R; its gate failed |

- p is 0.001 for every statistic on B, the smallest possible at K = 1,000.
- R_x30 fails on z for sets 17 (2.33) and 95 (2.86). Set 17's highest text (0.01677) almost equals B (0.01681).
- For R all 17 sets were judged, on 100 texts each.

## 3. Recomputed from the texts
- **B, own code** (own parser, unit split, pair table, strata and null; nothing shared with g826, fast826 or g823): 8,254
  pairs, same words and mask. R = 0.0173 with two different seeds, p 0.001, null SD 0.0025.
- **B, g823's original function** at the run's seed: R, R_xv and R_x30 equal the recorded values to 1e-14.
- **Nine generated texts** rewritten from their seeds: reference 0, 500, 999; envelope 2, 153; candidates 153/42 (the overall
  maximum), 74/30, 2/75, 105/7. All hashes match, g823 gives the cached R and R_xv to 1e-13, and my own R agrees within 0.0011
  (K = 200).
- **Not recomputed:** R_nr on B and on generated texts, G1, and the other generated texts.

## 4. Search for faults

| Point | Finding |
|---|---|
| Masking, units, page blocks | Same function, slots, mask and strata for B and generated texts; confirmed by my own code |
| K (1,000 for B, 200 for texts) | Changes only the Monte Carlo error of the null mean |
| Null | Calibrated on generated texts: p < 0.05 in 4.5% to 4.9%; p < 0.01 in 0.6% to 1.5% |
| Features only B has | 133 pairs contain a special glyph; without them R is 0.0165 |
| One bifolio | Leaving out one at a time gives 0.0141 (without T1) to 0.0195 |
| Several statistics | The label uses R alone, fixed in advance. Using all 17 sets for R makes the test stricter |
| Candidate selection | Weak, see below |

**The candidates are not "the closest sets".** They are the top five on each of four statistics. Only five (2, 67, 74, 105, 153)
were chosen on R, from one text each. That ranking is mostly noise: over 100 texts every set's mean R lies between −0.0003 and 0.0008.
The real risk is therefore a set with a wide spread, not a high mean. Set 153 is one (habit strength 0; SD 0.0046) and gives the
highest value. Nine other envelope sets also have a singleton share above 0.30 and were not re-run. Their single values lie
between −0.0048 and 0.0038, so nothing suggests they reach 0.0173, but this was not tested.

**Other explanations of B's R** (my checks, not pre-registered). Extra strata lower R by themselves, so each is compared with a
random factor of the same sizes.

| Added stratum | R on B | with a random factor (12 draws) |
|---|---|---|
| Previous word's length | 0.0074 | 0.0124 (0.0097–0.0145) |
| Exact position in line | 0.0105 | 0.0098 (0.0087–0.0112) |
| Half of page side | 0.0155 | 0.0147 (0.0132–0.0164) |

- Finer line position and drift within a page side do not explain R.
- **Previous-word length accounts for part of it.** What remains is above its null (p 0.005, the smallest possible at K = 200).
  Length and the penultimate unit are related, so this does not say which one matters.
- This does not affect the label. It is a second reason not to say "routing" or "ending".

## 5. The proposed wording
Its figures are correct, and it rightly states the anticipation, the phase-record status, the words not claimed and the limit on
copying in general. Edits:

1. **"The 17 closest sets"** is wrong. Write "17 of these sets (the five highest on each of four statistics)".
2. **"200 settings sampled from his ranges"**: one is the published set, 99 are uniform draws and 100 sit at range limits, with one
   text each. Say so.
3. **"At the published settings"**: the exemplar, three constants and the layout came from B. Say this, and that no setting was
   fitted to B. The test at fitted settings (stage 3) is still to come.
4. **Report R_x30**: QUESTIONABLE, with its gate failed. It is the control for frequent words, so it belongs beside "recurring word
   pairs remain an open explanation".
5. **Add the previous word's length** as an open explanation, marked as a check made after the result.
6. **Say what "anticipated" means**: his scribe sees only the last glyph of the previous word, so the result says little about
   copying with a longer memory.
7. **INDEX record 8**: R_xv's label should carry "gate failed". R_nr was not scored for 51 of 200 envelope sets.

**Suggested text**
> In Currier B (hand 3, Stars, bifolia T1–T6; 8,254 certain-space pairs), the first unit of a word depends on the previous word
> beyond that word's last unit (R 0.0173 bits, p 0.001). Markelov's scribe, given B's exemplar, layout and three constants, does
> not reach this value. The highest R was 0.0060 in 1,000 texts at his published parameters, 0.0076 in one text at each of 200
> settings (the published one, 99 random, 100 at range limits), and 0.0124 in 100 texts from each of 17 of those settings (the
> five highest on each of four statistics). This was anticipated: his scribe sees only the last glyph of the previous word. No
> setting was fitted to B; that test is still to come. "Routing" and "ending" are not claimed: their gates failed, and without
> the most frequent words the result is QUESTIONABLE. Recurring word pairs and the previous word's length remain open
> explanations. This does not exclude copying in general, or a scribe with a longer memory. Phase record only, no constraint.

If the 95% bound is quoted, it is "at most about 1.5% of settings, as sampled, with one text each".

## 6. Computed and only read
**Computed:** everything in sections 1 to 4 unless marked otherwise. One process of mine at a time, Idle priority,
PYTHONHASHSEED = 0. One script pair ran just over two minutes in total.
**Only read:** the pre-registration, INDEX, earlier audits, the stage 0 code, G1's result and his scribe's code.
Scratch scripts: `own.py`, `c1.py` to `c5.py` in
`C:\Users\epilectrik\AppData\Local\Temp\claude\s\227561445104\scratchpad\check826`.
