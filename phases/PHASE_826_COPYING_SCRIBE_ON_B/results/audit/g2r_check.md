# PHASE_826: check of gate G2R before its run (2026-12-24)

**Verdict: EDITS NEEDED. None is BLOCKING.** The code does what PLAN_Q1 section 6 says. Edits 1 and 2 concern the gate and its wording
and must be made before any G2R text is measured. Edit 3 protects a run of several hours.

## Edits

**1. IMPORTANT. Six texts instead of three makes the gate easier (section 6 and `gate`).** The limit is on an average. In G2 one text at
17% was enough to fail. With six texts, one text may reach 30% and still pass. G2's own six single-search texts (17, 0.5, 1, 0, 0.5, 0%)
average **3.2%**: with six texts counted, G2 would have passed without any extra search. So a pass would not be due only to B's
procedure. Keep the frozen count of three as well. In the PLAN table, replace the Limits row with:
> | Limits | DOES NOT FIT at most 5%; every p_fit at least 0.05 | **the same, met twice**: DOES NOT FIT at most 5% averaged over R1a, R2a, R3a, and over all six; every chosen set's p_fit at least 0.05 |

In `gate`, replace the lines `dnf = ...` and `rec = ...` with:
```python
    dnf = mean('DOES NOT FIT')
    dnf3 = float(np.mean([rt[t]['DOES NOT FIT'] for t in ('R1a', 'R2a', 'R3a')])) if judged else None
    rec = bool(judged and all(pf[t] >= 0.05 for t in KNOWN) and dnf <= 0.05 and dnf3 <= 0.05)
```
and add `does_not_fit_first_three=dnf3,` to the returned dict.

**2. IMPORTANT. Say plainly that G2R departs from the frozen plan (section 6).** Section 9 lets *Q1's rules* change in response to G2. G2R
changes no Q1 rule. It replaces a gate whose design is frozen in section 8 ("one full search each") after the stop in section 9 ("Q1
stops") was reached. The user may decide this, but the frozen text does not provide for it. Replace "The frozen plan stops Q1 there. It
also allows ... (section 9). The user chose one revision, on 2026-12-24." with:
> The frozen plan stops Q1 there. Section 9 lets Q1's rules change before freeze B in response to G2, on scribe-written or control texts
> only. It does not provide for a second gate. G2R is therefore a departure from the frozen plan, made on the user's decision
> (2026-12-24) after G2's result was known, and it is reported as such with any Q1 result.

Add under "Limits of G2R":
> - G2R was designed after seeing G2, including its second texts. With one search each, G2's six texts average 3.2%.
> - Recovery is now hard to fail: a wrong rejection needs all six sets to reject. A pass is weak evidence.
> - Texts written continuously over the arm are not scored again; G2's figures stand.

**3. IMPORTANT. A power cut can leave a damaged ensemble file that blocks the text for good (`step`, kind `set`).** The JSON is flushed to
disk, the `.npz` is not. If the JSON survives and the `.npz` does not, every restart skips the step and the judge fails (reproduced with a
cut file: `BadZipFile`). It cannot give a wrong result. Replace the `np.savez` line with:
```python
        tmp = d / f'ens_{name}_{k}.tmp'
        with open(tmp, 'wb') as f:
            np.savez(f, Ef=Ef, Et=Et)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, d / f'ens_{name}_{k}.npz')
```

**4. MINOR. Two promised reports are not in the output.** The share of sets that would have failed alone can be rebuilt from the saved rows.
In `gate`, before `return`:
```python
    alone = {t: [float(np.mean([J[t]['p_fit'][i] < 0.01 or (r[0][i] < 0.01 and r[1][i] < 0.01) for r in J[t]['tests']
                                if r[2] is not None])) for i in range(len(SEEDS))] if rt[t] is not None else None for t in TEXTS}
```
and add `alone=alone,` to the returned dict. G2's texts can be set beside it in the write-up.

**5. MINOR. If a worker process dies, all waiting steps fail and the run ends or stops with an error.** Starting the same command again
resumes it. The smoke output of 00:57:49 shows four `set` steps of NAI2 failing together, which looks like this. I repeated those steps
on a copy and they all ran, so I see no code fault. **Confirm that this was a deliberate stop test.** If not, find the cause before a run
of 6 to 7 hours.

## Checked, no fault found

| Point | Finding | Basis |
|---|---|---|
| Procedure | Seeds 11–16; best survivor of each search; choice by loss over 100 re-runs with the fixed scales and the same seeds for all six; six-set label rule as section 6 | read; judge step equals a direct version on 8 texts with synthetic ensembles |
| Seeds | No collision among G2R (run and smoke), stage 0 text blocks, stage 1 and search seeds 7–16 and 21–23. All texts share the six search seeds, as B will, so their search luck is not fully independent | computed |
| NAI2 | Words 16,000–20,527 and 22,000–27,495 of 34,764. No overlap with the exemplar (0–360) or G2's passages (1,000–5,527; 10,000–15,495). Its p share is 1.0 by B's rule | computed |
| Gate | Missing values give "not judged" and no pass; control passes only with a label other than NOT DISTINGUISHED | computed on made-up results |
| One-text memory cache | Rebuilt material is identical after another text was loaded | computed |
| Step caches | A repeated `set` step gives identical results; a code change stops the step | computed; read |
| `every=5` and `save()` | Searches stopped at six points resume to the same end; old file is replaced only by a complete one | computed; read |
| Equality checks | `check_search826.json` carries the hashes of the current `q1_826.py` and `markelov_fast.py` and passes | read |
| Order of events | G2's failure was committed at 00:53 (effd39bc); PLAN section 6 is not committed yet. **Commit it, with the code, before the run** | read |

## What a G2R pass would mean
B's six-search procedure rarely rejects a true scribe at these three parameter sets. It would not show power to detect a wrong scribe,
beyond one more passage of a cipher that G2 already rejected at p = 0.001.

Not run: the full gate or a full-length search. Nothing was measured on B's own words. Scratch: `...\scratchpad\checkq1` (`r.py`, `t.py`).
