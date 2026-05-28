# Research Core Workflow Guide

Use this reference when the user wants help with the overall paper workflow rather than a narrow writing or literature task.

## 0. Claude Command To Codex Workflow Map

The original plugin used Claude-style slash commands. In Codex, preserve the workflow but trigger it through natural language and durable files:

| Old command | Codex skill | Durable output |
|-------------|-------------|----------------|
| `/init-paper` | `init-paper` | `AGENTS.md`, `paper-spec.md`, folders, trackers |
| `/idea-formation` | `idea-formation` | updated `paper-spec.md`, `logs/idea-note.md` |
| `/novelty-check` | `novelty-check` | `logs/novelty-check.md` |
| `/data-pipeline` | `data-pipeline` | scripts in `code/`, outputs in `output/`, registry updates |
| `/write-round` | `write-round` | `reviews/round-N-*`, `reviews/scoreboard.md` |
| `/full-loop` | `full-loop` | latest scorecard, scoreboard, worklog |
| `/review-status` | `review-status` | concise status report |
| `/referee-report` | `referee-report` | optional saved referee report |

Do not rely on slash commands, Claude command frontmatter, or Claude-only subagent declarations. Use the same artifacts as the interface between steps.

## 1. Initialize A Workspace

Create the smallest useful project skeleton:

```text
data/
code/
latex/
latex/sections/
output/
references/
reviews/
logs/
shared/
```

Copy these files into the workspace:

- `codex/templates/AGENTS.md` -> `AGENTS.md`
- `codex/templates/paper-spec.md` -> `paper-spec.md`
- `codex/templates/gitignore` -> `.gitignore`
- `codex/shared/handoff_schemas.md` -> `shared/handoff_schemas.md`

Initialize:

- `logs/worklog.md`
- `reviews/scoreboard.md`

Use minimal headers:

```markdown
# Worklog

```

```markdown
| Round | Review A | Review B | Consensus | Delta | Decision |
|-------|----------|----------|-----------|-------|----------|
```

Recommended next steps:

1. Fill in `paper-spec.md` or refine the question
2. Run a novelty check
3. Start the first draft or data pipeline task

## 2. Idea Formation

Use this when the user has a topic but not yet a defensible paper question.

Workflow:

1. Clarify the phenomenon, mechanism, setting, and likely venue.
2. Read at most 3-5 directly relevant papers or abstracts.
3. Produce 2-3 candidate ideas.
4. Run the mandatory idea critique gate against
   `idea-critique-rubric.md`.
5. Recommend one idea based on the critique scores, novelty, feasibility,
   identification or model strength, and writing potential.
6. Populate `paper-spec.md`, carrying must-resolve critique items into
   the Notes section.
7. Save `logs/idea-critique.md` and a short summary in
   `logs/idea-note.md`.

Route to `../../literature-novelty/SKILL.md` for the search phase.

Codex adaptation: the Claude command may call Codex externally for this
critique. In Codex, run it as a separate adversarial pass in the current
thread unless the user explicitly asks for an external `codex exec`
critic.

## 3. Novelty Check

Use this when the project brief exists but overlap risk is unclear.

Workflow:

1. Extract the question, mechanism, method, and market or setting.
2. Build 3-5 focused search queries.
3. Search only the relevant sources:
   - English finance and economics: Google Scholar, SSRN, NBER, RePEc
   - Chinese targets: add CNKI
4. Identify the closest papers.
5. Judge overlap on question, mechanism, method, and sample or setting.
6. Write `logs/novelty-check.md`.

Route to `../../literature-novelty/SKILL.md`.

## 4. Data Pipeline

Use this when the paper needs new variables, cleaned data, merged panels, or reproducible output tables.

Workflow:

1. Read `paper-spec.md` for data scope and variable definitions.
2. Read `PROJECT_PLAN.md` if it exists, especially the Claim-To-Evidence Map.
3. Read existing scripts in `code/`.
4. If `Asset Root` is set, prefer `{Asset Root}/data-registry.md` over scanning raw files.
5. Build or extend scripts with numbered names such as `01_clean.py`, `02_merge.py`, `03_variables.py`.
6. Log merge diagnostics, key dimensions, and output locations.
7. For every generated or modified regression script, run the
   specification sanity gate in `econometric-spec-checklist.md`, append
   the result to `logs/spec-check.md`, and stop on likely econometric
   bugs before treating the pipeline as complete.
8. Save generated artifacts in `output/`.

Code quality rules:

- Print shape and column information after each major step.
- Log merge match rates and unmatched observations.
- Assert that key identifiers are unique after merges.
- Comment only non-obvious variable constructions, and tie the comment to the economic definition.
- Use the exact variable definitions in `paper-spec.md`; if they are ambiguous, stop and clarify the definition before coding.

For a new empirical pipeline, also create summary statistics and correlations for key variables when feasible. Save table-ready files such as `output/summary_stats.tex` and `output/correlation.tex`.

Regression-script rule: answer checklist items 1-10 explicitly. If an
item is not applicable, mark `n/a` with a short reason. The most important
first check is marginality: interaction terms require lower-order terms
unless those terms are absorbed by named fixed effects.

## 5. Write Round

This is the main drafting and revision loop.

### Determine The Round

- Read `reviews/scoreboard.md`.
- If there is no completed row, treat this as Round 1.
- Otherwise increment from the latest round.

### Read Only The Required Inputs

Always read:

- `paper-spec.md`
- `PROJECT_PLAN.md` if it exists

For Round 2 and later also read:

- the latest scorecard
- only the manuscript sections, code files, and outputs tied to unresolved priorities

### Round 1 Planning

If `PROJECT_PLAN.md` does not exist:

1. If `Asset Root` is set, read `{Asset Root}/data-registry.md`.
2. If the registry does not exist yet, scan once and create it.
3. Create `PROJECT_PLAN.md` with:
   - Thesis Snapshot
   - Literature And Positioning
   - Claim-To-Evidence Map
   - Writing Outline
   - Round Goal
   - Risk Register

### Draft Or Revise

- Round 1: build the working draft and the minimum code and evidence needed to support the core claim.
- Round 2 and later: address unresolved must-fix items first, then should-fix items.
- If the same blocker appears in two consecutive scorecards, revise `PROJECT_PLAN.md` before adding more manuscript text.

### Review The Round

Produce independent review passes using the rubrics in `review-rubrics.md`:

- Review A: research rigor and evidence
- Review B: writing quality and positioning
- Review C: empirical code, data, timing, inference, and reproducibility when empirical-code risk is material
- Review D: theory, derivation, assumptions, and theory-to-empirics mapping when model risk is material

If Antigravity CLI (`agy`) is available, it is a good default for Review B (the underlying model is still Gemini). If it is unavailable, do a second Codex pass with the Review B rubric and mark it as a Codex fallback.

Do not spawn subagents unless the user explicitly asks for parallel agent work. Otherwise run separated passes in the current thread and keep reviewer labels, inputs, and rubrics visibly distinct.

### Synthesize

Create `reviews/round-N-scorecard.md` and then append one row to `reviews/scoreboard.md`.

Use this scorecard structure:

```markdown
# Round N Scorecard

## Reviewer Info
- Review A:
- Review B:
- Review C: optional
- Review D: optional
- Synthesized by: Codex

## Reviewer Scores
- Review A:
- Review B:
- Review C:
- Review D:
- Consensus:
- Specialist consensus:

## Dimension Averages
- Question and contribution:
- Literature and novelty:
- Design or model:
- Evidence and code:
- Writing and presentation:

## Top Priorities
## Deferred Items
## Next Step
```

`Next Step` must be `REVISE` or `READY`.

Also append a short note to `logs/worklog.md` with:

- round number
- files changed
- strongest improvement
- main remaining blocker

## 6. Full Loop

Use this when the user wants multiple rounds in one push.

Rules:

- Run up to 4 write rounds.
- Stop early if:
  - consensus score >= 8.0 and no unresolved must-fix items
  - the latest scorecard says `READY`
  - the consensus score stagnates for 2 rounds

If repeated future runs are useful, prefer a Codex automation or heartbeat rather than a Claude-style slash command.

Context discipline:

- After each round, verify that `reviews/round-N-scorecard.md` and `reviews/scoreboard.md` were updated.
- Start the next round by rereading only `paper-spec.md`, `PROJECT_PLAN.md`, and the latest scorecard.
- Do not load older reviews unless the latest scorecard is missing or internally inconsistent.
- If the same blocker remains after two rounds, update `PROJECT_PLAN.md` instead of continuing to add prose.

## 7. Review Status

Read:

- `reviews/scoreboard.md`
- the latest `reviews/round-N-scorecard.md`

Report:

- completed rounds
- Review A, Review B, optional Review C/D, and consensus scores
- fallback usage if any
- top current blockers
- deferred items
- next step

If no rounds exist, say so and recommend the next concrete action: initialize, run a novelty check, build data, or start Round 1.

## 8. Referee Report

Use this when the user is reviewing an external paper.

Workflow:

1. Read the paper file provided by the user.
2. Extract question, method, findings, and claimed contribution.
3. Evaluate the paper on motivation, literature, identification or model, evidence, and presentation.
4. Draft a structured report with summary, contribution assessment, major concerns, minor concerns, suggestions, and overall recommendation.

Default structure:

```markdown
# Referee Report

## Summary
## Assessment Of Contribution
## Major Concerns
## Minor Concerns
## Specific Suggestions
## Overall Recommendation
```

Be direct about whether the paper is publishable in its current form. Separate hard factual contradictions from debatable academic judgment.
