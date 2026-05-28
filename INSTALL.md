# Paper Loop For Codex

This repository can be installed as a local Codex plugin on macOS.

## Install From This Repo

Run:

```bash
./install/install-plugin.sh
```

## Install From The Distribution Zip

1. Unzip `paper-loop-codex-macos.zip`
2. Change into the extracted directory
3. Run:

```bash
./install-plugin.sh
```

## What The Installer Does

- copies the plugin to `~/plugins/paper-loop`
- creates or updates `~/.agents/plugins/marketplace.json`
- backs up an existing `~/plugins/paper-loop` before replacing it
- updates the `paper-loop` marketplace entry in place without removing unrelated plugins

## Requirements

- macOS
- `python3` available on `PATH`

## After Install

Restart Codex so it can reload local plugins and discover the bundled skills.

## Rollback

If the installer printed a backup path, restore it by moving that backup back to `~/plugins/paper-loop`.
If a marketplace backup was created, copy it back to `~/.agents/plugins/marketplace.json`.
