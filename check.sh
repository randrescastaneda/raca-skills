#!/bin/bash
# Checks that every skill in skills/ follows the rules in AGENTS.md, then
# builds the skill catalog, which checks every public guide.
# Exit code 0 = all good, 1 = at least one FAIL. Warnings do not fail.
#
# Usage: ./check.sh

set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ERR=0
WARN=0
fail() { echo "FAIL  $1"; ERR=$((ERR + 1)); }
warn() { echo "warn  $1"; WARN=$((WARN + 1)); }

# Lines between the first two "---" of a SKILL.md.
frontmatter() {
  awk 'NR==1 && $0!="---" {exit} NR>1 && $0=="---" {exit} NR>1 {print}' "$1"
}

# Value of one top-level frontmatter field. Handles quotes and
# multi-line values (the ">" and "|" styles).
field() {
  frontmatter "$1" | awk -v k="$2" '
    $0 ~ "^" k ":" { on=1; sub("^" k ":[ ]*", ""); sub(/^[>|][-+]?[ ]*$/, ""); v=$0; next }
    on && /^[A-Za-z_-]+:/ { on=0 }
    on { v = v " " $0 }
    END { gsub(/^[ \t]+|[ \t]+$/, "", v); gsub(/^["\047]|["\047]$/, "", v); print v }'
}

shopt -s nullglob
COUNT=0
for d in "$REPO"/skills/*/; do
  d="${d%/}"
  n="$(basename "$d")"
  COUNT=$((COUNT + 1))

  case "$n" in raca-*) ;; *) fail "$n: folder name must start with raca-"; continue ;; esac

  f="$d/SKILL.md"
  [ -f "$f" ] || { fail "$n: SKILL.md is missing"; continue; }
  [ "$(head -n 1 "$f")" = "---" ] || { fail "$n: SKILL.md must start with a --- frontmatter block"; continue; }

  name="$(field "$f" name)"
  desc="$(field "$f" description)"
  [ "$name" = "$n" ] || fail "$n: name is '$name' but must equal the folder name"
  if [ -z "$desc" ]; then
    fail "$n: description is missing"
  else
    words="$(echo "$desc" | wc -w | tr -d ' ')"
    [ "$words" -le 60 ] || fail "$n: description has $words words (max 60)"
  fi

  lines="$(wc -l < "$f" | tr -d ' ')"
  [ "$lines" -le 200 ] || warn "$n: SKILL.md has $lines lines; move detail into references/"

  grep -qE "^\| *\`$n\` *\|" "$REPO/README.md" || fail "$n: no row in the README skills table"

  # Rule 4: a skill that runs only when typed needs the Codex setting too,
  # and every example in its public guide must start it by name.
  if [ "$(field "$f" disable-model-invocation)" = "true" ]; then
    grep -qE '^[[:space:]]+allow_implicit_invocation:[[:space:]]*false' "$d/agents/openai.yaml" 2>/dev/null ||
      fail "$n: runs only when typed, so agents/openai.yaml needs allow_implicit_invocation: false"
    guide="$d/references/public-guide.json"
    if [ -f "$guide" ]; then
      bad="$(python3 -c '
import json, sys
run = "/" + sys.argv[2]
for e in json.load(open(sys.argv[1], encoding="utf-8"))["examples"]:
    if e["prompt"] != run and not e["prompt"].startswith(run + " "):
        print("    " + e["title"])
' "$guide" "$n" 2>&1)" || bad="    could not read the guide: $bad"
      [ -z "$bad" ] || fail "$n: these guide examples do not start with /$n:"$'\n'"$bad"
    fi
  fi

  hits="$(grep -rnIE '/Users/|@worldbank\.org|gh[pousr]_[A-Za-z0-9]{20,}|(api[_-]?key|password|secret)[[:space:]]*[:=][[:space:]]*[^[:space:]]' "$d" | head -3)"
  [ -z "$hits" ] || fail "$n: private detail found (personal path, work email, or secret):"$'\n'"$hits"

  # Rule 10: a version written in a skill goes stale at the next release.
  hits="$(grep -rnIiEo '\b((opus|sonnet|haiku|fable|sol|terra|luna|astra|gemini[ -](neon|carbon|hydrogen))[ -]v?[0-9]+([.-][0-9]+)*|(gpt|gemini|grok|mai[ -]code)[ -][0-9][a-z0-9.-]*)\b' "$d" | head -5)"
  [ -z "$hits" ] || fail "$n: model version number found; write the model name alone (AGENTS.md, rule 10):"$'\n'"$hits"
done

# README rows that point to a skill that no longer exists.
while IFS= read -r row; do
  [ -d "$REPO/skills/$row" ] || fail "README lists $row but skills/$row does not exist"
done < <(grep -oE '^\| *`raca-[a-z0-9-]+`' "$REPO/README.md" | grep -oE 'raca-[a-z0-9-]+')

# The skill catalog (written to dist/, which git ignores).
out="$(python3 "$REPO/site/build.py" 2>&1)" || fail "$out"
out="$(python3 -B "$REPO/site/test_catalog.py" 2>&1)" || fail "$out"

echo "Checked $COUNT skill(s): $ERR failure(s), $WARN warning(s)."
[ "$ERR" -eq 0 ]
