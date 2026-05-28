---
name: full-loop
description: Run several write-review rounds in sequence until the draft is stable.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch, Agent, mcp
---

# Full Loop

Orchestrator for multi-round writing. Use when the user wants a sustained push.

## Pre-check

Read:

- `paper-spec.md`
- `PROJECT_PLAN.md` if it exists
- `reviews/scoreboard.md` if it exists

## Context Discipline

Each `/write-round` now consumes substantially more context than the legacy 2-reviewer flow: it reads the manuscript, code, and **four** reviews (A, B, C, D) before synthesizing the scorecard. Each reviewer subagent runs in its own context window, so the orchestrator only ever holds the four review *outputs* — not the four reviewers' working contexts. Still, treat context budget carefully:

1. **After each round completes and the scorecard is saved:**
   - Verify the scorecard was written correctly to `reviews/round-N-scorecard.md`
   - Verify the scoreboard row was appended to `reviews/scoreboard.md`
   - Run `/compact` to reclaim context space

2. **At the start of the next round, re-read only:**
   - `paper-spec.md`
   - `PROJECT_PLAN.md`
   - latest `reviews/round-N-scorecard.md`
   - Do NOT re-read older scorecards, old reviews, or the full worklog

3. **If context usage exceeds ~60% mid-round:**
   - Finish the current step (do not leave artifacts half-written)
   - Compact before proceeding to the review step

4. **Stop early on specialist convergence:** if the last two rounds both show `Specialist consensus >= 8.0` *and* zero must-fixes from C/D, the empirical and theoretical cores are stable. Further rounds tend to drift into prose polishing — switch to manual editing.

## Execution

Run up to 4 rounds of `/write-round`.

Stop early if:

- consensus score >= 8.0 and no unresolved must-fix items
- the latest scorecard says `READY`
- consensus score has stagnated for 2 rounds (delta <= 0.2 for 2 consecutive rounds — stop and revise `PROJECT_PLAN.md` instead of looping)

## Output

Leave round artifacts in `reviews/` and print a short summary:

```
Full loop complete.
Rounds completed: N
Score progression (consensus): [R1: X.X] -> [R2: X.X] -> ...
Specialist progression (mean of C, D): [R1: X.X] -> [R2: X.X] -> ...
Status: READY | REVISE | STAGNATED
Remaining blockers (split by reviewer type):
  - Generalist (A, B):
  - Econometrics (C):
  - Theory (D):
```
