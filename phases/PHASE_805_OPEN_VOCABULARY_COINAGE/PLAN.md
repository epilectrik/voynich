# PHASE_805 — Open-vocabulary coinage as a production of Currier B's page-level rare-word profile (exploratory)

**Status:** reading rule written before any generator in this phase was run. Scoring and B's band are PHASE_804's,
reused unchanged.

## Question
PHASE_804 excluded closed-vocabulary productions of B's page-level rare-word profile:
- page drift of word weights or of MIDDLE-family weights;
- local respelling into B's existing word types;
- both together.

The binding failure was the page-private share (priv). Every setting gave 0.12–0.13 at half size against B's
0.174–0.206. Its reading 3 named the open next model:
- it coins new forms by small edits;
- the edited forms come from the page;
- the local rate is low.

Does such a model, alone or on a drifting backbone, reach B's band on all five statistics?

## Statistics and band (unchanged from PHASE_804)
- **The five statistics.** PHASE_801's `f7_generators.stats`, imported unchanged, with 20 shuffles for close:
  - **priv:** page-private token share;
  - **rep:** share of page-private types that repeat on their page;
  - **loc2:** twice-occurring types on the same page, × chance;
  - **near:** page-private types with a one-glyph look-alike on the same page, relative to other pages;
  - **close:** look-alike pairs within 5 tokens, relative to a within-page shuffle.
- **Samples.** The same 50 random splits of the 80 folios (generator seed 804), giving 100 half-samples per corpus.
- **B's band.** For each statistic, the 2.5–97.5% range of B's 100 half-sample values:
  - priv 0.174–0.206;
  - rep 0.012–0.020;
  - loc2 2.03–3.22;
  - near 1.56–1.73;
  - close 1.32–1.66.

  The script recomputes the band and checks it against `PHASE_804/results/gen804.json`.
- **A setting's value.** For each statistic, the median of its 200 half-sample values (2 seeds × 100).
- **Scoring code.** `gen804.score` is imported, not copied.

## Generators
- **Backbone.** PHASE_804's M1 class Markov (49 classes plus the UN bucket, estimated from B), poured into B's P
  skeleton: 80 folios, 21,610 certain tokens.
- **Drift.**
  - **none:** no drift.
  - **word:** PHASE_804's G1 at κ = 1.
  - **family:** PHASE_804's G2 at κ = 1.

  κ = 1 is the drift level at which PHASE_804 reached or approached B's loc2 (G1 2.27, G2 1.83). Weaker drift
  (κ = 4) barely moved loc2, and stronger drift (κ = 0.25) overshot it.
- **Coinage.** At a slot where the backbone emits from the UN bucket (a word outside the 480 grammar types), with
  probability μ the emitted word is replaced by a coined form. A coined form is one edit, in EVA glyph units (`GL`),
  of a source word.
  - **Edit:** substitution, insertion or deletion, each with probability 1/3.
    - Deletion only if the source has 2 or more units.
    - Position uniform.
    - New unit drawn from the unit frequencies of B's UN tokens.
    - The edit must change the word, and the new string must re-segment into exactly the edited unit sequence, so
      the coined form is at glyph-unit distance 1 from its source in the statistics' own units.
    - Up to 50 draws are made. If none qualifies, the backbone's word is kept.
  - **Class state.** It stays UN, so the backbone's class sequence is the same with or without coinage.
  - **No novelty requirement.** A coined form may happen to equal an existing B type. The share that does is
    reported.
- **Source of the edited word.**
  - **self:** the UN word the backbone drew for this slot. This is open vocabulary with no page source. It is the
    control for the source.
  - **page(ρ):**
    - If a UN-class token (B-drawn or coined) is among the previous 5 tokens on the folio, then with probability ρ
      the source is one of those, chosen uniformly.
    - Otherwise the source is a uniformly chosen UN-class token from everything earlier on the folio.
    - If the folio has none yet, the source is as in self.
    - The token stream crosses lines but not folios.
    - ρ ∈ {0, 0.2, 0.5}. ρ = 0 is a pure page source with no local preference.
  - **Why sources are UN words only.** PHASE_803 Part A found that B's edge and first-line rare words are mostly not
    one-glyph respellings of common words.
- **Coinage rate.** μ ∈ {0.15, 0.3, 0.45}. UN slots are about 30% of B's tokens, so about 4.5%, 9% and 13.5% of
  tokens are coined.
- **Grid.** 3 drifts × 3 μ × 4 sources = 36 settings. With seeds 804 and 805 that is 72 corpora.
- **Reference.** G0 (M1, seeds 804/805) is regenerated. The script checks that it reproduces PHASE_804's G0
  statistics exactly. The backbone's random draws are unchanged when μ = 0.

## Reading
- **MATCHES:** for a statistic, the setting's median lies inside B's band.
- **REPRODUCES:** a setting matches all five statistics.
- **Confirmation.** Every setting that REPRODUCES is regenerated with two new seeds (806, 807) and scored the same
  way. It keeps the label only if the confirmation median again matches all five; otherwise it is reported as
  UNCONFIRMED. This is pre-registered because 36 settings are tried against a narrow band.
- **What a confirmed REPRODUCES means.** It is a label: "not excluded on these five statistics". It is not a
  generation claim.
  - Other productions may also reach the band.
  - The backbone has no line position, so this phase does not test PHASE_803's positional glyphs or the first-line
    excess.
  - It does not bear on C2077 or C2080. C2077 excluded Timm–Schinner self-citation as a complete account of B, on K2
    and K4. Here copying is confined to the rare tail and sits on B's own class backbone.
  - If such a hybrid reproduces B's page profile, the Tier-0 phrase "not reproduced by copy-and-modify generation"
    may need its scope stated ("as a complete account, C2077"). That is for human sign-off and is not changed here.
- **Per mechanism.** For each statistic, the report lists which drift and source combinations reach B's band at any μ.
- **If no setting reproduces.** The closest setting is reported (sum over the five statistics of the distance outside
  B's band, in band widths), with the statistic that binds. No grid is extended in this phase.
- **Also reported:** full-corpus values beside the half-sample medians; the coined token share; and the share of
  coined forms that equal an existing B type.

## Expectations, written before the runs
- **priv.** It rises with μ. μ = 0.3 should be the rate that reaches B's band, because about 9% of tokens are coined
  and almost all of them are page-private.
- **rep.** Coinage dilutes rep, because it adds page-private types that do not repeat.
  - Without drift, rep should fall below B's band at μ ≥ 0.3.
  - With κ = 1 drift, which alone gave rep above the band, coinage should bring rep into the band.
- **loc2.** It should be set mainly by drift: about 1 without drift, and about 1.8–2.3 at κ = 1. Page-source
  coinage may add a little through coined forms that occur twice on one page.
- **near.**
  - self should stay near G0 (about 1.2).
  - A page source should raise near, possibly above the band at high μ, because a coined form's source is usually a
    rare word absent from other pages.
- **close.**
  - self and page(ρ = 0) should give about 1: a source drawn uniformly from earlier on the page is placed like a
    random pair.
  - ρ > 0 should raise close.
- **Candidate for all five:** word or family drift at κ = 1, μ ≈ 0.3, page source with ρ ≈ 0.2.

## Machine
- Run at Idle priority with 6 workers, after checking that 4 GB of RAM will stay free.
- Not run while oracle-c2's hold is in force.
