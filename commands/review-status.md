---
name: review-status
description: Show exploration status, the review trajectory, open blockers, and the next action.
model: haiku
context: fork
allowed-tools: Read, Glob, Grep
---

# Review Status

## Read

- `Main Specification` in `paper-spec.md`
- `logs/spec-log.md` and the `Verdict` in `logs/diagnosis.md`, if they exist
- `reviews/scoreboard.md`, `reviews/issue-ledger.md`, and the latest scorecard

Do not open older scorecards or the individual reviews.

## Report

- **Specification**: exploring or locked, number of attempts and regressions,
  latest verdict
- **Rounds**: the scoreboard rows. If older rows use another format, show them
  separately and do not compare their scores with the new ones
- **Open Must Fix**, by reviewer, with the round each was first raised
- **Waiting for verification**: items marked `DONE` or `REJECTED`
- **Claims softened or dropped** so far
- **Missing reviews**, if any
- **Next step**: one command

If there are no rounds yet, recommend `/quick-test` for an empirical paper whose
specification is not locked, and `/write-round` otherwise.
