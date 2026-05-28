---
name: data-pipeline
description: >
  Build, extend, or debug reproducible empirical data pipelines for paper projects, including variable construction,
  merges, diagnostics, summary tables, and output artifacts tied to paper-spec.md.
---

# Data Pipeline

Use this when the paper needs cleaned data, merged panels, constructed variables, reproducible outputs, or empirical debugging.

## Inputs

Read in this order:

1. `paper-spec.md`
2. `PROJECT_PLAN.md` if it exists, especially the Claim-To-Evidence Map
3. Relevant existing scripts in `code/`
4. Relevant outputs in `output/`

If `paper-spec.md` has `Asset Root`, prefer `{Asset Root}/data-registry.md`. If it does not exist and the task cannot proceed without data inventory, scan once and create a compact registry under 4KB.

## Pipeline Rules

- Use numbered scripts such as `code/01_clean.py`, `code/02_merge.py`, `code/03_variables.py`, or the repo's existing convention.
- Follow variable definitions in `paper-spec.md` exactly.
- For asset-pricing and empirical finance code, check timing first: lag alignment, look-ahead bias, portfolio formation dates, and out-of-sample boundaries.
- Print shape and column diagnostics after major steps.
- Log merge match rates and unmatched observations.
- Assert no duplicate keys after merges.
- Comment only non-obvious constructions and tie the comment to the economic definition.
- Save generated artifacts in `output/` with descriptive names.

## Specification Sanity Check (regression scripts, mandatory)

For any script that fits a regression — DID, event study, IV, RDD, matched
panel, factor model — read `../research-core/references/econometric-spec-checklist.md`
first and walk through it before saving the file.

If the pipeline work only cleans, merges, or constructs variables and no
regression is generated or modified, state that the specification check
is not applicable in the handoff. Do not create a fake `logs/spec-check.md`
entry for non-regression work.

The single most common bug this loop has hit is **a DID specification that
reports the coefficient on `Treat × Post` without including `Treat`,
`Post`, or matching unit/time fixed effects that would absorb them**. That
is a violation of the marginality principle, not a stylistic choice, and
it biases the interaction coefficient by mixing in level differences
between groups and between periods.

For every regression block, at the top of the block write a comment
listing:

- the full equation (LHS, RHS, FE, cluster)
- the interaction term(s) if any
- which lower-order terms are explicit, which are absorbed by which FE
- the cluster level and why it matches the treatment-assignment level

Then append one block per regression script to `logs/spec-check.md` using
the template at the bottom of the checklist. Create the file with a
level-1 header `# Specification Checks` if it does not exist.

Walk through checklist items 1-10 explicitly. Each item must be either
confirmed in code/output or marked `n/a` with a short reason. An
unanswered item is an open concern, not a harmless omission.

If a checklist item flags a likely bug (marginality violation, wrong
cluster level, look-ahead bias, missing pre-trend, naive TWFE on
staggered treatment), stop and surface it to the user before continuing.
Do not silently "fix" the issue by adding another robustness column.

This is the data-pipeline-side defense. Review C repeats the same audit
adversarially on the finished manuscript and code, so `logs/spec-check.md`
must be precise enough for a later reviewer to verify or challenge it.

## Standard Outputs

When feasible for a new empirical pipeline, generate:

- summary statistics table
- correlation table
- table-ready files such as `output/summary_stats.tex` and `output/correlation.tex`

## Handoff

End with:

```text
Data pipeline updated.
Scripts:
Outputs:
Spec checks:
Next:
```

`Spec checks` lists each regression script audited and any open concerns
(marginality, cluster level, staggered DID estimator, pre-trend, etc.).
If none, write "N regression script(s) audited, no open concerns".
