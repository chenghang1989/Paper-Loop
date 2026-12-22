---
name: idea-formation
description: Turn a seed topic into 2-3 researchable paper ideas, stress-test each with an independent critic agent, and populate paper-spec.md once one is chosen.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch, Agent
---

# Idea Formation

Use the `literature-novelty` skill. Keep this stage short and decision-oriented.

## Inputs

- user seed idea or topic
- `paper-spec.md` if it already contains notes
- only the most relevant files in `references/`

## Workflow

### 1. Clarify the problem

Extract:

- target phenomenon
- economic mechanism
- likely data or setting
- intended venue or language if known

If the user is vague, ask a small number of high-value questions and then move on.

### 2. Read only nearby literature

- Read at most 3-5 directly relevant papers or abstracts.
- Do not read the full `references/` folder.
- Use web search only to fill the gap needed for positioning.

### 3. Generate 2-3 candidate ideas

For each idea, provide:

- research question
- why it matters
- core mechanism
- identification or model path
- likely data or proof requirements
- novelty risk
- best-fit venue

Keep each candidate compact — one paragraph plus the seven bullets above is
enough. The critic will stress-test the ideas in the next step; do not pre-polish.

### 4. Independent critique (mandatory)

Launch the `idea-critic` agent (`paper-loop:idea-critic` when installed as a
plugin). Give it the seed topic, the user's constraints, and the candidates in
full. Do not tell it which one you or the user prefers.

It writes `logs/idea-critique.md`. Check that the file has one block per
candidate and a `## Final Recommendation`. If not, run the agent once more. If
it still fails, tell the user that the critique is missing; do not write it
yourself and present it as independent.

### 5. Recommend one idea

Compare the candidates using:

- the critic's scores, tier, and red flags
- your own reading of novelty, feasibility, and writing potential
- how quickly `/quick-test` could show whether the relationship exists

If you disagree with the critic, say why in one sentence. If the user's
favorite got `Kill` or `Pivot`, show them the critique and let them decide.
Must-resolve items go into the `Notes` section of `paper-spec.md`.

### 6. Populate `paper-spec.md`

After the user chooses one idea, fill:

- working title
- research question
- main claim or expected finding
- language
- target venue
- paper type
- core mechanism or model
- data and sample
- key variables or objects
- identification or derivation strategy
- closest papers
- novelty hypothesis
- expected sign and smallest meaningful effect (empirical papers)
- planned core outputs

### 7. Save a short note

Write `logs/idea-note.md` with:

- chosen idea
- rejected alternatives
- main uncertainty to resolve next
- critique scores for the chosen idea (one line per dimension)
- any must-resolve items from the critic's Final Recommendation

`logs/idea-critique.md` (the full critique) stays as the auditable
record; `logs/idea-note.md` is the human-readable summary.

### 8. Handoff

Print:

```text
Idea stage complete.
Next step: run /novelty-check, then /quick-test for an empirical paper or /write-round for a theory paper.
```
