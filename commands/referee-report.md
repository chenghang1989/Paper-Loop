---
name: referee-report
description: Draft a structured referee report for a paper under review.
model: opus
context: fork
allowed-tools: Read, Write, Edit, Glob, Grep, WebSearch, WebFetch
---

# Referee Report

Help the user draft a structured referee report for a paper they are reviewing. This command runs in a forked context to avoid polluting the main session.

## Inputs

- PDF, text, or manuscript file of the paper being reviewed (user provides the path)
- User's initial impressions or specific concerns (optional)
- Target journal or venue (optional, for calibrating expectations)

## Workflow

### 1. Read the manuscript

- Read the full paper provided by the user.
- Extract: title, authors (if visible), research question, method, main findings, claimed contribution.

### 2. Evaluate along standard dimensions

Assess the paper on:

| Dimension | Key Questions |
|-----------|---------------|
| Question and motivation | Is the question clear, important, and well-motivated? |
| Literature and positioning | Are the right papers cited? Is the gap real? |
| Identification or model | Is the causal/structural strategy credible? What are the threats? |
| Data and evidence | Are the data appropriate? Are results robust? Any red flags in tables? |
| Writing and presentation | Is the paper well-organized? Are tables/figures clear? |

### 3. Identify issues by severity

- **Major concerns**: Problems that undermine the paper's core contribution (identification threats, missing controls, wrong data, logical gaps)
- **Minor concerns**: Issues that weaken but don't break the paper (missing robustness checks, unclear exposition, incomplete literature)
- **Suggestions**: Optional improvements (additional analysis, framing changes, presentation polish)

### 4. Draft the report

Use this structure:

```markdown
# Referee Report

## Summary
(2-3 sentences: what the paper does, how, and what it finds)

## Assessment of Contribution
(Is this question worth asking? Does the answer advance the literature?)

## Major Concerns

1. [Specific issue with reference to section/table]
   - Why it matters
   - What the authors could do

2. ...

## Minor Concerns

1. ...

## Specific Suggestions

- ...

## Overall Recommendation

- [ ] Accept
- [ ] Revise and resubmit (major)
- [ ] Revise and resubmit (minor)
- [ ] Reject

**Confidence:** [High / Medium / Low] — explain briefly.
```

### 5. Review the draft with the user

Present the report and ask:
- Are there additional concerns you want included?
- Should the tone be adjusted (more critical, more constructive)?
- Any specific points the editor asked you to address?

### 6. Save the report

Write to `referee-report-{short-title}.md` in the current directory.
