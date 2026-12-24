#!/bin/bash
# The guard of a coordinated project. It lets one session at a time take a
# workstream, holds the pause and the owner's answers, and gives out work
# only while the agreement in AGENTS.md is word for word what the owner
# approved. A yes counts for the text the owner saw, and for nothing else.
#
# Usage (run it with bash):
#   coordinate.sh check    <project>                    may a session work here? prints the agreement
#   coordinate.sh status   <project>                    pause, agreement, claims
#   coordinate.sh take     <project> <workstream> <session> <task> <version>
#   coordinate.sh touch    <project> <workstream> <session>
#   coordinate.sh release  <project> <workstream> <session>
#   coordinate.sh takeover <project> <workstream> <old session> <old updated> <session> <task> <version>
#   coordinate.sh ask      <project> <state file> <question>   fix its text, before the owner sees it
#   coordinate.sh answers  <project> [<question>]       what the owner decided
# Only on the owner's own words, in this conversation:
#   coordinate.sh pause    <project> <why>
#   coordinate.sh resume   <project>
#   coordinate.sh answer   <project> <state file> <question> <the owner's words>
#   coordinate.sh approve  <project> <file with the agreement as the owner saw it>
#
# <project>  the main project folder, never a second working copy.
# <session>  a name nobody else has: "t3 thread 1a2b, 2027-01-05T14:00Z".
# <version>  the number that check printed with the agreement. It shows that
#            the session has read the text that counts now.
# <question> its number: "Q3".
# Two workstream names have a meaning: "records" is the right to edit shared
# files, "overview" the right to write the report. Both work during a pause.
# Exit code: 0 done, 1 refused (the reason is printed), 2 wrong usage.
#
# Limits: it works between sessions on one computer. It does not notice an
# older .coordinate folder that is put back under the same agreement. It
# catches mistakes and changes that come from outside. It is not a wall
# against a program with full access to the computer.

set -u
usage() { sed -n '/^# Usage/,/^#$/p' "$0" >&2; exit 2; }
refuse() { echo "REFUSED: $1"; exit 1; }
[ $# -ge 2 ] || usage
case "$1" in check|status|take|touch|release|takeover|ask|answers|pause|resume|answer|approve) ;; *) usage ;; esac
project="$(cd -P -- "$2" 2>/dev/null && pwd -P)" || { echo "No such folder: $2" >&2; exit 2; }

# In git, a linked working copy has its own old copy of the records.
if git -C "$project" rev-parse --git-dir >/dev/null 2>&1; then
  common="$(cd "$project" && cd -P -- "$(git rev-parse --git-common-dir)" && pwd -P)"
  own="$(cd "$project" && cd -P -- "$(git rev-parse --git-dir)" && pwd -P)"
  [ "$common" = "$own" ] || refuse "this is a second working copy. Use the main project folder, near $common"
fi

# One change at a time. The computer frees this lock when the process
# ends, also after a crash.
case "$1" in check|status|answers) ;; *)
  if [ -z "${RACA_COORDINATE_LOCKED:-}" ]; then
    mkdir -p "$project/.coordinate/claims" || refuse "cannot write in $project/.coordinate"
    command -v perl >/dev/null || refuse "perl is missing, so claims cannot be made safely"
    export RACA_COORDINATE_LOCKED=1
    exec perl -e 'use Fcntl ":flock"; $^F = 255; my $f = shift; open(my $h, ">>", $f) or die "no lock file\n";
      flock($h, LOCK_EX) or die "no lock\n"; exec @ARGV or die "cannot start\n";' \
      "$project/.coordinate/lock" bash "$0" "$@"
  fi ;;
esac

action="$1"; shift 2
base="$project/.coordinate/claims"
paused="$project/.coordinate/paused"
asked="$project/.coordinate/questions"
mark="$project/.coordinate/approved"
# What the owner approved, was asked and answered is kept outside the project,
# where a change that arrives with the project's files cannot reach it. An app
# may forbid writing there: then a question and a pause are kept only inside.
kept="${RACA_COORDINATE_HOME:-$HOME/.agents/raca-coordinate}/$(basename "$project" | tr -c 'A-Za-z0-9._\n-' '_')-$(printf '%s' "$project" | cksum | cut -d' ' -f1)"

now() { date -u +%Y-%m-%dT%H:%M:%SZ; }
one_line() { printf '%s' "$1" | tr '\r\n' '  '; }
keep() {   # folder, name inside it; the text comes in. Afterwards the old or the new text is there, whole
  { mkdir -p "$(dirname "$1/$2")" && cat > "$1/new" && mv -f "$1/new" "$1/$2"; } 2>/dev/null
}
asked_text() {   # question; prints the text that was asked, or nothing. Fails if it is there and cannot be read
  local f; for f in "$kept/questions/$1" "$asked/$1"; do [ ! -e "$f" ] || { cat "$f" 2>/dev/null; return; }; done
}
pause_text() {   # prints why the project is paused, or nothing; kept in two places, one is enough
  local f; for f in "$paused" "$kept/paused"; do [ ! -e "$f" ] || { echo "PAUSED. $(cat "$f")"; return; }; done
}
agreement() {   # file; prints the marked section, or nothing if it is not there exactly once
  tr -d '\r' < "$1" 2>/dev/null | awk '
    /^<!-- raca-coordinate:start -->$/ { s++; on = 1 }
    on { text = text $0 "\n" }
    /^<!-- raca-coordinate:end -->$/ { e++; on = 0 }
    END { if (s == 1 && e == 1) printf "%s", text }'
}
# Read once per run: what is checked, printed and written down is one text,
# also if somebody edits the file at this moment.
text="$(agreement "$project/AGENTS.md")"
version="$(printf '%s\n' "$text" | cksum | cut -d' ' -f1)"
agreement_problem() {   # prints what is wrong with the agreement, or nothing
  if [ -z "$text" ]; then echo "AGENTS.md has no agreement, or not exactly one"
  elif [ ! -f "$kept/agreement.md" ]; then echo "the owner has not approved an agreement for this folder on this computer"
  elif [ "$text" != "$(cat "$kept/agreement.md")" ]; then
    echo "the agreement differs from the text the owner approved. Do not repair it. Ask the owner to type raca-coordinate change. Approved text: $kept/agreement.md"
  elif [ "$(cat "$mark" 2>/dev/null)" != "$version" ]; then
    echo "the folder .coordinate was emptied or put back, so claims, a pause and open questions may be lost. Follow commands.md, \"The guard lost its folder\""
  fi
}
may_work() {   # workstream
  local problem why
  [ "$1" = records ] && return    # closing, pausing and answering always work
  problem="$(agreement_problem)"; [ -z "$problem" ] || refuse "$problem"
  why="$(pause_text)"; [ "$1" = overview ] || [ -z "$why" ] || refuse "the owner paused this project. Start nothing new; close if you were working. $why"
}
value() { sed -n "s/^$2: //p" "$base/$1" 2>/dev/null | head -1; }
write() {   # workstream, session, start, task, agreement version
  printf 'session: %s\nstarted: %s\nupdated: %s\nagreement: %s\ntask: %s\n' \
    "$(one_line "$2")" "$3" "$(now)" "$5" "$(one_line "$4")" > "$project/.coordinate/new" &&
    mv -f "$project/.coordinate/new" "$base/$1" || refuse "cannot write in $base"
}
show() { echo "$1 | session: $(value "$1" session) | started: $(value "$1" started) | updated: $(value "$1" updated) | task: $(value "$1" task)"; }
name() {
  case "$1" in ''|.*|*[!A-Za-z0-9._-]*)
    echo "Use only letters, numbers, dots, _ and - in a workstream name." >&2; exit 2 ;;
  esac
}
question_name() {
  [[ "$1" =~ ^Q[0-9]+$ ]] || { echo "A question is named by its number, such as Q3." >&2; exit 2; }
}
question_in() {   # state file, question; prints it as it stands there
  local file="$1"; case "$file" in /*) ;; *) file="$project/$file" ;; esac
  tr -d '\r' < "$file" 2>/dev/null | awk -v q="### $2." 'index($0, q) == 1 { on = 1; print; next } /^#/ { on = 0 } on'
}
has_read() {   # workstream, version
  [ "$1" = records ] || [ "$2" = "$version" ] ||
    refuse "this is not the version of the agreement that counts now. Run check, read the text it prints, and give its version number"
}
held_by() {   # workstream, session
  [ -f "$base/$1" ] || refuse "nobody holds this workstream."
  [ "$(value "$1" session)" = "$(one_line "$2")" ] || refuse "held by another session. $(show "$1")"
}

# An old answer that cannot be read must never look like no answer.
history=""
case "$action" in ask|answer|answers)
  [ ! -e "$kept/answers.md" ] || history="$(cat "$kept/answers.md" 2>/dev/null)" || refuse "cannot read $kept/answers.md. Nothing was changed" ;;
esac

case "$action" in
  check)
    may_work any
    echo "OK. Not paused. Agreement version: $version. The owner approved this text:"
    printf '%s\n' "$text" ;;
  status)
    why="$(pause_text)"; echo "${why:-Not paused.}"
    problem="$(agreement_problem)"; echo "Agreement: ${problem:-as approved, version: $version}."
    echo "Kept outside the project: $kept"
    found=0; for f in "$base"/*; do [ -f "$f" ] && { show "${f##*/}"; found=1; }; done
    [ "$found" = 1 ] || echo "No claims." ;;
  take)
    [ $# -eq 3 ] || [ $# -eq 4 ] || usage; [ -n "$2" ] || usage; name "$1"; may_work "$1"; has_read "$1" "${4:-}"
    [ ! -f "$base/$1" ] || refuse "already taken. $(show "$1")"
    write "$1" "$2" "$(now)" "$3" "$version"; echo "TAKEN: $(show "$1")" ;;
  touch)
    [ $# -eq 2 ] || usage; name "$1"; held_by "$1" "$2"; may_work "$1"
    [ "$1" = records ] || [ "$(value "$1" agreement)" = "$version" ] ||
      refuse "the owner changed the agreement after this session started. Close; a new session continues with the new text"
    write "$1" "$2" "$(value "$1" started)" "$(value "$1" task)" "$(value "$1" agreement)"; echo "UPDATED: $(show "$1")" ;;
  release)
    [ $# -eq 2 ] || usage; name "$1"; held_by "$1" "$2"
    rm -f "${base:?}/${1:?}" && echo "RELEASED: $1" ;;
  takeover)
    [ $# -eq 5 ] || [ $# -eq 6 ] || usage; [ -n "$4" ] || usage; name "$1"; held_by "$1" "$2"; may_work "$1"; has_read "$1" "${6:-}"
    [ "$(value "$1" updated)" = "$3" ] || refuse "it was active after you looked. $(show "$1")"
    write "$1" "$4" "$(now)" "$5" "$version"; echo "TAKEN OVER from \"$2\": $(show "$1")" ;;
  pause)
    [ $# -eq 1 ] || usage
    printf 'Since %s: %s\n' "$(now)" "$(one_line "$1")" > "$paused" || refuse "cannot write $paused"
    keep "$kept" paused < "$paused" ||
      echo "Note: no second copy outside the project. The pause ends if .coordinate is emptied."
    pause_text ;;
  resume) rm -f "${paused:?}" "$kept/paused" && echo "RUNNING: the pause is over." || refuse "cannot remove the pause in $kept" ;;
  approve)
    [ $# -eq 1 ] || usage
    [ -n "$text" ] || refuse "AGENTS.md has no agreement, or not exactly one"
    shown="$(agreement "$1")"; [ -n "$shown" ] || refuse "no agreement in $1, the file with the text the owner saw"
    [ "$shown" = "$text" ] || refuse "AGENTS.md does not have the text the owner saw. Find out what changed it"
    [ ! -f "$base/records" ] || refuse "somebody holds the claim records, perhaps for an action the owner allowed under the present agreement. Try again when it is released. $(show records)"
    printf '%s\n' "$shown" | keep "$kept" agreement.md || refuse "cannot write in $kept"
    printf '%s\n' "$version" > "$mark" || refuse "cannot write $mark"
    echo "RECORDED as approved: $kept/agreement.md" ;;
  ask)
    [ $# -eq 2 ] || usage; question_name "$2"
    question="$(question_in "$1" "$2")"; [ -n "$question" ] || refuse "no question \"### $2.\" in $1"
    [ "$(grep -c '^Kind: ' <<<"$question")" = 1 ] && grep -Eq '^Kind: (decision|one action)$' <<<"$question" ||
      refuse "$2 needs one line \"Kind: decision\" or \"Kind: one action\""
    [ ! -f "$kept/agreement.md" ] || [ -f "$mark" ] || refuse "$(agreement_problem)"   # the numbers in use are lost
    before="$(asked_text "$2")" || refuse "cannot read the kept text of $2"
    if [ -n "$before" ]; then
      [ "$question" = "$before" ] || refuse "$2 was asked with another text. Close it, and ask with a new number"
    else
      ! grep -q "^## $2, " <<<"$history" || refuse "$2 was answered before. Ask with a new number"
    fi
    printf '%s\n' "$question" | keep "$project/.coordinate" "questions/$2" || refuse "cannot write in $asked"
    printf '%s\n' "$question" | keep "$kept" "questions/$2" ||
      echo "Note: no second copy outside the project. The question is lost if .coordinate is emptied."
    echo "ASKED: $2. Show the owner this whole text. An answer counts for it only:"; printf '%s\n' "$question" ;;
  answer)
    [ $# -eq 3 ] && [ -n "$3" ] || usage; question_name "$2"
    question="$(asked_text "$2")" || refuse "cannot read the kept text of $2"
    [ -n "$question" ] || refuse "the text of $2 was not fixed with ask before the owner saw it. Ask with a new number, and show the owner the whole question"
    now_there="$(question_in "$1" "$2")"
    [ -z "$now_there" ] || [ "$question" = "$now_there" ] || refuse "$2 in $1 is not the text that was asked. Close it, and ask with a new number"
    ! grep -q '^Kind: one action$' <<<"$question" || refuse "$2 allows one action. That yes is never stored: carry it out in this conversation, or it ends (commands.md)"
    printf '%s\n' "$question" | keep "$kept" "questions/$2" || refuse "cannot write in $kept"
    # Last, so that an answer counts only if all of this worked.
    { [ -z "$history" ] || printf '%s\n\n' "$history"
      printf '## %s, answered %s\nThe owner: %s\n' "$2" "$(now)" "$(one_line "$3")"; printf '%s\n' "$question" | sed 's/^/> /'; } |
      keep "$kept" answers.md || refuse "cannot write in $kept"
    echo "RECORDED: $2, \"$(one_line "$3")\", as the answer to this text:"; printf '%s\n' "$question" ;;
  answers)
    [ $# -le 1 ] || usage; [ $# -eq 0 ] || question_name "$1"
    [ -n "$history" ] || refuse "no answers are recorded for this folder on this computer"
    found="$(awk -v q="${1:-}" '/^## / { on = (q == "" || index($0, "## " q ",") == 1) } on' <<<"$history")"
    [ -n "$found" ] || refuse "no answer to $1 is recorded"
    printf '%s\n\nWith several answers to one question, the last one counts.\n' "$found" ;;
  *) usage ;;
esac
