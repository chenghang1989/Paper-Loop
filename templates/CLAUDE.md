# Academic Research Loop

## Purpose

This workspace is for economics and finance research projects. The goal is to turn a paper idea into a defensible draft while keeping context usage low.

## Core Principles

- Read the fewest files that can unblock the current step.
- Keep one source of truth per stage.
- Do not bulk-read `references/`, `output/`, or old review files.
- Summarize and move forward; avoid recursive meta-work.
- If the same unresolved issue appears twice without new evidence, stop and revise the plan instead of extending the loop.

<important if="drafting or revising manuscript or generating code">
- Never invent references, equations, results, or data availability.
- Never cite a paper without verifying it exists via web search or user-provided PDFs.
- Every empirical claim must trace to a specific table, figure, or code output.
- Do not fabricate regression coefficients, t-statistics, or sample sizes.
</important>

## Core Files

- `paper-spec.md` — fixed project brief
- `PROJECT_PLAN.md` — single working plan
- `latex/main.tex` or `latex/mainCN.tex` — manuscript
- `storyline.md` — one-page story, approved before drafting
- `logs/spec-log.md` — every attempt at the main empirical result
- `reviews/issue-ledger.md` — every review issue and whether it is verified as fixed
- `reviews/scoreboard.md` — one row per round
- `reviews/round-N-scorecard.md` — latest synthesis
- `logs/worklog.md` — short execution log

## Context Hygiene

- Run `/compact` when context usage reaches ~50%, especially during long `/write-round` or `/full-loop` sessions.
- When resuming after compact, re-read only: `paper-spec.md`, `PROJECT_PLAN.md`, `storyline.md`, the issue ledger, latest scorecard.
- If switching tasks mid-session (e.g., from writing to data processing), use `/clear` to reset context.

## Workflow

1. `/init-paper`
2. Fill `paper-spec.md` directly or run `/idea-formation`
3. `/novelty-check`
4. Empirical papers: `/quick-test`, then `/diagnose` as often as needed, then `/lock-spec`
5. `/data-pipeline` for the final data and tables
6. `/write-round`, or `/full-loop` for several rounds
7. `/final-check` before sharing or submitting

## Exploration Rules

- Trying several versions is expected. Log every attempt in `logs/spec-log.md`.
- Each change needs a reason that would hold whatever the estimate turned out to be. Significance is not one.
- After `/lock-spec`, change the main specification only through `Deviations` in `paper-spec.md`.
- The paper says that the specification was chosen after exploration.
- A regression with an interaction must include its lower-order terms unless a named fixed effect absorbs them.

## Read Order By Task

### Idea Formation

Read:
- `paper-spec.md`
- 3-5 directly relevant files in `references/` or a targeted web search result set

### Planning (built into Round 1 of `/write-round`)

Read:
- `paper-spec.md`
- `{Asset Root}/data-registry.md` if `Asset Root` is set (never scan the data folder directly)
- capped top-level listings of `data/`, `code/`, `output/`

### Data Processing

Read:
- `paper-spec.md` (Data And Sample, Key Variables sections)
- `PROJECT_PLAN.md` (Claim-To-Evidence Map)
- existing scripts in `code/`
- `{Asset Root}/data-registry.md` if available

### Drafting Or Revising

Read:
- `paper-spec.md`
- `PROJECT_PLAN.md`
- current manuscript
- only the code, tables, and figures being edited
- latest `reviews/round-N-scorecard.md` if a prior round exists

## Project Structure

```text
.
├── CLAUDE.md
├── paper-spec.md
├── PROJECT_PLAN.md
├── storyline.md
├── data/
├── code/
├── latex/
│   ├── main.tex
│   ├── mainCN.tex
│   └── sections/
├── output/
├── references/
├── reviews/
│   ├── scoreboard.md
│   ├── issue-ledger.md
│   ├── round-N-review-{a,b,c,d}.md
│   └── round-N-scorecard.md
├── logs/
│   ├── worklog.md
│   ├── idea-note.md
│   ├── idea-critique.md
│   ├── novelty-check.md
│   ├── spec-log.md
│   ├── diagnosis.md
│   ├── spec-check.md
│   └── final-check.md
└── shared/
    └── handoff_schemas.md
```

## Writing Rules

- Results first, then introduction and abstract if the evidence is still moving.
- Every empirical paragraph: what is estimated, sign and significance, magnitude, interpretation.
- Keep literature review selective. Cite papers that define the gap, not every adjacent paper.
- Chinese writing: use `本文`, keep tone restrained, make contribution explicit.
- English writing: short declarative sentences, direct contribution framing.

## Independent Review

Each round launches four Claude reviewers in fresh contexts. Do not pass them summaries, past scores, or known
problems, and never write a missing review yourself.

- `review-a`: question, contribution, literature
- `review-b`: writing, and claims against evidence
- `review-c`: data, code, econometrics; reruns the code
- `review-d`: model, derivations, design, mechanism; re-derives key results
- `check-fixes`: from round 2, verifies the fixes claimed in the ledger

`READY` means no open Must Fix item, every fix verified, and a locked main specification for empirical papers.
Scores show where the paper is weak. They are not averaged and do not decide when to stop. If the same Must Fix
item stays open for two rounds, revise `PROJECT_PLAN.md`.

## Commands

- `/init-paper` — create the lean project skeleton
- `/idea-formation` — generate or refine research questions and fill `paper-spec.md`
- `/novelty-check` — check overlap with nearby literature
- `/quick-test` — run one simple regression on the core relationship and log it
- `/diagnose` — find out why a result is weak, null, or wrong-signed
- `/lock-spec` — freeze the main specification after exploration
- `/data-pipeline` — build or extend data processing pipeline
- `/write-round` — execute one draft or revision round plus four independent reviews
- `/full-loop` — run repeated write-review rounds until the draft is stable
- `/final-check` — check numbers, consistency, citations, and claim strength
- `/review-status` — show current score trajectory and blockers
- `/referee-report` — draft a structured referee report for a paper under review

## Skills

- `research-core` — default workflow skill
- `literature-novelty` — targeted literature search and novelty assessment (with domain-specific search templates)
- `academic-writing` — bilingual writing guide for economics and finance (with reference examples)
