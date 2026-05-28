---
name: write-round
description: >
  Run one Codex-native drafting or revision round for an economics or finance paper: plan, revise,
  create independent review passes, synthesize a scorecard, and update reviews/scoreboard.md.
---

# Write Round

Run one complete round: read the brief, plan or revise, review independently, synthesize, and log the next action.

## Determine The Round

1. Read `reviews/scoreboard.md`.
2. If it has no completed row, this is Round 1.
3. Otherwise increment from the latest round.

## Read Only What Matters

Always read:

- `paper-spec.md`
- `PROJECT_PLAN.md` if it exists

For Round 2+ also read:

- latest `reviews/round-N-scorecard.md`
- only manuscript sections, code, and outputs tied to unresolved priorities

## Round 1 Planning

If `PROJECT_PLAN.md` does not exist, create it:

```markdown
# Project Plan: {title}

## Thesis Snapshot
## Literature And Positioning
## Claim-To-Evidence Map
| Claim | Evidence Needed | Output File | Code / Data Source | Success Criterion |
## Writing Outline
## Round Goal
## Data Inventory
## Risk Register
```

If `Asset Root` is set, read `{Asset Root}/data-registry.md`; if missing and necessary, scan once and create it.

## Draft Or Revise

- Round 1: build the minimum draft, code, and evidence needed for the core claim.
- Round 2+: address unresolved must-fix items first, then should-fix items.
- If the same blocker appears in two consecutive scorecards, update `PROJECT_PLAN.md` before adding more text.
- Route prose work to `../academic-writing/SKILL.md`.
- Route empirical code work to `../data-pipeline/SKILL.md`.

## Review Passes

Create separate review files:

- `reviews/round-N-review-a.md`: research rigor, contribution, identification or model, evidence, code.
- `reviews/round-N-review-b.md`: structure, positioning, writing clarity, interpretation.

Use `../research-core/references/review-rubrics.md` for the required format.

If the paper has substantial empirical-code risk, add:

- `reviews/round-N-review-c.md`: econometrics, data, code, inference, look-ahead checks.

If the paper has a model, derivation, or theory-to-empirics mapping risk, add:

- `reviews/round-N-review-d.md`: theory, derivation, assumptions, empirical mapping.

Do not spawn subagents unless the user explicitly asks for parallel agent work. Without that explicit request, keep the review passes distinct inside the current Codex thread.

## Synthesize

Create `reviews/round-N-scorecard.md`:

```markdown
# Round N Scorecard

## Reviewer Info
## Reviewer Scores
## Dimension Averages
## Specialist Findings
## Top Priorities
## Deferred Items
## Next Step
```

`Next Step` must be `REVISE` or `READY`.

Append one row to `reviews/scoreboard.md`.

Default scoreboard:

```markdown
| Round | Review A | Review B | Consensus | Delta | Decision |
|-------|----------|----------|-----------|-------|----------|
```

If C or D exists, use:

```markdown
| Round | A | B | C | D | Consensus | Specialist | Delta | Decision |
|-------|---|---|---|---|-----------|------------|-------|----------|
```

Append `logs/worklog.md` with round number, changed files, strongest improvement, and main remaining blocker.
