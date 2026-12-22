---
name: final-check
description: Check numbers, consistency, citations, claim strength, and the current literature before a paper is circulated or submitted.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch, Agent
---

# Final Check

Run after `/write-round` returns `READY`, or before sharing a draft. Report
problems first. Correct only clear slips, such as a number that differs from its
table, and list every correction.

## 1. Numbers

For each number in the abstract, introduction, results, and conclusion, find its
table or figure, then the file in `output/` and the script that made it. Check
the value, sign, unit, rounding, significance level, and sample size. Recompute
derived figures, such as percentages of the mean. A number without a source is a
blocker.

## 2. Consistency

- Variable names, definitions, and symbols are the same in text, equations,
  tables, and appendix
- Sample period, restrictions, and counts agree everywhere, and differences
  between tables are explained
- The main table matches the locked `Main Specification`, and every required
  robustness check is reported
- The disclosure sentence appears and matches `logs/spec-log.md`
- The abstract, introduction, results, and conclusion make the same claim
- The text still matches `storyline.md`

## 3. Citations

- Every citation has a bibliography entry, and every entry is cited
- Each paper exists. Check authors, year, title, and outlet online or against the
  user's PDF, and update working papers that have been published
- For each paper described in a sentence of its own, confirm that it supports that
  sentence. Read at least the abstract, and the relevant passage for a specific
  number or result
- Mark anything you could not open as `UNVERIFIED`. Never guess, and never fill
  in a missing reference from memory

## 4. Claim strength

Compare each main claim with the table in
`${CLAUDE_PLUGIN_ROOT}/skills/academic-writing/references/section-guide.md`. Flag
overclaiming and unnecessary hedging. Review the `SOFTEN` and `DROP` rows of the
ledger together: is the paper still making the point the evidence allows?

## 5. Literature after the results

Run `/novelty-check` in its post-results mode if `logs/novelty-check.md` is older
than the current main result.

## 6. Compile

Compile the paper. Report errors, undefined references, and missing citations.

## Output

Write `logs/final-check.md`:

```markdown
# Final Check
## Blockers
## Corrected
## Unverified citations
| Citation | Claim it supports | What could not be checked |
## Claims to strengthen or weaken
## Verdict
CLEAR | NOT CLEAR
```

`CLEAR` requires no blockers and no unverified citation behind a main claim. Tell
the user about any correction to a result or claim.
