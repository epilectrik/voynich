# PHASE_794 — How do Currier A and B differ, and do the differences follow the language/scribe or the subject?

**Status:** COMPLETE (bookkeeping done in v7.48, 2026-12-02). Registered as C2109 (Tier 2). A lean-expert check of
the registry wording against the locked results was run before registration.

**Question.** Between A and B the language, the scribe (Davis: Scribe 1 writes all of A) and the subject change
together. Using the ZL page labels (language, illustration type, hand), this phase measured a profile of statistics
on page groups that hold one or two of the three fixed. For each statistic it asks: does the A–B difference survive
on herbal pages in both languages (HH), and does a change of subject within one scribe and language reproduce it
(s1: hand 1, herbal → pharmaceutical A; s2: hand 2, herbal → bathing B)?

**Lock.** Tag `phase794-lock` (c35907cb). Pre-registration v3 after:
- a first calibration that showed the v1 design underpowered;
- a lean-expert design audit (seven required edits, all applied): corrected interval scaling, a three-state
  contrast rule in which "does not carry" must be shown, line-length-free line-edge statistics, family voting;
- a 120-split calibration that set each statistic's interval level. HF failed and is descriptive.
- a dry run under the final code, which caught a fault in the family rule before the lock.

Blind on every between-group contrast. Samples were drawn by pages without replacement at W = half the smaller
group; 1,000 replicates per contrast.

## Results (locked rules)

| Statistic | A → B (all) | Herbal A → herbal B (HH) | Hand 1: herbal → pharma A (s1) | Hand 2: herbal → bathing B (s2) | Label |
|---|---|---|---|---|---|
| WLEN, word length (units) | 4.49 → 4.98 (+0.50) | 4.36 → 4.66 (+0.31) carries | +0.45 carries | +0.34 carries | **BOTH** |
| HL, last-unit entropy (bits) | 2.60 → 2.21 (−0.39) | 2.64 → 2.33 (−0.31) carries | −0.18 inconclusive | −0.45 carries | **BOTH** |
| J, junction coupling (bits) | 0.093 → 0.201 (+0.107) | 0.088 → 0.200 (+0.112) carries | +0.024 inconclusive | +0.009 inconclusive | **UNRESOLVED** |
| JT2, junction without frequent words | 0.089 → 0.149 (+0.061) | +0.047 inconclusive | −0.006 inconclusive | +0.058 inconclusive | **UNRESOLVED** |
| START, line-first first units | 0.147 → 0.275 (+0.127) | 0.143 → 0.273 (+0.130) carries | +0.064 inconclusive | −0.081 does not carry | **UNRESOLVED** |
| END, line-last last units | +0.020 (interval includes 0) | +0.046 (clear) | +0.012 | −0.077 (clear) | **MASKED** |
| TOP20, formulaicity | +0.014 (includes 0) | −0.020 | +0.011 | **+0.084 (clear)** | NO A–B DIFFERENCE |
| REP, adjacent repetition | −0.04 (includes 0) | −0.11 | −0.09 | −0.07 | NO A–B DIFFERENCE |
| HF, first-unit entropy (descriptive) | 3.37 → 3.21 (−0.17) | −0.09 (includes 0) | −0.17 (clear) | −0.28 (clear) | failed calibration |

**Families → overall: MIXED.** Word length BOTH; last unit MIXED (HL BOTH, END MASKED); first unit (START alone)
UNRESOLVED; junction UNRESOLVED; formulaicity and repetition NO A–B DIFFERENCE. Of the four families with an A–B
difference, none follows only the language/scribe and none only the subject.

## Descriptive
- **Junction coupling and line-start distinctiveness sit with the language on herbal pages.**
  - Herbal B has B's values: J 0.200 against B overall 0.201; START 0.273 against 0.275. Herbal A has A's: J 0.088
    against 0.093; START 0.143 against 0.147.
  - Within one scribe a change of subject moves them little:
    - J: s1 +0.024, s2 +0.009;
    - START: s2 goes the other way (bathing pages are less distinctive at line start than herbal ones).
  - The intervals of s1 and s2 were too wide for the rule to call them "does not carry" (except START in s2). So
    the labels are UNRESOLVED, not FOLLOWS LANGUAGE/SCRIBE.
  - J on lines of 6 or more words (J6) gives the same picture (HH +0.109). The shorter herbal-A lines do not produce
    the junction difference.
- **The same scribe in two languages (L3, hand 3; A side only 2 pages, 592 words; descriptive).** Hand 3's A pages
  (f58r, f58v) have A-like values: J 0.085, START 0.210. Hand 3's stars-B pages have B-like values: J 0.180, START
  0.366. The differences are J +0.095 (95% +0.03 to +0.16) and START +0.156 (+0.05 to +0.25). Word length and
  ending variety differ in the same direction as A against B. On these two pages, then, the junction and line-start
  difference goes with the language even when the scribe is held fixed. It is a two-page lead, not a result.
- **Word length and ending variety move with both.** B's words are longer and their endings less varied. Herbal B
  shows this against herbal A, and so does a change of subject within one hand: pharmaceutical A against herbal A,
  bathing B against herbal B.
- **Formulaicity is a subject effect within hand 2.** The bathing pages concentrate their tokens in fewer word types
  (top-20 share 0.344 against 0.260 on the same hand's herbal pages). A and B overall do not differ on it.
- **Scribes within herbal B differ (small groups, descriptive).** Hand 3's herbal pages (f94–f95, 433 words) have
  low junction coupling (0.055), A-like. Hand 2's herbal pages have 0.184 (h3 difference −0.129, 95% −0.21 to
  −0.03). Hand 5's sit between (0.107). Herbal B is not uniform.
- **Vocabulary overlap** (descriptive). 53% of herbal-B tokens have a type that occurs in herbal A; 61% of bathing-B
  tokens have one in hand 2's herbal B.

## Reading (pre-registered: MIXED)
- No statistic family follows only the language/scribe or only the subject under the locked rule. The within-scribe
  subject contrasts were often too imprecise to show "does not carry".
- Descriptively the profile splits into two kinds of property:
  - **Rule-like properties** (how strongly a word's end predicts the next word's start; how distinctive the first
    word of a line is). On herbal pages they take the value of the language, not the subject. A change of subject
    within one scribe barely moves them. On the only same-scribe pages in two languages they again follow the
    language. That is the pattern expected if A and B are two settings of these rules.
  - **Vocabulary-like properties** (word length, variety of word endings, formulaicity). They move with both the
    language and the subject (the illustration type of the page). That fits topic-dependent word choice in a
    meaningful text, and it fits equally a generator, table or writing habit that changes by section, quire or
    sitting. "Subject" here is only the page label, and the result does not separate these.
- This matches the split named in the pre-registration as "one spelling system per scribe used for different kinds
  of text" only partly: the rule-like part follows the language, but the spelling-like part follows both. It is
  descriptive, and the rule did not certify it.
- Nothing here is a statement about meaning. Language and scribe stay bundled, except on two pages.

## Limits
- At the group sizes available (herbal B 2,386 words; pharmaceutical A 1,538; hand-2 herbal B 1,583) the
  within-scribe subject contrasts have wide intervals. "Inconclusive" is the common state.
- The calibration splits pages at random within a group. It does not see clustering by quire or writing session,
  so between-group intervals may be too narrow. The bathing pages are essentially one quire.
- Herbal B is mostly hand 2, and the hands within herbal B differ (hand 3 low on J).
- J here uses within-line permutation and is not comparable with PHASE_791–793's band-null values.
- L3 rests on two pages.

## What it changes / leads
- **For "two versions of one system":** the two structural rules that distinguish B from A (junction coupling,
  line-start distinctiveness) appear tied to the language rather than to the subject of the page. A test with
  power for "does not carry" would need larger same-scribe, different-subject groups than the manuscript offers.
  Alternatively, the language-only contrast could be widened: are there other pages where one hand writes both A
  and B?
- **Lead:** hand 3's herbal pages (f94–f95) behave like A on junction coupling although written in B.
- **Lead:** formulaicity belongs to the bathing section, not to B as such.

## Not done
- Bookkeeping for PHASE_791–794.
- Explanations 3 and 4 of the pre-registration (stages of one system; encoding settings): an ordering of pages, or a
  search for a mapping between A's and B's word endings.

## Files
- `PRE_REGISTRATION.md`: design, calibration table, revision record.
- `scripts/ab794.py`, `run794.py`.
- `results/phase794_log.txt`, `phase794_results.json`, `phase794_stdout.txt`; `calib/`, `dryrun/`; superseded
  `calib_v1/`, `calib_v2_stopped/`.
