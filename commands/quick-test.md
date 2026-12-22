---
name: quick-test
description: Run one simple regression on the core X and Y, log the attempt, and say whether the signal is there, absent, or unreadable.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# Quick Test

Find out early whether the core relationship is visible, before building the
full pipeline. Expect to run this many times: empirical results rarely work on
the first attempt. Every attempt is logged.

## Inputs

- `paper-spec.md` (core Y and X, expected sign, data, fixed effects)
- `logs/spec-log.md` if it exists (what has already been tried)
- the user's instruction for this attempt, if any

## Workflow

### 1. Check the phase

If `Main Specification` in `paper-spec.md` says `Status: locked`, stop. Tell the
user that new attempts would reopen exploration, and continue only if they
agree. Then set the status back to `exploring`, keeping the old lock record.

### 2. Settle the test

Take Y, X, controls, fixed effects, clustering, and sample from
`paper-spec.md`. Ask only for what is missing and cannot be inferred. On the
first attempt, also settle:

- **Expected sign**, from the mechanism, before seeing any estimate.
- **Smallest meaningful effect**: the smallest coefficient that would matter
  economically. Without it, a true null and a weak test look the same.
- **Holdout** (optional): if the sample is large enough, offer to set aside
  rows now, such as the last few years or a random set of firms. It only works
  if it is set before the first estimate. Do not hold out the only
  post-treatment years of a DID.

Record all three in the `Main Specification` section.

### 3. Prepare the data

Use an existing analysis file, or write a small `code/00_quick_test_data.py`
that merges only the variables needed. Report the merge match rate, and keep
raw data unchanged.

### 4. Run the probe

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/research-core/scripts/spec_probe.py" \
  --data output/panel.csv --y Y --x X --controls c1,c2 \
  --fe firm,year --cluster firm --unit firm --time year \
  --expected-sign + --meaningful 0.05 --out logs/quick-test.md
```

- Write interactions as `--x treat:post`. Lower-order terms are added for you.
- Later attempts also need `--change` (`bug-fix`, `measurement`, `sample`,
  `specification`, `mechanism`) and `--reason`.
- Pass `--holdout "year >= 2020"` on every attempt if a holdout was set.
- If the design needs another estimator (IV, RDD, staggered DID, portfolio
  sorts), write it in `code/` and add the row to `logs/spec-log.md` by hand,
  using the same columns. An unlogged attempt is a violation of this workflow.

`--reason` must be an argument that would hold whatever the estimate turned out
to be. "To get significance" is not a reason: ask the user for a real one.

### 5. Read the verdict

| Verdict | Meaning | Next |
|---|---|---|
| `SIGNAL` | Significant, sign as expected or none given | Still check data and influence with `/diagnose`, then `/lock-spec` |
| `OPPOSITE_SIGN` | Significant with the wrong sign | `/diagnose`, starting with coding |
| `INCONCLUSIVE` | The data cannot tell | `/diagnose` |
| `PRECISE_NULL` | Meaningful effects are ruled out | Rethink the mechanism, or consider the null as the finding |
| `NOT_IDENTIFIED` | No variation in X is left | Change the design or the fixed effects, with a reason |
| `SUSPECT_DATA` | Y and X look mechanically linked | Check variable construction |
| `CANNOT_RUN` | The regression failed | Fix the inputs |

A weak result here is a reason to look closer, not to drop the idea. A strong
result here is not evidence of causality.

### 6. Report

Give the coefficient in economic units, the verdict, the number of attempts so
far, and one recommended next step.
