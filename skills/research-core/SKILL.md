---
name: research-core
description: >
  Default workflow for economics and finance paper projects. Covers idea formation, literature check,
  exploring and diagnosing empirical results, locking the main specification, drafting with four independent
  Claude reviewers, tracking issues to verified closure, and final checks.
---

# Research Core

Default skill for the paper loop.

## Context Discipline

- Read `paper-spec.md` first.
- Read `PROJECT_PLAN.md` second if it exists.
- Read only the exact code, output, or manuscript section tied to the current task.
- Do not load the full `references/` folder, all past reviews, or every file in `output/`.

## Default Workflow

1. `/init-paper` creates the workspace.
2. `/idea-formation` turns a topic into a question. An independent `idea-critic` agent tests each candidate.
3. `/novelty-check` compares it with the closest literature.
4. Empirical papers explore first:
   - `/quick-test` runs one simple regression and logs the attempt
   - `/diagnose` finds out why a result is weak, null, or wrong-signed
   - repeat with justified changes, then `/lock-spec` freezes the main specification
5. `/data-pipeline` builds the final data and tables.
6. `/write-round` drafts or revises, then reviews. `/full-loop` repeats it.
7. `/final-check` checks numbers, consistency, citations, and claim strength.

`/review-status` shows where the project stands. `/referee-report` is for reviewing someone else's paper.
Theory papers skip step 4 and usually step 5.

## Exploration And Confirmation

Trying several versions is normal in empirical work. Two rules keep it honest:

- Every attempt is logged in `logs/spec-log.md`, with a reason that would hold whatever the estimate was.
- Once locked, the main specification changes only through a recorded deviation, and the paper discloses
  that it was chosen after exploration.

Significance is never a reason for a change, nor a condition for locking.

## Quality Gates

- **Idea critique**: `references/idea-critique-rubric.md`, applied by `idea-critic`.
- **Specification check**: `references/econometric-spec-checklist.md`, applied by `/data-pipeline` and again by
  Review C. The lead item is marginality: a product term needs its lower-order terms unless a fixed effect absorbs them.
- **Story approval**: the user approves `storyline.md` before prose is drafted.
- **Verified closure**: only `check-fixes` can confirm that an issue is resolved.

## Independent Review

Four Claude agents review each round in fresh contexts. They do not see each other, earlier reviews, scores, or
the plan.

- **A**: question, contribution, literature
- **B**: writing, and claims against evidence
- **C**: data, code, econometrics. Reruns the code
- **D**: model, derivations, design, mechanism. Re-derives key results

Each scores only its own dimensions. Scores are not averaged and do not decide when to stop. A paper is `READY`
when no Must Fix item is open, every fix is verified, and the main specification is locked if there is one.

The writer and the reviewers are the same model and can share blind spots. For a paper about to be submitted, a
human reader is still worth having.

## Main Artifacts

- `paper-spec.md`, `PROJECT_PLAN.md`, `storyline.md`
- `latex/main.tex` or `latex/mainCN.tex`
- `logs/`: `idea-critique.md`, `novelty-check.md`, `spec-log.md`, `diagnosis.md`, `spec-check.md`, `final-check.md`
- `reviews/`: `round-N-review-{a,b,c,d}.md`, `round-N-scorecard.md`, `issue-ledger.md`, `scoreboard.md`

## Data Registry

If `paper-spec.md` has an `Asset Root` field pointing to an external data folder:

- **Never scan the data folder directly.** Always read `{Asset Root}/data-registry.md` instead.
- If `data-registry.md` does not exist, scan the folder **once** and create it. Keep it under 4KB.
- The registry lists: dataset name, file pattern, key variables, time range, frequency, format.
- When planning, read the registry to discover available data, then note what is missing.
- When new computed variables are saved to the shared folder, append one line to the registry.
- Do not re-scan the folder in subsequent rounds; trust the registry.

## Output Discipline

- Keep planning in `PROJECT_PLAN.md`.
- Keep round history in `reviews/scoreboard.md` and issues in `reviews/issue-ledger.md`.
- Keep execution log short in `logs/worklog.md`.
