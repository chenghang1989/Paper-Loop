---
name: write-round
description: Execute one drafting or revision round with multi-model cross-review and a unified scorecard.
model: opus
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch, Agent, mcp
---

# Write Round

Run one complete loop: plan (if needed), draft or revise, then launch four independent review subagents in parallel, then synthesize a scorecard.

**Review Architecture (multi-agent, four specialists in parallel):**
- **Review A** -> `review-a` subagent (Codex via MCP, generalist, focus: research rigor and contribution)
- **Review B** -> `review-b` subagent (Gemini via Antigravity CLI `agy`, generalist, focus: writing quality and positioning)
- **Review C** -> `review-c` subagent (Codex via MCP, specialist, focus: econometric execution and code/data correctness — authoritative on "Evidence and code")
- **Review D** -> `review-d` subagent (Codex via MCP with `xhigh` reasoning, specialist, focus: theoretical derivations and theory-to-empirics mapping — authoritative on "Design or model")
- **Synthesis** -> Claude merges all four external reviews into a scorecard with specialty-weighted dimension averages.

## Step 1: Determine the round

- Read `reviews/scoreboard.md`.
- If there is no completed row, this is Round 1.
- Otherwise increment from the latest round.

## Step 2: Read only the files needed

Always read:

- `paper-spec.md`
- `PROJECT_PLAN.md` if it exists

For Round 2+ also read:

- `reviews/round-{N-1}-scorecard.md`
- only the manuscript sections, code files, and outputs tied to the unresolved priorities

## Step 3: Plan or revise

### If Round 1 and no `PROJECT_PLAN.md` exists

**Data discovery:** If `paper-spec.md` has an `Asset Root` field, read `{Asset Root}/data-registry.md`. If the registry does not exist, scan the data folder once (cap to 20 entries per category) and create it. Never scan the folder again in later rounds.

Create `PROJECT_PLAN.md` with:

```markdown
# Project Plan: {title}

## Thesis Snapshot
- Core question:
- Main claim:
- Venue and language:

## Literature And Positioning
- Closest papers:
- Main gap:

## Claim-To-Evidence Map
| Claim | Evidence Needed | Output File | Code / Data Source | Success Criterion |

## Writing Outline
- section order
- what each section must prove

## Round Goal
- what Round 1 must finish
- what can wait

## Data Inventory
| Dataset | Available? | Source / Path | Key Variables | Notes |

## Risk Register
- novelty, identification, data, writing risks
```

Then build the working draft in `latex/main.tex` or `latex/mainCN.tex`, write code in `code/` to generate key evidence, save outputs to `output/`, and use `academic-writing` in the manuscript language.

### If Round 2+

- Address every unresolved must-fix item first.
- Then address should-fix items.
- If the same blocker appears in two consecutive scorecards, update `PROJECT_PLAN.md` before adding more manuscript text.

## Step 4: Launch Reviews A, B, C, D in parallel

**Important:** Launch all four review subagents simultaneously using the Agent tool, in a single message with four `Agent` tool uses. Do NOT run them sequentially — that defeats the parallel-cross-review design and wastes wall time.

In a single message, invoke all four:

1. **Agent `review-a`** (generalist, research rigor): reads the manuscript, calls Codex via MCP, writes `reviews/round-N-review-a.md`.
2. **Agent `review-b`** (generalist, writing quality): reads the manuscript, calls Gemini via Antigravity CLI (`agy`), writes `reviews/round-N-review-b.md`.
3. **Agent `review-c`** (specialist, econometrics/code): reads the manuscript + `code/` + `output/`, calls Codex via MCP with workspace-write to reproduce headline numbers if needed, writes `reviews/round-N-review-c.md`.
4. **Agent `review-d`** (specialist, theory/derivation): reads the model section + any proof appendix, calls Codex via MCP with `xhigh` reasoning (can spin up a sympy script for symbolic verification), writes `reviews/round-N-review-d.md`.

Wait for all four agents to complete before proceeding to Step 5.

Example invocation pattern (single message, four parallel tool uses):
```
Agent({
  description: "Review A for round N",
  subagent_type: "review-a",
  prompt: "Run Review A for Round N of the paper in [cwd]. Read paper-spec.md and the manuscript, then use Codex MCP to generate the review. Write the result to reviews/round-N-review-a.md."
})

Agent({
  description: "Review B for round N",
  subagent_type: "review-b",
  prompt: "Run Review B for Round N of the paper in [cwd]. Read paper-spec.md and the manuscript, then use Antigravity CLI (`agy`) to generate the review. Write the result to reviews/round-N-review-b.md."
})

Agent({
  description: "Review C for round N",
  subagent_type: "review-c",
  prompt: "Run Review C for Round N of the paper in [cwd]. Audit the empirical execution: open code/ and output/, verify headline tables, flag identification or inference issues. Use Codex MCP with workspace-write sandbox. Write the result to reviews/round-N-review-c.md."
})

Agent({
  description: "Review D for round N",
  subagent_type: "review-d",
  prompt: "Run Review D for Round N of the paper in [cwd]. Stress-test the theoretical content: setup, derivations, comparative statics, theory-to-empirics mapping. Use Codex MCP with workspace-write sandbox (run sympy if needed). Write the result to reviews/round-N-review-d.md."
})
```

If `paper-spec.md` lists `Paper Type: Empirical` and there is no model section yet, still launch Review D — it will scope itself down to "implied mechanism vs empirical specification" (see `agents/review-d.md`). Do not skip it.

## Step 5: Synthesize the round

Read all four review files — `reviews/round-N-review-a.md`, `reviews/round-N-review-b.md`, `reviews/round-N-review-c.md`, `reviews/round-N-review-d.md` — then create `reviews/round-N-scorecard.md`.

### Dimension-weight rule

Each reviewer scores all 5 dimensions, but a specialist's score on their authority dimension counts double when computing the dimension average:

| Dimension                  | A weight | B weight | C weight | D weight |
|----------------------------|---------:|---------:|---------:|---------:|
| Question and contribution  |        1 |        1 |        1 |        1 |
| Literature and novelty     |        1 |        1 |        1 |        1 |
| Design or model            |        1 |        1 |        1 |    **2** |
| Evidence and code          |        1 |        1 |    **2** |        1 |
| Writing and presentation   |        1 |        1 |        1 |        1 |

So `Design or model` average = (A + B + C + 2D) / 5, and `Evidence and code` average = (A + B + 2C + D) / 5. Other dimensions are simple means of the four scores.

### Overall scores

- `Consensus` = arithmetic mean of the four `Overall Score` values, rounded to one decimal.
- `Specialist consensus` = mean of C and D overall scores (separately reported; flags when specialists are much harsher than generalists).

### Scorecard template

```markdown
# Round N Scorecard

## Reviewer Info
- Review A: Codex (via MCP) | or [FALLBACK: Claude self-review]
- Review B: Gemini (via Antigravity CLI `agy`) | or [FALLBACK: Claude self-review]
- Review C: Codex (via MCP, econometrics specialist) | or [FALLBACK: Claude self-review]
- Review D: Codex (via MCP, theory specialist, xhigh reasoning) | or [FALLBACK: Claude self-review]
- Synthesized by: Claude

## Reviewer Scores
- Review A:
- Review B:
- Review C:
- Review D:
- Consensus (mean of four):
- Specialist consensus (mean of C, D):

## Dimension Averages (specialty-weighted)
- Question and contribution:
- Literature and novelty:
- Design or model:           (weighted: D counts 2x)
- Evidence and code:         (weighted: C counts 2x)
- Writing and presentation:

## Specialist Findings
### Code / Data (from Review C)
- (top 1-3 confirmed bugs or empirical-execution issues)
### Theory / Derivation (from Review D)
- (top 1-3 derivation errors or theory-to-empirics mapping issues)

## Top Priorities
(must-fix items ranked by severity; specialist must-fixes get priority when they touch their authority dimension)

## Deferred Items
## Next Step
```

`Next Step` must be: `REVISE` or `READY`.

### Conflict resolution

- **Specialist vs generalist on the specialist's dimension**: trust the specialist. If C says the clustering is wrong and A says it's fine, the must-fix is "fix clustering".
- **Specialist vs generalist outside the specialist's dimension**: treat as equal weight; defer to the simpler/safer suggestion.
- **A vs B**: prioritize factual objections; for presentation disagreements, choose the simpler structure.
- **C vs D**: rare — they cover different domains. If they overlap (e.g. theory-to-empirics mapping), require both to sign off before declaring the issue resolved.

## Step 6: Update the scoreboard

Append one row to `reviews/scoreboard.md`. New format (four reviewers):

| Round | A | B | C | D | Consensus | Specialist | Delta | Decision |

- `A`, `B`, `C`, `D` — each reviewer's overall score.
- `Specialist` — mean of C and D.
- `Delta` — `Consensus` minus previous round's `Consensus`.
- `Decision` — `REVISE` or `READY`.

If the file already exists with the legacy 2-reviewer schema (`| Round | Review A | Review B | Consensus | Delta | Decision |`), leave the historical rows untouched and start using the new schema from this round onward. Add a one-line note `<!-- schema bumped to 4-reviewer at round N -->` above the new header.

## Step 7: Update the worklog

Append a short note to `logs/worklog.md`: round number, files changed, strongest improvement, main remaining blocker.
