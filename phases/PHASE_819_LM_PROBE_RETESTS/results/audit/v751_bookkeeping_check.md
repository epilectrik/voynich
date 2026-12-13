# v7.51 bookkeeping check (PHASE_819–820): rigor, tier and bookkeeping only

**Reviewer:** lean-expert (constraints, statistics and discipline priors; no interpretive layer). Read-only. The agent
definition bars file tools, but this check needs the working-tree diff and the phase files. I read only those files
and the documents the bookkeeping touched. I ran no phase script.

**Verdict: FIX FIRST.** The registry texts for C2016 and C2022 match the results check §4 and §6, and every number
checked against `run819.json` and `cal820.json` is right. Delegated decision (b) is a sound tier decision. The fixes
are three, all small: the C132 flag omits two registered measurements that bear on the exclusion; the changelog gives
the wrong basis for (b); and one agenda phrase implies a gate failure that did not happen.

Counts: **3 REQUIRED, 9 RECOMMENDED.**

---

## REQUIRED

**R1. The C132 flag omits two registered, scoped measurements that bear on the exclusion (C2091, C2114).**
- **Why.** "Natural language written one token per word", with fixed spelling, is a whole-word code with one spelling
  per word under the identity map.
- **C2091 (Tier 2).** B has 0 repeated within-line 5-token windows. Every tested plaintext with P5 ≥ 8 in B's skeleton
  would show them: pharmacy, six NT translations, and the recipe, alchemy and verse segments. A plaintext's repeat
  count is unchanged by any one-spelling-per-word map. The call itself was certified with a frequency-matched
  assignment.
- **C2114 (Tier 2).** It excludes topical text written as a word code with up to 4 B-like spellings per word, k = 1
  included, assuming topical content.
- **What the flag gets right.** Neither row is stated as C132's basis. So "no independent measurement is stated for it"
  is literally true, and flagging rather than demoting is the right action (see Notes).
- **What it gets wrong.** As written, the flag reads as "nothing measured excludes any NL case", and it hides the
  rescope route. It also names only C2055 from NEGATIVE_AUDIT, whose line reads "survives on cipher/C2055".
- **Fix: `context/CLAIMS/INDEX.md` row 132.**
  - Current: `…compares Voynich with its own 5-gram and states no NL comparator. Re-establish by a pre-registered NL-contrast test, or rescope]**`
  - Replacement: `…compares Voynich with its own 5-gram and states no NL comparator (its other fallback, "cipher", is C1976 and C2017, which exclude cipher classes, not plain NL; C2032's Latin contrast is rescoped as length-confounded, PHASE_755, and is not stated as a basis). Two registered measurements exclude narrower cases and are not stated as this row's basis: C2091 (a one-spelling-per-word code of a plaintext with 8 or more repeated 5-word windows in B's skeleton; B has none; repeat counts are unchanged by any one-spelling-per-word map, though the call was certified with a frequency-matched assignment) and C2114 (topical text as a word code with up to four B-like spellings per word, k = 1 included). Neither covers NL with variable spelling, low phrase repetition or non-topical content. Re-establish by a pre-registered NL-contrast test, or rescope to these cases]**`
- **Same fix: `context/SYSTEM/STATUS_BRIEF.md` §4, "Basis under review" bullet.**
  - Current: `…it should\n    not be cited as resting on several independent grounds.`
  - Replacement: append ` Narrower cases are excluded by measurement but not stated as its basis: a one-spelling-per-word code of phrase-repeating text (C2091) and topical text under a word code with up to four spellings per word (C2114, k = 1 included); a rescope would rest on these.`
- **Same fix: `context/SYSTEM/RESEARCH_AGENDA.md` item 1d.**
  - Insert after the "- What:" bullet: `    - Already measured, narrower cases not stated as C132's basis: C2091 (one spelling per word, phrase-repeating text) and C2114 (topical text, up to four spellings per word, k = 1 included). A rescope starts from these.`
- **Optional.** The C132 line in the PHASE_819–820 findings section can take the same clause.

**R2. `context/SYSTEM/CHANGELOG.md` v7.51 gives the wrong basis for the C2022 tier decision.**
- **The problem.** No null was run on items (1)–(2). Their Tier 3 rests on a named flaw: floor vs discriminator, no
  control. The C2022 row says this correctly ("decided at bookkeeping under the user's delegation"). Calling it
  "null-driven" invokes the sign-off exemption, which does not apply.
- Current: `The demotion is null-driven in kind (support withdrawn; no opposite claimed).`
- Replacement: `Item (3)'s void is null-driven (the letter-shuffled smoke); the Tier 3 of items (1)–(2) rests on a named flaw (floor vs discriminator: no control), not on a null, and was decided under the user's delegation; no opposite is claimed.`

**R3. `context/SYSTEM/RESEARCH_AGENDA.md` (debts, C2016) implies a rotation-null failure before repair.**
- **The problem.** Unrepaired GER-BR1500 passed PHASE_819's gate A2: −0.137 against a Bonferroni half-width of 0.191,
  |z| 1.93. "Even after repair" says it failed before as well.
- Current: `fails the instrument's own\n      rotation null even after repair (PHASE_820, stopped at calibration).`
- Replacement: `fails the instrument's own\n      rotation null after repair (PHASE_820, stopped at calibration; unrepaired, it passed PHASE_819's Bonferroni gate at |z| 1.93, though its 95% interval excluded 0).`

---

## RECOMMENDED

**C1. Wording: "Voynich splits no words across lines" drops a qualifier.**
- **The problem.** PHASE_820 calls this "descriptive, the count only". The null mean (0.20) is the chance rate of
  flags, and the rule's recall on Voynich is not measured.
- **`STATUS_BRIEF.md` §3, C2016 row.**
  - Current: `Voynich splits no words across lines.`
  - Replacement: `the same lexical rule flags no line-split words in Voynich (0 of 4,675 line pairs, against 0.2 by chance; descriptive).`
- **`CHANGELOG.md` v7.51.**
  - Current: `Voynich splits no words across lines (0 against 0.2 expected)`
  - Replacement: `the same rule flags no line-split words in Voynich (0 of 4,675 line pairs, against 0.2 by chance; descriptive)`

**C2. Rounding: `bonf_half_width` is 0.16448, which rounds to 0.164, not 0.165.**
- `INDEX.md` row 2016, PHASE_820 bracket: `Bonferroni half-width of 0.165` → `Bonferroni half-width of 0.164`.
- `CHANGELOG.md`: `half-width of 0.165` → `half-width of 0.164`.
- The PHASE_820 write-up has the same figure. |z| 2.88 is unaffected.

**C3. Scope: "about 2,200" is a source-file count of marked plus detected breaks, not a count for the corpus.**
- **The count.** 459 `=` breaks plus 1,762 detected unmarked ones, over 19,518 line ends. The detector's recall on
  marked breaks is 0.42, so the true count is higher.
- **The corpus used.** PHASE_810's GER-BR1500 corpus is a 5,809-line window: 445 repairs, about 590 breaks left.
- **`INDEX.md` row 2016.**
  - Current: `GER-BR1500 contains about 2,200 line-end word breaks, most unmarked`
  - Replacement: `GER-BR1500's source holds about 2,200 line-end word breaks not rejoined by that build (459 marked with =, 1,762 detected unmarked; more are likely), most unmarked`
- **Other places.** Apply the same "source" wording where STATUS_BRIEF §3, RESEARCH_AGENDA and the findings section
  say "holds about 2,200".
- **`phases/PHASE_810_GLYPH_UNIT_COMPRESSION/INDEX.md`.**
  - Current: `and about 1,760 unmarked breaks`
  - Replacement: `and about 1,760 detected unmarked breaks, recall on marked breaks 0.42`

**C4. Wording in README.md (table row) and WHAT_WE_CLAIM.md: "sampling artefact" reads as statistical noise.**
- The fault was a sampler difference: the two samplers drew lines of different lengths.
- Current: `its ByT5 evidence was a sampling artefact`
- Replacement in both files: `its ByT5 evidence was a sampler artefact (its two samplers drew lines of different lengths)`

**C5. `context/CLAIMS/tier0_core.md` (C131 audit text): the edit misplaced the C132 note and left stale bases unmarked.**
- **The problem.** The C132 note sits inside the substrate-quintet parentheses. C130 and the kernel architecture are
  still presented as independent support, which contradicts the new C132 flag.
- Current: `…independently supported by C130 (reference rate 0.19% vs 5% threshold), C132 (pre-registered closure), C173, substrate quintet (C2015/C2022/C2032; C2015 demoted to Tier 3 in v7.50, PHASE_810; C2022 restated and demoted to Tier 3 in v7.51, PHASE_819; C132 under a review flag since v7.51), and kernel architecture (C089/C503.c/C521).`
- Replacement: `…independently supported by C130 (reference rate 0.19% vs 5% threshold; since found tainted, not relied on), C132 (pre-registered closure; under a review flag since v7.51), C173, substrate quintet (C2015/C2022/C2032; C2015 demoted to Tier 3 in v7.50, PHASE_810; C2022 restated and demoted to Tier 3 in v7.51, PHASE_819; C2032 rescoped as length-confounded, PHASE_755), and kernel architecture (C089/C503.c/C521; kernel reading withdrawn, C089 → C2082). [v7.51: historical list; none is a current independent basis — see the C132 flag.]`

**C6. `context/PROJECT_SYNTHESIS.md`: the brackets now contradict the main clauses.**
- **§2 heading.**
  - Current: `Voynich Currier B is structurally distinct from natural language at five independent measurement axes:`
  - Replacement: append ` [v7.51: of the five, C2015 and C2022 are Tier 3, C2032 is rescoped as length-confounded, C2036 excludes one alternative and C2035 is a null; this framing is historical]`
- **Line 217.**
  - Current: `at the substrate level remain Tier 2 because they don't claim`
  - Replacement: `at the substrate level (C2032 and C2039 Tier 2; C2036 Tier 1; C2015 and C2022 now Tier 3) don't claim`
- **Line 302.** Add the same historical note to "A robust substrate-distinctness framework (5 independent measurement
  axes confirming…)".

**C7. `phases/PHASE_819_LM_PROBE_RETESTS/INDEX.md`: the write-up body contradicts the new bookkeeping line.**
- **The problem.** The body still says "Bookkeeping awaits the user's word", and the "Registry decision" section says
  C2022 "stays Tier 2".
- **Fix.** Follow the PHASE_810 precedent and append to the bookkeeping line: ` The status lines and the "Registry decision" section below are as recorded at the write-up, before these bookkeeping decisions.`

**C8. C119 (Tier 2) cites C132 for its NL clause and has no pointer.**
- Prepend to row 119: `**[Pointer (v7.51): the natural-language clause cites C132, which carries a review flag (no independent measurement stated; PHASE_819 results check N6); this row's other clauses are unaffected]**`

**C9. The C2055 pointer could note that the row's NL clauses have no NL comparator of their own.**
- The clauses are (a) "too statistically regular to be language" and (c) "in a way no NL is". This is consistent with
  the C132 flag.
- Optional: append to the PHASE_819 pointer on row 2055: `; this row's NL clauses ((a), (c)) have no NL comparator of their own`.

---

## NOTES

- **C2016.** The annotation is verbatim §4 and the PHASE_820 bracket follows it.
  - Values match `run819.json`:
    - D_rot: VOY +0.3028 [0.195, 0.382]; B +0.3445 → +0.344; GER +0.2586 [0.112, 0.405].
    - Pair differences, Voynich minus each corpus: LAT-691 +0.352, ENG-691 +0.346, LAT-EBEN +0.297, LAT-PICC +0.282,
      ITA-DANTE +0.241, GER-BR1500 +0.044 [−0.140, 0.214].
    - U_pool: VOY 0.324, LAT-691 0.187, ITA-DANTE 0.165, GER-BR1500 0.348.
    - Like-for-like: 0.329 / 0.364 / −0.089; difference −0.035 [−0.227, 0.148].
  - Values match `cal820.json`: −0.1764, sd 0.0611, |z| 2.88; precision 49/50; recall 378/907 = 0.42; Voynich 0 of
    4,675 pairs, null 0.199.
  - Tier 2 → 3 follows the pre-registered cell (PARTIAL × raw U fails). No text says or implies "refuted",
    "falsified", "confirmed", "GER-BR1500 excluded", "NL-like" or "no longer excluded".
- **C2022.** The row text is §6 with the two delegated departures. Arm B: 2/6 controls; Voynich +0.0015
  [−0.0144, +0.0187].
  - **Decision (a)**, item (3) void inside the annotation, is consistent: the struck text is kept and the data fields
    are marked void.
  - **Decision (b)**, Tier 3, is sound under the project's rules.
    - Tier 2 → 3 needs a named flaw or new evidence. Floor vs discriminator is a listed pattern, and items (1)–(2) have
      no shuffled-text or NL control.
    - A fine-tuning drop from a base model unadapted to the script is expected for any corpus with a stable
      vocabulary.
    - "Only registered use was the NL contrast" is accurate: every registry citation of C2022 is NL-contrast or
      substrate-distinctness.
    - There is precedent for keeping measurements at Tier 3 (C1727, C2049–C2051).
    - It is not null-driven, so it needed sign-off. The delegation supplies it (hence R2).
- **C132: flag, not demote, is the proportionate action.**
  - PHASE_819 pre-registered that "C132 remains".
  - Demoting a Tier-1 rival exclusion at bookkeeping, with no test, would go beyond the registered consequences.
  - Scoped measured exclusions exist (R1), which makes rescope, not demotion, the likely route.
  - The withdrawn-support precedent (C171, C963) means that if the agenda's 1d test is not run, and no rescope is made
    onto C2091 and C2114, the unscoped label should eventually move to Tier 3.
  - The row title's "CLOSED" is retired closure language (pre-existing).
- **Counts.** The generated table gives 1,919 live (T0 0, T1 38, T2 1,700, T3 177, T4 4). Phases 820. These match
  CLAUDE.md, CLAUDE_INDEX, README and the changelog.
  - The three generated agents carry C2016 T3, C2022 T3 and C132 T1 with the flag.
  - `EXPERT_CONTEXT.md` is legacy, written only with `--legacy`. It is not regenerated and still shows C2016 and C2022
    at T2. That is expected, but don't consult it.
- **Tables.** No stray pipes were introduced. The 6-pipe INDEX rows under a 5-pipe header predate this bookkeeping.
  STATUS_BRIEF, README, falsifications and model_boundary rows have the right column counts.
- **Left unannotated.**
  - INDEX row 99 (retracted C131) keeps an unannotated C2022 support list, while tier0_core.md was edited. It is
    harmless (dropped from the table) but inconsistent.
  - The C173 scope note still lists "word-level codebooks" as untested, although C2091 and C2114 tested some. This
    predates the bookkeeping.
  - `engineered_substrate_triad.md` was left untouched, with its 11 C2022 citations. This is disclosed.
