---
name: referee-report
description: >
  Draft a structured referee report for an academic paper from a PDF, manuscript, or text file,
  with major concerns, minor concerns, actionable revision suggestions, and recommendation.
---

# Referee Report

Use when the user asks to review an external manuscript or draft a referee report.

## Inputs

- PDF, text, or manuscript file path.
- User's initial concerns, if provided.
- Target journal or venue, if provided.

## Workflow

1. Read the manuscript. For PDFs, extract text and inspect tables or formulas when the critique depends on layout.
2. Extract title, research question, method, main findings, and claimed contribution.
3. Evaluate:
   - question and motivation
   - literature and positioning
   - identification, model, or derivation
   - data, evidence, and table consistency
   - writing and presentation
4. Separate major concerns from minor concerns.
5. Tie each major concern to concrete evidence in the paper: section, table, formula, variable, sample, or identifying assumption.

## Output Format

```markdown
# Referee Report

## Summary
## Assessment of Contribution
## Major Concerns
## Minor Concerns
## Specific Suggestions
## Overall Recommendation
```

For finance and economics papers, prioritize identification, measurement, sample construction, timing, inference, and overclaiming before prose polish.

If saving is useful, write `referee-report-{short-title}.md` in the current directory unless the user names another path.
