# Running contestants on each platform

Read this when planning and in Steps 3 and 4. Only the way
to start a helper on a chosen model, and to read its token count, changes.

## Folders and names

```
.model-fit/<date>/            (in the project; excluded from git)
  plan.md, lock.txt, key.json, report.md
  tasks/   <task>-brief.md, <task>-checklist.md, <task>-reference.*
  runs/<code>/   meta.json, note.md, changes.diff (copied in after the run)
  judges/<code>.md
<copies folder>/<code>/       (outside the project; one copy per run)
```

Keep contestants and judges in fresh sessions without the coordinator's
conversation. If a helper inherits that conversation, use an independent
command-line session or manual mode. Give judges only the files their
brief names. Keep the plan, key, raw results and usage records private.

Name every run by its random code from the start (for example `K7`), never
by model, so no path shows the model to a judge. Copies get the same code.
`key.json` maps each code to task, full model id, effort and repeat number. Only
the coordinator reads it. Record the actual effort and how it was confirmed.
An omitted option may inherit a setting. Record `default` only if the
platform or operator confirms the model default actually applied. When
unverified, record `unknown` and retain the requested setting separately.
Apply this rule to imported results without rewriting their records.

## Versions

Test the newest version of each model unless I named another. Follow
raca-dispatch's `references/models.md`, "Which version runs", and its
`references/platforms.md` for where each agent shows the live list and
what to do when a short name such as `opus` starts an older version.

A test is evidence about one exact version, so:
- the plan, `key.json` and each `meta.json` hold full ids, never only
  short names;
- if a newer version comes out during the test, finish on the locked one
  and say so in the report;
- after each run, compare the version that ran with the plan. If they
  differ, the run does not count for the planned version. If you cannot
  confirm it, record `unknown`.

## Making the copies

Use a new, empty folder for each run. Without project history, give
contestants identical copies of the task inputs, leaving out `.model-fit/`
so the plan, key and other outputs stay private. Use the `git init` steps
below inside each copy if git is available. Otherwise compare files with
an untouched starting copy, including additions and deletions. Skip git
commands throughout. Give judges the changed files and the list of changes.

With project history, each run gets a copy at the task's start commit,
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
- `model`: `haiku`, `sonnet`, `opus` or `fable`, when that short name
  starts the version in the plan ("Versions" above); if not, use the
  command-line route with the full id;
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

- Claude Code CLI: `claude -p "<brief>" --model <full id> --effort low
  --output-format json` run inside the copy. The JSON result reports usage, time and turns. It
  needs permission to edit files without asking; use the narrowest
  permission mode that allows edits in that folder.
- Codex CLI: `codex exec -m <full id> --json "<brief>"`, with the copy as its
  working folder. Reasoning effort is a CLI setting; find the current flag
  in `codex exec --help` or the Codex configuration docs. The JSON events
  report token usage.

Run them in the background, one per run, and save each JSON result in
`runs/<code>/`. This route also lets one test compare models from
different companies. Offer that in the plan, as "Both providers" below
says, and run it only on my OK. The same rules apply.

## Codex as coordinator

If Codex can start helpers on the planned model, use that. If not, use the
command-line route above (Codex CLI for its own models, Claude Code CLI for
Claude models). Judges can run the same way. If neither route can use
the planned models, offer manual mode before locking the plan.

## Both providers (T3 Code, or a command-line route to each)

When this session can start helpers from both Claude and Codex, the plan
offers a Codex round next to the Claude one. Use the size classes in
raca-dispatch's `references/models.md`: round 1 adds the Codex small, mid
and large class at their own default effort. The Codex classes there are
provisional (a judgement, not a test), so this test is what confirms or
corrects them. Show the extra runs and judges in the cost estimate.

- **Starting runs in T3 Code.** Call `orchestrator_capabilities` once, then
  start each run with `delegate_task`: `task` = the contestant brief,
  `target` = provider, full `model` id and `options` (Claude's effort
  option is `effort`, Codex's is `reasoningEffort`). Always send the
  level, default included: a T3 helper without it inherits the
  coordinator's effort. Record the level sent, and `default` when it
  matches the live default. The helper starts with no history, as a
  contestant should. If a Codex helper
  cannot write in its copy outside the project, start it with the Codex
  CLI inside the copy instead. Do not poll; follow what `delegate_task`
  returns. Record tokens if T3 reports them, otherwise `unknown`.
- **Effort words differ.** Each model has its own scale and default
  (`models.md`). Record the level actually sent, and `default` only when
  the live list confirms that level is the model's default.
- **Hints differ.** Claude and Codex helpers may load different global
  instructions. Say so in the report's limits.
- **Two judges per output**, one from each provider (`scoring.md`,
  "Judge model"). Start both blind, the same way.
- **Usage is separate.** Each provider has its own usage limit and price,
  so costs are ranked within a provider, never across (`scoring.md`).

## T3 Code with one provider, Kilo Code, GitHub Copilot and Posit Assistant

First check what this agent can do: can it start helpers or sub-tasks on a
model you choose, and does it report their tokens? If yes, use that. If it
can run shell commands and a CLI agent is installed, use the command-line
route. Otherwise use manual mode. Do not guess token counts: a test without
them cannot judge efficiency, and the report must say so.

## Manual mode (works anywhere)

For an agent that cannot start helpers on a chosen model:
1. Do Steps 1 to 3 as usual. Write each brief into its copy as
   `.model-fit-brief.md`. When using git in the copy, add that name to
   its `.git/info/exclude`. Without git use the file comparison above.
2. Give me a table: code, full model id and effort to set (in Claude Code:
   `/model <full id>`, then `/effort <level>`), and a prompt to paste in a
   new session of any agent, opened in that copy:

   ```
   Read <copies>/<code>/.model-fit-brief.md and carry it out exactly as
   written.
   ```

   Ask me to note the tokens and time the agent reports when it ends, in
   `runs/<code>/meta.json` or in one line to you.
3. After each round, I type `/raca-model-fit judge <date folder>` in Claude
   Code or `$raca-model-fit judge <date folder>` in Codex. Do Steps 5 and 6,
   then prepare only the follow-up runs due under the locked plan. Repeat
   until all approved rounds are judged. Only then do Step 7.
4. Judging without helpers: give me one paste prompt per output for a fresh
   session, built from the judge brief. If I prefer not to, judge in a
   fresh session that has never opened `key.json`, one output at a time,
   and return the verdicts to the coordinator. Only the coordinator opens
   the key. Say in the report that one judge saw all outputs, so the
   no-comparison protection was
   weaker.

If I cannot record tokens, judge quality only, and say in the report that
efficiency was not measured.
