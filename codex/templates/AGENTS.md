# Academic Research Loop

## Purpose

This workspace is for economics and finance research projects. The goal is to turn a paper idea into a defensible draft while keeping context usage low.

## Core Principles

- Read the fewest files that can unblock the current step.
- Keep one source of truth per stage.
- Do not bulk-read `references/`, `output/`, or old review files.
- Summarize and move forward instead of recursively discussing process.
- If the same unresolved issue appears twice without new evidence, stop and revise the plan before adding more text.

## Integrity Rules

- Never invent references, equations, results, or data availability.
- Never cite a paper without verifying it through web search, user-provided PDFs, or trusted bibliographic metadata.
- Every empirical claim must trace to a specific table, figure, regression output, or reproducible code artifact.
- Do not fabricate regression coefficients, t-statistics, or sample sizes.

## Core Files

- `paper-spec.md` — fixed project brief
- `PROJECT_PLAN.md` — single working plan
- `latex/main.tex` or `latex/mainCN.tex` — manuscript
- `reviews/scoreboard.md` — round-by-round score log
- `reviews/round-N-scorecard.md` — latest synthesis and action list
- `logs/worklog.md` — short execution log

## Codex Workflow

1. Initialize the paper workspace by creating the standard folders and copying the templates in this plugin.
2. Fill `paper-spec.md` directly or refine the research question with targeted idea formation. The idea-formation skill runs a mandatory adversarial critique against the finance rubric in `research-core/references/idea-critique-rubric.md` and writes the audit to `logs/idea-critique.md`.
3. Run a novelty check if the contribution still needs validation.
4. Build or extend the data processing pipeline before drafting evidence-heavy sections. Every regression script must pass the specification sanity check (marginality principle, FE absorption, cluster level, staggered-DID estimator, etc.) recorded in `logs/spec-check.md`.
5. Draft or revise in rounds.
6. Review the manuscript with the Paper Loop rubrics and update the scorecard. Review C audits the same specification checklist adversarially and must answer the marginality check with a file:line citation.

Use natural-language requests or the relevant skills to trigger these steps. Do not rely on slash commands.

## Standing Quality Gates

Two adversarial gates catch the failure modes this loop has hit before:

- **Idea critique gate**: when running idea formation, Codex must score
  each candidate against `research-core/references/idea-critique-rubric.md`
  (first-order importance, mechanism plausibility, identification
  feasibility, publishability tier, red flags). A `Kill` or `Pivot`
  verdict surfaces to the user before any drafting starts. In Codex,
  run this as a separate adversarial pass in the current thread; external
  `codex exec` is only needed when the user asks for a separate process.
- **Specification sanity gate**: every regression with an interaction
  term must include its lower-order terms unless absorbed by a named
  fixed effect. The canonical bug — a DID reporting only `Treat × Post`
  with neither main effects nor unit/time FE — is what this gate exists
  to catch. For regression scripts, answer checklist items 1-10 and write
  the audit to `logs/spec-check.md`. Reference:
  `research-core/references/econometric-spec-checklist.md`.

## Read Order By Task

### Idea Formation

Read:
- `paper-spec.md`
- 3-5 directly relevant files in `references/` or a targeted web search result set

### Planning

Read:
- `paper-spec.md`
- `{Asset Root}/data-registry.md` if `Asset Root` is set
- capped top-level listings of `data/`, `code/`, and `output/`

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
├── AGENTS.md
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
- Every empirical paragraph should cover the estimate, sign and significance, magnitude, and interpretation.
- Keep literature review selective. Cite papers that define the gap, not every adjacent paper.
- Chinese writing: use `本文`, keep tone restrained, make the contribution explicit.
- English writing: use short declarative sentences and direct contribution framing.

## Review System

Each round should produce independent review passes:

- Review A: research question, contribution, novelty, identification, evidence, and code.
- Review B: structure, flow, motivation, contribution framing, and interpretation.
- Review C: optional empirical-code specialist pass when data, timing, inference, or reproducibility risk is material.
- Review D: optional theory-mechanism specialist pass when model, derivation, or theory-to-empirics risk is material.

Shared score dimensions:

1. Question and contribution
2. Literature and novelty
3. Design or model
4. Evidence and code
5. Writing and presentation

Consensus is the average of the reviewer overall scores. Specialist consensus is the average of C and D when both exist.

Decision rule:

- `>= 8.0` and no must-fix items: ready to submit
- `6.5 - 7.9`: revise with focused changes
- `< 6.5`: repair structure, evidence, or model
- stagnated for 2 rounds: rewrite `PROJECT_PLAN.md` before continuing
