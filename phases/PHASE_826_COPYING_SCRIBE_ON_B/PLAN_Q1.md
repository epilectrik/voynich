# PHASE_826, Q1: working plan for stages 1 to 3 (to become freeze B)

**DRAFT v0.2 (2026-12-23), after the code check (`results/audit/q1_code_check.md`, 8 edits, none blocking, all made). Not frozen.** The rules are those of `PRE_REGISTRATION.md` (sections 5, 6-Q1, 7, 8-G2, 9), which is
frozen and unchanged. This file fixes what those sections leave open, and the change of code. Written after Q2's result was
known; Q2's R is not used anywhere in Q1.

## 1. Faster code (no rule changes)
- `scripts/markelov_fast.py` is a compiled port of his scribe and his 19 metrics. On all 200 stage 0 parameter sets and three
  layouts it writes the same text word for word (600 of 600). Every metric agrees to 5e-15 and the random generator ends in the
  same state (`results/check_markelov_fast.json`; 28 to 30 times faster).
- An earlier version failed this check on a few texts: the compiler rewrote `0.5 ** x`. That number is now computed in Python.
- `scripts/q1_826.py: search` reproduces his `EvolutionarySearch.run`: the same eight survivors after 3 generations with his
  loss, and the same end after a stop and restart (`results/check_search826.json`).
- After any later change to these files both checks are run again before results are used.

- The compiled port replaces the wrapper of section 5; the constants are saved per job.

## 2. Details fixed here
- **Text records:** the hash and type count of every target, scale, fitting, test and continuous text are saved. The search's own
  texts are not listed one by one; the search seed, the trace and the code tag rebuild them.
- **Shuffles:** every text that enters a target, a scale or a p-value is measured with 12 shuffles, B included. Inside the
  search each text gets 4, as in his loss.
- **Seeds:** a text's metrics use its seed + 1. Stage 1 searches use seeds 7 to 10 and 21 to 23. Arm S's six searches use his manuscript
  seeds, 11 to 16.
- **Scales:** 200 texts at his published herbal A parameters on the layout being fitted, with that layout's exemplar and
  constants.
- **An undefined metric** adds nothing to the search loss (his rule). In p-values the 1% rule of section 6 applies.
- **p_bound** pairs test and fitting texts by index over the shorter clean ensemble.
- **Naibbe control:** its three constants are taken from its own fitting text by the rule used for B.

## 3. Stage 1 (gate G2; B is not measured)
| Job | Text | Use |
|---|---|---|
| T1a, T2a, T3a | written from the published herbal A set, his Appendix F set, his Naibbe set, on arm S's layout | decide G2 |
| NAI | his Naibbe text on arm S's layout | negative control |
| T1b, T2b, T3b | a second text from each known set | **reported only**; added because the search is now cheap |

Pass rules as in section 8: all three p_fit at least 0.05 and DOES NOT FIT at most 5% on average; the control not NOT
DISTINGUISHED. The second texts cannot rescue a failure. Also reported: the NOT DISTINGUISHED rate (Q1's power), texts written
continuously over the arm, which parameters are recovered, and which label the control got. Three searches are added to the four
of section 8; they cannot change G2. A set without a p-value counts as not judged, not as a pass.

**What a pass does not show:** that Q1 can detect a wrong scribe. The 5% bar is easy to meet, the rate rests on three fits, and one
search stands in for six.

## 4. Before freeze B
1. A check of this file and of `q1_826.py`, `stage1_826.py` and the stage 2 and 3 code.
2. The two scripts for C2077's kills are named (section 7).
3. The user's word. B's fitting half is measured on his metrics only after freeze B is committed.

## 5. Compute
Measured in the smoke run beside another job: about 22 ms per text in the search, so about 16 minutes per search. Stage 1 is
seven searches, about 35 to 45 minutes at 4 Idle workers. Stage 2 is six, about the same. The old estimate was 1 to 4 days.
