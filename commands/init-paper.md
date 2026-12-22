---
name: init-paper
description: Initialize a lean paper workspace with the core files and folders.
model: haiku
allowed-tools: Read, Write, Edit, Bash, Glob
---

# Initialize Paper Project

Set up the smallest useful project skeleton.

## Steps

### 1. Check the current directory

- Confirm the folder is intended for a new paper project.
- If `CLAUDE.md` already exists, warn before overwriting.

### 2. Create the project structure

```text
data/
code/
latex/
latex/sections/
output/
references/
reviews/
logs/
shared/
```

### 3. Copy the templates

- `${CLAUDE_PLUGIN_ROOT}/templates/CLAUDE.md` -> `./CLAUDE.md`
- `${CLAUDE_PLUGIN_ROOT}/templates/paper-spec.md` -> `./paper-spec.md`
- `${CLAUDE_PLUGIN_ROOT}/templates/gitignore` -> `./.gitignore`
- `${CLAUDE_PLUGIN_ROOT}/shared/handoff_schemas.md` -> `./shared/handoff_schemas.md`

### 4. Initialize tracking files

Create `logs/worklog.md`, `reviews/scoreboard.md`, and `reviews/issue-ledger.md` with the headers from
`shared/handoff_schemas.md`. Do not create `logs/spec-log.md`: `/quick-test` writes it.

### 5. Print the next steps

```text
Paper workspace initialized.

Next steps:
1. Fill in paper-spec.md or run /idea-formation
2. Run /novelty-check to validate the contribution
3. Empirical paper: run /quick-test, then /diagnose and /lock-spec
4. Run /write-round to start drafting
```
