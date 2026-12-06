# PHASE_804 — Which production gives Currier B's page-level rare-word profile? (exploratory)

**Status:** reading rule written before any generator in this phase was run. B's half-sample band (below) is
computed first. It is a calibration on B only.

## Question
PHASE_801 §7 measured five page-level statistics (`f7_generators.py`, `stats`) on Currier B's P text (80 folios):

| priv | rep | loc2 | near | close |
|---|---|---|---|---|
| 0.146 | 0.008 | 2.66 | 1.7 | 1.56 |

- **priv:** page-private token share.
- **rep:** share of page-private types that repeat on their page.
- **loc2:** twice-occurring types on the same page, × chance.
- **near:** page-private types with a one-glyph look-alike on the same page, relative to other pages.
- **close:** look-alike pairs within 5 tokens, relative to a within-page shuffle.

Memoryless productions match rep but have no page locality (loc2 and near about 1; close about 1). Timm's
self-citation as fitted is far too page-local. No tested production gave B's middle position. PHASE_801 named two
candidates: page-level drift of a generator's settings, and local production of variants.

## Generators
All generators use the class-Markov backbone M1 (PHASE_757 harness: 49 classes plus the UN bucket; class-conditional
emission estimated from B). Output is poured into B's P skeleton, keeping B's folios, lines and blockers. Two seeds
(804, 805) per setting.
- **G0:** M1 as is.
- **G1(κ), word drift.** On each folio every word type's emission weight is multiplied by g ~ Gamma(κ, 1/κ), drawn
  independently per (folio, type). κ ∈ {0.25, 1, 4}; smaller κ means stronger drift.
- **G2(κ), family drift.** As G1, but g is shared by all types with the same MIDDLE (`Morphology.extract`; a type with
  no MIDDLE is its own family). κ ∈ {0.25, 1, 4}.
- **G3(λ), local respelling.** At each certain slot, with probability λ:
  - pick one of the previous 5 generated tokens on the same folio (the stream crosses lines);
  - if it has edit-distance-1 neighbours among B's word types (EVA glyph units), emit one of them, chosen uniformly;
  - otherwise emit from M1.
  The class state then becomes the emitted word's class. λ ∈ {0.05, 0.15, 0.3}.
- **G4(κ, λ):** G2(κ) and G3(λ) together, for all 9 combinations.

That makes 19 settings and 38 corpora.

## Statistics and band
- The five statistics are computed with PHASE_801's `stats` (imported unchanged), with 20 shuffles for close.
- **Half-samples.** The same 50 random splits of the 80 folios into two halves of 40 are used for B and for every
  corpus, giving 100 half-samples each.
- **B's band:** for each statistic, the 2.5–97.5% range of B's 100 half-sample values.
- A generator's value for a statistic is the median of its 200 half-sample values (2 seeds × 100).

## Reading
- **MATCHES:** for a statistic, the generator's median lies inside B's band.
- **REPRODUCES B's profile:** a setting matches all five statistics. That is a label, "not excluded on these five
  statistics". It is not a generation claim. The rival exclusions C2077 and C2080 rest on other statistics and are
  not re-tested here.
- **Per mechanism:** for each statistic, which generator families reach B's band at any of their settings.
- **Expectations, written before the runs:**
  - G1 raises rep with loc2, so it should miss rep where loc2 matches.
  - G2 should raise loc2 and near with less rep.
  - G3 should raise close and near.
  - G4 is the candidate for all five.
- **If no setting reproduces the profile:** the closest setting is reported (sum over the five statistics of the
  distance outside B's band, in band widths). No grid is extended in this phase.
- Full-corpus values for every corpus are reported beside the half-sample medians.
