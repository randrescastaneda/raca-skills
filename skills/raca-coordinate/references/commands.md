# Status, answers, pause and resume

For these the owner is present. Do only what is asked. None of them starts
work on a task; at most, a yes to one action is carried out.

## Status

Change nothing. Run `coordinate.sh status`, read the state file and the last
session record and, if the app can show it, the timer. Compare them with the
project itself. Say in a few lines: running or paused; who works on what,
and whether that session is really active; the next three tasks with stages, checks and remaining starts; open
questions; and anything that does not match. Repair it only if the owner
asks.

## Answers ("Q3 A, Q4 no")

First take the claim `records` (see `records.md`), so that no session changes
a question meanwhile. Compare each answer with the text of its question. If
it does not fit, or the question was replaced, ask about that one only. If
this conversation gave only a short form of the question, show the whole text
first and wait for the answer to it. Never read a yes more widely than the
question. If the owner allows something that nobody asked, write it as a
question first ("Q8. May ...?"), run `ask`, show them the whole text it
prints, and wait for the yes to that text. Release your claims whenever you
wait for the owner. Meanwhile others go on working, and the owner may answer
elsewhere: after a wait, read again what you rely on before you act.

For a cycle **decision**, check the task revision and any limits in `cycle.md`.
Only approval of the fixed proposal unblocks it. On refusal keep it held.
For any replacement follow the steps in `cycle.md`.
For owner edits, record the owner's actual words against the original decision
before closing it as replaced. Ask a new numbered question with the full
revision. Record corrections and withdrawals against the original too. Stop work relying on a withdrawn decision.

**Kind: decision.** Record the owner's exact words:

```sh
coordinate.sh answer <project> <state file> Q3 "<the owner's words>"
```

- It keeps the words and the question outside the project. Later sessions act
  on that copy only. Say back what the answer means, in the words the command
  prints ("Q3 A: drop the missing incomes"), so that the owner sees at once if
  it is not what they meant.
- It is refused if the question is not word for word the one that was asked,
  or was never fixed with `ask`. Then close that question, ask it with a new
  number, and show the owner the whole text.
- If the app does not let you write there, ask the owner to allow this one
  command. Without it the answer does not count.
- The owner may correct or take back a decision at any time, also when the
  question is already in the log: run `answer` again with the new words. The
  last answer counts. Say what was already done with the old one.
- Add a line to Approvals and move only what it unblocks from Held to Ready.

**Kind: one action.** A no closes the question. For a shipping refusal,
record "not published" and keep publication-dependent work held.
A yes ("Q7 go") counts once,
here and now. Hold `records` from the first step to the last: while you hold
it, no other session can close the question, and the guard accepts no new
agreement.

1. Check that the question is still open in the state file, and run
   `coordinate.sh ask` for it again. If it is refused, the question has
   changed since it was asked, and the yes does not count.
2. Claim each affected workstream once, covering all members of a grouped
   release. If any is busy or the project is paused, release
   claims taken here, say so and stop.
3. Look whether the action has already happened, and look again at every fact
   the question names, including every task revision, current decisions,
   commits, destination, files and checks. For shipping repeat the outgoing
   checks in `session.md` section 5. If anything differs, close the stale
   question. Verify completed steps and hold missing checks. Only when
   ready, ask about remaining work under a new number using `ask`.
   Show it whole. Start again at step 1 when the owner answers it here.
4. Write in a session record what you are about to do. Run
   `coordinate.sh touch` for each claim just before the action. If one is
   refused, do not start. Do that action and nothing else; for a push or a
   release, with `raca-ship`. Before each step repeat `touch` and check
   the approved scope. Stop on refusal or an unexpected change. Any new
   push, merge or release outside the exact plan needs a fresh question.
5. Once any part of the action has started, always finish this step, also
   after a refused `touch` and during a pause: otherwise somebody may do it
   twice. Look at the result, for example on GitHub. Write down the owner's
   words and what happened, and move the question to the log. This is a
   record of what was done. It allows nothing. For shipping, update each
   affected item with the evidence and next stage per `cycle.md`.

If nothing was done in this conversation, for whatever reason, the yes has
ended. Say so. If the question is still right as it stands, leave it open; the
owner answers it again when it can be done. If only a part was done, close it
and ask about the rest with a new number. Never record it with `answer`, and
never leave it for a later session.

If the owner says no while another session is carrying the action out,
`records` is taken. Tell the owner at once which session it is, that they can
stop it in the app, and that a pause stops it at its next `touch`.

At the end release your claims. Say what is ready now, and that the next
session finds it. Start it only if the owner asks.

## Pause

Run `coordinate.sh pause <project> "<the owner's words>"` at once, before
anything else. From then on no session can take work, and a working one is
refused at its next `touch` and closes. Name it, and say that the owner can
stop it at once in the app.

The timer still starts sessions, which end at once. Say that typing
`/raca-coordinate timer off` turns it off (`$raca-coordinate` in Codex).

The owner can also pause without an agent: an empty file named `paused` in the
folder that `status` shows under "Kept outside the project". Name that folder
when you say this. A file `.coordinate/paused` in the project works too, but it
is lost with that folder.

## Resume

Run `coordinate.sh status`. Show what changed since the pause and what comes
first. Then run `coordinate.sh resume <project>`. If a timer was turned off,
say so, with the words to type to turn it on.

## The guard lost its folder

`check` says that `.coordinate` was emptied or put back. It held the claims,
and in an app that may not write outside the project also the texts of
questions and a pause. So the project may have been paused, and somebody may
still be working. Only the owner can say.

1. Find out what happened to the folder, and look for active sessions.
2. Show the owner what you found and the approved text (`coordinate.sh status`
   names the file). Ask whether work may go on. After a yes, run `pause`
   first, so that no timer starts work while you finish, and then `approve`
   with that text.
3. The state file may be old too. Raise the "Next question number" above every
   number in it, in the log, in `coordinate.sh answers`, and in the folder
   `questions` next to the approved text. Run `ask` again for each open
   question. If one is refused, close it and ask with a new number.
4. Run `resume`, unless the owner wants the project to stay paused.
