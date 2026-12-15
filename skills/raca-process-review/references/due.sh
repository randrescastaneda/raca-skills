#!/bin/bash
# Says whether a process review is due in a project. Prints one line when
# it is due, and nothing otherwise. It reads two lines of PROCESS-REVIEW.md
# at the project root:
#   Last review: 2026-12-15, commit 2583a00
#   Due after: 25 commits, 3000 changed lines or 30 days
# The session-start reminder of raca-process-review runs it. Any problem
# means "say nothing", so it can never block a session.
#
# Usage: due.sh [project folder]   (default: $CLAUDE_PROJECT_DIR, else .)

cd "${1:-${CLAUDE_PROJECT_DIR:-.}}" 2>/dev/null || exit 0
root="$(git rev-parse --show-toplevel 2>/dev/null)" || exit 0
f="$root/PROCESS-REVIEW.md"
[ -f "$f" ] || exit 0

last="$(grep -m1 '^Last review:' "$f")"
day="$(grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}' <<<"$last" | head -1)"
hash="$(grep -oE 'commit [0-9a-f]{7,40}' <<<"$last" | cut -d' ' -f2)"
[ -n "$day" ] || exit 0

limits="$(grep -m1 '^Due after:' "$f" | tr -d ',')"
limit() { grep -oE "[0-9]+ $1" <<<"$limits" | grep -oE '^[0-9]+' | head -1; }
max_c="$(limit commits)"; max_c="${max_c:-25}"
max_l="$(limit 'changed lines')"; max_l="${max_l:-3000}"
max_d="$(limit days)"; max_d="${max_d:-30}"

# Count from the recorded commit. If history was rewritten or the branch
# differs, count from the last commit made before the review date.
base="$hash"
if [ -z "$base" ] || ! git merge-base --is-ancestor "$base" HEAD 2>/dev/null; then
  base="$(git rev-list -1 --before="$day 23:59:59" HEAD 2>/dev/null)"
fi
if [ -n "$base" ]; then
  range="$base..HEAD"
else  # no commit before that date: count the whole history
  range=HEAD; base="$(git hash-object -t tree /dev/null)"
fi

commits="$(git rev-list --count "$range" 2>/dev/null)" || exit 0
[ "${commits:-0}" -gt 0 ] || exit 0   # nothing new, nothing to review
lines="$(git diff --shortstat "$base" HEAD 2>/dev/null |
  grep -oE '[0-9]+ (insertion|deletion)' | awk '{s += $1} END {print s + 0}')"
then="$(date -j -f %Y-%m-%d "$day" +%s 2>/dev/null || date -d "$day" +%s 2>/dev/null)" || exit 0
days=$(( ($(date +%s) - then) / 86400 ))

if [ "$commits" -ge "$max_c" ] || [ "$lines" -ge "$max_l" ] || [ "$days" -ge "$max_d" ]; then
  echo "Process review due: $commits commits, $lines changed lines and $days days" \
    "since the last one ($day); the limits are $max_c commits, $max_l lines or" \
    "$max_d days. Mention this once, in one line at the end of your first reply," \
    "and ask the owner whether to run /raca-process-review. Do not start it" \
    "yourself: it runs only when typed."
fi
exit 0
