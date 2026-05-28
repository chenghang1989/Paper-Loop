# Lean Handoff Schemas

This repository uses a small set of handoff artifacts. Each artifact should stay compact and directly useful to the next step.

## Schema 1: `paper-spec.md`

Purpose: fixed project brief.

Required sections:

- `Working Title`
- `Research Question`
- `Main Claim Or Expected Finding`
- `Language`
- `Target Venue`
- `Paper Type`
- `Core Mechanism Or Model`
- `Data And Sample`
- `Key Variables Or Objects`
- `Identification Or Derivation Strategy`
- `Closest Papers`
- `Novelty Hypothesis`

Rule:
- keep this file stable once drafting begins

## Schema 2: `PROJECT_PLAN.md`

Purpose: single working plan that replaces separate empirical plan, paper outline, and pipeline state documents.

Required sections:

```text
# Project Plan: {title}

## Thesis Snapshot
## Literature And Positioning
## Claim-To-Evidence Map
## Writing Outline
## Round Goal
## Risk Register
```

Minimum content for `Claim-To-Evidence Map`:

| Claim | Evidence Needed | Output File | Code / Data Source | Success Criterion |
|-------|-----------------|-------------|--------------------|-------------------|

## Schema 3: `reviews/round-N-review-a.md`, `reviews/round-N-review-b.md`, and optional specialist reviews

Purpose: independent reviews of the same draft.

Required fields:

```text
# Review A, Review B, Review C, or Review D
Round: N
Overall Score: X/10

## Dimension Scores
- Question and contribution:
- Literature and novelty:
- Design or model:
- Evidence and code:
- Writing and presentation:

## Must Fix
## Should Fix
## Optional Upgrades
## Summary Verdict
```

Specialist files:

- `reviews/round-N-review-c.md` for empirical code, data, timing, inference, and reproducibility risk
- `reviews/round-N-review-d.md` for theory, derivation, assumptions, and theory-to-empirics mapping risk

## Schema 4: `reviews/round-N-scorecard.md`

Purpose: synthesis of the reviews and the next-round action list.

Required fields:

```text
# Round N Scorecard

## Reviewer Info
- Review A: Codex research review
- Review B: Antigravity CLI (`agy`) writing review (Gemini model) | or [FALLBACK: Codex writing review]
- Review C: optional empirical-code specialist review
- Review D: optional theory-mechanism specialist review
- Synthesized by: Codex

## Reviewer Scores
- Review A:
- Review B:
- Review C:
- Review D:
- Consensus:
- Specialist consensus:

## Dimension Averages
## Top Priorities
## Deferred Items
## Next Step
```

`Next Step` should be one of:
- `REVISE`
- `READY`

## Schema 5: `{Asset Root}/data-registry.md`

Purpose: lightweight index of available datasets at the shared data folder. Generated once on first scan, reused in all subsequent rounds. Keep under 4KB.

Required sections:

```text
# Data Registry
Root: {path}
Updated: {date}

## Datasets
| Dataset | File Pattern | Key Variables | Time Range | Frequency | Format | Notes |
```

Rules:
- list dataset categories, not individual files
- when new computed variables are added, append one line
- do not embed file contents; record paths only

## Schema 6: `reviews/scoreboard.md`

Purpose: short history of round outcomes.

Required table:

| Round | Review A | Review B | Consensus | Delta | Decision |
|-------|----------|----------|-----------|-------|----------|

Optional specialist table:

| Round | A | B | C | D | Consensus | Specialist | Delta | Decision |
|-------|---|---|---|---|-----------|------------|-------|----------|
