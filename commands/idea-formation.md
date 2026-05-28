---
name: idea-formation
description: Turn a seed topic into 2-3 researchable paper ideas, stress-test each through a Codex expert critique, and populate paper-spec.md once one is chosen.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch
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
enough. Codex will stress-test the ideas in the next step; do not pre-polish.

### 4. Codex expert critique (mandatory)

Stress-test every candidate with the Codex finance critic before you
recommend one. Skipping this step is the difference between a generic
idea and a defensible one.

Read `skills/research-core/references/idea-critique-rubric.md` first so
you know the exact output Codex must return.

Assemble the prompt at `reviews/.idea-critique-prompt.md`. The file must
contain, in order:

- the critic role + `<task>` + `<grounding_rules>` + `<structured_output_contract>`
  blocks from the Codex Prompt Template below
- the full text of `skills/research-core/references/idea-critique-rubric.md`
  (inline it; Codex will not have read your filesystem)
- the seed topic, any clarifications from Step 1, and the 2-3 candidate
  ideas from Step 3 in full

Send to Codex via the CLI. Use `xhigh` reasoning — idea-stage judgment is
the same class of work as the theory specialist. Model and effort come from
`~/.codex/config.toml` (currently `gpt-5.5` + `xhigh`); do not pass `-m`.

```bash
codex exec --skip-git-repo-check -C "$PWD" -s read-only \
    -o logs/idea-critique.md - \
    < reviews/.idea-critique-prompt.md
```

`read-only` is correct here — the critic only needs to read prior literature
references; it must not write code or modify the workspace at this stage.

Validate the output: it must start with `# Idea Critique`, contain one
rubric block per candidate, and a `## Final Recommendation` block. If
malformed or empty, retry once before falling back.

Delete `reviews/.idea-critique-prompt.md` after a successful run.

**Codex Prompt Template:**

```
You are a finance-research expert critic for a top journal screening
committee. Your job is not to be polite. Your job is to kill ideas that
are second-order, mechanism-implausible, unidentifiable, or already done
— before the author wastes weeks on them.

<task>
Stress-test each candidate idea against the rubric below. Return one
rubric block per idea, then a Final Recommendation. Score on the
calibrated 1-10 anchors; do NOT inflate. A median PhD-student idea
scores 5-6 on most dimensions.
</task>

<grounding_rules>
- Cite specific recent papers (Author Year, Journal) when claiming an
  idea is already done or that a mechanism collides with established
  results. "Some paper showed X" is not acceptable.
- For each idea, name at least one observationally-equivalent
  alternative mechanism. If none exists, that is a yellow flag — the
  mechanism is under-specified.
- For Identification Feasibility, name the specific shock / IV / RDD
  cutoff the design relies on. If you cannot name it, score <= 4.
- It is acceptable to score all candidates below 5 and recommend the
  user return to the drawing board.
- Do not invent journal placements. Tier each idea against the last 3
  years of the cited venues only.
</grounding_rules>

<structured_output_contract>
Return exactly the structure defined in the inlined
idea-critique-rubric.md, with no prose before or after.
</structured_output_contract>

[inline the full idea-critique-rubric.md here]

[inline the seed topic, clarifications, and candidate ideas here]
```

**Fallback**: if `codex` CLI is not on PATH, exits non-zero, or returns
empty/malformed output after one retry, perform the critique yourself
(Claude self-review) using the same rubric and tag the first line of
`logs/idea-critique.md` with `[FALLBACK: Claude self-review]`.

### 5. Recommend one idea

Now compare candidates with Codex's critique in hand. Synthesize across:

- Codex's per-dimension scores (1st-order importance, mechanism plausibility,
  identification feasibility, publishability tier)
- Codex's red flags — any **must-resolve** items become open questions in
  `paper-spec.md` Notes section
- your own read of novelty, feasibility, writing potential

If Codex's strongest idea and your own choice disagree, write one sentence
explaining the disagreement and which you are choosing. If Codex flagged
the user's apparent favorite as `Kill` or `Pivot`, do not steamroll — show
the user the critique and let them decide.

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
- planned core outputs

### 7. Save a short note

Write `logs/idea-note.md` with:

- chosen idea
- rejected alternatives
- main uncertainty to resolve next
- Codex critique scores for the chosen idea (one line per dimension)
- any must-resolve items from Codex's Final Recommendation

`logs/idea-critique.md` (the full Codex output) stays as the auditable
record; `logs/idea-note.md` is the human-readable summary.

### 8. Handoff

Print:

```text
Idea stage complete.
Next step: run /novelty-check or /write-round.
```
