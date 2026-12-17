# Running contestants on each platform

Read this in Steps 3 and 4. The method is the same everywhere. Only the way
to start a helper on a chosen model, and to read its token count, changes.

## Folders and names

```
.model-fit/<date>/            (in the project; excluded from git)
  plan.md, lock.txt, key.json, report.md
  tasks/   <task>-checklist.md, <task>-reference.*
  runs/<code>/   meta.json, note.md, changes.diff (copied in after the run)
  judges/<code>.md
<copies folder>/<code>/       (outside the project; one copy per run)
```

Name every run by its random code from the start (for example `K7`), never
by model, so no path shows the model to a judge. Copies get the same code.
`key.json` maps each code to task, model, effort and repeat number. Only
the coordinator reads it.

## Making the copies

Each run gets its own copy of the project at the task's start commit,
**without git history**. With history, a contestant on a replayed commit
could look up the real answer. In the project folder, for each run:

```
mkdir -p "<copies>/<code>"
git archive <start commit> | tar -x -C "<copies>/<code>" --exclude '<file to leave out>'
cd "<copies>/<code>" && git init -q && git add -A \
  && git -c user.name=base -c user.email=base@example.invalid commit -qm base
echo ".model-fit-note.md" >> .git/info/exclude
```

Leave files out with `--exclude`, never by deleting them afterwards:
deleting with paths built from variables is risky, and agents may refuse
it. Put the copies where my own instructions say git repositories or
worktrees go; if they name no place, ask.

The contestant writes its note **inside its copy**, as
`.model-fit-note.md`, and is told to read and write only inside the copy.
This keeps the real project's path out of the brief. After the run, copy
the note to `runs/<code>/note.md` and save the change to
`runs/<code>/changes.diff`.

## Hints the contestants inherit

A helper may load more than its brief: the project rules (CLAUDE.md,
AGENTS.md) of the session that started it, and my own global instructions.
All contestants get the same, so the test stays fair between models. But
on a replayed commit, today's project rules may describe the answer. In
Step 2, check whether they do. If they do, prefer the command-line route
below, started inside each copy, so the contestant loads the copy's own
rules. If you cannot, say in the report's limits that every model had that
hint.

## Claude Code

Start each contestant as a background helper (the Agent tool) with:
- `model`: `haiku`, `sonnet`, `opus` or `fable`;
- `effort`: as the plan gives it (`low` or `high`); leave it out for
  `default`. This skill counts as an explicit instruction to set it;
- a prompt that is the contestant brief, with the full path of its copy.

Start all runs in one message so they run at once. With more than about 12
runs, start them in groups of 12 to avoid hitting rate limits.

When each finishes, its notice gives total tokens, time and tool uses.
Write them to `runs/<code>/meta.json` at once. They are shown only there.

Judges are fresh helpers on `opus`, one per output, given the judge brief.
Ask each judge to reply with only its verdict line, since the full answer
is in its file. That keeps the coordinator's own tokens low.

## Agents with a command line (Claude Code CLI, Codex CLI)

Any agent that can run shell commands can start a contestant as a separate
program, inside its copy, and read its token count from the output. Check
the current flags with `--help` before the first run. Flags change.

- Claude Code CLI: `claude -p "<brief>" --model sonnet --effort low
  --output-format json` run inside the copy. The JSON result reports usage, time and turns. It
  needs permission to edit files without asking; use the narrowest
  permission mode that allows edits in that folder.
- Codex CLI: `codex exec -m <model> --json "<brief>"`, with the copy as its
  working folder. Reasoning effort is a CLI setting; find the current flag
  in `codex exec --help` or the Codex configuration docs. The JSON events
  report token usage.

Run them in the background, one per run, and save each JSON result in
`runs/<code>/`. This route also lets one test compare models from
different companies. Do that only when I ask. The same rules apply.

## Codex as coordinator

If Codex can start helpers on a chosen model, use that. If not, use the
command-line route above (Codex CLI for its own models, Claude Code CLI for
Claude models). Judges can run the same way.

## Kilo Code and other agents

First check what this agent can do: can it start helpers or sub-tasks on a
model you choose, and does it report their tokens? If yes, use that. If it
can run shell commands and a CLI agent is installed, use the command-line
route. Otherwise use manual mode. Do not guess token counts: a test without
them cannot judge efficiency, and the report must say so.

## Manual mode (works anywhere)

For an agent that cannot start helpers on a chosen model:
1. Do Steps 1 to 3 as usual. Write each brief into its copy as
   `.model-fit-brief.md` (add it to the copy's `.git/info/exclude`).
2. Give me a table: code, model and effort to set (in Claude Code:
   `/model`, then `/effort <level>`), and a prompt to paste in a
   new session of any agent, opened in that copy:

   ```
   Read <copies>/<code>/.model-fit-brief.md and carry it out exactly as
   written.
   ```

   Ask me to note the tokens and time the agent reports when it ends, in
   `runs/<code>/meta.json` or in one line to you.
3. When all are done, I type `/raca-model-fit judge <date folder>`. Then do
   Steps 5 to 7.
4. Judging without helpers: give me one paste prompt per output for a fresh
   session, built from the judge brief. If I prefer not to, judge in a
   fresh session that has never opened `key.json`, one output at a time,
   and open the key only after every verdict is written. Say in the report
   that one judge saw all outputs, so the no-comparison protection was
   weaker.

If I cannot record tokens, judge quality only, and say in the report that
efficiency was not measured.
