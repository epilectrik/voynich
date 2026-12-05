# PHASE_801 — Head echo (exploratory)

**Status:** exploratory probe; no constraint will come from it. Written after the real-book calibration and before
any Voynich value was computed.

**Question.** In real entry books, does the opening of an entry name something that recurs in the entry (the plant
in an herbal)? If so, do the openings of Voynich folios or paragraphs behave the same way?

**Statistic** (`scripts/probe801.py`). Entries under 40 tokens are dropped and longer ones cut to 120. Windows are
8 tokens long.

- echo(W) is the share of W's positions whose key is private to the entry (it occurs in no other entry of the work
  or unit set) and also occurs in the entry outside W.
- D = echo(head window) − mean echo(interior windows).

**Calibration (real books, PHASE_800 corpora; `results/log_real.txt`).**

- **Herbals show a clear head echo.**
  - With printed titles: median D +0.064 (E0); 5/7 works have a bootstrap CI above 0.
  - Without titles (the first 8 body words): +0.028 (E0), 5/7 works.
- **Under the encoding forms it survives**, except where the opening is written differently:
  - Without titles: E1 +0.017 (5/7); E2 +0.012 (4/7); E3 +0.009 (4/7).
  - Under E4 it vanishes at the exact level (0/7). With the opening mark removed it is back to +0.008 (4/7).
- **Other genres sit near zero.** ASTRO, REGIMEN, TREATISE and RECORDS have D ≤ +0.01 and almost no positive CIs.
  RECIPE is weakly positive with titles.

**Reading rule for the Voynich values (fixed now).** Units: folios and paragraphs by language and section. Levels:
- exact;
- open: the library's articulator removed;
- middle: the library's MIDDLE.

For each unit and level:
- **Herbal-like head echo:** D's bootstrap 95% CI lies above 0 and D ≥ +0.008, the lowest herbal median under any
  encoding form or level without titles.
- **No head echo detected:** the CI includes 0 and its upper end is below +0.008.
- **Otherwise:** unresolved at this size.

The main unit is the Currier A herbal folios. The others are secondary.

**Not covered.**
- The real entries are not matched to the Voynich sizes; a cut at 80 tokens is the planned sensitivity.
- Paragraph units are short (many under 40 tokens) and are reported, not read.
