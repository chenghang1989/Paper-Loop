#!/bin/bash
# PostToolUse hook: check LaTeX compilation after .tex file edits
#
# Install by adding to your project or global settings.json:
#
# "hooks": {
#   "PostToolUse": [
#     {
#       "matcher": "Edit",
#       "hooks": [
#         {
#           "type": "command",
#           "command": "/path/to/paper-loop-plugin/hooks/check-latex.sh"
#         }
#       ]
#     },
#     {
#       "matcher": "Write",
#       "hooks": [
#         {
#           "type": "command",
#           "command": "/path/to/paper-loop-plugin/hooks/check-latex.sh"
#         }
#       ]
#     }
#   ]
# }

# Claude Code passes the tool call as JSON on stdin.
FILE_PATH=$(python3 -c '
import json, sys
try:
    print(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))
except Exception:
    pass
')

case "$FILE_PATH" in
  *.tex) ;;
  *) exit 0 ;;
esac

command -v latexmk >/dev/null 2>&1 || exit 0

# Find the main file: next to the edited file, or one or two levels up
DIR=$(dirname "$FILE_PATH")
MAIN_FILE=""
for CANDIDATE in "$DIR" "$DIR/.." "$DIR/../.."; do
  for NAME in main.tex mainCN.tex; do
    # Prefer the main file that was edited, if both languages exist
    if [ -f "$CANDIDATE/$NAME" ]; then
      if [ -z "$MAIN_FILE" ] || [ "$NAME" = "$(basename "$FILE_PATH")" ]; then
        LATEX_DIR="$CANDIDATE"
        MAIN_FILE="$NAME"
      fi
    fi
  done
  [ -n "$MAIN_FILE" ] && break
done
[ -n "$MAIN_FILE" ] || exit 0

cd "$LATEX_DIR" || exit 0

# Chinese manuscripts usually need XeLaTeX
ENGINE="-pdf"
if grep -qE 'ctex|xeCJK|fontspec' "$MAIN_FILE"; then
  ENGINE="-xelatex"
fi

# Keep latexmk's own exit status; piping it into tail would hide failures
OUTPUT=$(latexmk "$ENGINE" -interaction=nonstopmode -halt-on-error "$MAIN_FILE" 2>&1)
STATUS=$?

if [ "$STATUS" -ne 0 ]; then
  {
    echo "LaTeX compilation failed for $MAIN_FILE:"
    echo "$OUTPUT" | grep -E -A3 '^!' | head -20
    echo "Run 'latexmk $ENGINE $MAIN_FILE' in $LATEX_DIR for the full output."
  } >&2
  # Exit code 2 shows the message to Claude
  exit 2
fi
