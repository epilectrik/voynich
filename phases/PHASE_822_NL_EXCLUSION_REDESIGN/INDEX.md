# PHASE_822 — Redesigned NL-contrast test for the natural-language exclusion (C132)

**Status:** STOPPED AT CALIBRATION (2026-12-14). Every code check passed (C1, C2, C5, C6, P1) and so did the floor check
C4, but no class had a rule with full-label power ≥ 0.80, even at plant strength p = 1.0. So no class is callable, and
the feasibility gate (at least one callable class; §2, §11 A4) fails. `cal822.json` records `all_gates_pass: false`,
and `run822.py` refuses to run.
- **What did not happen.** There is no lock and no run. **Currier B was not placed**, and no B statistic of §4 was
  computed. B stays unexposed on G_EB, as on PHASE_821's G_edge.
- **Phase record only.** No registry row is proposed. C132 stays at Tier 3 as restated in v7.52 (§9: nothing is
  registered without a placement).
- **Origin.** PHASE_821 stopped at calibration, and C132 was demoted to Tier 3 (v7.52). The user said "do it" to the
  redesign (2026-12-13).
- **What changed from PHASE_821.**
  - The statistic is G_EB: an empirical-Bayes type-level line-edge gain, with no identity cut-off, a marginal
    likelihood and a paired within-line null.
  - The decision rule is chosen from a menu by measured power on plants before B.
  - A new class S holds run-on text written with marked line-end splits, rejoined (11 texts, 5 languages; 7 with
    P5 < 8). Its rejoin artefact is declared; an S label needs a split-boundary sensitivity panel to agree, and INSIDE_S
    is never registered.
  - Size is checked by leave-one-out (every NL text plays B; own-class false OUTSIDE must be 0) and by 10,000
    model-based new-language draws (a consistency check).
  - The design is declared NL-unblind; it stays B-blind.
- **Design history.**
  1. Pre-registration v1 with synthetic smokes (74bc655c), then the class-S build (76f7017d).
  2. Design audit (REVISE, D1–D16); v2 (f9762f82).
  3. Code implementation; v2.1 with amendments A1–A7 (1bd8470e).
  4. Confirmation pass (FIX FIRST: two blocking items, eight should items); v2.2 (e0bbd744).
  5. Diff check (FREEZE); frozen at tag `phase822-freeze` (a1aebe4c).
- **Calibration.** `results/cal822.json`, `cal822_log.txt`, per-replicate logs in `cal822_reps.jsonl.gz`. NL texts and
  plants only, 4 workers from an Idle-priority parent, 2,652 s, announced to the coordinator.

## What calibration found (NL and plants only)

**1. Gates.**
- **Code checks pass.**
  - C1: permuted copies of Teseida, the Castilian *Secreto de los secretos* (hsms_SEC) and Kaufmann cover 0, with
    medians −0.002, −0.003 and +0.000.
  - C2: the one-to-one map leaves replicates unchanged, bit for bit.
  - C5: the Laplace shortfall is at most 7.6e-10 bits, and g differs by at most 2.0e-4.
  - C6: 20 and 40 AGH nodes agree within 1.9e-4.
  - P1: at p = 1.0 the planted median exceeds the unplanted one in every text.
- **C4, floor check: passes.** On the case-folded, fillers-dropped variant, the median verse text is at +0.200 against
  +0.057 for the three pure run-on texts, a difference of 0.143 against a margin of 0.074.
- **Size: own-class leave-one-out size is 0 for every rule and class.** Cross-class shares are reported, not gating.
  Under R2′ and R3′ five verse texts (Erec, Havelok, mvn_bs, mvn_vds and Ring) read OUTSIDE_S. That is a correct
  statement that they are not run-on text.
- **Power: no class reaches 0.80** (full label, pooled over hosts and 3 seeds).

  | Class | p = 0.4, every rule | p = 1.0, R1 / R2′ / R3′ | Main rule only, p = 1.0 |
  |---|---|---|---|
  | L (8 hosts) | 0 | 0 / 0 / 0 | 0 / 0 / 0 |
  | N (3 hosts) | 0 | 0 / 0 / 0 | 0 / 0 / 0 |
  | S (6 hosts) | 0 | 0 / 0.33 / 0.33 | 0.17 / 0.50 / 0.50 |

  At the B-matched strength, power is 0 in every class.
- **Feasibility.** The panel-wide counts pass: 31 texts, 10 languages, 30 hands, 7 genres and 6 compilations. But no
  class is callable, so the gate fails.

**2. The NL panel on G_EB (bits per scored token; medians of R = 1,000).**
- **Range:** 0.007 (Ayenbite) to 0.493 (Hartebok).
- **By class:**
  - verse (L): 0.091–0.493, median 0.292;
  - no-split run-on (N): 0.013–0.384, median 0.063;
  - split-marked run-on (S): 0.007–0.074, median 0.036.
- **The high end is case-kept vernacular verse:** Hartebok 0.49, Havelok 0.45, mvn_bs 0.44, Erec 0.44, mvn_vds 0.43,
  Ring 0.40.
- **The low end of the verse class is Latin and Italian HTR verse:** 0.09–0.15.
- **Two texts vary widely across windows:** Hartebok (replicate SD 0.115) and Runtinger (0.152). The panel's median
  replicate SD is 0.024.

**3. Why no class is callable (post hoc diagnosis; `scripts/post/diag822_power.py` → `results/diag822_power.json`; NL
only, not pre-registered).**
- **The new-language bounds are wide because of variance between languages.**
  - The REML model (class fixed, language random) gives τ̂² = 0.0116 between languages and σ̂² = 0.0044 within, so the
    new-language predictive SD is about 0.134 bits in every class.
  - With t(0.95, 7) = 1.895, the 95% bound sits about 0.25 above each class mean: L 0.533, N 0.384 and S 0.239,
    against class maxima of 0.493, 0.384 and 0.074. The 99% bounds are 0.681, 0.538 and 0.387.
  - The variance components are shared across classes (§6, D9), so L's spread between languages also widens the S
    bound, which is about 0.16 above S's highest text.
- **A full-strength code does not lift a typical lower-half host past those bounds.** At p = 1.0 (every edge token
  replaced by a position-specific variant of its type), the host medians rise by:

  | Class | Rise | Hosts whose median exceeds the class's 95% bound |
  |---|---|---|
  | L | +0.013 to +0.296 | 1 of 8 (Märterbuch, 0.587, which still fails on z against Hartebok's wide replicate spread) |
  | N | +0.120 to +0.339 | 0 of 3 |
  | S | +0.167 to +0.490 | 3 of 6 |
- **The plant is weakly visible in some texts even against the text's own baseline.**
  - Self-detection in the both arm at p = 1.0 (planted G above the text's own unplanted 97.5th percentile) is
    below 0.8 in 8 of 31 texts:
    - the Castilian *Libro de Alexandre* (hsms_ALX), 0.09;
    - Ovid, 0.15;
    - Petrarch's RVF, 0.21;
    - Seneca's *Medea*, 0.30;
    - mvn_bs, 0.49;
    - the three high-variance texts Spieghel, Runtinger and Hartebok, 0.64–0.65.
  - At p = 0.4 the split-marked run-on texts detect the plant (0.54–1.00 in 8 of 11), while verse stays near the
    false-positive rate.
  - Self-detection is not explained by the window hapax share (Spearman ρ = −0.16, p = 0.39, n = 31). The texts that
    already carry strong edge structure (verse) gain least.
- **Unlike PHASE_821, this is not an instrument fault.** The code checks pass, the floor check passes, and the plant
  is detected against its own baseline in most texts. **The between-language spread of line-edge type dependence in
  natural language is as large as what a full positional code adds to a typical text,** so no rule can certify
  "outside the class" with power.

## Why the phase stops
- **The rule.** Selection makes a class callable only with power ≥ 0.80 at p = 0.4, or at p = 1.0 under the flagged
  fallback, with size within the criteria. Feasibility needs a callable class. With none, the calibration fails, and
  `run822` refuses by its guard.
- **No post hoc rescue.** Changing the bound model (for example per-class variance components), the panel or the plant
  after seeing these values would make any redesign B-blind only, and NL-unblind on G_EB as well as on G_edge.

## Consequence
- **C132 is unchanged:** Tier 3, restated in v7.52 to the measured cases (C2091, C2114). The open part stays open: NL
  with P5 < 8, and either non-topical or outside C2114's tested codes and power.
- **Method ceiling, scoped (PHASE_821 + PHASE_822).**
  - Two line-edge word-identity statistics, one band-pooled and one empirical-Bayes, could not be calibrated to call
    "outside NL" against a cross-language manuscript panel.
  - The first lacked sensitivity to codes on rare words. The second has the sensitivity, but the panel's spread
    between languages and conventions on that axis is as large as a strong code's effect.
  - This scopes to line-edge type-identity statistics judged against a heterogeneous NL panel. It is not a statement
    that line position cannot distinguish B from natural language, and not a statement about B.

## Never
- "B is NL-like", "B is inside the NL range", or "the NL exclusion is refuted". B was not placed.
- "Line position cannot distinguish B from NL." What was measured is that this instrument, on this panel, has no power
  to certify it.
- "NL manuscripts are as line-structured as B." B's G_EB is not known.

## Files
- `PRE_REGISTRATION.md` (v2.2, frozen at `phase822-freeze`); `CORPUS_SPEC_S.md` (class S, twelve judgement calls).
- `scripts/`: `g822.py` (engine and labels), `cal822.py` (calibration), `run822.py` (B placement and descriptives; not
  run), `freeze822.py` (freeze hashes), `build/` (class S build), `post/diag822_power.py` (post-stop diagnosis).
- `data/` (git-ignored).
- `results/`:
  - `build822_report.*`, `build822_hashes.json`, `freeze822_hashes.json`;
  - `cal822.json`, `cal822_log.txt`, `cal822_reps.jsonl.gz`, `diag822_power.json`;
  - `audit/` (design audit, confirmation pass with diff check);
  - `*_smoke*` (synthetic smokes only).
