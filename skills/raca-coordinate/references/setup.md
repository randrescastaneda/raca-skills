# Set up, change or remove

Only the owner starts these, by typing the skill's name. Setup writes
nothing in the project before the owner has read the exact text and said
yes.

## 1. Read the project

Read, without changing anything: the instruction files (`AGENTS.md`,
`CLAUDE.md` and similar, plus the owner's own global instructions), the
README, plans, roadmap, task lists, decision records, notes for the next
session, the last 30 commits, uncommitted changes, and `coordinate.sh status`.
Find out whether the repository is public. If the app can list schedules
and sessions, look for a coordinator that already runs: never add a second
one.

Then show one short table:

| Information | Its home now | Gap or contradiction |
|---|---|---|

Rows: objective and what proves it; limits and constraints; task list;
decisions; approvals; what comes next; evidence and checks; reviews that
are required; branch and publishing rules; model preferences.

Each kind of information gets **one** home. Keep the home it has. If two
files disagree, show both lines and ask which is right. Do not choose
quietly.

If there is no written objective with a way to check it, settle that first.
Without it no agent can choose the next task or know when
to stop. Test the check by asking what wrong result would still pass it. A
check that compares a paper with a saved table, for example, passes when
both are old; it must rebuild the table first.

Use `cycle.md` to show the roadmap, levels and checks from the real work.
Show how the first task would run and what it could cost. Keep setup,
task approval and scheduling separate. Only explicit standing terms can authorize future launches without a task decision.

## 2. Propose the agreement

Fill in the text below. Take each line from the owner's instructions, the
project's rules, or the default here, and show the source of each line in a
table beside it: `your rule`, `project rule` or `default, new`. The owner
must see what is new.

- Never make an existing rule weaker. If a rule prevents useful autonomy,
  show it, explain the effect, and ask about that rule by itself.
- Never derive a permission from how often the owner said yes before.
- Point to a rule that already exists instead of repeating it.
- Look in the owner's global instructions for rules that make every session
  wait, such as an OK before helpers start. If the agreement should work
  differently here, name that rule in the line, so the owner sees what the
  yes changes.
- Ask at most two questions at a time, only where the answer changes the
  agreement.

```markdown
<!-- raca-coordinate:start -->
## Working without the owner

Approved by the owner on <date>. Version 1. Only the owner changes this section.

When a timer starts a session here, or the owner says "continue", "pause"
or "resume the project", asks for its status or report, or answers a
numbered question ("Q3 A"), read
`~/.agents/skills/raca-coordinate/references/session.md` first. It says what
to do for each. The same file is under `~/.claude/skills/`. If it is missing,
say so and stop. Helpers skip this section and follow their brief.

- **Objective:** <file and section>. Proved by: <check>.
- **Records:** state `NEXT.md`; task list <file>; log <folder>. They stay in
  <main folder> on branch <branch>.
- **Alone:** choices that can be undone; tests on made-up or copied data;
  edits and commits on task branches; commits of the records.
- **After an independent check:** start work that needs more than one
  session, if every effect can be undone.
- **Only the owner:** methods; numbers that will be reported;
  interpretation; scope; promises to others; spending; private data.
  <project's own additions>
- **Only the owner, each time:** any push; merge, release and publishing;
  deleting what cannot be brought back. The yes counts once, in the
  conversation where the owner gives it. A run that a timer started never does
  these; it prepares and asks.
- **Approval:** per task, following `cycle.md` beside `session.md`. Prepare
  proposals locally. Wait for approval before execution, including solo
  work. A planning helper needs its own prior approval.
- **Helpers:** use `raca-dispatch` and the owner's model preferences.
  Only named assignments within the approved counts. At most 3 at a time.
  No paid overflow. Retries and follow-ups must be named and counted in advance.
- **Limits:** 4 working sessions a day (<time zone>); one task each;
  3 review rounds; 2 sessions without progress; a claim is old after
  3 hours without a sign of activity.
- **Report:** daily, first session after 06:00.
<!-- raca-coordinate:end -->
```

What to know about the defaults:
- Offer per stage for tighter control or per project for bounded unattended
  work. Replace the approval and helper lines together to match the choice.
  For project approval, explicitly name what can start without waiting,
  eligible tasks, models, effort, review rules and total starts by provider
  per task and period. Retain all stricter rules. Ask about any exception.
  Include any owner limits and reset times. Never silently update an old agreement.
- "Helpers" is the owner's standing permission to use `raca-dispatch` here
  without typing its name. Ask for it plainly. Without it, the coordinator
  works alone or waits.
- What is "only the owner, each time" stays there, also when the owner asks
  for less. Say why: a push, a release or a deletion cannot be taken back, and
  git settings can send a push further than one branch.
- For research, add the project's own lines: which files hold final
  estimates, which data are confidential, who else must agree.

## 3. Say what could go wrong

Tell the owner in a few lines:
- **Most rules are text, not locks.** The guard script stops work when the
  agreement is not the approved text. It cannot stop a session with full
  access from breaking another rule. For harm that cannot be undone, propose a real lock: protected
  branches, read-only access to raw data, a narrower permission mode in the
  app. Set one up only if the owner agrees.
- **What can be undone and how:** the marked section and the new files.
- **What it costs:** each start uses some allowance, also when there is
  nothing to do.

Then ask for a clear yes to the exact text.

## 4. Write it, after the yes

1. Put the marked section in `AGENTS.md`, the one place every app and the
   timer look for it. Create that file if it is missing. If `CLAUDE.md` does
   not include it, propose the line `@AGENTS.md` there, because Claude Code
   may not read `AGENTS.md` by itself.
2. Create the state file from `records.md`, filled from the project's real
   plan. Run `coordinate.sh ask` for each question in it. Create the log
   folder only if the project has none.
3. In git, add `.coordinate/` to the local exclude file
   (`git rev-parse --git-path info/exclude`). In a public repository add the
   state file and the log too, and say that git then keeps no history of
   them. The list does nothing for a file that git already tracks
   (`git ls-files <path>`): choose new names for the records then, and tell
   the owner that the old file and its history are public already, or will be
   with the next push. If they hold something private, no push goes out
   before the owner has decided what to do about it.
4. Check: the difference shows only the marked section, the new files and
   the rule changes the owner approved, and every path named in the section
   exists.
5. Write the text that the owner said yes to into a file outside the
   project. Take it from this conversation, not from `AGENTS.md`. Then run
   `coordinate.sh approve <project> <that file>`. It is refused if
   `AGENTS.md` says anything else, and keeps a copy of the approved text
   outside the project. From then on, no session gets work if the
   section differs from that copy, for example after a colleague's change
   arrives. Tell the owner where the copy is. Another computer needs its own
   approval. If the app does not let you write there, ask the owner to allow
   this one command. Timed sessions do not need that right, and should not
   have it.
6. Offer to commit these files. An agreement that is not committed can be
   lost without a trace. If nobody may commit to the main branch, commit them
   on a branch for the usual review and leave the same text in the main
   folder, because sessions read it there. If the review changes the
   agreement, the owner approves it again.

## 5. Try it by hand, then decide about a timer

Run one session now with the owner present ("continue the project"). It
shows whether the records are clear enough for a session with no memory.

Only after that, offer a timer, as a separate decision, with
`platforms.md`. Setting up a project never starts a schedule.

## Change the agreement

Show the old line and the new one, what it would allow, and what could go
wrong. If the section already differs from the approved copy, show that
difference first and find out where it came from. Then show the whole new
section, with its new version number and date, because the yes covers all of
it. After a clear yes, put exactly that text in place while you hold
`records`, release it, and run `approve` as in step 5 of section 4. The guard
refuses `approve` while somebody holds `records`, because that session may be
carrying out an action under the old text. Wait for it.

What is "only the owner, each time" stays there (section 2).

After an update of this skill, compare the section with the text above and
propose only the differences that matter to this project.

## Remove

1. Run `coordinate.sh pause` and look at `coordinate.sh status`. Wait for a
   running session, or ask the owner.
2. Turn off the timer, with the owner's yes.
3. Move open questions and unfinished items to the task list. Copy the
   approved agreement and the owner's answers into the log, from the folder
   that `coordinate.sh status` shows under "Kept outside the project".
4. Show the owner the exact list of what would be deleted, with full paths:
   the two marker lines and what is between them in `AGENTS.md`, that folder,
   `.coordinate/` and its exclude line. Say what each holds and where the copy
   is. Ask also about the state file and the log; keep them by default,
   because they are the project's history.
5. After a yes to that list, take `records` and make the copies in step 3
   again, because the owner may have answered something meanwhile. Compare them
   with the originals. If the list is still right, delete what is on it and
   nothing else. Otherwise show the new list.
