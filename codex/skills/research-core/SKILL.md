---
name: research-core
description: >
  Codex-native umbrella workflow for economics and finance paper projects. Use when the user needs
  workspace setup, idea formation, novelty checks, data pipelines, drafting rounds, full-loop
  academic automation, review synthesis, referee reports, or round-by-round scoring.
---

# Research Core

Default umbrella skill for the Paper Loop plugin in Codex. Use it to route requests to the narrower Paper Loop skills.

## Routing Rules

- Use this skill when the request spans multiple phases of the paper workflow.
- Use this skill when the user asks to move, organize, or run the automated academic workflow in Codex.
- Route workspace initialization to `../init-paper/SKILL.md`.
- Route idea generation to `../idea-formation/SKILL.md`.
- Route literature search and overlap assessment to `../literature-novelty/SKILL.md` or `../novelty-check/SKILL.md`.
- Route empirical code and tables to `../data-pipeline/SKILL.md`.
- Route drafting or revision rounds to `../write-round/SKILL.md`.
- Route multi-round pushes to `../full-loop/SKILL.md`.
- Route trajectory summaries to `../review-status/SKILL.md`.
- Route external manuscript reviews to `../referee-report/SKILL.md`.
- Route manuscript prose work to `../academic-writing/SKILL.md`.
- Read `references/workflow-guide.md` for the Codex-native workflow steps.
- Read `references/review-rubrics.md` when producing Review A, Review B, or a scorecard.

## Context Discipline

- Read `paper-spec.md` first.
- Read `PROJECT_PLAN.md` second if it exists.
- Read only the exact code, output, or manuscript section tied to the current task.
- Do not load the full `references/` folder, all past reviews, or every file in `output/`.
- Do not depend on slash commands, Claude-only command metadata, or Claude-specific subagent declarations.

## Default Workflow

1. Initialize the workspace with `AGENTS.md`, `paper-spec.md`, `.gitignore`, and `shared/handoff_schemas.md`.
2. Turn a seed topic into a paper question, run the idea critique gate, and fill `paper-spec.md`.
3. Validate the contribution against nearby literature.
4. Build the data pipeline and key evidence, including the specification sanity gate for regression scripts.
5. Draft, review, and score in rounds. Repeat 1-4 rounds as needed.
6. Check review trajectory and blockers at any time.

## Quality Gates

Two gates are mandatory because they catch the recurring failure modes
this workflow is designed to prevent:

- **Idea critique gate**: during `idea-formation`, Codex scores each
  candidate against `references/idea-critique-rubric.md` before any
  recommendation. Output: `logs/idea-critique.md`. In Codex, this is a
  separate adversarial critique pass in the current thread; do not depend
  on Claude slash commands or spawn a recursive Codex process unless the
  user explicitly asks for an external pass.
- **Specification sanity gate**: during `data-pipeline`, every regression
  script must answer the econometric checklist in
  `references/econometric-spec-checklist.md` before the script is treated
  as complete. Output: `logs/spec-check.md`. The canonical bug is an
  interaction regression, especially DID, that omits lower-order terms
  without fixed-effect absorption.

## Codex Command Map

Codex does not use Claude-style slash commands. Treat these as natural-language workflows:

- `init-paper`: use `../init-paper/SKILL.md`.
- `idea-formation`: use `../idea-formation/SKILL.md`.
- `novelty-check`: use `../novelty-check/SKILL.md`.
- `data-pipeline`: use `../data-pipeline/SKILL.md`.
- `write-round`: use `../write-round/SKILL.md`.
- `full-loop`: use `../full-loop/SKILL.md`.
- `review-status`: use `../review-status/SKILL.md`.
- `referee-report`: use `../referee-report/SKILL.md`.

## Required Artifacts

- `paper-spec.md`
- `PROJECT_PLAN.md` (created automatically in the first write round)
- `latex/main.tex` or `latex/mainCN.tex`
- `logs/idea-critique.md` (produced by `idea-formation`)
- `logs/spec-check.md` (produced by `data-pipeline` when regression code is generated or modified)
- `reviews/round-N-review-a.md`
- `reviews/round-N-review-b.md`
- `reviews/round-N-scorecard.md`
- `reviews/scoreboard.md`

## Default Review Split

### Review A

Focus: research question, contribution, identification or model validity, code and evidence quality.

### Review B

Focus: structure, positioning, writing clarity, interpretation of evidence.

## Score Dimensions

Each review scores (1-10):

1. Question and contribution
2. Literature and novelty
3. Design or model
4. Evidence and code
5. Writing and presentation

Consensus score = average of reviewer overall scores, rounded to one decimal.

## Review Execution

- Review A should use the research-and-evidence rubric.
- Review B should use the writing-and-positioning rubric.
- Add Review C for empirical-code risk and Review D for theory/model risk when needed.
- If Antigravity CLI (`agy`) is available, it is a good default for Review B (Gemini model under the hood).
- If Antigravity CLI (`agy`) is unavailable, run a second Codex pass with the Review B rubric and mark it as a fallback in the scorecard.
- Do not spawn subagents unless the user explicitly asks for parallel agent work. Otherwise produce separated review passes in the current Codex thread.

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
- Keep round history in `reviews/scoreboard.md`.
- Keep execution log short in `logs/worklog.md`.
- Keep workspace instructions in `AGENTS.md`, not `CLAUDE.md`.
- Keep Claude-specific command metadata out of Codex artifacts.
