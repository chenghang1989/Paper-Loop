---
name: idea-formation
description: >
  Turn a seed topic into 2-3 researchable economics or finance paper ideas, stress-test each
  through an adversarial finance-rubric critique, recommend the strongest one, update
  paper-spec.md when the user chooses, and save logs/idea-note.md plus logs/idea-critique.md.
---

# Idea Formation

Use this when the user has a topic but not a defensible paper question.

## Inputs

- User seed idea or topic.
- `paper-spec.md` if it already exists.
- Only the most relevant local notes or references.

## Workflow

1. Extract the phenomenon, mechanism, likely setting or data, and target venue or language.
2. If the missing information changes feasibility, ask at most two high-value questions; otherwise proceed with stated assumptions.
3. Use `../literature-novelty/SKILL.md` for targeted literature checks.
4. Read at most 3-5 directly relevant papers, abstracts, or local notes.
5. Generate 2-3 candidate ideas.

For each idea, provide:

- research question
- why it matters
- mechanism
- identification, model, or measurement path
- likely data or proof requirements
- novelty risk
- best-fit venue

Keep each candidate compact — one paragraph plus the seven bullets above is
enough. The critique step will stress-test them; do not pre-polish.

## Adversarial Critique (mandatory)

Before recommending an idea, run an explicit adversarial critique against
the finance rubric in `../research-core/references/idea-critique-rubric.md`.

Codex-native adaptation: the Claude workflow calls Codex as an external
critic via CLI. When this skill is already running in Codex, do not
recursively spawn another Codex process by default. Instead, run a
separate adversarial critique pass in the current thread, keep its
inputs and output visibly distinct from the generation pass, and persist
the result to `logs/idea-critique.md`. Only use `codex exec` for a
second-process critic if the user explicitly asks for an external pass.

Read the rubric in full first. Then, for each candidate, score:

- **First-Order Importance** (1-10, calibrated anchors)
- **Mechanism Plausibility** (1-10, must name one observationally-equivalent alternative)
- **Identification Feasibility** (1-10, must name the specific shock / IV if any)
- **Publishability Tier** (T5 / Field-Top / Field / Below-Field / CN-Top, calibrated against last 3 years of the cited venue)
- **Red Flags** (at least 2 specific concerns with Author Year citations; "no material red flags" requires a one-sentence justification)
- **Verdict** (Proceed / Sharpen / Pivot / Kill)

Score on the calibrated anchors; do not default to 7/10. A median PhD-student
idea scores 5-6 on most dimensions. It is acceptable — sometimes necessary
— to score all three candidates below 5 and recommend the user return to the
drawing board.

Save the full critique to `logs/idea-critique.md` using the structured
output format defined in the rubric file. This file is the auditable
record; it must contain one rubric block per candidate plus a
`## Final Recommendation` block.

Validation before moving on:

- the file starts with `# Idea Critique`
- it contains one rubric block per candidate
- it contains `## Final Recommendation`
- every `Kill` or `Pivot` verdict has at least one concrete reason

## Decision

Recommend one idea based on the critique scores, novelty, feasibility,
identification or model strength, and writing potential. If the rubric's
strongest idea and your own choice disagree, state the disagreement in
one sentence and which you are choosing.

If a candidate scored `Kill` or `Pivot` in the critique, do not steamroll
the user into proceeding — surface the red flags and let them decide.

## Artifact Update

After the user chooses an idea, update `paper-spec.md`:

- Working Title
- Research Question
- Main Claim Or Expected Finding
- Language
- Target Venue
- Paper Type
- Core Mechanism Or Model
- Data And Sample
- Key Variables Or Objects
- Identification Or Derivation Strategy
- Closest Papers
- Novelty Hypothesis
- Planned Core Outputs

In the `Notes` section of `paper-spec.md`, list any **must-resolve** items
from the critique's Final Recommendation — these are open questions the
project must address before the first write-round.

Save `logs/idea-note.md` with:

- chosen idea
- rejected alternatives
- main uncertainty to resolve next
- critique scores for the chosen idea (one line per dimension)
- must-resolve items pulled forward from the critique
