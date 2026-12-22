# Lean Handoff Schemas

This repository uses a small set of handoff artifacts. Each artifact should stay compact and directly useful to the next step.

## Schema 1: `paper-spec.md`

Purpose: fixed project brief.

Required sections:

- `Working Title`
- `Research Question`
- `Main Claim Or Expected Finding`
- `Language`
- `Target Venue`
- `Paper Type`
- `Core Mechanism Or Model`
- `Data And Sample`
- `Key Variables Or Objects`
- `Identification Or Derivation Strategy`
- `Main Specification` (empirical papers; frozen by `/lock-spec`)
- `Closest Papers`
- `Novelty Hypothesis`

Rule:
- keep this file stable once drafting begins
- after `/lock-spec`, change the main specification only through `Deviations`

## Schema 2: `PROJECT_PLAN.md`

Purpose: single working plan that replaces separate empirical plan, paper outline, and pipeline state documents.

Required sections:

```text
# Project Plan: {title}

## Thesis Snapshot
## Literature And Positioning
## Claim-To-Evidence Map
## Competing Explanations
## Writing Outline
## Round Goal
## Data Inventory
## Risk Register
```

Minimum content for `Claim-To-Evidence Map`:

| Claim | Evidence Needed | Output File | Code / Data Source | Success Criterion |
|-------|-----------------|-------------|--------------------|-------------------|

## Schema 3: `reviews/round-N-review-{a,b,c,d}.md`

Purpose: four independent reviews by Claude agents in fresh contexts. Each agent
file in `agents/` holds its own full format.

| Review | Scope | Scores it gives |
|--------|-------|-----------------|
| A | Question, contribution, literature | Question and contribution; Literature and novelty |
| B | Writing, structure, claims against evidence | Writing and presentation |
| C | Data, code, econometrics | Evidence and code |
| D | Model, derivations, design, mechanism | Design or model |

Common sections: `Scores`, `What I Checked`, `Must Fix`, `Should Fix`,
`Optional`, `Verdict`. C adds `Code And Data Audit`. D adds
`Theory And Design Audit`.

Each Must Fix and Should Fix item has an ID (`A1`, `C3`), location, evidence,
why it matters, remedy, and status (`confirmed` or `suspected`).

## Schema 4: `reviews/issue-ledger.md`

Purpose: one row per issue, kept across all rounds. Never delete rows.

| ID | Severity | Issue | Location | Check | Decision | Status | Evidence |
|----|----------|-------|----------|-------|----------|--------|----------|

- `ID`: round plus reviewer item, such as `R1-C3`. Merged items list both IDs
- `Severity`: `MUST` or `SHOULD`
- `Check`: `CONFIRMED`, `REJECTED`, or `JUDGMENT`
- `Decision`: `FIX`, `NEW_ANALYSIS`, `SOFTEN`, `DROP`, or `-` if rejected or undecided
- `Status`: `OPEN` -> `DONE` (writer) -> `VERIFIED` (`check-fixes`). Rejected items
  are `REJECTED` until `check-fixes` confirms them, then `CLOSED`. `DEFERRED` is
  for `SHOULD` items only
- `Evidence`: where the change is, or what refutes the issue

## Schema 5: `reviews/round-N-scorecard.md`

```text
# Round N Scorecard

## Scores
- Question and contribution (A):
- Literature and novelty (A):
- Evidence and code (C):
- Design or model (D):
- Writing and presentation (B):

## Must Fix: open
## Verified as fixed this round
## Rejected, with evidence
## For the user to decide
## Missing reviews
## Decision
READY | REVISE, with the reason
```

Scores are not averaged and do not determine the decision.

## Schema 6: `{Asset Root}/data-registry.md`

Purpose: lightweight index of available datasets at the shared data folder. Generated once on first scan, reused in all subsequent rounds. Keep under 4KB.

Required sections:

```text
# Data Registry
Root: {path}
Updated: {date}

## Datasets
| Dataset | File Pattern | Key Variables | Time Range | Frequency | Format | Notes |
```

Rules:
- list dataset categories, not individual files
- when new computed variables are added, append one line
- do not embed file contents; record paths only

## Schema 7: `reviews/scoreboard.md`

| Round | Question | Literature | Design | Evidence | Writing | Open Must Fix | Decision |
|-------|----------|------------|--------|----------|---------|---------------|----------|

Rows in older formats stay as they are. Add the new header below them with
`<!-- format changed at round N -->`.

## Schema 8: `logs/spec-log.md`

Purpose: every attempt at the main empirical result, written by `spec_probe.py`
or added by hand when another estimator is used. Never edit or delete rows.

| # | Time | Phase | Change | Reason | Spec | Sample | Holdout | N | Coef | SE | p | Verdict | Regressions run |
|---|------|-------|--------|--------|------|--------|---------|---|------|----|---|---------|-----------------|

- `Phase`: `explore`, `diagnose`, or `confirm`
- `Change`: `baseline`, `bug-fix`, `measurement`, `sample`, `specification`, `mechanism`
- `Reason`: must hold whatever the estimate turned out to be

## Schema 9: `storyline.md`

One page: question, why it matters, answer, why a skeptic should believe it,
strongest competing explanation, what we learn, what is not claimed. The user
approves it before any prose is drafted.
