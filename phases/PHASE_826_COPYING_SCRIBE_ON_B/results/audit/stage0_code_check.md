# PHASE_826 — check of v0.2 and the stage 0 code

**Verdict: EDITS NEEDED.** The changes are small. Nothing found would change the R gates (G3 and G4 for R) or the arithmetic of
the R label. Edits 1–4 must be made before the gates run, because the gate cache is tied to the code's hash and any later code
change means running them again. Edits 5–10 can be made in the same pass. No further audit is needed, only a rerun of the smoke
test and G1.

**Reviewer:** the same general-purpose agent as the two audits, under lean rules; not the lean-expert. 2026-12-21.

**Blindness kept.** No metric, R or line-start statistic was computed on B. No run-mode stage was run. My texts used my own
parameter sets and seeds, apart from ten new texts from the envelope set at index 2, which the smoke run had already used.

## 1. What passes

| Point | Result |
|---|---|
| Exemplar cut | 366 words; the remaining words equal his parser's output, in order |
| Mask | rebuilt line by line from the parse; identical, 8,254 pairs |
| Cut paragraph | the exemplar ends at a paragraph end, so `cut_lines` = 0 is right |
| Constants | taken from the fitting half without the exemplar, before the gates; the herbal A rule check passes |
| Worker constants | held in each scribe object, not patched on the class; the earlier Windows fault cannot occur |
| Seeds | no collisions across the text, device, plant, null and line-start streams |
| Device | 24 A and 14 B chunks, both arms excluded, 22 drawn without replacement; the rule matches PHASE_825's |
| Plant | PHASE_823's functions unchanged; plants and their unplanted texts are paired correctly |
| Equivalent size and power | median paired difference, linear interpolation, out-of-grid target fails: as written |
| `label825` | the same rule as `run825.label` |
| `label_stage0` | follows section 6 for certification, REACHED and precedence; p at B uses K = 1,000 |
| `fast826` | same random draws as `g823`; on five collapsed texts (under 300 word types) the largest difference was 7e-15, with identical p-values |
| Order | the script measures B only after the envelope and candidates are complete |

**Collapsed texts are not a problem for R.** R always keeps 8,254 pairs. Over 70 parameter sets of mine, the largest R was
0.0058. I wrote ten more texts from each of the five highest sets and from envelope set index 2. The highest "mean + 3.09 SD" was
0.0094, against a published median of 0.0150 for B's 8,000-pair windows.

## 2. Edits before the gates

**1. BLOCKING. R_nr is not usable when a text has many near copies.**
- Removing near copies leaves pairs chosen by how the two words relate. The null then re-pairs them freely and creates near
  copies again. That alone produces a positive R_nr.
- Four of my 70 sets gave R_nr between 0.022 and 0.027, above any value expected for B, with near-copy shares of 0.35 to 0.82.
  Re-running two near-heavy sets gave means of 0.011 and 0.009, with SDs of 0.017 and 0.013, while their R stayed near 0.
- Such sets would become candidates and could make the R_nr label REACHED or QUESTIONABLE. "Routing" would then be lost to an
  artefact.
- With near-copy share at most 0.15, the largest R_nr in my sets was 0.0055 (47 sets).

> R_nr is scored only if at most 15% of the text's certain-space pairs are near copies. This applies to B and to every generated
> text. If B is not scored, "routing" is not claimed.

In `measure_text`, return "not scored" for R_nr when `nr.mean() > 0.15`. The reference texts in the smoke run have shares of
0.05 to 0.07, so the limit does not touch them.

**2. BLOCKING. The near-copy seal leaks.** Stage B removes `n` from R_nr but keeps `singleton_share`, which is a whole number
divided by n. On a generated text I recovered n = 7,636 exactly from that field alone. Stage B also saves B's number of word types,
a close relative of his hapax metric that section 3 does not list.

> In stage B, move `R_nr.n`, `R_nr.singleton_share`, `near_share` and `types` to the sealed file. The public output for R_nr holds
> only `scored`, `v` and `p`.

The log itself prints no count. If B's R_nr is not scored, the public output shows that its share is above 15%. Section 3 should
say so.

**3. BLOCKING. The word rules ignore the gates.** Section 8 says that a word is lost if R_x30 or R_xv fails G4. `LABEL` compares
only the stage 0 labels. It would also set `routing_allowed` to true when every label is UNRESOLVED, as the smoke run shows.

> `routing_allowed` = R's label is NOT REPRODUCED OVER HIS RANGES, R_nr and R_x30 have the same label, G4 passed for R_x30, and G3
> passed for R_nr and R_x30. `ending_allowed` = the same for R_xv, with G3 and G4 passed for R_xv.

**4. BLOCKING. The freeze lock can be passed too easily.** There is no path in the script that measures B's R without a freeze
file; smoke mode uses a device text and `--time` never reaches stage B. But:
- `check_freeze` accepts any file list, including an empty one. A list that omits the scripts would pass.
- Stage B trusts `G1`, `G3` and `G4` saved in `stage0_826.json`. They carry no code tag, so gates passed by older code would be
  accepted.

> `check_freeze` requires at least: `PRE_REGISTRATION.md`, `g826.py`, `fast826.py`, `stage0_826.py`, `parameter_sets_826.json`,
> `stage0_826.json` as copied at the freeze, PHASE_825's `g825.py`, PHASE_823's `g823.py` and `pilot823.py`, `ls786.py`, his
> `voynich_scribe.py` and `fit.py`, and `ZL3b-n.txt`. Each gate result stores the code tag, and the locked stages require it to equal
> the current tag.

Freeze a **copy** of the gate output (for example `gates826A.json`), because `stage0_826.json` changes when the locked stages run.
The lock guards the script only. Anyone can import `g826` and call `measure_text` on B, so that stays a rule, not a barrier.

## 3. Other edits

**5. IMPORTANT. Candidates with few scored texts.** The code drops a candidate set for a statistic when fewer than 50 of its 100
texts are scored. The text does not say this, and a dropped set could be one of the top five.
> For each statistic, a candidate set is judged on its scored texts if there are at least 50. Otherwise it is listed as "not judged".
> If one of that statistic's own top five is not judged, the label cannot be NOT REPRODUCED OVER HIS RANGES.

R always keeps 8,254 pairs, so this touches only the wording statistics in practice.

**6. IMPORTANT. Disclose the smoke run.** It used the real envelope sets and seeds for the first 12 sets, and the real reference,
device and candidate seeds for a few texts. No B value was involved, so the label is not affected. Say so in section 3 or 9, and
give smoke mode its own seed offsets from now on.

**7. MINOR. The null draw.** Section 5 says each statistic has its own generator. R and R_xv share one, as in PHASE_823. Write:
"R and R_xv share one draw; R_nr and R_x30 have their own."

**8. MINOR. Wrapper paragraph (section 5).** It still describes constants set in worker initializers. Write: "The constants are
passed to each scribe object, not set on his class. Each text records the constants it used, and the run stops on a mismatch."

**9. MINOR. Left-over wording.**
- Section 2: "over his whole parameter range" should be "at settings sampled from his ranges".
- `INDEX.md`: the question still says "any setting in his ranges", and the status line says both "no gate run except G1" and "no
  gate run".
- Section 12 gives the time for the gates only. The envelope and up to 2,000 candidate texts add about 45 minutes at 4 workers.

**10. MINOR. Interrupted cache.** If a run is killed in the middle of a line, the next record is appended to the broken one and both
are lost. They are recomputed at the next start, so results are safe. Write a newline first when the file does not end with one.

## 4. The text against my replacement wording

All 17 edits of the re-audit are in, with the meaning intact, apart from the left-over phrase in section 2 (edit 9). Section 6 adds
the K values and the `fast826` note, and both are accurate.

## 5. What to expect from the gates

- **R:** should pass. In the smoke run, plant rates 0.06 and 0.17 bracket the target. The smoke power figures mean nothing, with 4
  texts and a reference of 8.
- **R_x30:** probably fails, as already written.
- **R_xv:** may fail for a new reason. In the smoke run the equivalent size was only 0.25 at rate 0.17, so 0.30 will be reached only
  near the top of the grid. If the grid never reaches it, the gate fails and "ending" is lost. Do not extend the grid after seeing the
  result. Adding a rate of 0.36 **now**, before any run-mode G4, is legitimate and costs 200 texts.

## 6. Computed here, and taken from files

**Computed** (scratch only; one process, Idle, PYTHONHASHSEED = 0, about seven minutes): the cut and mask checks; the recovery of n;
70 parameter sets of my own (half uniform, half at range limits) with all four statistics at K = 60; ten more texts for each of six
sets; `fast826` against `g823` on five collapsed texts from an earlier pass of the same script.

**Read, not run:** the gate, envelope, candidate, B and label stages; the freeze check; G1 (its logged result is a pass).

**Not tested:** the plant or device at full size, and the edits proposed here. The 15% limit is my choice, made from generated texts
only.

Scratch scripts: `s1.py`, `s2.py` in `C:\Users\epilectrik\AppData\Local\Temp\claude\s\227561445104\scratchpad`.
