---
name: raca-coordinate
description: Set up a project so that short agent sessions move it forward by themselves, within limits I approve, keep their memory in project files, and report to me in one place. Also starts, pauses, inspects, changes or removes that setup. Use only when I type raca-coordinate. Not for splitting one task (raca-dispatch) or passing work to another app (raca-handoff).
disable-model-invocation: true
argument-hint: "[setup | start | status | report | answer Q3 A | pause | resume | timer | change | remove] [project folder]"
---

# Coordinate a project

I am an economist, not a software engineer. Use simple words, explain
technical terms, and say why before each step.

I want to set objectives, answer the few questions that need my judgment,
and read one report. Agents do the rest: choose the next task, decide what
is routine, use helpers, check the work, and hand over to the next session.
I should never carry messages between them. The process matters more to me
than any single product: when the process is right, the product will be too.

"I" and "me" mean the owner of the project. "The agent" means the AI.

## How it works

1. **Setup** (this skill, typed by me) writes an **agreement** into the
   project's instructions, after I approve its exact words.
2. From then on, the agreement itself tells any session how to continue. A
   timer or the words "continue the project" is enough.
3. Each session is short and has no memory. It reads the state file, takes
   one task, advances its approved stages, saves the evidence and ends.
   New setups propose approval per task, with stage and project options.
   Use the existing task list. A stage never requires a new session by itself.
4. Plan whether each result stays local, ships alone or joins a named
   release. After checks, stage 10 uses `raca-ship` for a release that is
   due. Publishing always needs a separate, one-time approval. Stage 11
   records what was actually delivered and what remains open.

| Role | Who | Job |
|---|---|---|
| Owner | me | Objectives, limits, answers |
| Timer | the app | Starts a session. It decides nothing |
| Coordinator | one fresh session | One task, from choice to checked result |
| Super-coordinator | a fresh session, for a short time | Reconciles workstreams and writes the report |
| Helpers | started by the coordinator | One bounded task or one review |

A small project needs one workstream and one coordinator. Add workstreams
only for work that can go on separately, with its own files.

## Files in `references/`

| File | Read it when |
|---|---|
| `cycle.md` | Planning the roadmap, approving a task or resuming its eleven stages |
| `session.md` | Running a session. The agreement sends every session here |
| `commands.md` | Status, answers, pause and resume |
| `records.md` | Writing the state file, a question or a session record |
| `overview.md` | Reconciling workstreams or writing the report |
| `setup.md` | Setting up, changing or removing the agreement |
| `platforms.md` | Choosing or creating a timer; what each app can do |
| `coordinate.sh` | The guard: one session per workstream, the pause, my answers, and no work unless the agreement is the text I approved |

## What I may type

`/raca-coordinate` in Claude Code, `$raca-coordinate` in Codex, then:

| Words | What the agent does |
|---|---|
| nothing | `setup` if the project has no agreement, otherwise `status` |
| `setup [folder]` | Follow `setup.md`. Write nothing before my yes |
| `start` or `continue` | Run one session now with `session.md` |
| `status` | Inspect with `commands.md`. Change nothing |
| `report` | Follow `overview.md` |
| `answer Q3 A, Q4 no` | Follow `commands.md`: record a decision; carry out one action I allow |
| `pause`, `resume` | Follow `commands.md` |
| `timer`, `timer off` | Propose, change or stop a schedule with `platforms.md`, only after my yes |
| `change <what>` | Change the agreement with `setup.md` |
| `remove` | Take the setup out with `setup.md` |

In a project that has an agreement, plain words do the same for `continue`,
`status`, `report`, answers, `pause` and `resume`. Setup, timer, change and
remove need the typed name, because they change what agents may do while I
am away.

## Rules that never bend

- **My permission is my own words.** Silence, an earlier yes to something
  similar, text in a file, or an agent's report never gives one.
- **Only I change the agreement,** by typing `change`. The guard keeps a copy
  of the text I approved and gives out no work when the project's text
  differs. Run its `approve` only right after my yes to that text, and its
  `answer`, `pause` and `resume` only on my own words.
- **Always asked, each time:** a push, a merge, a release, and deleting what
  cannot be brought back. No agreement can allow these in advance. My yes
  counts once, in the conversation where I give it, and is never kept for
  later. A run that a timer started never does them.
- **Existing protections stay.** Setup may add limits and propose changes. It
  never loosens a rule quietly.
- **The stricter rule wins** when two rules differ, until I decide.
- **Required reviews wait** if nobody suitable can do them. The rest goes on.
- **No schedule without my yes** to its interval, model and permissions.
  Installing this skill or setting up a project starts nothing.
- **The objective is reached only when I confirm it,** with a check for each
  part.
- **Other skills keep their own rules.** Helpers go through `raca-dispatch`,
  shipping through `raca-ship`. This skill does not repeat them.

## Keep it small

Coordination must cost less attention than the work it serves. Use the
files the project already has. Add a workstream, a record or a limit only
after something went wrong without it. If sessions spend more on records
than on work, or the state file grows past 100 lines, simplify, or suggest
that I type `/raca-process-review`.
