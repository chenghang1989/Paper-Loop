#!/bin/bash

set -euo pipefail

PLUGIN_NAME="paper-loop"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
DEST_ROOT="${HOME}/plugins"
DEST_PLUGIN_DIR="${DEST_ROOT}/${PLUGIN_NAME}"
MARKETPLACE_PATH="${HOME}/.agents/plugins/marketplace.json"
PACKAGE_DIR=""
WORK_DIR=""
PLUGIN_BACKUP=""
MARKETPLACE_BACKUP=""

cleanup() {
  if [[ -n "${WORK_DIR}" && -d "${WORK_DIR}" ]]; then
    rm -rf "${WORK_DIR}"
  fi
}

trap cleanup EXIT

require_command() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 1
  fi
}

copy_path() {
  local src_root="$1"
  local rel="$2"
  local dst_root="$3"
  local src="${src_root}/${rel}"
  local dst="${dst_root}/${rel}"

  if [[ ! -e "${src}" ]]; then
    echo "Missing required plugin path: ${src}" >&2
    exit 1
  fi

  mkdir -p "$(dirname "${dst}")"
  if [[ -d "${src}" ]]; then
    ditto "${src}" "${dst}"
  else
    cp "${src}" "${dst}"
  fi
}

stage_repo_plugin() {
  local repo_root="$1"
  local staged_plugin_dir="$2"

  mkdir -p "${staged_plugin_dir}"
  copy_path "${repo_root}" ".codex-plugin" "${staged_plugin_dir}"
  copy_path "${repo_root}" "codex" "${staged_plugin_dir}"
}

discover_package_dir() {
  if [[ -f "${SCRIPT_DIR}/paper-loop/.codex-plugin/plugin.json" ]]; then
    PACKAGE_DIR="${SCRIPT_DIR}/paper-loop"
    return
  fi

  if [[ -f "${SCRIPT_DIR}/../.codex-plugin/plugin.json" ]]; then
    WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/paper-loop-install.XXXXXX")"
    PACKAGE_DIR="${WORK_DIR}/${PLUGIN_NAME}"
    stage_repo_plugin "${SCRIPT_DIR}/.." "${PACKAGE_DIR}"
    return
  fi

  echo "Could not locate a paper-loop plugin payload next to the installer." >&2
  exit 1
}

install_plugin_payload() {
  mkdir -p "${DEST_ROOT}"

  if [[ -d "${DEST_PLUGIN_DIR}" ]]; then
    PLUGIN_BACKUP="${DEST_PLUGIN_DIR}.backup-${TIMESTAMP}"
    mv "${DEST_PLUGIN_DIR}" "${PLUGIN_BACKUP}"
  fi

  ditto "${PACKAGE_DIR}" "${DEST_PLUGIN_DIR}"
}

update_marketplace() {
  mkdir -p "$(dirname "${MARKETPLACE_PATH}")"

  if [[ -f "${MARKETPLACE_PATH}" ]]; then
    MARKETPLACE_BACKUP="${MARKETPLACE_PATH}.backup-${TIMESTAMP}"
    cp "${MARKETPLACE_PATH}" "${MARKETPLACE_BACKUP}"
  fi

  python3 - "${MARKETPLACE_PATH}" <<'PY'
import json
import pathlib
import sys

marketplace_path = pathlib.Path(sys.argv[1])
entry = {
    "name": "paper-loop",
    "source": {
        "source": "local",
        "path": "./plugins/paper-loop",
    },
    "policy": {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL",
    },
    "category": "Productivity",
}

if marketplace_path.exists():
    payload = json.loads(marketplace_path.read_text())
else:
    payload = {
        "name": "local-plugins",
        "interface": {
            "displayName": "Local Plugins",
        },
        "plugins": [],
    }

if not isinstance(payload, dict):
    raise SystemExit("marketplace.json must contain a JSON object")

plugins = payload.setdefault("plugins", [])
if not isinstance(plugins, list):
    raise SystemExit("marketplace.json field 'plugins' must be an array")

for index, existing in enumerate(plugins):
    if isinstance(existing, dict) and existing.get("name") == entry["name"]:
        plugins[index] = entry
        break
else:
    plugins.append(entry)

marketplace_path.write_text(json.dumps(payload, indent=2) + "\n")
PY
}

main() {
  require_command ditto
  require_command python3

  discover_package_dir
  install_plugin_payload
  update_marketplace

  echo "Installed ${PLUGIN_NAME} to ${DEST_PLUGIN_DIR}"
  if [[ -n "${PLUGIN_BACKUP}" ]]; then
    echo "Backup created: ${PLUGIN_BACKUP}"
  fi
  if [[ -n "${MARKETPLACE_BACKUP}" ]]; then
    echo "Marketplace backup created: ${MARKETPLACE_BACKUP}"
  fi
  echo "Restart Codex to load the plugin."
}

main "$@"
