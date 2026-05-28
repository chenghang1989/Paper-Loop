#!/bin/bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
DIST_DIR="${REPO_ROOT}/dist"
BUILD_DIR="${DIST_DIR}/.build/paper-loop-codex-macos"
PACKAGE_PLUGIN_DIR="${BUILD_DIR}/paper-loop"
ZIP_PATH="${DIST_DIR}/paper-loop-codex-macos.zip"

copy_path() {
  local rel="$1"
  local src="${REPO_ROOT}/${rel}"
  local dst="${PACKAGE_PLUGIN_DIR}/${rel}"

  mkdir -p "$(dirname "${dst}")"
  if [[ -d "${src}" ]]; then
    ditto "${src}" "${dst}"
  else
    cp "${src}" "${dst}"
  fi
}

require_command() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 1
  fi
}

main() {
  require_command ditto
  require_command zip

  rm -rf "${BUILD_DIR}"
  mkdir -p "${PACKAGE_PLUGIN_DIR}"
  mkdir -p "${DIST_DIR}"

  copy_path ".codex-plugin"
  copy_path "codex"

  cp "${REPO_ROOT}/install/install-plugin.sh" "${BUILD_DIR}/install-plugin.sh"
  chmod +x "${BUILD_DIR}/install-plugin.sh"
  cp "${REPO_ROOT}/INSTALL.md" "${BUILD_DIR}/INSTALL.md"

  rm -f "${ZIP_PATH}"
  (
    cd "${BUILD_DIR}"
    zip -qry "${ZIP_PATH}" paper-loop install-plugin.sh INSTALL.md
  )

  echo "Built distribution: ${ZIP_PATH}"
}

main "$@"
