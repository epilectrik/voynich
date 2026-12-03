# Leg-map brief (PHASE_798, before the lock)

You build part of the locked leg map for PHASE_798. Read `phases/PHASE_798_LINE_ORDER_RERUN/PRE_REGISTRATION.md`
first (decision rules, leg map section). Arm B (numeric order) has NOT been run and must not be run or computed by
you, in any form: do not re-sort, re-order or recompute anything in numeric order. You may read arm A and arm C
outputs only.

Inputs per target script (directory `phases/PHASE_798_LINE_ORDER_RERUN/results/runs/<script_stem>__<commit>/`):
`armA_stdout.txt`, `armA/<repo-relative output files>`, and the same for arm C. `run798_log.json` lists outputs.
`results/armC_diff798.json`: A and C differ only in run times and in C690/C691's printed record ids.
Registered values: the row in `context/CLAIMS/INDEX.md` (grep `| **NNNN** |` or `| NNNN |`) and its claim file
`context/CLAIMS/CNNNN_*.md` (Statement, numbers, verdicts). Ignore the v7.48 bracketed notes at the start of rows when
extracting registered values; they are later annotations. PHASE_797 findings for the row:
`phases/PHASE_797_SCRIPT_FAULT_SWEEP/results/review/batch_*_findings.json` (field `row`).

For each of your rows, list every registered leg: each number or verdict the row (INDEX row text, else claim file
Statement) asserts that this script produces. For each leg write one JSON object:

```json
{"row": "C1031", "leg_id": "C1031.endpoint_rho_narrow",
 "script": "phases/.../fl_cross_line.py", "commit": "47b1a719",
 "locator": {"type": "json", "file": "phases/.../results/fl_cross_line.json", "path": "/T1/endpoint/rho"},
 "registered_text": "endpoint rho=0.003 narrow", "registered_source": "INDEX row C1031",
 "registered_numeric": 0.003, "precision": "3 decimals",
 "decision": {"kind": "script_verdict | row_criterion | none",
              "locator": {"type": "json", "file": "...", "path": "/T1/verdict"},
              "rule": "exact rule, e.g. 'not significant if p >= 0.05 (script line 212)'",
              "source": "script line / claim file sentence"},
 "registered_decision": "not significant",
 "effect_registered_as": "null | nonzero | n/a",
 "stat_kind": "deterministic | monte_carlo", "n_draws": null, "alpha": 0.05,
 "order_dependent_per_797": "yes | no | unknown",
 "invariant": false,
 "armA_value": 0.0031, "armA_decision": "not significant",
 "replication": "REPRODUCED | REPRODUCED_LAST_DIGIT | NOT_REPRODUCED | SOURCE_MISMATCH",
 "armC_equal": true,
 "notes": ""}
```

Rules:
- Locator: a JSON path into an output file (use `/key/sub/[i]` style; it must resolve in arm A's file), or for stdout
  `{"type": "stdout", "regex": "...", "group": 1}` matching exactly one line of `armA_stdout.txt`. Test every
  locator on arm A and C and record the values.
- Replication (pre-registered rule 1): REPRODUCED if equal after rounding to the decimals the row shows, or
  REPRODUCED_LAST_DIGIT if off by one unit in the last shown digit; counts exact; stated inequalities satisfied.
  NOT_REPRODUCED otherwise. SOURCE_MISMATCH if arm A reproduces the script's committed output (outputs identical to
  committed are listed in run798_log.json) but the registered value is not that output.
- Decision: prefer a verdict the script computes (a PASS/FAIL field, a significance printed with its alpha). Else a
  criterion stated in the row/claim file (e.g. "p < 0.05"). Else `none` (the leg is DESCRIPTIVE ONLY). Never invent
  a criterion. Quote its source.
- Also add invariant entries (`"invariant": true`, no decision) for any output field giving tokens loaded, distinct
  lines, folios, total paragraphs before a length filter, or (suffix-mode scripts) paragraphs and body lines, and for
  C1387 the number of lines with a suffix mode. Do not mark as invariant a count that depends on line order by
  construction (paragraphs after a length filter, adjacent pairs, pairs across lines).
- If a registered leg is not produced by this script, add it with `"locator": null` and `"replication":
  "NOT_COVERED"` and say where it comes from if you can tell.
- Row-level: also write one object per row `{"row": ..., "row_rule": "standard", "coverage": "full | partial",
  "uncovered_legs": [...], "notes": ...}`.

Write a JSON list (leg objects and row objects) to the output file named in your task. Do not edit any other file.
Reply with: legs per row, replication counts, any NOT_REPRODUCED / SOURCE_MISMATCH / NOT_COVERED legs with one
line each.
