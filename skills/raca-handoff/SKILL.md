---
name: raca-handoff
description: Hand planned work from one coding agent to another (Claude Code to Codex, or back) when one runs low on its usage limit. Proposes tasks or takes the ones I name, writes self-contained briefs (several can run in parallel), tracks them, and reviews the work. Use only when I type raca-handoff. Not for planning from scratch.
disable-model-invocation: true
---

# Handoff

I am an economist, not a software engineer. I use two coding agents, Claude
Code and Codex. Each has its own weekly usage limit. When one runs low, I want
the other to do the work the first one planned, and then the first one checks
it. That way I keep working and spend the scarce limit only on planning and
review.

The agent that writes briefs is the **planner**. The agent that does the work
is the **executor**. Either one can be Claude Code or Codex, and there can be
several executors at once, one per task.

The executor remembers nothing of our conversation. Its brief is all it gets,
so everything it needs must be in the brief or in a file the brief names.

## Files

Everything lives in `.handoff/` in the project:
- `.handoff/<task>/brief.md` and `.handoff/<task>/log.md`, one folder per
  task. `<task>` is a short name such as `tests-weights` or `docs-readme`.
- `.handoff/done/` for finished or replaced tasks.

Before writing briefs in git, add `.handoff/` to the local exclude file
(`git rev-parse --git-path info/exclude`). Verify git ignores the briefs
and logs. If already tracked or still exposed, stop and tell me.

## Pick the mode

Type `/raca-handoff` in Claude Code or `$raca-handoff` in Codex, then:
- nothing: **write**. Assess the work and propose what to hand off.
- words that describe work ("write the tests", "the data cleaning", "run the
  pipeline and report the errors", "two tasks: docs and tests"): **write**,
  limited to that work.
- `status`: list every task with its state from its log. Read only the logs.
- `review` or `review <task>`: **review** all finished tasks, or one.
- `continue <task>`: first confirm the executor has stopped. Never start
  another executor on a running task. For a stopped task read its
  brief and log, start after the last step marked done, and follow the brief
  as an executor would.

## Write mode

Every token spent here comes from the limit that is running out. Work from
what this conversation already knows. Do not reread the project to write
briefs; open a file only to confirm a path or a name you are unsure of.

### 1. Propose the tasks

If I named the work, use it. If I typed nothing, look at where the work
stands (the plan we agreed, the open to-do items, the last changes) and
propose what an executor could do.

Hand off work that is clear enough to follow without judgment: code to a
settled design, the same change in many places, tests, docs, running checks
and fixing what they report, running a pipeline and reporting what fails.
Keep decisions not yet made, unclear requirements and anything that needs
me. Settle those with me now, in one short question each, or list them as
"stays with you".

Then group the work into tasks:
- One task when the work is small or each part needs the one before.
- Several tasks when the parts are independent: no task needs another's
  result, and **no two tasks change the same file**. Only these can run in
  parallel. If two parts touch the same file, put them in one task or order
  them ("start B after A is accepted").

Show me a short table: task name, what it does, number of steps, files it
touches, parallel or after which task. Add what stays with me. Wait for my
OK before writing anything.

### 2. Protect the starting point

In a git repository:
- Check `git status`. If there are changes not yet committed, tell me and
  recommend committing them first, so the review can tell earlier work from
  the executor's. Do not commit without my OK. If work stays uncommitted,
  identify it in the brief and explain what the task copy will include.
  Parallel copies start at the recorded commit.
- Record the starting branch and the current
  commit (its short id) as the **base**. For a task that must wait, use
  the base after its prerequisite is accepted. Prepare that task then.
- One task: the executor works in the project folder on its own branch
  `handoff/<task>`.
- Several parallel tasks: create one **worktree** per task (a second working
  copy of the project on its own branch) with
  `git worktree add <path> -b handoff/<task> <base>`. Put worktrees outside
  the project, in the folder my own instructions name for worktrees; if
  none is named, ask me. Two executors in one folder would overwrite each
  other's work.

Not a git repository: say that the review will rely on the executors' logs
alone and be weaker, recommend a copy of the folder first, and allow only one
task at a time.

### 3. Write each brief

Create `.handoff/<task>/brief.md` from `references/brief-template.md`. If
that task folder already exists, move it to `.handoff/done/<date>-<task>/`
first. Never move a running task or overwrite an archive. Check that the
executor can read the brief and write the named log, even from another
working copy. If not, stop before handing it over and explain what is missing.

What makes a brief work:
- **Self-contained.** State each decision and its reason; the executor
  cannot ask "why" and will otherwise undo choices it does not understand.
  Name the files with project rules (AGENTS.md, CLAUDE.md, style guides)
  instead of copying them.
- **Small steps with a check.** Each step changes few files and ends with a
  check the executor can run or see: a test, a command and its expected
  output, a line that must exist. A step without a check cannot be reviewed.
- **Exact names.** File paths, function names, column names, commands. Vague
  words ("clean up", "improve") make the executor guess.
- **Clear limits.** The files it may change, what is out of scope, and when
  to stop and write instead of guessing. A stopped executor costs little; a
  wrong guess costs a review and a redo.
- **Short.** One to three screens. Longer usually means the work is not
  settled yet.

### 4. Hand them over

For each task, give me the prompt to paste, in its own code block, with full
paths:

```
Read <project>/.handoff/<task>/brief.md and carry it out in <work folder>.
Follow its rules exactly. Record your progress in
<project>/.handoff/<task>/log.md.
```

Say which prompts can go into separate executor sessions at the same time,
and which must wait. End with what stays with me and how to check progress
and finished work. Use `status` and `review` after `$raca-handoff` in Codex
or `/raca-handoff` in Claude Code.

## Review mode

This also spends the planner's scarce limit, so read only what the review
needs. Review tasks one at a time, in the order they were meant to finish.

1. Read the task's brief and log. If either is missing, say so and skip it.
   Skip running tasks and point stopped tasks to `continue`. In git, check the task
   folder and branch against the brief before testing or accepting. If
   there are uncommitted changes, report them and pause that review.
2. In git, note the task's current commit. See what changed with
   `git diff --stat <base>..handoff/<task>`, then open the
   diff only for files tied to a step, and any changed file the brief does
   not allow. Without git: read the files the log lists.
3. Run the brief's checks in the task's work folder. Ask before a slow
   check (more than a few minutes). If a check would change files, ask first
   unless I requested those changes. Say which checks you skipped and why.
4. Judge each step: **Done** (check passes, change matches), **Partly** (say
   what is missing), **Wrong** (done differently; say how and whether it
   matters), **Not done** (give the reason from the log). Flag changes
   outside the allowed files and questions the executor left in its log.
5. Report per task: one line verdict, a table of steps with status and
   reason, numbered problems to fix, open questions. With several tasks,
   start with one line per task.
6. Offer the next move per task and wait for my answer:
   - fix it here (small fixes, costs planner tokens). Follow the brief's
     rules for changes and commits in the task's work folder. Review again before
     offering to accept the fixes.
   - round two: move the task folder to `.handoff/done/` and write a new
     brief with only the fixes, same branch and work folder. Keep the original
     base and starting branch. Link the archived brief and log. Before accepting,
     review the full change against both briefs, including the original checks;
   - accept: without git, acknowledge the work in place. With git, check
     that the task branch still points to the commit I approved. If it
     changed, review again and ask for a new OK. Otherwise switch to the
     recorded starting branch and merge the approved task commit into it,
     one task at a time, only on my OK. Switch and merge in the main
     project folder. If a merge conflicts, stop and tell me. After the
     merge, offer to remove the task's worktree and branch, and move its
     folder to `.handoff/done/`. Never push.

Do not change any file during the review itself unless I ask.
