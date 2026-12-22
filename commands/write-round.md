---
name: write-round
description: Run one drafting or revision round, with four independent Claude reviewers, verified findings, and an issue ledger.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch, Agent
---

# Write Round

One complete loop: plan or revise, review independently, verify the findings,
and decide what happens next. File formats are in
`${CLAUDE_PLUGIN_ROOT}/shared/handoff_schemas.md`.

| Agent | Scope | Scores |
|---|---|---|
| `review-a` | Question, contribution, literature | Question and contribution; Literature and novelty |
| `review-b` | Writing, structure, claims against evidence | Writing and presentation |
| `review-c` | Data, code, econometrics | Evidence and code |
| `review-d` | Model, derivations, design, mechanism | Design or model |
| `check-fixes` | Fixes claimed since the last round (round 2 on) | none |

All run on Claude in fresh contexts. The writer and the reviewers are therefore
the same model and can share blind spots. Independence comes from what each one
sees and from checking evidence, so do not shortcut either.

## Step 1: Determine the round

Read `reviews/scoreboard.md`. With no completed row, this is Round 1. Otherwise
add one to the latest round.

## Step 2: Read only what is needed

Always: `paper-spec.md`, and `PROJECT_PLAN.md` and `storyline.md` if they exist.

From Round 2: `reviews/issue-ledger.md`, the latest scorecard, and the sections,
code, and outputs tied to open issues.

For an empirical paper, check `Main Specification` in `paper-spec.md`. If it is
still `exploring`, tell the user and recommend `/quick-test`, `/diagnose`, and
`/lock-spec` first. If they want a draft anyway, mark the results as preliminary.
The round cannot end in `READY` while the specification is unlocked.

## Step 3: Plan and agree on the story (Round 1)

If `paper-spec.md` sets an `Asset Root`, read its `data-registry.md`. If there is
none, scan the folder once and create it.

Create `PROJECT_PLAN.md` if it is missing:

```markdown
# Project Plan: {title}

## Thesis Snapshot
## Literature And Positioning
## Claim-To-Evidence Map
| Claim | Evidence Needed | Output File | Code / Data Source | Success Criterion |
## Competing Explanations
| Explanation | What it predicts differently | Test | Result |
## Writing Outline
## Round Goal
## Data Inventory
| Dataset | Available? | Source / Path | Key Variables | Notes |
## Risk Register
```

List the two or three strongest competing explanations, each with a prediction
that separates it from the paper's mechanism.

Then write `storyline.md`, one page at most, in the manuscript language:

```markdown
# Storyline
- Question:
- Why it matters:
- Answer, with the main number or result:
- Why a skeptic should believe it:
- Strongest competing explanation, and what rules it out:
- What we learn that we did not know:
- What the paper does not claim:
```

**Show it to the user and wait for approval before drafting prose.** If later
evidence changes the story, update this page and ask again.

## Step 4: Draft or revise

Use the `academic-writing` skill in the manuscript language. Build the draft in
`latex/main.tex` or `latex/mainCN.tex`, code in `code/`, and results in `output/`.

From Round 2, work through the ledger: open Must Fix items, then Should Fix. For
each item record one decision:

- `FIX`: correct the problem
- `NEW_ANALYSIS`: run something new, then report whatever it shows
- `SOFTEN`: weaken the claim, only if the evidence cannot support it
- `DROP`: remove the claim

Prefer `FIX` or `NEW_ANALYSIS` to `SOFTEN`. If the headline claim would have to be
softened or dropped, ask the user first. Set finished items to `DONE` and record
where the change is. Only `check-fixes` can turn `DONE` into `VERIFIED`.

If an item has stayed open for two rounds, revise `PROJECT_PLAN.md` before adding
more text.

## Step 5: Review in parallel

Launch the reviewers in one message so that they run at the same time, plus
`check-fixes` from Round 2. When installed as a plugin the names carry a prefix,
for example `paper-loop:review-a`.

Give each reviewer only this prompt, with the values filled in:

```text
Run Review {A|B|C|D} for round {N} of the paper in {project path}.
The plugin files are in ${CLAUDE_PLUGIN_ROOT}.
```

Do not add a summary, past scores, known problems, what changed, or what you
hope to hear. Do not use forked agents: they inherit this conversation.

If a review is missing or malformed, rerun that agent once. If it fails again,
record the review as missing. Never write a replacement yourself. A round with a
missing review cannot end in `READY`.

## Step 6: Verify the findings

You wrote the draft, so you are not a neutral judge of the criticism.

For every Must Fix item, open the cited location and record in the ledger:

- `CONFIRMED`: the evidence is there
- `REJECTED`: the item is factually wrong. Quote the text, code, or output that
  refutes it. Disagreement is not enough, and `check-fixes` will review it
- `JUDGMENT`: it turns on opinion, not fact. It stays open and goes to the user

Merge duplicates and keep both IDs. Two reviewers who agree independently raise
the priority. Where reviewers conflict, evidence decides; if there is none on
either side, mark it `JUDGMENT`.

Apply the `check-fixes` table: `VERIFIED` closes an item, while `NOT_FIXED` and
`REJECTION_FAILS` reopen it.

In Round 1 there is no `check-fixes`, so list any rejected items for the user.

## Step 7: Write the scorecard and scoreboard

Create `reviews/round-N-scorecard.md` and append one row to
`reviews/scoreboard.md`:

| Round | Question | Literature | Design | Evidence | Writing | Open Must Fix | Decision |

Scores come straight from the reviewer responsible for that dimension. Do not
average them. They are noisy between rounds, so use them to see where the paper
is weakest, never to decide whether it is finished.

`Decision` is `READY` only when all of these hold:

- all four reviews exist
- no Must Fix item is open, and every fix is `VERIFIED`
- no rejected Must Fix item is waiting for `check-fixes`
- for an empirical paper, the main specification is locked and Review C
  reproduced the headline result, or the user accepted the stated reason it could not

Otherwise it is `REVISE`. If fixes were made after the last review, another round
is needed to verify them.

If `scoreboard.md` uses an older format, leave its rows alone and add the new
header below them with `<!-- format changed at round N -->`.

## Step 8: Log and report

Add a short entry to `logs/worklog.md`. Then tell the user what improved, what is
still open, which findings were rejected and why, and which decisions are theirs.
When the decision is `READY`, recommend `/final-check`.
