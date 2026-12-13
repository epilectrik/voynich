# v7.50 bookkeeping check (PHASE_808–817): rigor only

**Reviewer:** lean-expert (constraints, statistics and discipline priors; no interpretive layer). **Date:** 2026-12-13.
**Scope:** the uncommitted working-tree changes for v7.50, read against each phase's INDEX.md and its result files
(`results/*.json`, `*_log.txt`). The pre-existing changes listed in the brief were ignored. Read-only file access was
used because the check needs the result files; no file other than this one was written.

**Verdict:** 6 REQUIRED corrections, 12 RECOMMENDED changes. The eight new rows and the 24 edited rows say what the
locked results and write-ups support, with one wrong percentage (C2114). The other required items are provenance
statements in the CHANGELOG and INDEX preamble, and scope that four orientation documents drop.

---

## REQUIRED

### R1. Provenance sentence: delegation, results check and "as written" are not true for every phase

Three things in this sentence are wrong:
- PHASE_808 and PHASE_809 carry *registry proposals* ("bookkeeping only on the user's word"), written before the
  delegation of 2026-12-10. They are not decisions made under it.
- PHASE_808 had a lean-expert design audit only. It has no results check (no `results/audit/`).
- Not every row is entered as written:
  - C2119's headline is reordered.
  - Pipes are replaced in C2116 and C2120.
  - C2114–C2118 carry sentences added from other sections of the same INDEX.md files (all faithful; see OK).

**`context/SYSTEM/CHANGELOG.md`** (v7.50 Summary, first paragraph)
- Current: "Each phase's registry decision was made in its INDEX.md under the user's delegation (2026-12-10) and is
  entered as written there; each write-up followed a lean-expert results check."
- Replace with: "PHASE_808 and PHASE_809 carried registry proposals written before the user's delegation of
  2026-12-10; PHASE_810–817 carried registry decisions made in their INDEX.md under that delegation. All are entered
  here on the user's word, as written there except for these bookkeeping edits: C2119's headline is turned to the
  placement-label direction ("Currier B is NOT REPRODUCED by [the cipher]"; PHASE_815 wrote "[the cipher] … is NOT
  REPRODUCED by Currier B", the reverse of C2116's and C2117's convention); pipe characters in C2116 ("medians |z| ≤
  0.11" → "medians of z within ±0.11") and C2120 (the slot-band list) are replaced so that the table keeps its
  columns; and C2114–C2118 carry sentences taken from other sections of the same INDEX.md files (provenance, the
  blindness decision, "What this does not show", the fired implication). The write-ups of PHASE_809–817 followed a
  lean-expert results check; PHASE_808 had a lean-expert design audit only."

**`context/CLAIMS/INDEX.md`** (preamble of "## PHASE_808–817 …")
- Current: "Registry decisions were made in each phase's INDEX.md under the user's delegation (2026-12-10) and entered
  here at bookkeeping."
- Replace with: "Registry proposals (PHASE_808, PHASE_809) and decisions made under the user's delegation of
  2026-12-10 (PHASE_810–817) were written in each phase's INDEX.md and entered here at bookkeeping. C2119's headline
  is turned to the placement-label direction, and pipes in C2116 and C2120 are replaced (CHANGELOG v7.50)."

**`phases/PHASE_815_POSITIONAL_CIPHER_MODEL/INDEX.md`** (bookkeeping line)
- Current: "Registered as C2119 (Tier 2; family A NOT REPRODUCED, a placement label)."
- Replace with: "Registered as C2119 (Tier 2; family A NOT REPRODUCED, a placement label), with the headline turned to
  the placement-label direction ("Currier B is NOT REPRODUCED by …"); the registry entry below reads the other way
  round."

### R2. C2015: "no sign-off is needed" contradicts PHASE_810

PHASE_810 says two things:
- Null-driven demotions are exempt from the echo gate.
- That exemption "does not override the pre-registration". The deviation from §5.1 was put "for the user's
  decision", and the delegation supplied that decision.

**`context/SYSTEM/CHANGELOG.md`** (v7.50, "C2015 demoted to Tier 3" paragraph)
- Current: "(PHASE_810; null-driven, so no sign-off is needed; decided 2026-12-10 under the delegation, option (b))"
- Replace with: "(PHASE_810; option (b), decided 2026-12-10 under the user's delegation. Being null-driven it is exempt
  from the echo gate, but as a post hoc deviation from the pre-registration (§5.1) it needed the user's decision,
  which the delegation supplied)"

### R3. C2114: wrong percentage

- `results/posthoc/posthoc809.txt` gives "share with z >= B 0.435" for the 168 no-message runs. The exact value is
  0.43452 (73 of 168), which rounds to 43%.
- 44% comes from rounding twice (0.4345 → 0.435 → 44%).

**`context/CLAIMS/INDEX.md`**, row C2114 (then regenerate CONSTRAINT_TABLE.txt and the agents)
- Current: "B's z lies inside the 168 no-message size-set runs (44% at or above it)."
- Replace with: "B's z lies inside the 168 no-message size-set runs (73 of 168, 43%, at or above it)."

### R4. C2114's exclusion compressed in four orientation documents (an over-claim)

The exclusion covers only "up to four *random or B-page-profile-steered* spellings per word". PHASE_809 lists
"spellings steered by registers on unmodelled features" as **not excluded**. Dropping the qualifier therefore extends
the exclusion over a case the phase says is open. STATUS_BRIEF and falsifications.md keep the qualifier; these four
files drop it.

- **`context/CLAUDE_INDEX.md`** (line 23)
  - Current: "a word code with up to four spellings per word is excluded for topical text (C2114)"
  - Replace with: "a word code with up to four random or page-profile-steered spellings per word is excluded for
    topical text (C2114; codes at B-matched spelling counts, stem codes and register-steered spellings are not)"
- **`context/MODEL_CONTEXT.md`** (line 30)
  - Current: "topical text under a word code with up to four spellings per word (C2114)"
  - Replace with: "topical text under a word code with up to four random or page-profile-steered spellings per word
    (C2114)"
- **`context/CORE/model_boundary.md`** (lines 58–59)
  - Current: "topical text under a word\n> code with up to four spellings per word (C2114)."
  - Replace with: "topical text under a word\n> code with up to four random or page-profile-steered spellings per word
    (C2114)."
- **`context/CRAZY_EXPERT_STANCE.md`** (line 36)
  - Current: "topical text under a word code with up to four spellings per word (C2114)"
  - Replace with: "topical text under a word code with up to four random or page-profile-steered spellings per word
    (C2114)"
  - Then regenerate the agents.

### R5. The C2120/C2121 sensitivity scope is dropped in two documents

PHASE_817 put its sensitivity in the headline "so that registry compression cannot drop it". Two documents give a
bare "not PRESENT". (MODEL_CONTEXT, CLAUDE_INDEX and falsifications.md keep "at measured sensitivity".)

- **`context/CORE/model_boundary.md`** (line 61)
  - Current: "and running-word-count carriers (C2120, C2121, not PRESENT)"
  - Replace with: "and running-word-count carriers (C2120, C2121, not PRESENT at measured sensitivity; C2121 only for
    keys on every token counted exactly on H's word division; no exclusion claim)"
- **`context/CRAZY_EXPERT_STANCE.md`** (line 36)
  - Current: "position-keyed and running-word-count carriers (C2120, C2121, not PRESENT)"
  - Replace with: "position-keyed and running-word-count carriers (C2120, C2121, not PRESENT at measured sensitivity;
    C2121 only for keys on every token counted exactly on H's word division; no exclusion claim)"

### R6. CLAUDE_INDEX calls every tested cipher class excluded, two clauses before it says C2119 is not

**`context/CLAUDE_INDEX.md`** (line 23)
- Current: "the cipher classes tested so far are excluded —"
- Replace with: "these cipher classes are excluded —"
- Why: the edited paragraph goes on to say "a Naibbe-table cipher with B-fitted conventions is NOT REPRODUCED, not
  excluded (C2119)". C2120, C2121 and the grille's fitted variants are also tested and not excluded.

---

## RECOMMENDED

1. **`context/SYSTEM/RESEARCH_AGENDA.md`** (line 69). Make "up to four spellings per word are excluded for topical text
   by page association" read "up to four random or page-profile-steered spellings per word are excluded for topical
   text by page association". The next bullet clarifies, but this line stands alone.
2. **`context/SYSTEM/RESEARCH_AGENDA.md`** (around line 247). Make "but does with the start above offered at every line
   start (C2117)" read "but does, on G2/ASYM z, with the start above offered at every line start (a stress setting,
   not a published form; C2117)". PHASE_813's never-write list includes "that ts_align100 reproduces B, or B's
   line-start profile", and PHASE_814 shows that the stress setting does not reproduce the likeness beneath the first
   glyph.
3. **`context/SYSTEM/CHANGELOG.md`**, Limits paragraph:
   - Make "C2114's exclusion reaches only four spellings per word" read "C2114's exclusion reaches only topical text
     under up to four random or page-profile-steered spellings per word".
   - Make "blind to count slips at about one word boundary in a hundred" read "… in a hundred or more" (PHASE_817's
     wording).
4. **C1400 note** (INDEX row, `C1400_paragraph_state_independent_ordering.md`). Make "and the next-zone test (P2) is
   null" read "and the next-zone test (P2) gives a null estimate (UNRESOLVED, below power)":
   - P2 is labelled UNRESOLVED in both arms.
   - The same note later says "P2 and P3 stay unbounded".
   - The wording is copied from PHASE_808's own reading, so this is optional.
5. **`phases/PHASE_809_DISTANT_ASSOCIATION/INDEX.md`.** Correct the same 44% to 43% (73 of 168) in two places: the
   post hoc placement and the registry proposals (see R3).
6. **`context/MODEL_CONTEXT.md`** (line 1219). The edited scoped note still says "word-level codebooks, modified
   verbose ciphers and the Rugg grille are untested". Make it read "word-level codebooks with more than four spellings
   per word, verbose ciphers with nulls or other modifications and grilles with boundary or line-position rules are
   untested". The grille clause was already stale before this bookkeeping (C2096).
7. **`README.md`** (line after the rival table). Make "Not yet tested: modified or coarser-unit ciphers (syllables
   written with spelling variation, word-level codebooks), the Rugg grille." read "Tested, not excluded: one modified
   Naibbe cipher (C2119, NOT REPRODUCED), position-keyed and running-word-count carriers (C2120, C2121, not PRESENT at
   measured sensitivity), the Rugg grille's fitted variants (C2096). Not yet tested: syllables written with spelling
   variation, word-level codebooks with more than four spellings per word, verbose ciphers with nulls or other
   modifications."
8. **`context/CORE/falsifications.md`**, "Untested" row. Add "position-keyed tables that vary only token edges;
   running-word-count keys with count slips, on part of the tokens, at P < 5 or P > 120; running line-count keys", to
   match the STATUS_BRIEF §4 Untested list.
9. **`context/CLAIMS/INDEX.md`** (line 7579, the historical PHASE_691 findings). "Strongest single result: C2015
   (Voynich ~2x more compressible …)" carries no status note. Append "[C2015 demoted to Tier 3, v7.50, PHASE_810]"
   (the STATUS_BRIEF §5 incidental-citation rule).
10. **C2119 headline (optional).** Add "(four variants; A/P-REC per statistic only)" after "NOT REPRODUCED". The body
    states it, but the headline is what survives compression.
11. **Row layout (optional).** The new rows C2115, C2116, C2117 and C2120 start with cross-reference notes, so the
    table's first characters for C2115 are "[PHASE_814 (C2118): …]". Prepending follows the registry convention, so
    this is not a defect.
12. **After R4/R5.** Re-run `generate_expert_context.py --compact`, because CRAZY_EXPERT_STANCE.md feeds crazy-expert.md.
    Then re-run `registry_integrity_check.py`.

---

## OK (checked, no change needed)

**New rows against the results**

| Row | Checked against | What matches |
|---|---|---|
| C2114 | `results/locked/run809_log.txt`, `posthoc809.txt` | W +0.0179, z +0.68, Z_CRIT 4.41, split seeds +1.47/+0.47; K\* 4; 8/17; 28/29 and 29/29; 9–28% (2/23 = 8.7% to 5/18 = 27.8%). Tier 2. Excluded and not-excluded lists as proposed. |
| C2115 | `run811_log.txt` | G2 196.8 vs 109.8, z +6.38, p 0.0002; ASYM z +3.76; ASYM_TRIM +3.22 (p 0.0030); N_B4 +6.00/+3.92; ALIKE-removed +6.39/+4.16; G2L2 −0.26; H B +6.06/+3.29; ZL A +4.20/+3.86 (+2.28). 90 interiors, 564 pairs; hand 2 71/90; q-removed p 0.005/0.004 (post hoc, from the blindness decision). Tier 2, "partly not blind". |
| C2116 | `run812_log.txt` | B G2 +5.95, ASYM +3.15, 494 pairs. Members 1000+999+1000+1000+1000+998+998 = 6,995. G2 maximum +4.14 (Naibbe); medians −0.10 to +0.21. Naibbe ASYM 6/999, p2 0.014; others ≤ 2 at or above. Informative ensembles' medians −0.09/−0.11 (Timm) and +0.02/−0.11 (PUBLISHED reset); SAME_RATIO 1.178/1.177. Not-tested list updated as PHASE_813 specifies. |
| C2117 | PHASE_813 result tables | Wording from the results check. B ref +5.76/+3.07, 448 pairs; ASYM 3 and 4; per pair 0 and 4 (at the bar); realised shares 0.18/0.36/0.72; 87th/85th percentiles (132 and 154 at or above B). "From now on …" matches the fired implication. |
| C2118 | PHASE_814 result table | KOFF −0.0002 (z −0.02, p2 0.997); NOCOPY median −0.0016 [−0.024, +0.023]; COPY_C +0.082 [+0.057, +0.103]; 117.15/435 = 0.269; kin 0.777/0.840 and 0.727; guard z −0.77; bound 0.045/0.620/0.915 and 0.090. Not blind in direction; GLYPH-LEVEL named a placement outcome. |
| C2119 | `run815_log.txt` | Size checks 0.18/0.10/0.08/0.08/0.10. D4 P-PHA 1 of 1,000, p2 0.004; tails p2 0.034/0.012/0.10; A/P-REC in band p2 0.19. Null designs untested. |
| C2120 | `run816_log.txt`, `cert816_verdict_log.txt`, thresholds | G KZ −0.00267 (p 0.9892), KBL −0.00058 (p 0.6487), KB +0.00012; τ 0.00739/0.00271; α 0.0033; R1 KZ 5/8, KBL 14/16; K0 +0.00451 (z +2.84). |
| C2121 | `run817_log.txt`, `cert817_verdict_log.txt` | T UP +2.43 (p 0.229), UF +3.09 (p 0.114); τ_T 4.00/4.15; S1 0/178 per arm; S2 26/30, 16/18; P̂ 40/116; the sensitivity cells as in the INDEX. The scope is in the headline as decided. |

**Edited rows**
- **Tiers.** Only C2015 changes (2 → 3). Its tier cell "~~2~~ 3" follows the convention of C209, C221, C963, C1139,
  C1148 and C1400. The generated table reads Tier 3.
- **C2015 note.** Matches PHASE_810's decided wording (0.44–0.49 from −0.436/−0.4945; ratios 1.30, 0.94, 1.75, 1.44
  from `posthoc810_checks.json`).
- **C2016 and C2022 flags.** OPEN, tiers unchanged; faithful.
- **C2032, C2033, C2055.** Pointers as specified.
- **C1400.** χ² 12.6 vs 11.2, p 0.32; −0.138 vs −0.152, p 0.88; 109 pairs; MDE80 0.06.
- **C1785.** Flagged as specified.
- **Sign-off notes.** C209, C221, C963, C1139 and C1148 carry them, as do their claim files and operations.md.
- **Verbatim from the phase INDEX files:** C2101, C1233, C1429 and C2105 (PHASE_811); C2096 (PHASE_812: maxima +3.74,
  +4.13, +3.20; 998 members); C2077 (PHASE_813 and PHASE_814); C2102 (PHASE_814); C2080 (PHASE_815); C2091, C2093,
  C2095 (PHASE_816); the C2120 scope note (PHASE_817).
- **C173** (organization.md) and the tier0_core.md C131 audit text are annotated for C2015.

**Bookkeeper's choices**
- **C2119 reorder.** The direction is correct. PHASE_812/813 use NOT REPRODUCED as a property of the generator against
  B ("the dependence is not reproduced by seven generator ensembles"). PHASE_815's text ("the cipher … is NOT
  REPRODUCED by Currier B") was the inverted form. Recording the change is R1.
- **Pipe replacements.** C2116: "medians |z| ≤ 0.11" → "medians of z within ±0.11" is correct and clearer. The logged
  medians are within ±0.11, while median |z| under a null would be about 0.67, so the original could be misread.
  C2120: the band list joined with commas keeps its meaning. All touched rows parse as 7 cells. C1233, C2096 and C2105
  have extra pipes, but they did before this bookkeeping.
- **STATUS_BRIEF §4 Untested.** Follows PHASE_809 ("more than four spellings per word"), PHASE_815 ("verbose ciphers
  with nulls or other modifications"), PHASE_816 (edge-only tables kept) and PHASE_817 (running-index keys replaced by
  its untested list). The 809, 815, 816 and 817 bullets match the phase-proposed text. §2 C2115–C2118 and §3 rows: no
  never-write item is violated.

**Orientation documents**
- **Counts.** 1,919 live (T0 0, T1 38, T2 1,702, T3 175, T4 4), numbering through C2121, 817 phases. They match the
  generated table header and a direct count of its rows in CLAUDE.md, CLAUDE_INDEX (two places), the CHANGELOG and
  the INDEX header.
- **Tier 0.** Unchanged: the frozen_conclusion.md diff touches the rival list only; the CLAUDE.md frozen section is
  untouched; the STATUS_BRIEF §1 sentence is untouched.
- **Wording.** No echo-class wording (encodes, tracks, signature of) was added. No placement label is called an
  exclusion, except R6.

**Phase INDEX files.** All ten bookkeeping lines name the right row numbers and dispositions. PHASE_808 and PHASE_810
correctly have no rows. The lock tags listed in the CHANGELOG exist; PHASE_810 has none, as stated.

**Integrity report**
- Deltas: LIVE +7, DEMOTED +1, registered +8. These are consistent with 8 new Tier-2 rows and the C2015 demotion.
- The only new unannotated citations are the 11 C2015 lines in `SPECULATIVE/engineered_substrate_triad.md`, which are
  known and off-limits.
- The 7 ATOM_RELATIONAL_DEFINITIONS.md entries were in the previous report.
