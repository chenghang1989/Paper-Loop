---
name: data-pipeline
description: Build or extend data processing pipeline for empirical analysis.
model: sonnet
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# Data Pipeline

Build, extend, or debug the data processing pipeline for the current paper project.

## Inputs

- `paper-spec.md` (for variable definitions, data sources, and sample scope)
- `PROJECT_PLAN.md` (for the Claim-To-Evidence Map, if it exists)
- `logs/spec-log.md` and `logs/diagnosis.md`, if they exist
- User instructions on what to build or fix

For a new empirical idea, run `/quick-test` first. Build the full pipeline once
the core relationship has been examined.

## Workflow

### 1. Understand the data needs

Read `paper-spec.md` sections:
- **Data And Sample** — what datasets are available and their status
- **Key Variables Or Objects** — what needs to be constructed
- **Identification Or Derivation Strategy** — what the analysis requires

If `PROJECT_PLAN.md` exists, read the **Claim-To-Evidence Map** to identify which variables and outputs are needed.

If `Main Specification` in `paper-spec.md` is `locked`, the main table must follow it exactly, and
every required robustness check must be produced and saved, including those that weaken the result.
Record any forced change under `Deviations` and tell the user. If it is still `exploring`, append
every main-hypothesis regression to `logs/spec-log.md` and label outputs as preliminary.

### 2. Survey existing code

- Read files in `code/` to understand what processing already exists.
- Check `output/` for already-generated intermediate data.
- If `Asset Root` is set in `paper-spec.md`, read `{Asset Root}/data-registry.md` for available raw data.

### 3. Build or extend the pipeline

Generate processing scripts following these conventions:

**Naming:** `code/01_clean.py`, `code/02_merge.py`, `code/03_variables.py`, `code/04_sample.py`, etc. Use numbered prefixes to indicate execution order.

**Standard operations:**

| Step | Typical Code |
|------|-------------|
| Load raw data | Read from `data/` or `Asset Root`, handle encoding (GBK for Chinese sources) |
| Clean | Drop duplicates, handle missing values, filter sample period |
| Winsorize | 1st/99th percentile by default (adjustable per variable) |
| Merge | Left-join on firm-date identifiers, report merge diagnostics |
| Variable construction | Follow definitions in Key Variables table exactly |
| Panel construction | Firm-month, firm-quarter, or firm-year as specified |
| Save | Write to `output/` with descriptive names, e.g. `panel_firm_quarter.csv` |

**Code quality rules:**
- Print shape and column info after each major step
- Log merge match rates (how many matched, unmatched left, unmatched right)
- Assert no duplicate keys after merge
- Comment non-obvious variable constructions with the economic definition

### 4. Specification sanity check (regression scripts)

This step is mandatory for any script that fits a regression, including DID,
event study, IV, RDD, matched panel, or factor model. Skipping it is a
confirmed bug. Read `${CLAUDE_PLUGIN_ROOT}/skills/research-core/references/econometric-spec-checklist.md`
first.

**Marginality rule (most common bug)**: if the regression contains an
interaction term `x1*x2` (e.g. `Treat*Post` in a DID), the lower-order
terms `x1` and `x2` must be in the spec **unless** absorbed by a fixed
effect that exactly subsumes them. Common failure mode the loop has hit
before: reporting only the `Treat × Post` coefficient with neither the
main effects nor matching unit/time FE — the coefficient then mixes the
DID effect with level differences between groups and between periods.

For every regression script generated or modified:

1. At the top of the regression block, write a comment that lists:
   - the full equation (LHS, RHS, FE, cluster)
   - the interaction term(s) if any
   - which lower-order terms are explicit, which are absorbed by which FE
   - the cluster level and why it matches the treatment-assignment level
2. Walk through items 1-10 of the checklist. Confirm each in code or
   document why it does not apply.
3. Append one block per regression script to `logs/spec-check.md` using
   the template defined at the bottom of the checklist. If `logs/spec-check.md`
   does not exist yet, create it with a level-1 header `# Specification Checks`.
4. If a checklist item flags a likely bug (marginality violation, wrong
   cluster level, look-ahead bias, missing pre-trend, naive TWFE on
   staggered treatment), **stop and surface it to the user** before
   continuing. Do not silently "fix" by adding a robustness column.

This is the data-pipeline-side defense. Review C runs the same checklist
adversarially on the finished manuscript; the two layers exist so a single
miss does not propagate.

### 5. Generate descriptive statistics

If the user asks, or if this is a new pipeline:

- Summary statistics table (N, mean, sd, p25, median, p75) for key variables
- Correlation matrix for main variables
- Save as `output/summary_stats.tex` and `output/correlation.tex`

### 6. Update data registry

If new computed variables are saved to the shared data folder (`Asset Root`), append entries to `{Asset Root}/data-registry.md`.

### 7. Handoff

Print:
```text
Data pipeline updated.
Scripts: [list of created/modified files]
Outputs: [list of generated files]
Spec checks: [N regression script(s) audited; M open concern(s)]
Next step: run /write-round to incorporate the evidence.
```

If any spec check left an open concern (marginality, cluster level,
staggered DID estimator, pre-trend, etc.), list it explicitly under
`Spec checks` so it does not get lost between sessions.
