---
name: diagnose
description: Find out why an empirical result is weak, null, wrong-signed, or implausible, and recommend the next justified change.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch
---

# Diagnose

Explain why the current result looks the way it does, then recommend what to
try next. The goal is to find the problem, not to find a significant column.

## Inputs

- `paper-spec.md`, especially `Main Specification` and the mechanism
- `logs/spec-log.md` and the latest `logs/quick-test.md`
- the scripts that build Y, X, and the sample
- the user's own suspicion, if they have one

## Workflow

### 1. Run the diagnostics

Reuse the latest specification from the log and add `--diagnose`:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/research-core/scripts/spec_probe.py" \
  ...same arguments as the latest attempt... \
  --diagnose --alt-x X_alt --alt-y Y_alt --split soe,size \
  --change specification --reason "diagnosis of attempt N" \
  --out logs/diagnosis-data.md
```

Pass `--split` only for variables where the mechanism predicts a difference,
and write the predicted direction down before running. If the main estimator is
not OLS, reproduce the relevant checks in `code/`.

### 2. Work through the causes in order

Do not move to a later stage while an earlier one has an unresolved problem: a
merge error can look exactly like a missing mechanism.

| Stage | Question | What to inspect |
|---|---|---|
| 1. Data and code | Is something simply wrong? | Read the construction scripts. Merge losses, duplicate keys, shifted lags, units, impossible values, sentinel codes such as -99, sample attrition at each step |
| 2. Measurement | Do X and Y measure the concepts? | Distributions, missing values, correlation with alternative measures. Replicate one well-known result from the literature with the same data |
| 3. Variation | Is there anything left to identify from? | Share of X variance left after each fixed effect, units whose X ever changes, bad controls |
| 4. Precision | No effect, or no power? | Interval against the smallest meaningful effect, detectable effect, number of clusters |
| 5. Specification | Right shape and timing? | Curvature in the bins, influence of single periods, lag structure, pre-trends, which control moves the coefficient |
| 6. Mechanism | Is the prediction itself right? | Predicted splits, channels with opposite signs, who should not respond |

For stage 2, name the paper whose result you replicate and verify that it exists.

### 3. Separate evidence from guesses

For each candidate cause record the evidence, a test that would tell it apart
from the others, and a confidence level. If nothing is wrong with stages 1-4
and the interval rules out meaningful effects, say plainly that the hypothesis
is probably false in this setting.

### 4. Decide what may change

| Change | Allowed when |
|---|---|
| `bug-fix` | There is an identifiable error. Fix it whichever way the result moves |
| `measurement` | The new measure is closer to the concept, argued without reference to the estimate |
| `sample` | The mechanism or the data coverage requires it |
| `specification` | The design or the theory requires it |
| `mechanism` | The story changed. The new prediction needs its own test, ideally on data not used to form it |

Never recommend a change because a row in the diagnostic table is significant.
Never drop observations, controls, or years for that reason.

### 5. Write `logs/diagnosis.md`

```markdown
# Diagnosis of attempt N

## Result being explained
## Most likely causes
| Rank | Cause | Stage | Evidence | Confidence |
## Ruled out
## Next attempt
- Change:
- Type:
- Reason that holds whatever the estimate is:
- What result would count against the hypothesis:
## Verdict
```

List two or three causes at most. `Verdict` is one of `FIX_DATA`,
`IMPROVE_MEASURE`, `CHANGE_DESIGN`, `REVISE_MECHANISM`, `NULL_IS_THE_FINDING`,
`READY_TO_LOCK`, or `STOP`.

### 6. Hand the decision to the user

Show the causes, the recommended next attempt, and the running count of
attempts and regressions. Apply a clear bug fix directly and rerun. For any
other change, let the user choose before you run `/quick-test` again.

Recommend `STOP` or a new mechanism when stages 1-4 are clean and three
successive justified changes have not altered the picture.
