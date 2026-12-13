# PHASE_820 — Corrected re-test of C2016's line-position measure (GER-BR1500 line-end word breaks)

**Status:** STOPPED AT CALIBRATION (2026-12-13). Gate G2 failed and `run820.py` refuses without every gate passing.
There is no lock and no locked run. PHASE_819's arm A call (PARTIAL) and its consequence (C2016 Tier 3) stand.
Phase record only.
**Bookkeeping:** COMPLETE (v7.51, 2026-12-13). No row and no tier change. Findings (1)–(3) entered as a scope sentence on C2016 (after its PHASE_819 annotation); route back recorded in RESEARCH_AGENDA (debts) and STATUS_BRIEF §3. Calibration runtime 107 s (peak RSS 0.8 GB), single process, Idle priority.
- **Origin.** PHASE_819's results check (E1) found that PHASE_810's corpus build never rejoined GER-BR1500's `=`
  line-end hyphens. GER-BR1500 was the only NL text that Voynich's line-position measure (D_rot) did not separate
  from. The user asked for the corrected re-test (2026-12-13).
- **Design history.**
  - **v1:** a full rebuild. It was dropped because it re-drew 95% of GER-BR1500's test lines, so a change could not be
    attributed.
  - **v2:** an in-place repair of the 13 marked breaks in the corpus window (only 6 test lines change).
  - **Focused lean-expert audit** (`results/audit/lean_design_audit_v1.md`): REVISE. D1: most of GER-BR1500's line-end
    word breaks carry no mark. D2: gate G2 sat on a knife edge.
  - **v3:** an in-place repair of marked AND lexically detected unmarked breaks in every NL corpus, under the audit's
    rule, with G2 at PHASE_819's z of 2.69.
- **Calibration** (`results/cal820.json`, `cal820_stdout.txt`): G1, G3 and G4 pass; **G2 fails**.

## What the calibration found

**1. GER-BR1500's printed lines are full of split words.**
- **Detection.** The pre-registered lexical rule flags 1,762 unmarked line-end breaks in the source (19,518 line
  ends), on top of 459 `=` and 448 `-` marked ones.
  - The rule: line i's last token plus line i+1's first token form a word seen at least twice inside lines, and line
    i+1's first token never stands alone.
  - Precision on 50 sampled flags is 49/50, judged against the raw source and not blind; one was a probable compound.
  - Recall on the marked breaks is 0.42.
- **Inside PHASE_810's corpus window,** 445 repairs change 765 of 5,809 lines, including 65 of 540 test lines. About 590
  breaks remain unrepaired (estimated from that recall).
- **The other NL corpora show essentially none:** LAT-EBEN 1, outside its window; LAT-PICC 0; ITA-DANTE 0. LAT-691 and
  ENG-691 cannot be checked, because their line order is random.

**2. Voynich does not split words across lines** (descriptive, the count only): 0 flags in 4,675 consecutive
within-folio line pairs, against a null mean of 0.20 (SD 0.42) from 1,000 re-pairings. So Voynich's own line-edge
measure is not a fragment artefact of this kind.

**3. The instrument's rotation null fails on GER-BR1500 (G2).**
- **The rule.** D_rot of a rotated copy, scored against 10 further rotations, should be about 0 with |D_rot| ≤ 2.69 ×
  the paired unit-bootstrap sd.
- **Repaired GER-BR1500:** D_rot(rot0) −0.176, with a half-width of 0.164 (corrected from 0.165 at bookkeeping; stored 0.16448), so |z| ≈ 2.88. **FAIL.**
- **Unrepaired, in PHASE_819:** −0.137 (|z| 1.93). It passed there only under the Bonferroni rule (v2.1), and its 95%
  interval had excluded 0. The two draws share seeds and 87% of lines, so they are not independent.
- **The other six corpora (PHASE_819's gate):** rotation nulls from −0.069 to +0.102, all covering 0.
- **Reading.** On GER-BR1500 the D_rot instrument does not come out at 0 when there is no position effect. The cause
  is not established. A plausible one: residual split words, which violate the instrument's assumption that words are
  exchangeable within a line.

## Why the phase stops rather than revises
- **Dropping GER-BR1500.** Removing it from the comparators after seeing PHASE_819's result is the asymmetric update
  this project's method rules out, even though the exclusion would rest on a null-only gate. So it is not done.
- **Null-centring.** Re-centring every corpus's D_rot on its own rotation null would need several independent rot0
  draws per corpus, about an hour of fits, and a new audit. With GER-BR1500's null negative, centring would raise its
  adjusted effect, not lower it. It is recorded as an option, not run.
- **What the pre-registration says.** `run820.py` refuses unless every gate passed. Stopping is that rule applied.

## Consequence
- **C2016 stays Tier 3,** as PHASE_819 decided: PARTIAL × raw U fails gives "Tier 3 as a whole".
- **The route back is restated.** Voynich's line-position excess (D_rot +0.303) exceeds five of six NL texts. The sixth
  (GER-BR1500, early-print lines) contains many split words and fails the instrument's own null check, so it can
  neither confirm nor refute the contrast.
- **What a decisive test needs:** NL comparators with whole-word lines on which the rotation null holds. For example, a
  print or manuscript transcribed line by line with complete hyphenation marking, or a rule with high recall.
- **No row and no tier change from this phase.** Its findings (1)–(3) go into C2016's PHASE_819 annotation at
  bookkeeping as a scope sentence: "PHASE_820: GER-BR1500 contains about 2,200 line-end word breaks, most unmarked;
  after repairing those detected, the instrument's rotation null fails on it, so this comparator is uninformative for
  the line-position contrast; Voynich shows no line-split words (0 against 0.2 expected)".
- **Inherited scope.** PHASE_810's GER-BR1500 compression figures were built from the same fragment-laden lines. Their
  effect on C2015's demotion is not assessed; C2015 was demoted on other grounds and stays demoted.

## Never
- "C2016 rescued" or "the line-position effect is confirmed".
- "GER-BR1500 excluded".
- "Print lines have no position structure".
- "Voynich lines are unlike NL lines". Five of six were separated, and the sixth is uninformative.

## Files
- `PRE_REGISTRATION.md`: v3, not locked.
- `scripts/`: `build_corpora820.py`, `repair820.py`, `precision820.py`, `common820.py`, `cal820.py` and `run820.py`.
  `run820.py` was never run except in smoke mode.
- `results/`:
  - `cal820.json`, `cal820_log.txt` and `cal820_stdout.txt`;
  - `build820_report.json` and `inplace_repair820.json`;
  - the precision sample;
  - smokes;
  - `audit/lean_design_audit_v1.md`.
