---
name: init-paper
description: >
  Initialize a Codex-native economics or finance paper workspace. Use when the user asks to init paper,
  create a research project skeleton, set up paper-spec.md, AGENTS.md, reviews, logs, latex, code, data,
  output, references, or the standard Paper Loop project structure.
---

# Init Paper

Create the smallest useful workspace for a new academic paper. This replaces the old `/init-paper` slash command.

## Default Behavior

1. Confirm the current directory is the target only if it is ambiguous or contains unrelated project files.
2. Run `scripts/init_paper.py` from this skill folder against the target directory.
3. Do not overwrite existing core files unless the user explicitly asks for replacement.
4. After initialization, tell the user which files were created and the next useful action.

## Deterministic Setup

From the target workspace, run:

```bash
python3 <plugin-root>/codex/skills/init-paper/scripts/init_paper.py .
```

Use `--force` only when the user explicitly asks to overwrite existing `AGENTS.md`, `paper-spec.md`, `.gitignore`, or `shared/handoff_schemas.md`.

## Created Structure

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

Copied from the plugin:

- `codex/templates/AGENTS.md` -> `AGENTS.md`
- `codex/templates/paper-spec.md` -> `paper-spec.md`
- `codex/templates/gitignore` -> `.gitignore`
- `codex/shared/handoff_schemas.md` -> `shared/handoff_schemas.md`

Initialized if missing:

- `logs/worklog.md`
- `reviews/scoreboard.md`

## Handoff

End with:

```text
Paper workspace initialized.
Next: fill paper-spec.md, run idea formation, or run novelty check.
```
