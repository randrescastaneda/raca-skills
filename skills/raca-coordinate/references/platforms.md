# Applications

The routine is the same everywhere. Only three things depend on the app:
what starts a session, how helpers start, and what a session may do while
nobody watches. Check what this session really has before you promise it,
and read the app's current documentation before you set up a timer: these
details change. The notes below were checked in December 2026.

## Why the project rule starts the work, not the skill

This skill runs only when the owner types its name. Claude Code gives a
scheduled session only the *text* of such a skill's command; it does not
run it. Codex can start it by name in a scheduled prompt. To behave the
same in both, the timer points to the project's agreement, and the
agreement points to `session.md`. The owner approved that agreement, so the
typed-only setting stays as it is, and setup can never start by itself.

## The timer's prompt

The same short text in every app. Everything that can change is in the
project's files, so the timer never needs rewriting. Put a limit, such as "no
helpers", in the agreement and not here: the owner approved only that text.
Fill in both folders. This skill is in `~/.agents/skills/raca-coordinate` or
in `~/.claude/skills/raca-coordinate`: use the one that exists here.

```
Continue the project in <full path of the main project folder>. First run
bash <folder of this skill>/references/coordinate.sh check "<that folder>"
If it is refused, say why and stop. Otherwise follow the agreement it prints
for one session. The owner may be away: do not wait for an answer in chat.
```

## Before a timer is created or changed

A timer spends allowance without anyone watching. Show the owner: the
interval, model and effort, folder, permissions and how to stop it.
Count every scheduled wake-up per day, including idle and report runs,
separately from the working-session limit. Show total permitted helper
starts including retries and reviews. Simultaneous helpers do not bound
daily starts. Show unknown costs as unknown. Prefer manual continuation
while waiting on decisions. Propose slowing or stopping idle timers. If the app's tool
cannot set one of these, say where the value comes from. Create the timer
only after a clear yes to those values. A timed run never pushes, merges,
publishes or deletes for good. Where the app can withhold those rights, do so:
that is a real lock. Suggest every 2 to 3 hours to begin
with: a short interval mostly finds work already taken. After the first
runs, compare starts that worked with starts that found nothing, and
suggest a better interval.

Then test it once, with the owner's yes, and look at what it did.

## What each app offers

| | T3 Code | Claude Code | Codex |
|---|---|---|---|
| Timer for local files | Built in (`schedule_task`) | Schedule in the desktop app | Scheduled tasks in the desktop app |
| Needs | T3 Code running, computer on | App open, computer awake | App open, computer on |
| Models for helpers | Claude and Codex | Claude | Codex |
| By hand | "continue the project" | the same | the same |

**All of them:** choose the main project folder and not a separate working
copy (worktree) for the run. In a copy, the session would read an old state
file and make claims nobody else sees. Every run must be a fresh session.

**T3 Code**
- `schedule_task` cannot set the model, effort, folder or permission mode.
  A timer copies them from the session that creates it, not from the
  project's settings. A costly model would then run every time, and a timer
  made from another project can run in a separate working copy. So create it
  from a session in this project's main folder that already has the model and
  effort the owner approved.
- With `freshSession: true` and `bindToCurrentThread: true` all runs stay in
  that thread, each with an empty memory; a run waits for the one before.
- Create it with `enabled: false`, check it, then switch it on. After the
  first run read the thread: `executedModel` is the model that really ran.
  If it is not the approved one, turn the timer off and tell the owner.
- To see whether another session is active, list and read the threads of
  the project. Turn the timer off with `enabled: false`.

**Claude Code**
- The desktop schedule skips a run while the last one is still working, and
  after a sleep it starts one catch-up run. That run may come at an odd
  hour, so use the clock and the state file, never the planned time.
- Cloud schedules cannot see files on the computer. Use them only if the
  whole project and its records are on GitHub, and test that first: the
  skill's folder, the claims and the approved copy are not there.
- `/loop` and timers made inside a session end with that session.
- Permission questions stop a run when nobody is there. Run it once with
  the owner present and settle them.

**Codex**
- The usual mode lets a session edit files but keeps `.git` read-only, so it
  can neither commit nor make a branch. Either the owner allows it for this
  project, or the sessions list their files under "Not committed" and a later
  session commits them. Work that needs a branch then waits under Held.
- Results appear in the app's list of scheduled runs.

**Other apps:** no timer is assumed. If the app reads `AGENTS.md` and can
run a shell command, "continue the project" works. Otherwise paste the
timer's prompt.

## Without helpers, or with one provider

If the app cannot start helpers, do the tasks in turn. An independent check
then needs a separate fresh session: leave the plan or the change under
Held, "waits for: review by a fresh session". The next session may do that
review if it did not do the work, and does only that.

With one provider, reviewers come from the same company. `raca-dispatch`
says when that is enough. Write "same provider" in the record.

## Other systems

The guard script was tested on macOS only. It needs `bash` and `perl`. On
Linux or Windows, tell the owner so, and try `check`, `take` and `release`
by hand before any timer.

## Several computers

Claims, the approved copy and the owner's answers stay on one computer. If a
sync service shares the project folder, let only one computer run sessions.
The owner may read on the other one, but answers on the one that works: an
answer given elsewhere never reaches the sessions.
