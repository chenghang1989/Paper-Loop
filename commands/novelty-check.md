---
name: novelty-check
description: Compare the paper with the closest recent literature, either at the idea stage or again after the results are known.
model: opus
context: fork
allowed-tools: Read, Write, Edit, WebSearch, WebFetch
---

# Novelty Check

Use the `literature-novelty` skill.

## Inputs

- argument text if provided, otherwise `paper-spec.md`
- in post-results mode, also `storyline.md` and the abstract

## Modes

- **Idea** (default before there are results): has this question been answered?
- **Post-results** (use when the main specification is locked or a draft exists):
  has this *finding* been reported, or contradicted? The closest papers often
  change once the result is known. Search for the finding and mechanism as they
  now stand, not only the original question.

## Workflow

1. Extract the question, mechanism, method, and setting. In post-results mode add
   the main finding and its sign.
2. Build a small set of focused queries.
3. Search Google Scholar, SSRN, NBER, and RePEc. For Chinese targets add CNKI.
   Say which sources you could not reach.
4. Identify the 5 closest papers. Open each one, and record its link.
5. Judge overlap in question, mechanism, method, and setting. In post-results
   mode also compare the sign and size of the estimates.
6. Write `logs/novelty-check.md`. In post-results mode keep the earlier check
   below the new one.

## Output Format

```markdown
# Novelty Check
Mode: idea | post-results
Date:

## Question Or Finding
## Closest Papers
| Paper | Link | Finding | Overlap | Difference |
## What Is Still New
## Results That Conflict With Ours
## Risk Level
## Recommendation
```

If the closest papers changed, list the edits needed in the introduction. Do not
make them here.
