---
name: full-loop
description: Run several write-review rounds in sequence until no verified blocker remains or progress stalls.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch, Agent
---

# Full Loop

Run `/write-round` repeatedly, following
`${CLAUDE_PLUGIN_ROOT}/commands/write-round.md` in full each time.

## Before starting

Read `paper-spec.md`, and `PROJECT_PLAN.md`, `reviews/scoreboard.md`, and
`reviews/issue-ledger.md` if they exist. For an empirical paper, the main
specification should be locked. If it is not, recommend `/quick-test`,
`/diagnose`, and `/lock-spec` before looping.

## Between rounds

Confirm that the scorecard, scoreboard row, and ledger were saved. Start the next
round from those files, `paper-spec.md`, `PROJECT_PLAN.md`, and `storyline.md`.
Do not reread old reviews or older scorecards.

## When to stop

Run at most 4 rounds. Stop earlier when:

- **READY**: the latest round meets every condition in `/write-round` Step 7
- **STALLED**: the same Must Fix item is open for two rounds, or the number of
  open Must Fix items has not fallen for two rounds. Revise `PROJECT_PLAN.md`
- **NEEDS_USER**: the story needs approval, the headline claim would change, the
  locked specification would change, or an open item is a matter of judgment

Never stop, or continue, because of a score.

## Report

```text
Full loop: READY | REVISE | STALLED | NEEDS_USER
Rounds completed: N
Open Must Fix by round: R1 x -> R2 y -> ...
Weakest dimension now:
Claims softened or dropped:
Remaining blockers, by reviewer:
Decisions for you:
```

List every softened or dropped claim. Several rounds of small retreats can empty
a paper of its point without any single edit looking wrong.
