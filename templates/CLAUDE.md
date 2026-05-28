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
- `reviews/scoreboard.md` — round-by-round score log
- `reviews/round-N-scorecard.md` — latest synthesis and action list
- `logs/worklog.md` — short execution log

## Context Hygiene

- Run `/compact` when context usage reaches ~50%, especially during long `/write-round` or `/full-loop` sessions.
- After completing a write-round, review prompt artifacts (`.review-a-prompt.md`, `.review-b-prompt.md`) are deleted automatically. If they remain, delete them.
- When resuming after compact, re-read only: `paper-spec.md`, `PROJECT_PLAN.md`, latest scorecard.
- If switching tasks mid-session (e.g., from writing to data processing), use `/clear` to reset context.

## Workflow

1. Run `/init-paper`
2. Fill `paper-spec.md` directly or run `/idea-formation` — this includes a mandatory Codex expert critique that scores each candidate idea on first-order importance, mechanism plausibility, identification feasibility, publishability tier, and red flags. The full critique lands in `logs/idea-critique.md`.
3. Run `/novelty-check` if the contribution still needs validation
4. Run `/data-pipeline` to build or extend the data processing pipeline — every regression script must pass the specification sanity check (marginality, FE absorption, cluster level, staggered-DID estimator, etc.) recorded in `logs/spec-check.md`.
5. Run `/write-round` for 1-4 rounds until the manuscript is stable. Review C audits the same specification checklist adversarially as a second-line defense.
6. Run `/full-loop` to automate multiple rounds

## Standing Quality Gates

Two adversarial gates catch the failure modes this loop has hit before:

- **Idea critique gate** (built into `/idea-formation`): Codex scores
  each candidate idea against the finance rubric. A `Kill` or `Pivot`
  verdict surfaces to the user before any drafting starts.
- **Specification sanity gate** (built into `/data-pipeline` and Review
  C): every regression with an interaction term must include its
  lower-order terms unless they are absorbed by a named fixed effect.
  The canonical bug — a DID reporting only `Treat × Post` with neither
  main effects nor unit/time FE — is what these two layers exist to
  catch. Review C's output must explicitly answer the marginality check
  with a file:line citation; silence on it is treated as a finding.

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
│   ├── round-N-review-a.md
│   ├── round-N-review-b.md
│   ├── round-N-review-c.md
│   ├── round-N-review-d.md
│   └── round-N-scorecard.md
├── logs/
│   ├── worklog.md
│   ├── idea-note.md
│   ├── idea-critique.md
│   ├── novelty-check.md
│   └── spec-check.md
└── shared/
    └── handoff_schemas.md
```

## Writing Rules

- Results first, then introduction and abstract if the evidence is still moving.
- Every empirical paragraph: what is estimated, sign and significance, magnitude, interpretation.
- Keep literature review selective. Cite papers that define the gap, not every adjacent paper.
- Chinese writing: use `本文`, keep tone restrained, make contribution explicit.
- English writing: short declarative sentences, direct contribution framing.

## Multi-Agent Review System

Each round launches four independent review subagents in parallel: two generalists (A, B) and two role-specialists (C, D). The specialists are authoritative on their dimension and get 2x weight there.

### Review A: Research And Evidence — generalist (via `review-a` subagent)

Backend: Codex MCP. Focus: question, contribution, novelty, identification, evidence quality at a high level.

### Review B: Writing And Positioning — generalist (via `review-b` subagent)

Backend: Antigravity CLI `agy` (Gemini). Focus: structure, flow, motivation, contribution framing, interpretation.

### Review C: Econometrics And Code — specialist (via `review-c` subagent)

Backend: Codex MCP with workspace-write sandbox. Focus: sample construction, variable definitions, identification *execution*, standard errors, multiple-testing risk, reproducibility (does `code/` actually produce the numbers in the tables?). **Authoritative on the "Evidence and code" dimension** — its score there counts 2x.

### Review D: Theory And Derivation — specialist (via `review-d` subagent)

Backend: Codex MCP with workspace-write sandbox and `xhigh` reasoning. Focus: model setup, derivations (SDF, Euler, no-arbitrage, HJ bound, Bellman, FOC, comparative statics), theory-to-empirics mapping, literature embedding. Can run `sympy` symbolically when needed. **Authoritative on the "Design or model" dimension** — its score there counts 2x. For pure-empirical papers, scopes itself down to "implied mechanism vs empirical specification".

### Shared Score Dimensions (1-10)

1. Question and contribution
2. Literature and novelty
3. Design or model            *(D counts 2x in the average)*
4. Evidence and code          *(C counts 2x in the average)*
5. Writing and presentation

Consensus = mean of all four overall scores.
Specialist consensus = mean of C and D overall scores (tracked separately as a sanity check).

Decision rule:
- `>= 8.0` consensus and no must-fix from any reviewer: ready to submit
- `6.5 - 7.9`: revise with focused changes
- `< 6.5`: repair structure, evidence, or model
- Specialist consensus `< 6.0` (regardless of overall consensus): the empirical or theoretical core is broken — fix before polishing prose
- Stagnated for 2 rounds: stop and rewrite `PROJECT_PLAN.md`

## Commands

- `/init-paper` — create the lean project skeleton
- `/idea-formation` — generate or refine research questions and fill `paper-spec.md`
- `/novelty-check` — check overlap with nearby literature
- `/data-pipeline` — build or extend data processing pipeline
- `/write-round` — execute one draft or revision round plus four-reviewer multi-agent review
- `/full-loop` — run repeated write-review rounds until the draft is stable
- `/review-status` — show current score trajectory and blockers
- `/referee-report` — draft a structured referee report for a paper under review

## Skills

- `research-core` — default workflow skill
- `literature-novelty` — targeted literature search and novelty assessment (with domain-specific search templates)
- `academic-writing` — bilingual writing guide for economics and finance (with reference examples)
