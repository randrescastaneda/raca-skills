---
name: raca-process-review
description: Review a project, or the part I name, for creeping complexity: dead code, duplicates, too many agent rules, checks and review steps, and parts that no longer fit the roadmap. Parallel reviewers read, a checker challenges each removal, I choose. Reminds me when the next review is due. Use only when I type raca-process-review. Not for one diff.
disable-model-invocation: true
argument-hint: "[project folder] [focus: folders, stage or instructions] [\"apply all\" to skip choosing]"
---

# Process review

I am an economist, not a software engineer. Use simple words and short
sentences, and say why before each step.

Long projects built with an agent grow in layers. Each phase adds files,
rules, checks and review steps, and few are ever taken out. Later, the time
goes into debugging and working around the layers. This skill finds what
no longer earns its place and removes what I approve.

You are the **coordinator**. You gather the roadmap, start the reviewers,
check their claims, write the report and apply what I choose. Fresh
reviewers do the reading in parallel, which is quicker and keeps your own
context small.

Four rules guide every step:
- **Subtract.** The goal is a smaller, simpler project. Nothing new is
  proposed unless it replaces at least two things.
- **Prove before removing.** "Nothing uses it" is a claim to test, not a
  guess. Deleting something still in use costs more than it saves.
- **Only what is worth it.** Every suggestion must pass the six tests in
  `references/reviewer-briefs.md`. If none pass, the answer is "Nothing
  worth changing". That is a good result, never a failure to fill.
- **Remember decisions.** What I keep is recorded with the reason, so later
  reviews do not propose it again.

## Step 1: Set up

1. The project is the folder I named, or the current one. Find its git
   root. Without git, the review still works, but the history, the branch
   in Step 6 and the reminder do not. Say so in one line and go on.
2. Review only what git tracks. Uncommitted work is still being shaped:
   leave it out and say so in one line.
3. Read the **focus**: anything I typed after the name, other than the
   project folder. Folders or files I name set the area where changes may
   be proposed. The rest is my instructions, such as the stage I am
   working on or what worries me. With no focus, the whole project is the
   area. Repeat the focus to me in one line. Reviewers still read the
   whole project, because something in my area may be used elsewhere. My
   instructions point the reviewers; they never lower the six tests. If
   they say "apply all", use **apply-all mode**: Step 5 does not wait for
   my choice. By default it always does.
4. Read `PROCESS-REVIEW.md` at the project root, if it exists. It is the
   memory between reviews: the last review's commit, the reminder limits,
   the **Kept** list and the history. Its layout is in
   `references/memory-and-reminder.md`.
5. Make a review folder named `process-review-<project>-<YYYYMMDD>`. Put it
   where my own instructions say temporary work goes. If they say nothing,
   ask me once. Never put it inside the project. Tell me its full path.
6. If the project has more than about 2,000 tracked files or 200,000 lines
   and I gave no focus, say so and offer to focus on some folders.

## Step 2: Know the roadmap

Reviewers judge each part against where the project is going. Without a
roadmap, "not used" and "not needed yet" look the same.

1. Look for it in the README, the agent instruction files (`AGENTS.md`,
   `CLAUDE.md` and similar), and files or folders named like roadmap, plan,
   phases, milestones, todo or status. Read the last 30 commit messages:
   they show what is really happening.
2. Write `roadmap.md` in the review folder, 10 to 20 lines: the goal, the
   phases done, the current phase, the next phases, anything dropped,
   decisions I made on purpose recently, and the focus from Step 1. Name
   the source of each line.
3. If the roadmap agrees with the recent commits, show me the goal and the
   current phase in two lines and go on. If there is none, or it disagrees
   with the commits, ask me at most two questions: what is the goal, and
   which phase are we in and what comes next? Skip a question my focus
   already answers. Wait for my answer. This is the only stop before the
   report.

## Step 3: Measure

1. Count the scorecard described in `references/report-template.md` and
   save it as `scorecard.md`, next to the last review's numbers.
2. If there was a last review, check its track record: of the items it
   applied, were any put back since (reverted, or the file or rule added
   again)? Note proposed, applied and undone for the report. Items undone
   mean the last review's bar was too low.

## Step 4: Review in parallel, then check

Start three reviewers **at the same time**, in the background if your agent
can. Send each the common part, the six tests and its lens from
`references/reviewer-briefs.md`, filled with the project path, the review
folder and the focus. Reviewers only read. Each returns its findings as its reply; save
each reply as `findings-<lens>.md` in the review folder.

| Lens | Looks at | Model in Claude Code |
|---|---|---|
| code | dead code, duplicates, unused files and packages, leftover experiments | `sonnet` |
| process | agent rules, hooks, CI, check scripts, review steps, plan and status files | `opus` |
| roadmap | parts that serve no current phase, outdated documents, signs in the git history | `opus` |

In other agents, pick a strong model for process and roadmap if you can
choose; otherwise use your own. With no helper agents, do the three lenses
yourself, one after another, and say so in the report. Then do the checker
step below as a separate pass: re-run its searches instead of trusting the
findings, and mark the report "checked by the same agent", since a fresh
checker is stricter. If a reviewer fails, start one replacement; if that
fails too, go on without the lens and say so.

While they work, tell me in one line that the review is running and that I
can keep working.

When all three are back:
1. Merge the findings into `candidates.md`, numbered. Join duplicates.
   Drop items on the **Kept** list unless the reviewer names what changed.
2. Start one fresh **checker** (`opus` in Claude Code) with the checker
   brief and the six tests. It tries to prove each candidate wrong and marks
   each test pass or fail. Save its reply as `checked.md`.
3. Keep only items that the checker did not prove wrong and that pass all
   six tests. An item that fails only test 5 because it undoes a recent
   decision of mine becomes a question for me that names the decision. List
   the others under "Considered and dropped", one line each with the reason.

## Step 5: Report

Write `report.md` in the review folder with the layout in
`references/report-template.md`. Each item gets an action (remove, merge or
simplify), its evidence, the saving, the risk, the checker's verdict, and
one recommendation: **Do it** or **Your call**. Items that cost something
every session or every change come first.

Before showing me anything, check the report against these markers, and
fix it if one fails:
- Every item passed all six tests, and the report shows the results.
- Applying all **Do it** items would raise no scorecard measure.
- No item touches the **Kept** list or a recent decision of mine.
- With a focus, every item changes only files in the focus area, apart
  from the files that must change with it.
- Nothing is there to fill space. With no items, the report says "Nothing
  worth changing", and that is the whole message.

In chat, show only: the scorecard against the last review in one line; the
track record, if any; how many items are **Do it** and **Your call**; the
three that save the most; the reviewers' questions, two at most; and the
path to `report.md`. Then ask which items to apply: all **Do it** items,
all **Do it** items except some numbers, any list of numbers, or none. Say
that you will apply them on a new branch, one commit each, and that I may
also bring back a dropped item by its D number. For a dropped item, first
tell me in one line which test it failed and what could break, and apply
it only if I confirm.

In apply-all mode, ask nothing: say that you are applying the **Do it**
items and go to Step 6. **Your call** items are never applied this way.

## Step 6: Apply what I choose

1. Run `git status`. If the project has unsaved changes, stop and ask me to
   commit them or set them aside first, so the review's changes stay apart
   from my own work.
2. Make a new branch `process-review-<YYYYMMDD>`. Deleting the branch
   undoes everything, so every later step is safe to try.
3. Apply the chosen items one at a time, one commit each, with a message
   such as `process review: remove old export script (item 4)`. When you
   remove a rule, also remove its test, and the other way round. After each
   commit, run the project's checks and tests, if it has any. If they fail,
   drop that commit, mark the item as failed, and go on.
4. Update `PROCESS-REVIEW.md` as `references/memory-and-reminder.md` says,
   with every item I declined added to **Kept**. Commit it last.
5. Show me the scorecard before and after, the items applied and failed,
   and the commands to merge the branch or delete it. Do not merge or push.

If I chose no items, still update `PROCESS-REVIEW.md`, then ask before
committing it. In apply-all mode, add nothing to **Kept**: I declined
nothing.

## Step 7: Next review

End every review with one line saying when the next one is due, using the
limits in `PROCESS-REVIEW.md` (by default 25 commits, 3000 changed lines or
30 days, whichever comes first).

In Claude Code, offer the session-start reminder if it is not installed
yet, following `references/memory-and-reminder.md`. Tell me what it does,
what could go wrong, that you recommend it, and how to undo it. Install it
only if I say yes. Other agents get no reminder: the line above is it.

## Rules for the whole run

- Only Step 6 changes the project, on its own branch, after I choose
  (or after the report, in apply-all mode).
- Never delete files git does not track, data, or outputs that others may
  use. Git cannot bring them back.
- Anything others can call (exported functions, documented commands,
  published files) counts as used, unless the roadmap drops it.
- At most two questions per message. No raw reviewer output in chat.
- At the end, tell me when I can delete the review folder.
- To test this skill itself, see `evals/`: a lean project must get
  "Nothing worth changing", and planted traps must never be proposed.
