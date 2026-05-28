---
name: full-loop
description: >
  Run multiple Paper Loop write rounds in Codex with early stopping, compact context discipline,
  score progression tracking, and remaining blocker synthesis.
---

# Full Loop

Use when the user wants a sustained push across several write-review rounds.

## Pre-Check

Read:

- `paper-spec.md`
- `PROJECT_PLAN.md` if it exists
- `reviews/scoreboard.md` if it exists

## Execution

Run up to 4 write rounds using `../write-round/SKILL.md`.

Stop early if:

- consensus score is at least 8.0 and there are no unresolved must-fix items
- latest scorecard says `READY`
- consensus stagnates for 2 rounds, defined as absolute delta <= 0.2 for two consecutive rounds

If the loop stagnates, revise `PROJECT_PLAN.md` before adding more text or robustness tables.

## Context Discipline

- After each round, verify that the scorecard and scoreboard were updated.
- At the next round, read only `paper-spec.md`, `PROJECT_PLAN.md`, and the latest scorecard.
- Do not bulk-read older scorecards, old reviews, full logs, or all outputs.

## Output

End with:

```text
Full loop complete.
Rounds completed:
Score progression:
Status: READY | REVISE | STAGNATED
Remaining blockers:
```
