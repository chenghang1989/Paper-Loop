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

## Schema 3: `reviews/round-N-review-{a,b,c,d}.md`

Purpose: four independent reviews of the same draft. A and B are generalists (research rigor and writing quality). C and D are specialists (econometrics/code and theory/derivation). The specialist files extend the base schema with an audit section.

### Common fields (all four)

```text
# Review {A|B|C|D}
Round: N
Overall Score: X/10

## Dimension Scores
- Question and contribution: X/10
- Literature and novelty: X/10
- Design or model: X/10
- Evidence and code: X/10
- Writing and presentation: X/10

## Must Fix
## Should Fix
## Optional Upgrades
## Summary Verdict
```

### Specialist extension — Review C (econometrics/code)

Insert between `Dimension Scores` and `Must Fix`:

```text
## Code And Data Audit
- Sample construction findings:
- Variable definition findings:
- Identification execution findings:
- Standard error / inference findings:
- Reproducibility findings (code → table):
```

### Specialist extension — Review D (theory/derivation)

Insert between `Dimension Scores` and `Must Fix`:

```text
## Theory Audit
- Setup and assumptions:
- Key derivations (line-by-line where needed):
- Comparative statics / signs:
- Theory-to-empirics mapping:
- Literature embedding / closest benchmark model:
```

Specialist authority: Review C is authoritative on the **Evidence and code** dimension; Review D is authoritative on the **Design or model** dimension. The synthesizer counts the authoritative score 2x in the dimension-average computation.

## Schema 4: `reviews/round-N-scorecard.md`

Purpose: synthesis of the four reviews and the next-round action list.

Required fields:

```text
# Round N Scorecard

## Reviewer Info
- Review A: Codex (via MCP) | or [FALLBACK: Claude self-review]
- Review B: Gemini (via Antigravity CLI `agy`) | or [FALLBACK: Claude self-review]
- Review C: Codex (via MCP, econometrics specialist) | or [FALLBACK: Claude self-review]
- Review D: Codex (via MCP, theory specialist, xhigh reasoning) | or [FALLBACK: Claude self-review]
- Synthesized by: Claude

## Reviewer Scores
- Review A:
- Review B:
- Review C:
- Review D:
- Consensus (mean of four):
- Specialist consensus (mean of C, D):

## Dimension Averages (specialty-weighted)
- Question and contribution:
- Literature and novelty:
- Design or model:        (D counts 2x)
- Evidence and code:      (C counts 2x)
- Writing and presentation:

## Specialist Findings
### Code / Data (from Review C)
### Theory / Derivation (from Review D)

## Top Priorities
## Deferred Items
## Next Step
```

`Next Step` should be one of:
- `REVISE`
- `READY`

Weighted dimension-average formulas:
- `Design or model` = (A + B + C + 2·D) / 5
- `Evidence and code` = (A + B + 2·C + D) / 5
- All other dimensions = (A + B + C + D) / 4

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

Required table (4-reviewer schema):

| Round | A | B | C | D | Consensus | Specialist | Delta | Decision |
|-------|---|---|---|---|-----------|------------|-------|----------|

Columns:
- `A`, `B`, `C`, `D` — each reviewer's `Overall Score` for that round.
- `Consensus` — mean of A, B, C, D, rounded to one decimal.
- `Specialist` — mean of C and D, rounded to one decimal. Tracks whether the empirical and theoretical cores are converging independently of writing polish.
- `Delta` — current `Consensus` minus previous round's `Consensus`.
- `Decision` — `REVISE` or `READY`.

Legacy 2-reviewer rows (`| Round | Review A | Review B | Consensus | Delta | Decision |`) from earlier projects should be left untouched; bump the schema on the next new round and add a one-line comment `<!-- schema bumped to 4-reviewer at round N -->` above the new header.
