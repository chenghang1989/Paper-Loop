---
name: review-status
description: Show the current review trajectory, latest blockers, and next action from the scorecard files.
model: haiku
context: fork
allowed-tools: Read, Glob, Grep
---

# Review Status

## Read

- `reviews/scoreboard.md`
- latest `reviews/round-N-scorecard.md`

Do not read older scorecards unless the latest one is missing or unusable.

## Report

Show:

- completed rounds
- per-reviewer scores by round: Review A (Codex generalist), Review B (Gemini generalist), Review C (Codex econometrics specialist), Review D (Codex theory specialist)
- consensus and specialist-consensus (mean of C and D) by round
- which reviews used fallback (Claude self-review) if any
- score trend, separating overall consensus trend from specialist consensus trend
- current must-fix priorities, grouped by source (generalist vs econometrics vs theory)
- deferred items
- next step

If no rounds exist yet, say so and recommend `/write-round`.
