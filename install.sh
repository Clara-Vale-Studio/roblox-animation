#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd -P)"
target="${1:-codex}"
studio="${2:-$HOME/roblox-animation-studio}"
case "$target" in
  codex) dirs=("$HOME/.agents/skills") ;;
  claude) dirs=("$HOME/.claude/skills") ;;
  both) dirs=("$HOME/.agents/skills" "$HOME/.claude/skills") ;;
  antigravity) dirs=("$studio/.agents/skills") ;;
  studio) dirs=() ;;
  *) echo "Usage: bash install.sh [codex|claude|both|antigravity|studio] [new-studio-path]" >&2; exit 2 ;;
esac
if [[ $# -gt 2 ]]; then echo "Expected a target and an optional studio path." >&2; exit 2; fi
if [[ ( -e "$studio" || -L "$studio" ) && ! -f "$studio/.roblox-animation-setup-pending" ]]; then
  echo "Studio already exists. Choose a fresh path or run bash scripts/setup.sh inside the existing studio." >&2
  exit 1
fi
if [[ "$target" != studio ]]; then
  for dir in "${dirs[@]}"; do
    dest="$dir/roblox-animation"
    if [[ -e "$dest" || -L "$dest" ]]; then
      echo "Existing skill at $dest. Choose studio mode to skip skill installation." >&2
      exit 1
    fi
  done
fi
bash "$root/template/scripts/setup.sh" --check
mkdir -p "$(dirname "$studio")"
if [[ ! -f "$studio/.roblox-animation-setup-pending" ]]; then
  mkdir "$studio"
  touch "$studio/.roblox-animation-setup-pending"
  cp -R "$root/template/." "$studio/"
fi
(
  cd "$studio"
  bash scripts/setup.sh
)
if [[ "$target" != studio ]]; then
  for dir in "${dirs[@]}"; do
    mkdir -p "$dir"
    dest="$dir/roblox-animation"
    mkdir "$dest"
    cp -R "$root"/{SKILL.md,references,template,LICENSE} "$dest/"
    echo "Installed $dest"
  done
fi
cd "$studio"
unlink .roblox-animation-setup-pending
printf 'Studio ready in %s\nRun the demo with\n  cd %q && .venv/bin/python scripts/produce.py echo --reuse\n' "$PWD" "$PWD"
