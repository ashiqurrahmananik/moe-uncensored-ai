#!/usr/bin/env bash
# MoE Uncensored AI — one-line Linux/macOS installer.
#
#   curl -fsSL https://raw.githubusercontent.com/ashiqurrahmananik/moe-uncensored-ai/main/install.sh | bash
#
# Clones (or updates) the repo into ~/moe-uncensored-ai, checks Python, then
# runs `moe check` so you see what your PC can run before downloading a model.
# Nothing is installed system-wide; delete the folder to remove everything.
set -euo pipefail

REPO="https://github.com/ashiqurrahmananik/moe-uncensored-ai.git"
TARGET="$HOME/moe-uncensored-ai"

command -v git >/dev/null 2>&1 || { echo "git is needed first: install it, then run this again." >&2; exit 1; }

if [ -d "$TARGET/.git" ]; then
  echo "Updating existing install in $TARGET"
  git -C "$TARGET" pull --ff-only
else
  echo "Cloning MoE Uncensored AI into $TARGET"
  git clone "$REPO" "$TARGET"
fi

cd "$TARGET"

PYTHON=""
if command -v python3 >/dev/null 2>&1; then
  PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON="python"
fi
if [ -z "$PYTHON" ]; then
  echo "Python 3.10+ is needed: install it, then run:  $PYTHON -m moe check" >&2
  exit 1
fi

echo ""
echo "Checking this PC (nothing is downloaded yet):"
"$PYTHON" -m moe check || true

echo ""
echo "Next steps:"
echo "  cd ~/moe-uncensored-ai"
echo "  python3 -m moe setup     (pick a model, download it, plan it)"
echo "  python3 -m moe start     (chat UI + local APIs)"
echo "  python3 -m moe agent     (terminal coding agent)"
