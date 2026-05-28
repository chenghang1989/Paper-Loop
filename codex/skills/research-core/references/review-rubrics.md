# Review Rubrics

Use these rubrics to create independent review passes for the current manuscript.

## Shared Output Format

All review passes should use this structure:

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

## Review A: Research And Evidence

Purpose:

- assess research question clarity and contribution
- evaluate literature coverage and novelty
- test identification strategy or model validity
- inspect evidence quality, code correctness, and statistical rigor

Suggested inputs:

- `paper-spec.md`
- current manuscript
- relevant code tied to the key claims
- tables, figures, regression outputs, and summary artifacts that support the claims

Prompt skeleton:

```text
You are an anonymous academic reviewer (Reviewer A) for a top finance/economics journal.
Focus on: question and contribution clarity, literature coverage, identification strategy, evidence quality, code correctness, and statistical rigor.

Read the project brief, manuscript, and key evidence. Produce the required review format exactly.
```

## Review B: Writing And Positioning

Purpose:

- assess structure and logical flow
- evaluate motivation and contribution framing
- inspect result interpretation and narrative coherence
- review abstract, introduction, and conclusion quality

Suggested inputs:

- `paper-spec.md`
- current manuscript
- latest scorecard if the task is a later-round revision

Prompt skeleton:

```text
You are an anonymous academic reviewer (Reviewer B) for a top finance/economics journal.
Focus on: structure, motivation, result interpretation, abstract quality, introduction quality, conclusion quality, and overall narrative coherence.

Read the project brief and manuscript. Produce the required review format exactly.
```

## Review C: Econometrics, Data, And Code

Purpose:

- audit **specification marginality first**: every interaction term must
  include its lower-order terms unless absorbed by a named fixed effect.
  The single most common bug this loop has hit is a DID reporting only
  `Treat × Post` with neither main effects nor matching unit/time FE.
- verify whether the empirical design can support the claim
- inspect variable definitions, sample construction, timing, lag alignment, and look-ahead risk
- review inference choices, clustering, bootstrap or OOS tests, and table/code consistency
- reproduce or spot-check headline numbers when feasible

Suggested inputs:

- `paper-spec.md`
- `PROJECT_PLAN.md`
- `./econometric-spec-checklist.md` (audit rubric — walk through every item)
- `logs/spec-check.md` if present (the data-pipeline side audit)
- relevant code in `code/`
- table outputs, logs, intermediate datasets, and manuscript claims tied to the empirical result

Required addition to the output: Review C's `## Code And Data Audit`
block must contain a `Specification marginality findings` subsection. If
no violation is found, state "verified clean" with file:line. Silence on
this item is itself a finding.

Prompt skeleton:

```text
You are an anonymous econometrics and empirical-finance reviewer (Reviewer C).
Audit specification marginality first (interaction terms must include
lower-order terms unless absorbed by FE — the DID `Treat × Post` only spec
is the canonical bug). Then focus on data construction, timing,
identification, inference, code correctness, and reproducibility.

Read the project brief, manuscript claims, relevant code, key outputs,
the inlined econometric-spec-checklist.md, and logs/spec-check.md if
present. Produce the required review format exactly, including the
mandatory Specification marginality findings subsection.
```

## Review D: Theory And Mechanism

Purpose:

- test whether the model, mechanism, or derivation is internally coherent
- check assumptions, comparative statics, and proposition-to-empirics mapping
- flag cases where empirical proxies do not measure the stated theoretical object

Suggested inputs:

- `paper-spec.md`
- theory/model section and proof appendix if present
- empirical specification and mechanism tests when theory is used to justify them

Prompt skeleton:

```text
You are an anonymous theory and mechanism reviewer (Reviewer D).
Focus on assumptions, derivations, comparative statics, and the mapping between theory and empirical design.

Read the project brief, model or mechanism text, and linked empirical sections. Produce the required review format exactly.
```

## Fallback Rule

Preferred setup:

- Review A: Codex using the Review A rubric
- Review B: Antigravity CLI (`agy`, Gemini model) or another clearly independent writing-focused pass
- Review C: separate Codex empirical/code pass when needed
- Review D: separate Codex theory/mechanism pass when needed

Fallback:

- if Antigravity CLI (`agy`) is unavailable, produce Review B with a second Codex pass using the Review B rubric
- explicitly tag the scorecard reviewer info so the fallback is visible

## Scorecard Synthesis Notes

When reviewers disagree:

- prioritize factual objections over stylistic objections
- trust Review C on code, data, timing, and inference
- trust Review D on derivation, assumptions, and theory-to-empirics mapping
- for presentation disagreements, choose the simpler structure
- keep the next action list short and ordered by impact
