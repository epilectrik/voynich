# v7.52 bookkeeping check (C132 demotion after PHASE_821) — lean-expert rigor pass

**Scope.** Uncommitted diffs of the 22 listed files; spot checks of CONSTRAINT_TABLE.txt, the three agents and
REGISTRY_INTEGRITY_REPORT.md; numbers checked against `INDEX.md`, `PRE_REGISTRATION.md` (v2.3) and `results/cal821.json`;
greps of `context/` for surviving statements of the general NL exclusion. Read only; nothing computed on any corpus or
on B.

## Verdict: PASS WITH REQUIRED CORRECTIONS

The registry change itself is sound: the C132 row, its `~~1~~ 3` tier cell, the C119 pointer, the C173 scope note, the
INDEX findings section, the CHANGELOG entry, the counts and every PHASE_821 number are correct, and no edited text
claims or implies anything toward natural language. But eight places in seven living documents, none of them touched by
this bookkeeping, still present the general exclusion as established (two cite the tainted 0.19% as the RIGHT answer).
Fix those before commit.

**Checks.**
1. **C132 row: correct.** The tier cell is `~~1~~ 3`; the generator reads 3. The demotion is basis-driven, its scope fits
   C2091 and C2114, and it says "not evidence for natural language". Two precision points are under RECOMMENDED (R1, R2).
2. **PHASE_821 numbers: all match.**
   - C3: 7 of 20 texts detected, failing in 13: Märterbuch, Rimado, Baena, Dante, Teseida, Kaufmann, Syriac (`p80 both = 1.0`).
   - Full-rule power: 20 of 20 INSIDE (2 classes × 2 strengths × 5).
   - G_edge 0.00695–0.37963, written 0.007–0.380.
   - Bounds L 0.5565 and N 0.4196, written 0.557/0.420 or 0.56/0.42.
   - N 1,800; 20 texts in 10 languages; runtime 2,632 s; C4 0.187 against 0.068.
   - The "panel lacked low-repetition prose" claim matches PRE_REGISTRATION l.135: the P5 < 8 subset is 6 texts, all class L.
3. **Over-claim.**
   - Toward NL: none found. Nothing says or implies that B is NL-like, that B was measured, that line position cannot
     distinguish B, or that a removed basis is evidence for NL.
   - Toward exclusion: residual statements remain in documents the bookkeeping did not touch (REQUIRED list below).
4. **Consistency across the edited documents: consistent.** The residual statements are listed under REQUIRED and RECOMMENDED.
5. **Counts: match.**
   - Table: 1919 live, T0 0, T1 37, T2 1700, T3 178, T4 4. These were recounted from the table rows.
   - 821 phases.
   - Integrity report: TIER1 37; DEMOTED 99 + SPECULATIVE 83 = 182 = T3 + T4.
6. **Tables: no stray pipes.** Every added table row has the same column count as its header.
7. **Demotion: correctly characterised.**
   - Named flaws: X.5's figure is tainted, and C2015 and C2022 were demoted on named flaws. So the anti-dismissal rule is met.
   - The non-call is cited only as a failed re-establishment, not as evidence against the exclusion.
   - No opposite claim is made, and the user's sign-off is recorded.
   - C130 does need a note (R3).

## REQUIRED corrections

1. **`context/MODEL_CONTEXT.md` l.117.**
   - Current: `| Language hypothesis | CLOSED (scoped) | Rejected for natural language written one token per word |`
   - Replace: `| Language hypothesis | PARTLY EXCLUDED (scoped) | Natural language written one token per word is excluded only in the measured cases of C2091 and C2114; the general claim (C132) is Tier 3 since v7.52 |`
2. **`context/MODEL_CONTEXT.md` l.1223.**
   - Current: `| Natural language | FALSIFIED | 0.19% reference rate, no syntax |`
   - Replace: `| Natural language (one token per word) | Excluded only in the measured cases of C2091 and C2114; not established in general (C132 Tier 3, v7.52) | 0.19% reference rate (tainted, not relied on); C2091, C2114 |`
3. **`context/SYSTEM/STOP_CONDITIONS.md` l.70–71.** The current text tells agents not to reopen the question, citing the
   tainted figure, which contradicts RESEARCH_AGENDA 1d.
   - Current: `**RIGHT:** Language encoding was falsified in Phase X.5 (0.19% reference rate)`
   - Replace: `**RIGHT:** Natural language written one token per word is excluded only in the measured cases of C2091 and C2114; the general claim (C132) is Tier 3 since v7.52, and Phase X.5's 0.19% is tainted. Reopen only through a new pre-registered test (RESEARCH_AGENDA 1d).`
4. **`context/SYSTEM/TIERS.md` l.49.** This line is a Tier-1 example under "never retried; the evidence for rejection is final".
   - Current: `- Language encoding (0.19% reference rate)`
   - Replace: `- ~~Language encoding (0.19% reference rate)~~ [no longer a Tier-1 example (v7.52): the figure is tainted and C132 is Tier 3; natural language written one token per word is excluded only in the measured cases of C2091 and C2114]`
5. **`context/CORE/falsifications.md` l.77.** The table is "Specific Claim Falsifications", but the claim cell still
   reads as falsified.
   - Current: `| Text encodes language | 0.19% reference rate (tainted, not relied on — C130/C131; C132 demoted to Tier 3 in v7.52; measured exclusions C2091, C2114; C2015 and C2022 Tier 3) | X.5 |`
   - Replace: `| ~~Text encodes language~~ [not a falsification: the general claim is not established (C132 Tier 3, v7.52); natural language written one token per word is excluded only in the measured cases of C2091 and C2114] | 0.19% reference rate (tainted, not relied on — C130/C131; C2015 and C2022 Tier 3) | X.5 |`
6. **`context/PROJECT_SYNTHESIS.md` l.47.** The heading at l.42 says the eight classes were "tested and falsified", but
   none of this row's sources stands.
   - Current, first two cells: `| Natural language Latin | Multiple corpora at multiple decomposition levels |`
   - Replace: `| Natural language Latin [not falsified in general: every source below is Tier 3 or rescoped; excluded by measurement only in the cases of C2091 and C2114] | Multiple corpora at multiple decomposition levels |`
7. **`context/SPECULATIVE/rupescissa_comparative.md` l.162.** l.202 of this file was annotated; this line was missed.
   - Current: `- C130/C132 (language/DSL encoding CLOSED) [scoped: excludes natural language written one token per word; C130's rate is tainted, STATUS_BRIEF §4]`
   - Replace: `- C130/C132 (language/DSL encoding CLOSED) [historical: C130's rate is tainted; C132 is Tier 3 since v7.52; natural language written one token per word is excluded only in the measured cases of C2091 and C2114, STATUS_BRIEF §4]`
8. **`context/PAPER_NOTES.md`.** This file is paper-facing.
   - l.283, current status cell: `STILL HOLDS (C130, C132 Tier 1)`
   - l.283, replace: `NO LONGER HOLDS in general (C132 Tier 3 since v7.52; C130's 0.19% tainted); natural language written one token per word excluded only in the measured cases of C2091 and C2114`
   - l.349, current: `- Language/cipher rejection (C130, C132) — Tier 1`
   - l.349, replace: `- ~~Language/cipher rejection (C130, C132) — Tier 1~~ [v7.52: do not cite; cite C2091 and C2114 (natural language written one token per word, measured cases) and C1976, C2017, C2080 (the tested cipher classes)]`
   - Part A as a whole is stale (it gives C085 and C089 as Tier 0). A banner is advisable.

## RECOMMENDED

**R1. C2091's assignment caveat.** C132, STATUS_BRIEF §4, README and the other documents drop it. The C2091 row says
"frequency-matched (deficit) word-to-token assignment (other assignments not tested)".
- The direction holds for any one-spelling map, because a function preserves repeated windows. Even so, the restatement
  is broader than the row.
- Add to C132: `(certified with a frequency-matched assignment; repeat counts are unchanged by any one-spelling-per-word map)`.
  The v7.51 flag carried this caveat.

**R2. The open-part list** in C132, STATUS_BRIEF §4 and CHANGELOG reads "fixed-spelling NL with low phrase repetition,
non-topical NL, more spellings per word". It overlaps both covered cases, which errs safe:
- topical text under a random one-spelling code with low repetition is covered by C2114 (k = 1);
- non-topical text with P5 ≥ 8 is covered by C2091.

Its "more spellings" is also ambiguous between more than one and more than four. Under the more-than-four reading, the
list omits a case that is not excluded: variable-spelling stem codes, which C2114 leaves open and which ordinary
orthography resembles. Suggested wording:
- `Open: NL with low phrase repetition (P5 < 8) that is non-topical or not written as C2114's random or page-profile-steered word code (e.g., ordinary stem-sharing orthography; C2114 leaves stem codes open);`
- `NL with variable spelling outside C2114's tested codes (stem, register-steered or homophone spellings);`
- `NL with more than four spellings per word or at the B-matched counts 8–32, where C2114 is unpowered.`

Relatedly, the short form "word code with up to four spellings" drops "random or page-profile-steered". This affects
STATUS_BRIEF §4, README, WHAT_WE_CLAIM, CLAUDE_INDEX, CRAZY_EXPERT_STANCE, MODEL_CONTEXT and frozen_conclusion. Restore
the qualifier, at least in STATUS_BRIEF §4.

**R3. C130** ("DSL hypothesis rejected (0.19% reference rate)") stays Tier 1 on the very figure every edited document
now calls tainted. That is an asymmetric update: the generated table and all three agents carry it unflagged.
- Add a review-flag annotation now, as C132 received in v7.51.
- Decide its tier at a later bookkeeping. C132's demotion does not carry over automatically, because the DSL claim is a
  different claim, but the taint is shared.
- Also add a pointer to the INDEX/table C131 row, whose narrative still says "Language-hypothesis falsification is
  independently and robustly supported by C130 …, C132 …, C2015/C2022/C2032". Every leg of that list is now Tier 3,
  tainted or rescoped. The tier0_core copy already has such a pointer.

**R4. `context/CLAIMS/tier0_core.md` l.70.** Change `[v7.51: historical list; none is a current independent basis — see the C132 flag.]`
to `[v7.52: historical list; none is a current independent basis — C132 is Tier 3 since v7.52.]` The flag is closed.

**R5. `context/CLAIMS/INDEX.md`.**
- l.8390 (the v7.51 summary, `C132 | REVIEW FLAG (OPEN; tier unchanged)`): append `(Closed v7.52: C132 Tier 3, PHASE_821.)`.
  Precedent: l.8370.
- l.94 heading `## Language Rejection (C130-C132)`: consider `(C130-C132; C132 Tier 3 since v7.52)`.

**R6. `context/MAPS/claim_to_phase.md` l.29.** The note `[C132 demoted…]` was appended to the heading
`## Family/Illustration (C126-C144)`, whose table does not list C132. It duplicates the note on l.26; remove it from
the heading. This looks like a replace-all artefact.

**R7. `context/MAPS/phase_index.md` l.41.** The cell `Language REJECTED` still states the general result. Prefix it
`[historical]`.

**R8. Phrasing.**
- `context/CLAUDE_INDEX.md` l.23 opens "Not natural language written one token per word (in two measured cases only: …)".
- `context/PROJECT_SYNTHESIS.md` l.19 opens "the substrate is not natural language … (in two measured cases only …)".
- Both lead with the general claim and qualify it afterwards. Reword as "Natural language written one token per word
  is excluded only in two measured cases (…)", as STATUS_BRIEF §4 and README do.

**R9. `context/SYSTEM/RESEARCH_AGENDA.md` l.70.** "the decision rule had no power to reach OUTSIDE" generalises beyond
what was tested. INDEX says it "would almost never have returned OUTSIDE for codes of that kind"; the check planted
codes on NL hosts, and B's own G_edge is unknown. Replace with `had essentially no power against planted codes of that kind (0 of 20 planted runs OUTSIDE)`.

**R10. Other stale lines (pre-existing, adjacent).**
- `context/CLAIMS/C121_49_instruction_classes.md` l.25, "NOT natural language (different compression signature)", rests
  on the C2015-type compression contrast. Annotate it.
- `context/PENDING_TESTS.md` l.737, "A is natural language (C130, C132)", sits under "What we have falsified". The file
  is bannered as unmaintained, but this line should still be annotated.
- `context/STRUCTURAL_CONTRACTS/currierB.bcsc.yaml` l.4004 note: append the scope (C2091, C2114; C132 Tier 3).
- `context/CLAUDE_INDEX.md` l.301 still gives "Completed phases 763", next to the updated v7.52 row. It should be 821.

**R11. C173 title.** C173 still reads "Linguistic hypothesis EXHAUSTED" at Tier 2, a phrase its own scope note retires.
Consider striking the title as was done for C132.

**R12. CHANGELOG "Changes" table.** It omits MAPS/claim_to_phase.md, MAPS/phase_to_claim.md, INTERPRETATION_SUMMARY.md
and rupescissa_comparative.md, which were edited.

## NOTES
- **CHANGELOG's G_edge gloss.** "held-out gain … from its identity, beyond line length" omits two things: the
  within-line permutation null that is subtracted, and that only frequent types keep an identity (the rest are frequency
  bands). This matters because the band pooling is exactly why C3 failed.
- **Integrity report.** It shows LIVE (Tier 0/2) 1681 against the table's T2 1700. That gap predates this change and
  was not introduced here.
- **`context/EXPERT_CONTEXT.md`** (legacy, `--legacy` only) still says "Natural language | FALSIFIED". It is not
  regenerated by default.
- **Agent definition.** This lean-expert ran from the cached v7.51 definition. The regenerated agent files on disk do
  carry the v7.52 C132 row and the v7.52 STATUS_BRIEF.
- **File reads.** The agent header forbids file-reading tools, but this task required reading diffs and phase files.
  Reads were limited to those files and to greps.
