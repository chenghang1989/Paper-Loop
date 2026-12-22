---
name: lock-spec
description: End exploration by freezing the main specification in paper-spec.md, with the attempt history disclosed.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# Lock Specification

Move the project from exploration to confirmation. After this step the main
table is fixed, whatever later checks show.

## Workflow

### 1. Check that it is ready

Read `paper-spec.md`, `logs/spec-log.md`, and `logs/diagnosis.md`. Report any of
these and resolve them before locking:

- no logged attempts, or an open problem in diagnosis stages 1-4
- a change whose reason depends on the estimate
- a result that appears in only one of several equally defensible versions
- a failed item in `${CLAUDE_PLUGIN_ROOT}/skills/research-core/references/econometric-spec-checklist.md`

A null result can be locked. Significance is not a condition.

### 2. Fill in the main specification

Complete the `Main Specification` section of `paper-spec.md`: sample, Y, X, all
controls, fixed effects, clustering, estimator, expected sign, required
robustness checks, and planned heterogeneity. Fix the robustness list now,
including the versions most likely to weaken the result.

### 3. Get the user's approval

Show the completed section with the number of attempts and regressions run.
Lock only after the user approves. Then set `Status: locked` with the date.

### 4. Use the holdout, if there is one

After approval, run `spec_probe.py` once with the latest specification, the
same `--holdout`, and `--confirm`. The script allows this once. Report the
outcome even if it fails, and do not adjust the specification in response.

### 5. Disclose

Add to `paper-spec.md`, for use in the paper, one or two sentences saying that
the specification was chosen after exploration, how many versions were tried,
and what changed. Do not describe it as preregistered.

### 6. Handoff

Next step: `/data-pipeline` for the final tables, then `/write-round`.

A later change needs a row in `Deviations` with the reason, and the locked
version stays in the paper or its appendix.
