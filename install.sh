#!/bin/bash
# Links every skill in this repo (skills/raca-*) into the skill folders of
# your agents, so each agent sees the same files. Nothing is copied: after
# a `git pull`, every agent has the new version.
#
# Usage:
#   ./install.sh                      link into all agents
#   ./install.sh --dry-run            show what would happen, change nothing
#   ./install.sh --agents claude,codex   link into some agents only
#
# Safe to run more than once. If a real folder or a link to somewhere else
# is in the way, it is moved to a backup folder first, never deleted.

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$HOME/.agents/backup-raca-skills-$STAMP"

# agent name -> skills folder. GitHub Copilot reads ~/.claude/skills and
# ~/.agents/skills, so it needs no folder of its own.
agent_dir() {
  case "$1" in
    claude) echo "$HOME/.claude/skills" ;;
    codex)  echo "$HOME/.agents/skills" ;;
    kilo)   echo "$HOME/.kilo/skills" ;;
    posit)  echo "$HOME/.posit/assistant/skills" ;;
    *) return 1 ;;
  esac
}
ALL_AGENTS="claude,codex,kilo,posit"

DRY=0
AGENTS="$ALL_AGENTS"
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --agents) shift; AGENTS="${1:?--agents needs a list, e.g. claude,codex}" ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

say() { if [ "$DRY" = 1 ]; then echo "[dry-run] $*"; else echo "$*"; fi; }
run() { [ "$DRY" = 1 ] || "$@"; }

shopt -s nullglob
SKILLS=("$REPO"/skills/raca-*/)
if [ ${#SKILLS[@]} -eq 0 ]; then echo "No skills found in $REPO/skills" >&2; exit 1; fi

IFS=',' read -ra LIST <<< "$AGENTS"
for agent in "${LIST[@]}"; do
  dir="$(agent_dir "$agent")" || { echo "Unknown agent: $agent" >&2; exit 2; }
  run mkdir -p "$dir"
  for src in "${SKILLS[@]}"; do
    src="${src%/}"
    name="$(basename "$src")"
    dest="$dir/$name"
    if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ]; then
      say "ok       $agent: $name (already linked)"
      continue
    fi
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      run mkdir -p "$BACKUP/$agent"
      run mv "$dest" "$BACKUP/$agent/$name"
      say "backup   $agent: $name -> $BACKUP/$agent/"
    fi
    run ln -s "$src" "$dest"
    say "linked   $agent: $name"
  done
done
say "Done. Check with: ls -l ~/.claude/skills | grep raca"
