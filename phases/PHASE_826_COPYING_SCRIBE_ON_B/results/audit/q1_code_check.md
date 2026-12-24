# PHASE_826 Q1: code check before gate G2 (2026-12-23)

**Verdict: EDITS NEEDED. None is BLOCKING.** I found no fault that would change G2's numbers. One gap in the pass rule (edit 1)
could turn a missing p-value into a pass. Edits 1 to 4 are best made before the run, because any code change afterwards alters the
version tag and calls for the equality checks again.

No metric, line-start statistic, near-copy count or type count was computed on B's own words. The sealed file was not opened.

## Edits

**1. IMPORTANT. A missing p counts as a pass (`stage1_826.py`, `rates` and the G2 block).** If more than 1% of a set's texts have an
undefined metric, the set gets no p (section 6). `label_q1` then returns UNCLEAR, so DOES NOT FIT is 0% and recovery can pass. The
Naibbe control passes the same way. I saw no undefined metric in 2,100 texts, so this is unlikely. Replace `rates` with:
```python
def rates(rows):
    """Label rates over the texts that have p-values; None if more than 1% have none (section 6)."""
    ok = [r for r in rows if r[0] is not None and r[1] is not None]
    if len(ok) < 0.99 * len(rows):
        return None
    return {k: sum(r[2] == k for r in ok) / len(ok) for k in ('DOES NOT FIT', 'NOT DISTINGUISHED', 'UNCLEAR')}
```
and the body of `if all(j in J for j in JOBS[:4]):` with:
```python
        T, N = [J[j] for j in JOBS[:3]], J['NAI']
        rt = [rates(r['tests']) for r in T]
        judged = all(x is not None for x in rt) and all(r['p_fit'] is not None for r in T)
        mean = lambda k: float(np.mean([x[k] for x in rt])) if judged else None  # noqa: E731
        dnf, c_judged = mean('DOES NOT FIT'), N['p_fit'] is not None and rates(N['tests']) is not None
        out['G2'] = dict(p_fit=[r['p_fit'] for r in T], does_not_fit=dnf, by_set=rt,
                         power_not_distinguished=mean('NOT DISTINGUISHED'), recovery_judged=judged,
                         recovery_pass=bool(judged and all(r['p_fit'] >= 0.05 for r in T) and dnf <= 0.05),
                         naibbe=N['tests'][0], naibbe_p_fit=N['p_fit'], control_judged=c_judged,
                         control_pass=bool(c_judged and N['tests'][0][2] != 'NOT DISTINGUISHED'))
        print('G2', json.dumps(out['G2']), flush=True)
        out_f.write_text(json.dumps(out, indent=1), encoding='utf-8')
```

**2. IMPORTANT. Frozen rule not carried out: "Every text's sha256 and type count are saved" (section 5).** Stage 1 saves neither. In
`q1_826.py` add `import hashlib` and:
```python
def text_id(text):
    A, L = text
    return [hashlib.sha256(L.tobytes() + A.tobytes()).hexdigest(), len({(int(n), w[:n].tobytes()) for w, n in zip(A, L)})]
```
Return these from `ensemble` as a fourth list (and update its callers), and save them for the target, scale, fitting, test and
continuous texts. Add to PLAN_Q1 section 2: "The search's own texts are not listed one by one. The search seed, the trace and the
code tag rebuild them." The hash is of the numbered arrays, so also save `Ff.glyphs`.

**3. IMPORTANT. The tag, the checks and the output file (`stage1_826.py`).**
- `markelov_fast.py` was saved at 20:14:46. That is after the 600-text check (20:06:06) and 13 s after the search check. PLAN_Q1
  section 1 asks for both to be repeated. **I repeated both on the current file and they pass** (below), but the stored JSON files
  do not say which version they tested.
- The tag leaves out `stage0_826.py`, his files and the Naibbe data. `check_freeze()` covers all but the Naibbe text and parameters.
- If the tag differs, an earlier G2 result is silently overwritten.
- Nothing enforces Python 3.11.4 or PYTHONHASHSEED=0.

At the start of `main()`, after `s0.idle()` (with `import os`):
```python
    assert os.environ.get('PYTHONHASHSEED') == '0' and sys.version.startswith('3.11.4')
    s0.check_freeze()
```
In `tag()`, before the return, and joined to it:
```python
    data = [h.g.EXT / 'data' / f for f in ('naibbe.txt', 'naibbe.params.json')]
    extra = '-'.join(hashlib.sha256(p.read_bytes()).hexdigest()[:8] for p in data)
```
Replace `if old['tag'] == tg: out = old` with:
```python
        assert old['tag'] == tg, 'results of other code exist: rename the file and record why'
        out = old
```
Both check scripts should write the sha256 of `markelov_fast.py` and `q1_826.py` into their JSON.

**4. IMPORTANT for stage 2, no effect on G2. More than 62 glyph kinds stops the program (`markelov_fast.py`, `Fast.__init__`).** The
shared-glyph masks are single 64-bit numbers. Herbal A's own words have 98 glyph kinds and fail the assertion. B's fitting half
may do the same (not counted). Fixing it now avoids changing the code between G2 and B. Remove the assertion and use several masks
per word:
- in `_metrics`: `np.zeros((nv, N // 62 + 1), np.int64)` for `M`, and `M[x, V[x, i] // 62] |= 1 << (V[x, i] % 62)`;
- in `_adjacent`: wrap the count in `for g in range(M.shape[1]):` with `m = M[x, g] & M[y, g]`;
- in `_vertical`: the same loop, with `m |= M[X[u0 + k], g]` and `m &= M[x, g]`.

Tested on a scratch copy (`patched/markelov_fast.py`): herbal A's own words agree with his code to 1e-16, and six scribe texts to
9e-16. Run both checks again after the change.

**5. MINOR. One failed job loses the others' results.** `f.result()` raises inside the loop, so jobs that finish later are not saved
(their searches are, in the checkpoints). Replace `r = f.result()` with:
```python
            try:
                r = f.result()
            except Exception as e:  # noqa: BLE001
                print(fs[f], 'FAILED', repr(e), flush=True)
                continue
```

**6. MINOR. A metric with no spread gives p = 0 (`p_pool`, `p_bound`).** 0/0 becomes NaN and every comparison is false: my test case
gave p_fit 0.0 and p_bound 0.001, which reads as DOES NOT FIT. It did not occur in any ensemble. In both functions, before `T` is
computed, add `assert (SD > 0).all(), 'a metric has no spread'`, with SD being `P.std(axis=0, ddof=1)` or `s`.

**7. MINOR. Search seeds.** T1b, T2b and T3b use 11, 12 and 13, which B's searches will use again (same starting sets and text seeds).
This is harmless for validity. For separate streams, use:
`SEEDS = dict(T1a=7, T2a=8, T3a=9, NAI=10, T1b=21, T2b=22, T3b=23)`.

**8. MINOR. PLAN_Q1 wording.**
- Section 3, add: "Three searches are added to the four of section 8. They cannot change G2." The code respects this: the G2 block
  reads only the first four jobs.
- Section 5, add: "Hold flags (section 12): the watcher must be started with `stage1_826.py` in its script list." The watcher now
  running lists only `stage0_826.py` and `check_markelov_fast.py`, and the stage 1 code does not read the flags itself.
- Section 1, add: "The compiled port replaces the wrapper of section 5; the constants are saved per job."

## Points checked, no fault found

| Point | Finding | Basis |
|---|---|---|
| Changed loss | Equals an independent version built from his own functions on 4 sets, 8 texts each, one with the top-word penalty active (relative difference below 1e-14). 18 metrics, floors, tolerance 1.5, width 0.2 and target normaliser as section 5 | computed |
| p_fit, p_test, label | As section 6. False rejection on synthetic normals: 0.7% at 1%, 4.6% at 5% | computed |
| p_bound | Equals a brute-force version. Pairing by index is right: the two ensembles are independent, so any fixed pairing serves | computed |
| Seeds | No collision among target, scale, ensemble, test, continuous, search, stage 0 and check seeds | computed |
| Can the search regenerate the target? | No. Search texts use seeds 700,000 to 1,369,019; targets use 826,500,000 and up | computed |
| Naibbe control | Same line lengths as arm S; words 0–360, 1,000–5,527 and 10,000–15,495, no overlap; constants by B's rule (weights 14, 24, 20, 6; p share 0.5; longest word 8). Five glyphs are missing from its exemplar and handled correctly: metrics equal his to 1e-15, 8 of 8 texts identical | computed |
| Continuous texts | Whole arm in manuscript order, cut at the right bifolia | read |
| Rare branches | Rescaling (57 of the 200 sets), some weight zero (99), all six zero (3), habit strength 0 (48), habit shift 0 (52) are all in the 600-text check; four extra cases also identical | computed |
| Equality checks on the current code | 600 of 600 texts identical, largest metric difference 4.6e-15; search survivors and restart identical | computed |
| Checkpoints | Tied to job, tag and number of generations; another version stops the run | read |
| Smoke run (T3a, NAI; outputs in scratch) | Runs through; about 21 ms per text, so about 16 minutes per search | computed |
| Blindness | Arm S supplies only exemplar, line lengths and constants | read |

## What G2 can and cannot establish
- **It can** show that one search of this length finds a set that fits a true scribe's text, that the fitted set does not wrongly reject
  new test halves from that scribe, and how often a true scribe is accepted.
- **The 5% DOES NOT FIT bar is easy to pass.** With no fitting error, p_bound fell below 0.05 in 0.07% of synthetic cases and never
  below 0.01. A pass shows that fitting error is not large. It does not show that Q1 can detect a wrong scribe.
- **The 200 test halves of a set share one fit.** The rate rests on three fits, not 600 independent trials.
- **The control is one text and one search.** It passes on UNCLEAR as well as on DOES NOT FIT, so report which label it got.
- **One search for six:** G2 does not test the choice among six sets (100 re-runs), the spread between searches, or the "all six"
  condition. That condition makes DOES NOT FIT harder to reach for B than in G2, so G2's false-rejection rate should be on the high
  side, and any power to reject seen in G2 may be too high. The NOT DISTINGUISHED rate depends on the chosen set and could move
  either way.
- G2 speaks for scribes with these three parameter sets, not for all of his ranges.

## Not checked
A full-length search, the stage 2 and 3 code (not written yet), and the script of the choice step. For a short time two of my
processes ran at once by mistake; the second was stopped and its run repeated. Scratch:
`C:\Users\epilectrik\AppData\Local\Temp\claude\s\227561445104\scratchpad\checkq1`.
