---
name: novelty-check
description: >
  Check a paper idea against nearby economics and finance literature, identify the closest papers,
  judge overlap risk, and write logs/novelty-check.md.
---

# Novelty Check

Use this when contribution overlap is unclear. This replaces the old `/novelty-check` slash command.

## Inputs

- User-provided argument text, or
- `paper-spec.md`, especially question, mechanism, method, sample, and closest papers.

## Workflow

1. Extract the core question, mechanism, method or identification, and market or setting.
2. Read `../literature-novelty/SKILL.md` and the relevant search template if the domain matches.
3. Build 3-5 focused search queries.
4. Search only enough to identify the closest 5 papers.
5. Judge overlap on:
   - question
   - mechanism
   - method or identification
   - market, sample, data, or institutional setting
6. Decide whether the idea should proceed, sharpen, or pivot.

## Output Artifact

Write `logs/novelty-check.md`:

```markdown
# Novelty Check

## Question
## Closest Papers
## Overlap Assessment
## What Is Still New
## Risk Level
## Recommendation
```

Do not inflate novelty. If the closest paper already owns the question and mechanism, say so directly.
