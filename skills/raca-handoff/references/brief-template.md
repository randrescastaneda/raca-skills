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
Starting branch: <branch to merge back into, if using git>
Base commit: <short id, or "not a git repository">
Earlier uncommitted work: <paths to protect, or "none">
Work branch: handoff/<task> (or none without git)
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
- <paths or folders inside the work folder> and the exact log named above.
  Everything else is read-only for this task.

## Out of scope
- <Things that look related but must not be touched.>
- Files that belong to other tasks listed above.

## Stop and write instead of guessing when
- A step's check fails twice after a fix attempt.
- A step needs a file, package or decision the brief does not mention.
- Something in the project contradicts this brief.
- <Anything specific to this work.>

## How to work
1. Read the log if it exists. If another executor is running or the
   task is finished, return without changing the log. For a stopped task, resume after the last step marked
   done. Create the log if missing and mark it running before work starts.
2. Work only in the work folder, except for that log. In git, use
   `handoff/<task>`: if the work folder is a worktree, the branch is already
   there; otherwise create it from the base commit, or switch to it if it
   exists for this task. Stop if the branch belongs to other work.
   Check for existing edits before changing files. Protect earlier work.
   If you cannot separate it from this step, stop and record why.
   In git, commit only this step’s changes after each finished step with the
   message `handoff step <n>: <short name>`. Never push, never merge, never
   rewrite history.
3. Change only the files this brief allows. If you must touch another file, say
   which and why in the log.
4. Update the log after each step. When you stop, set its first line to
   finished if all steps are complete, or stopped with the reason below.

## Log format
First line: running | finished | stopped. Then, for each step:
- Step <n>: done | partly | not done | stopped
- Files changed: <paths>
- Check result: <what you ran and what it showed>
- Notes or questions: <anything the reviewer should know>

End with a short summary: what is done, what is not, and why.
```
