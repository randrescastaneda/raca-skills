# The records

Three kinds of record, and no more. Use the project's own files when it
has them, whatever their names. Never keep a second task list.

| Record | Holds | Usual place |
|---|---|---|
| Agreement | Standing permissions, limits, where the records are | A marked section in `AGENTS.md` |
| State file | What is true now and what comes next | `NEXT.md` |
| Task list and log | All the work, and what each session did | What the project has; else the state file and a folder `work-log/` |

They live in the **main project folder** and stay on the branch that folder
has. Work that needs its own branch goes in a separate working copy
(worktree), so the records never change place. Workstreams that own
different files may share the main folder. If their files cannot be kept
apart, make them one workstream. Whether the project is paused, who works
now, and what the owner was asked and decided are **not** in these files: the
guard `coordinate.sh` keeps them, so that putting back an old copy cannot
change them.

**One writer at a time.** Before you change the state file, the task list or
another file that belongs to no workstream (a glossary, the README):

1. `coordinate.sh take <project> records "<your name>" "<why>"`. If it is
   refused, wait a few seconds and try again. After 10 minutes without a
   change in `updated`, it is an old claim: take it over.
2. Read the file again. It may have changed since you last saw it.
3. Change only the lines about your work, save, and
   `coordinate.sh release` at once. Hold it for seconds, not for a task. The
   one exception is an action that the owner allows in this conversation
   (`commands.md`).
4. If `release` is refused, somebody took it over while you were writing.
   Read the file again and check that both changes are there.

Two sessions could otherwise give the same number to two questions, or use
the last session of the day twice.

## The state file

Keep it near one screen, 100 lines at most without the Sessions table. It
holds the present; move what is finished to the log. Leave out a part that is
empty.

```markdown
# What comes next

Rules: AGENTS.md, "Working without the owner". Task list: <file>. Log: <folder>.
**Last report:** <date>, <file>   **Next question number:** Q4

## Workstreams
| Name | Owns (files or folders) | Goal now |
| main | everything | first complete draft |

## Ready, in this order
1. [main] <ID, level, next stage>. Proof: <check/link>. Uses: <decision>. Tried: 0.
   Starts by provider: <reserved/approved, including reviews>.

## Held
- [main] <ID, stage, same counts and evidence as Ready>. Waits for: Q3 | review by <who, possible from when> | <date or event>. Tried: 1.

## Running jobs
- <job>, started <UTC>, how to see if it still runs: <command>, output: <path>.

## Questions for the owner
<see below>

## Approvals
| Decision | Covers | Until |
| Q2 A, 2027-01-05 | missing incomes stay missing, in all tables | changed, or <task> ends |

## Notes between workstreams
- To data, from paper, 2027-01-05: <one line and the record that shows it>.

## Sessions (all of today, and at least the last ten)
| Start (UTC) | Workstream | Task | Result | Record |
```

In "Waits for", name something that the next session can check: a question, a
date, a file. "Until the owner has finished" cannot be checked.

## A question

```markdown
### Q3. <the question in one line>   (asked 2027-01-05)
Kind: decision
Root cause: <why this has to be decided at all>
- A (recommended): <option>. For: <benefit>. Against: <risk>.
- B: <option>. For: ... Against: ...
Undo: <how, or "cannot be undone">. Blocks: <items, or nothing>.
```

- A number is never used twice.
- **Kind** is one of two, written exactly like this. `Kind: decision` is a
  choice that later sessions follow; the answer is stored. `Kind: one action`
  is something done once: always for a push, a merge, a release or a deletion
  that cannot be undone. Name exactly what would be done, with the options
  "go" and "no". That yes is carried out in the conversation where the owner
  gives it, and never kept for later.
- **Fix the text before the owner sees it:**
  `coordinate.sh ask <project> <state file> Q3`. From then on an answer
  counts for that text only, and the guard refuses it if the question in the
  state file has changed. If facts change, retire the old question and any decision
  under `cycle.md` before asking its replacement. No line inside a question starts with `#`,
  because the text ends there.
- One decision per question, in plain words, so that "Q3 A, Q4 no" is a
  complete answer.
- When it is answered (`commands.md`), move the question to the log. A
  decision also gets a line under Approvals.

## A session record

One short file per session in the log, `<UTC start>-<workstream>.md`, about
30 lines. If the project has its own form (a handoff, a lab book), use that.

```markdown
# <task>   (<UTC start>, <workstream>, <app and model>, status: running | done | blocked)
Cycle: <task/revision, decision, stages verified, skips and reasons, next stage>
Shipping: <local, alone or group ID>. <status, question number if any, evidence and outstanding work>
Cost: <starts by provider, usage including coordinator or unknown, remaining limits>
Result: <one or two sentences>
Decisions: <for each that matters: problem, root cause, choice, evidence, effect, how to undo>
Checks: <command or test, and what it gave>. Not run: <which, why>
Review: <who, what they found, how it was settled> or none
Disagreements: <with whom, how evidence settled it> or none
State left: <branch, commit, files changed, not committed, running jobs>
Open: <limits and unknowns; never empty>
Next: <the next action>
```

## What stays out

Passwords, keys, private data, raw conversations. In a public repository,
setup keeps the state file and the log out of git, because they show open
problems and plans to everybody.
