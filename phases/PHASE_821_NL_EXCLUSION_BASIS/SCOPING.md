# PHASE_821: scoping a measured basis for the natural-language exclusion (C132)

**Status:** SCOPING (2026-12-13). Not a pre-registration. No Currier B statistic is computed in this phase until a
pre-registration is locked. Origin: the v7.51 review flag on C132 and RESEARCH_AGENDA Tier A item 1d. Started under
the user's "proceed as you see fit" (2026-12-13).

## 1. The claim, and what is already covered
- **Rival R_NL.** Currier B is a natural language written one token per word, with one fixed spelling per word, in an
  invented script. Equivalently: any one-to-one map from the words of an NL text to tokens. This includes a
  letter-level simple substitution that keeps word spaces.
- **Registry today.** C132 ("Language encoding CLOSED", Tier 1) is the only stated basis, and it states no measurement
  (v7.51 flag).
- **Measured, narrower exclusions** (not stated as C132's basis):
  - C2091: a one-spelling-per-word code of a plaintext with P5 ≥ 8 (8 or more repeated 5-word windows in B's
    skeleton). B has 0.
  - C2114: topical text as a word code with up to four B-like spellings per word, k = 1 included.
- **The open part.** NL with a fixed spelling and low phrase repetition (P5 < 8), and non-topical NL.
- **Invariance.** A one-to-one word map preserves every word-level statistic: frequencies, repetition, the dependence of
  word identity on line position, repeats of line-first words. A letter substitution also preserves letter-level
  statistics up to relabelling, but not the unit inventory: B's units (EVA glyphs or glyph groups) need not correspond
  to letters. So the primary statistics should be word-level (unit-free). Unit-level statistics (first glyph by line
  zone, boundary coupling) are secondary and need unit-sensitivity variants (PHASE_782's "not like for like").

## 2. Candidate discriminators and what is already known (B is not blind on any of them)
| Statistic | B | NL values known | Source |
|---|---|---|---|
| First unit × line zone, excess MI per 30-line chunk | 0.234 bits | Brunschwig 1500 print 0.042–0.048; Aberdeen Bestiary (MS, c. 1200) 0.007; both drop lines with words broken across an edge; not like for like | PHASE_782 (descriptive) |
| The same statistic for the Codex Seraphinianus (pseudo-script, OCR) | — | 0.097 (OCR noise of unknown direction) | PHASE_782 |
| Word identity × line zone (word-level analogue) | not computed | none | — |
| Line-start avoidance (consecutive lines' first units) | B ratio 0.67 within section and position class (Currier A 0.39) | none | C2101–C2103 |
| Boundary coupling S1 (last unit × next first unit) | 0.164 | Gaskell & Bowern meaningful texts, artificial line wraps: AUC B vs meaningful 0.775 | PHASE_764, PHASE_782 |
| Within-line rotation contrast D_rot | +0.303 | 5 of 6 NL texts lower; GER-BR1500 uninformative (null fails) | PHASE_819–820 |
| Repeated 5-token windows | 0 | P5 ≥ 8 in all tested phrase-repeating plaintexts | C2091 |

- **Not blind.** B's values are known for every candidate. The comparator panel must be new: NL texts not yet measured
  on the statistic, with the decision rule fixed on NL alone before B is placed.
- **The leading candidate** is line-position dependence (B's value is 5× the one print and 30× the one manuscript
  measured). That ordering is descriptive and rests on two anchors.

## 3. Corpus requirement
- **NL with original line breaks** (the scribe's or printer's), and whole words at line edges: hyphenation marked
  completely, or breaks known so they can be rejoined without dropping lines. Dropping lines with broken words selects
  on line-end behaviour (PHASE_782's anchors kept 38% of Aberdeen lines). PHASE_820 showed that a print with unmarked
  breaks makes the instrument's null fail.
- **Manuscripts as well as prints.** The relevant rival is a scribe writing NL by hand, with abbreviations, line-end
  fillers and decorated line-initial letters. These are line-position conventions that could raise a line-position
  statistic. Diplomatic transcriptions that keep abbreviations and letter forms are needed.
- **Breadth.** Several languages and genres (herbal, recipe, medical, narrative, legal), at B's size or larger.
- **Candidate sources** (to verify: licences, line-break encoding, completeness of break marking):
  - **ReM** (Referenzkorpus Mittelhochdeutsch, 1050–1350): manuscripts, a diplomatic layer that conserves original word
    boundaries, page and line location per token. TEI/JSON on Zenodo; CC BY-SA 4.0 stated for v1.0.
  - **Menota** (Old Norse manuscripts): diplomatic and facsimile levels, line-begin milestones in the XML.
  - **Deutsches Textarchiv** (German prints, mostly 1600–1900): TEI DTABf with line breaks. Hyphenation encoding and
    licence (CC BY-SA vs CC BY-NC) to be checked per text.
  - **Local:** Aberdeen Bestiary (Latin MS; line-break model for quires G–I; transcription not licensed, local only);
    Brunschwig 1500 (print; unmarked breaks, PHASE_820's repair has recall 0.42; probably unusable as a primary
    comparator); Dante (verse lines are semantic units, a separate class).

## 4. Threats the design must address
1. **Line-position orthography in NL** (positional allographs, line-initial capitals, line-end abbreviations). If B's
   line-position dependence is of this kind, it would also appear in a scribe's NL. The panel must contain such
   manuscripts transcribed diplomatically, and a variant must merge known allograph and abbreviation classes.
2. **Unit definition** for unit-level statistics (EVA glyph against letter). Word-level statistics are primary.
3. **Not blind on B**, as declared. The NL panel is new, and the rule is calibrated on NL alone.
4. **Same estimator, same chunking, every corpus** (PHASE_810 lesson). Chunk by lines and match the number of lines and
   words per chunk.
5. **Positive controls and an invariance check, before B:**
   - an NL text recoded by a one-to-one word map must stay in the NL range (exact for word-level statistics);
   - an NL text recoded with position-dependent spellings (a known positional code) must leave the range, to show
     sensitivity.
6. **Instrument nulls per corpus** (within-line permutation centred at 0 on every corpus; PHASE_819–820).
7. **What each outcome means:**
   - B outside the NL panel by the calibrated margin: the exclusion is re-established for NL with a fixed spelling and
     the line conventions represented in the panel.
   - B inside: the exclusion is rescoped to C2091 and C2114's cases. This is not evidence for NL.

## 5. What this phase cannot do
- It cannot exclude NL with position-dependent spelling. That is a code or cipher class (C2114 covers up to four random
  or page-steered spellings; Naibbe-type positional homophony is C2119's territory).
- It cannot exclude languages or writing traditions outside the panel's typology. The scope sentence will name the
  panel.

## 6. Next steps
1. A lean-expert scoping audit of this memo.
2. Corpus scouting: download and verify ReM, Menota and DTA candidates. Light work (no B data), allowed under
   coordinator holds.
3. Pre-registration v1, a design audit, calibration on NL and controls only, a confirmation pass, then the lock.
