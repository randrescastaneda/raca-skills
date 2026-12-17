# Brief template

Copy this into `.handoff/<task>/brief.md` and fill every part. Delete a part only
if it truly does not apply, and write "none" rather than leaving it empty.

```markdown
# Handoff brief: <short title>

Written by: <planner, e.g. Claude Code> on <date>
For: <executor, e.g. Codex>
Task: <task>
Project folder: <full path>
Work folder: <full path; the project folder, or this task's worktree>
Base commit: <short id, or "not a git repository">
Work branch: handoff/<task>
Log: <project>/.handoff/<task>/log.md
Other tasks running at the same time: <names and their files, or "none">

## Goal
<Two or three sentences: what should be true when the work is done, and why
it matters.>

## Already decided (do not change)
- <Decision> — because <reason>.
- <Option we rejected> — because <reason>.

## Project rules to follow
- Read <AGENTS.md / CLAUDE.md / style guide paths> before starting.
- <Language, packages, code style, anything not written in those files.>
- How to run the checks: <command(s)>.

## Steps
Do them in order. After each step, run its check.

### Step 1: <short name>
- Do: <exact change>
- Files: <paths>
- Check: <command and expected result, or what must be visible>

### Step 2: <short name>
...

## Files you may change
- <paths or folders>. Everything else is read-only for this task.

## Out of scope
- <Things that look related but must not be touched.>
- Files that belong to other tasks listed above.

## Stop and write instead of guessing when
- A step's check fails twice after a fix attempt.
- A step needs a file, package or decision the brief does not mention.
- Something in the project contradicts this brief.
- <Anything specific to this work.>

## How to work
1. If the log named above exists, read it and start after the last step
   marked done. Otherwise create it.
2. Work only in the work folder. In git, work on the branch
   `handoff/<task>`: if the work folder is a worktree, the branch is already
   there; otherwise create it from the base commit, or switch to it if it
   exists. Commit after each finished step with the
   message `handoff step <n>: <short name>`. Never push, never merge, never
   rewrite history.
3. Change only the files this brief allows. If you must touch another file, say
   which and why in the log.
4. When you stop, for any reason, make sure the log is up to date and its
   first line says: running, finished, or stopped.

## Log format
First line: running | finished | stopped. Then, for each step:
- Step <n>: done | partly | not done | stopped
- Files changed: <paths>
- Check result: <what you ran and what it showed>
- Notes or questions: <anything the reviewer should know>

End with a short summary: what is done, what is not, and why.
```
