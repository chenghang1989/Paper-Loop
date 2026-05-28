---
name: novelty-check
description: Check the paper idea against the closest recent literature and record the overlap risk.
model: sonnet
context: fork
allowed-tools: Read, Write, Edit, WebSearch, WebFetch
---

# Novelty Check

Use the `literature-novelty` skill.

## Inputs

- argument text if provided
- otherwise `paper-spec.md`

## Workflow

1. Extract the paper's core question, mechanism, and method.
2. Build a small set of focused search queries.
3. Search the sources that matter for the paper:
   - English finance or economics: Google Scholar, SSRN, NBER, RePEc
   - Chinese targets: add CNKI
4. Identify the closest 5 papers.
5. Judge overlap on:
   - question
   - mechanism
   - method or identification
   - market, sample, or setting
6. Write `logs/novelty-check.md`.

## Output Format

```markdown
# Novelty Check

## Question
## Closest Papers
## Overlap Assessment
## What Is Still New
## Risk Level
## Recommendation
```
