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

# Only run if the tool input references a .tex file
if ! echo "$TOOL_INPUT" 2>/dev/null | grep -q '\.tex'; then
  exit 0
fi

# Find the latex directory
if [ -d "latex" ]; then
  LATEX_DIR="latex"
elif [ -d "../latex" ]; then
  LATEX_DIR="../latex"
else
  exit 0
fi

# Determine the main file
if [ -f "$LATEX_DIR/main.tex" ]; then
  MAIN_FILE="main.tex"
elif [ -f "$LATEX_DIR/mainCN.tex" ]; then
  MAIN_FILE="mainCN.tex"
else
  exit 0
fi

# Try to compile (quick check, nonstopmode)
cd "$LATEX_DIR"
OUTPUT=$(latexmk -pdf -interaction=nonstopmode -halt-on-error "$MAIN_FILE" 2>&1 | tail -20)

if [ $? -ne 0 ]; then
  echo "LaTeX compilation warning — errors detected:"
  echo "$OUTPUT" | grep -E "^!" | head -5
  echo ""
  echo "Run 'latexmk -pdf $MAIN_FILE' in latex/ for full output."
fi
