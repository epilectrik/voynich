# PHASE_820 — lean-expert design audit v1 (pre-registration v2, commit 0eab6520)

**Scope.** Rigor only, on what PHASE_820 adds to PHASE_819's locked arm A: the in-place repair, the symmetry of treating
only GER-BR1500, the call and readings, the attribution descriptive, gates G1–G3, the lock mechanics and the exposure
statement. The statistic itself was audited in PHASE_819 and is not re-audited.

**What this audit computed.** No bits, no D_rot, no U, on any real or shuffled corpus. Only:
- text and data checks on the corpora and the raw sources (hashes, line diffs, word counts, raw-line matches);
- the rotation offsets that `pos819.rotate_lines` draws for the reference and repaired GER-BR1500 under the locked
  seeds (integers only).

Read-only; nothing committed.

**Verdict: REVISE.** Two blocking findings. D1: the repair covers only a small share of GER-BR1500's line-end word
breaks; most breaks in that source carry no mark. D2: gate G2 sits on a known knife edge.

---

## Findings

### D1 — BLOCKING. Most of GER-BR1500's line-end word breaks carry no mark. The repair fixes 13 breaks in the window; a conservative count finds at least 340 more.
- **Evidence (text only).** Take adjacent raw lines whose last word w1 and next first word w2 satisfy two conditions:
  w1+w2 is attested at least twice as an interior word, and w2 is never an interior word. Raw-source results for
  GER-BR1500:
  - **Recall on the marked breaks:** 195 of 459 (`=`) and 183 of 448 (`-`), about 0.42.
  - **Unmarked letter-final line ends flagged:** 1,762 of 19,518.
  - **Precision:** a random sample of 12 flagged pairs held 12 genuine breaks (ma|chet, getrun|cken, rey|niget, co|lera,
    Strass|burg, lati|nischen, hy|tzig, gesch|wulst, fu|chtikeit, le|ren, …). "getrun|cken" alone occurs 28 times
    unmarked.
  - **In PHASE_810's corpus window:** 340 lines flagged (5.9%), 35 of them among the 540 test lines. That compares with
    the 11 fragment lines and the 6 test lines the repair touches. After the repair, 335 lines remain flagged (34 in
    test).
  - **This is a lower bound.** Scaled by the recall, it suggests about 800 fragment lines in the window and about 80 in
    test.
  - **Example inside the repaired test block.** blk0087 line 1756 begins with "chen", the tail of the unmarked
    "krie|chen" at raw lines 4613–4614. The repair leaves it in place.
- **Symmetry is kept if the repair is extended.** The same rule flags 1 of 13,227 line ends in LAT-EBEN and 0 of 13,431
  in LAT-PICC; LAT-PICC is a fair check, because the rule's recall on its own marked breaks is 1,480 of 4,384. It flags
  0 of 5,096 in ITA-DANTE. The fault is specific to GER-BR1500 for unmarked breaks as well as marked ones.
- **Consequence.** PRE_REGISTRATION.md has three passages the primary cannot support:
  - the title and §1 Q ("once that corpus's line-end hyphens are repaired");
  - §6, lines 155–156 ("The PARTIAL would then rest on GER-BR1500's print lines, not on the hyphen fragments");
  - §7, line 178 ("The build fault was not the cause").

  The expected PARTIAL (D4) would then be written up as clearing line-end fragments, when roughly 95% of them were never
  repaired.
- **Fix: choose one before calibration.**
  - **(a) Narrow.** Re-title the phase and §1 to "the 13 `=`-marked breaks in the window". Strike or replace the
    passages above. Record the unmarked breaks as an inherited fault (E2) known before the lock. State that the phase
    can then only re-confirm PHASE_819 (D4); it may not be worth running in that form.
  - **(b) Extend.** Repair the unmarked breaks in place under a pre-registered rule:
    - a lexical join rule like the one above, fixed before any statistic;
    - applied to all four raw-text sources, with the counts reported (expected about 0 outside GER-BR1500);
    - its recall measured on the marked breaks with the marks stripped;
    - its precision measured on a blind manual sample and on the three control sources.

    G1's expected count (common820.py:39) and §2 change to match.
  - If the question in the title is to be answered, (b) is the design that answers it.

### D2 — BLOCKING. G2 at z 1.96 is a knife edge whose outcome is close to known, and the known value is not disclosed.
- **The known value.** PHASE_819's gate A2 on the unrepaired GER-BR1500 (`results/cal819.json`) gave D_rot(rot0)
  −0.1373, bootstrap sd 0.0710: |z| = 1.93.
- **Why the repaired value will land near it.** G2 (common820.py:40, cal820.py:101–104; PRE_REGISTRATION.md line 140)
  runs the same code with the same rot0 and rotation seeds. I checked that rot0's offsets agree with the reference on
  every line whose word count is unchanged (D7). The repaired value will therefore sit near 1.93, against a bar of 1.96.
  A failure "stops the phase for diagnosis" with no re-run. Changing the gate after seeing it fail would be an
  asymmetric update.
- **Fix.**
  - Use PHASE_819's own rule. The z of 2.69 is a Bonferroni correction over the 7 corpora, and the call still compares
    against all of them. Alternatively, drop G2 and inherit PHASE_819's A2 pass: the code is unchanged and 23 lines
    differ.
  - Either way, add the logged −0.137 / |z| 1.93 to §9.
  - The same decision is needed under D1(b), where more lines change.

### D3 — SHOULD-FIX. The attribution interval and its three-way label are not a sampling statement about the fragments.
Code: common820.py:124–134. Pre-registration: §3, lines 101–109; §11.7.

- **All six changed test lines sit in one bootstrap unit.** They are lines 1740, 1748, 1749, 1750, 1756 and 1757, all
  in blk0087, out of 27 test units.
  - In about 36% of the draws ((26/27)^27), blk0087 is absent. In those draws Δ is only the refit and selection
    component.
  - The percentile interval is therefore a mixture with a point mass near that component. The label ("adding",
    "lowering" or "no detectable") turns on the sign of a component of order 1e-4, not on the fragments.
- **Δ is a whole-pipeline difference.** It includes the refit on 10 train and 7 val lines that changed, and any change in
  the selected (K, β, KMAX).
  - PHASE_819's GER-BR1500 rotations selected K 7, 8 and 10, with KMAX 8–12, so near-ties exist.
  - A selection flip in one refit could move Δ by more than the fragments' direct effect.
- **Fix.**
  - Report Δ as a point descriptive.
  - Add the median Δ over draws where blk0087 is absent, which isolates the refit component.
  - Record (K, β, KMAX) for the reference and repaired fits: the real fit and the 10 rotations. `d_rot` already stores
    them; the reading rule must use them.
  - Replace the CI label with: "if any fit's (K, β, KMAX) differs, or |Δ| > 0.03, the reading names a model-selection
    change, not fragment content."
  - Apply the same rule to the §7 "never" line (line 201).
  - Under D1(b) the changed test lines spread over many units, but the refit and selection clause still applies.

### D4 — SHOULD-FIX. The expectation and the readings say more than the data can carry.
- **Wrong count.** Line 146 says "6 of the 520 test lines". The in-place split has **540** test lines in 27 units; 520 is
  the re-drawn split's count. Line 79, "27 of 520", is right only for the re-drawn split; label it so.
- **Probability language.**
  - The direct effect of the repair is bounded at about 0.02 (§6's own bound; 203 → 199 letters in the six test lines).
    SURVIVES needs GER-BR1500's D_rot to fall by about 0.15, and NOT REPRODUCED needs it to rise by about 0.044.
  - Neither is reachable through the fragments. Only a selection change could produce either (D3).
  - "Roughly 90%" understates PARTIAL. Say plainly that under the current repair the call cannot change except through
    a pipeline jump, which would itself be diagnosed.
- **What the test can attribute (the user's question).** Yes, state it, but more exactly than "the 6 lines".
  - It can attribute the whole-pipeline effect of the 23 changed lines: 6 test lines in one block, plus the refit on 17
    train and val lines.
  - It cannot speak to unmarked breaks (D1), the line-merge convention (D5), out-of-window breaks or editorial lines
    (D6).
- **Line 178: replace "The build fault was not the cause" with a scoped sentence,** for example: "The 13 `=` breaks in
  the window, repaired at fixed lines (23 lines; 6 test lines in one block), do not account for the non-separation."
- **§7, "SURVIVES with fragments adding".** Its registry-note sentence ("the line-end fragments were carrying part of
  GER-BR1500's D_rot") rests on D3's label; condition it on unchanged (K, β, KMAX).

### D5 — NOTE (wording). The in-place repair is not PHASE_810's convention.
- `build_corpora810.raw_lines` rejoins `-` breaks by deleting the newline. Its 448 `-` breaks are therefore merged into
  single corpus lines of two print lines each.
- The in-place repair moves the `=` fragment and keeps both lines. That is right for attribution at fixed lines, but it is
  not what the builder would have produced for `=`.
- The fault's line-merge and window consequences (run start 2,575 → 2,535) show only in the re-drawn descriptive, where
  the re-draw confounds them.
- **Fix.** Say this in §2.2 and in the §7 readings.

### D6 — NOTE (out of scope; bears on §6 and §7 wording). GER-BR1500 has other build properties specific to it.
- **WOODCUT descriptions.** The source holds 258 English editorial "[WOODCUT: …]" descriptions. They give 110 corpus
  lines, 10 of them in test. No other corpus has them.
- **One-letter list labels.**
  - 12.6% of GER-BR1500's test lines begin with a one-letter list label left by the sentence split. Its interior
    one-letter rate is 0.1%.
  - The other corpora: LAT-EBEN 0.4% and LAT-PICC 1.5%. ITA-DANTE's 20% is natural Italian, with an interior rate of
    14%.
- **Numeral splits.** 28 test lines begin with "lot" after a numeral split.
- **Apparatus brackets.** LAT-PICC and LAT-EBEN contain bracketed apparatus (142 and 599 `[`). Any future scan of
  editorial insertions must cover every source.
- **None of this enters PHASE_820.** It is another reason not to attribute a residual non-separation to "print lines"
  (D1, D4). List these as untested properties.

### D7 — NOTE. The repair is correct for the class it targets (Check 1).
- **Byte identity.** `data_ref/GER-BR1500.json` and the seven unchanged corpora in `data/` are byte-identical to
  PHASE_810's files (sha256).
- **Mapping.** It is asserted in code (build_corpora820.py:147–153).
- **The 23 changed lines.** They match the record and consist exactly of:
  - 11 fragment moves with both lines in the corpus;
  - 2 extensions whose fragment chunk was a filtered one-word chunk: "getrun=|cken. ii. lot" and "nye=|ren. EE".
- **No chains.** Lines 1748–1750 hold two consecutive breaks, ge=|leyt and ge=|netzt, not a chain.
- **Counts.** Words go from 37,436 to 37,425 (−11). Changed lines keep at least 3 words. Units and splits are unchanged.
  One move crosses a split: line 1739 (train) gains "lurt" from line 1740 (test).
- **Spot check: all 13 repairs**, not only 5, match raw source lines 4295–4614 (tru=|cken, ge=|nant, tra=|gent,
  getrun=|cken ×2, zer=|brichet, be=|strichen, nye=|ren, iun=|gen, ver=|lurt, ge=|leyt, ge=|netzt, lati=|nischer).
- **No stray cases.**
  - No `=` follows a letter that folds outside a–z.
  - No letter-`=` occurs mid-line.
  - The two `=` lines followed by a page marker lie outside the window.
  - The Roman numeral ("LX=") is at chunk 32,726, outside the window (3,763–13,157).
- **Pairing.** It holds as claimed. For the rotation seeds (885912, r) with r 0–9, and for the G2 rot0 seed (886012, 0),
  the offsets differ only on the 11 lines whose word count changed. The test units are identical (27), so the bootstrap
  draws are identical.
- **Optional.** G1 checks the indices of the changed lines but not their content (common820.py:89–90). Add an invariant:
  each pair's concatenated letters are preserved.

### D8 — NOTE. The smokes.
- **They did not run on the final script.** common820.py was edited at 13:26:41, after the cal820 smoke (13:22:57) and
  the run820 smoke (13:24:47). Re-run both on the final scripts before the lock, and correct §9, lines 235–238.
- **The smoke Δ is not paired.** `pos819.letter_shuffle` uses one RNG across all lines, and the changed lines have
  different letter counts. The repaired and reference shuffles therefore diverge after line 1430. The smoke Δ (−0.012)
  is not a test of the pairing.
- **Add a zero-bit pre-run assertion** of offset alignment, as in D7, to G1 or run820.

### D9 — NOTE. §2, item 5 ("Committed", lines 84–86).
- The corpus JSON files are git-ignored (`data*/.gitignore`: `*.json`), as in PHASE_810.
- Write: "checksummed at the lock, not committed; regenerated deterministically by build_corpora820.py".

### D10 — NOTE. The call and the lock mechanics are sound (Checks 3 and 5).
- **The call.** `call_a` is imported unchanged; pos819.py's sha256 equals its phase819-lock checksum; there is no diff
  since phase819-lock in PHASE_819's or PHASE_810's scripts.
- **The reduction in §4 is correct.**
  - A GER-BR1500 value in (0.303, 0.344) gives NOT REPRODUCED through the NL-max clause.
  - The VOY-ALL__B agreement fails only at a value of 0.344 or more.
- **The consequence** follows PHASE_819's 3×2 table.
- **The reproduction check** (common820.py:137–151) matches §3 and covers the reference.
- **The override is one assignment** (common820.py:52–55). The reference and the re-drawn corpora are passed straight to
  `d_rot`.
- **Lock mechanics.**
  - The run-once guard runs before any log is opened (run820.py:99–100).
  - `--write-checksums` refuses unless cal820.json exists, so the checksums come after calibration.
  - The run checks the tag copy of the checksum file and refuses a smoke or failed cal820.json.

---

## Symmetry (Check 2)
- **For marked breaks, the treatment is fair.**
  - The scan covers every source and reproduces as stated.
  - LAT-EBEN's two `=` are the separator lines 2 and 14; one more `=` occurs mid-line ("Albrecht = alweg").
  - The dashes are punctuation: in ITA-DANTE the "cune—" / "augure" dash is parenthetical; in LAT-PICC "domino— maximo"
    is apparatus.
  - Repairing only GER-BR1500 is not an asymmetric update within that class.
- **The class E1 named is mostly unmarked in GER-BR1500 (D1).** A rule for unmarked breaks finds about 0 breaks
  elsewhere, so extending the repair keeps the symmetry.

## Exposure (Check 6)
§9 is incomplete. Add:
- PHASE_819's A2 values from cal819.json (D2);
- that all six changed test lines sit in blk0087 (D3);
- that the smokes ran on an earlier common820.py (D8);
- this audit's findings: unmarked-break counts, WOODCUT lines and label starts (D1, D6).

These are text counts, not statistics, but they were known before the lock. No bit-level quantity on any real corpus was
computed by this audit.

## Summary of fixes before calibration
1. Decide D1: narrow the scope (a) or extend the repair (b); then revise the title, §1, §2, §6, §7 and G1.
2. Change G2's rule (2.69, or inherit A2) and disclose |z| 1.93 (D2).
3. Turn the attribution into a point descriptive with a refit component and a (K, β, KMAX) rule (D3).
4. Correct 540, the probability language and the scoped readings (D4); record D5, D6 and D9.
5. Re-run both smokes on the final scripts, and add the offset-alignment assertion (D8).
