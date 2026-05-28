---
name: research-core
description: >
  Default workflow for economics and finance paper projects. Covers idea formation, literature check,
  drafting with four-reviewer multi-agent review (two generalists + econometrics specialist + theory specialist),
  and round-by-round scoring.
---

# Research Core

Default skill for the paper loop.

## Context Discipline

- Read `paper-spec.md` first.
- Read `PROJECT_PLAN.md` second if it exists.
- Read only the exact code, output, or manuscript section tied to the current task.
- Do not load the full `references/` folder, all past reviews, or every file in `output/`.

## Default Workflow

1. `/init-paper` — create the workspace.
2. `/idea-formation` — turn a seed topic into a paper question and fill `paper-spec.md`. Includes a mandatory Codex expert critique step that scores each candidate against the finance rubric in `references/idea-critique-rubric.md`.
3. `/novelty-check` — validate the contribution against nearby literature.
4. `/data-pipeline` — build or extend data and regression code. Every regression script must pass the specification sanity check in `references/econometric-spec-checklist.md` (marginality, FE absorption, cluster level, staggered DID estimator, etc.).
5. `/write-round` — draft, review, score. Repeat 1-4 rounds.
6. `/review-status` — check score trajectory and blockers at any time.

## Quality Gates

The loop has two adversarial gates that exist specifically to catch
recurring failure modes the team has hit in past projects:

- **Idea critique gate** (Step 2): Codex-as-critic scores each candidate
  on first-order importance, mechanism plausibility, identification
  feasibility, publishability tier, and red flags. Lives in
  `references/idea-critique-rubric.md`. Output: `logs/idea-critique.md`.
- **Specification sanity gate** (Steps 4 and 5): the data-pipeline
  command and Review C both walk through
  `references/econometric-spec-checklist.md`. The marginality rule —
  "if a regression contains `x1*x2`, it must also contain `x1` and `x2`
  unless they are absorbed by a fixed effect" — is the canonical bug;
  Review C's output must contain a `Specification marginality findings`
  subsection that names file:line.

## Required Artifacts

- `paper-spec.md`
- `PROJECT_PLAN.md` (created automatically in the first write round)
- `latex/main.tex` or `latex/mainCN.tex`
- `logs/idea-critique.md` (Codex's adversarial scoring of candidate ideas; produced by `/idea-formation`)
- `logs/spec-check.md` (per-regression specification audit log; produced by `/data-pipeline`)
- `reviews/round-N-review-a.md`
- `reviews/round-N-review-b.md`
- `reviews/round-N-review-c.md`
- `reviews/round-N-review-d.md`
- `reviews/round-N-scorecard.md`
- `reviews/scoreboard.md`

## References

The `references/` folder in this skill holds the standing rubrics that
the workflow leans on:

- `idea-critique-rubric.md` — the finance rubric Codex uses to score each
  candidate idea in `/idea-formation`. Anchored 1-10 scales for
  first-order importance, mechanism plausibility, identification
  feasibility; tiered publishability; required red flags.
- `econometric-spec-checklist.md` — the specification audit used by
  `/data-pipeline` (before saving any regression script) and by Review C
  (when auditing the manuscript). Lead item is the marginality
  principle; also covers FE absorption, staggered DID estimators,
  cluster level, IV first-stage, multiple testing, reproducibility.

## Multi-Review Architecture

Each `/write-round` launches four independent reviewer subagents in parallel. Two are generalists, two are role-specialists. The specialist's score on their authority dimension counts double in the scorecard's dimension averages.

### Review A — generalist, research rigor

Backend: Codex MCP (defaults to user's `~/.codex/config.toml` model and reasoning effort).
Focus: research question, contribution, identification or model validity at a high level, overall evidence quality.

### Review B — generalist, writing and positioning

Backend: Antigravity CLI `agy` (Gemini, defaults to user's agy config).
Focus: structure, motivation, narrative coherence, abstract/intro/conclusion quality.

### Review C — specialist, econometrics and code execution

Backend: Codex MCP with workspace-write sandbox (can open `code/`, `output/`, and re-run scripts).
Focus: sample construction, variable definitions, identification *execution*, standard errors, multiple testing, reproducibility (code → table).
Authority: **Evidence and code** dimension (counts 2x).

### Review D — specialist, theory and derivation

Backend: Codex MCP with workspace-write sandbox + high reasoning effort (`xhigh`) (can run sympy to verify algebra).
Focus: model setup, derivations (SDF, Euler, no-arbitrage, HJ bound, Bellman, FOC, comparative statics), theory-to-empirics mapping, literature embedding.
Authority: **Design or model** dimension (counts 2x).

For pure-empirical papers without a model section, Review D scopes itself down to "implied mechanism vs empirical specification" — it still runs, just produces a shorter report.

## Score Dimensions

Each review scores (1-10):

1. Question and contribution
2. Literature and novelty
3. Design or model
4. Evidence and code
5. Writing and presentation

Consensus score = arithmetic mean of the four reviewer overall scores, rounded to one decimal.
Specialist consensus = mean of Review C and Review D overall scores (a sub-metric tracked separately on the scoreboard).
Dimension averages are *specialty-weighted*: a specialist's score on their authority dimension is counted twice (so `Design or model` = (A + B + C + 2D) / 5 and `Evidence and code` = (A + B + 2C + D) / 5).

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
