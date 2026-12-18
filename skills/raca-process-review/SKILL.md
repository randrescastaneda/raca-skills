---
name: raca-process-review
description: "Review a project, or the part I name, for creeping complexity: dead code, duplicates, too many agent rules, checks and review steps, and parts that no longer fit the roadmap. Parallel reviewers read, a checker challenges each removal, I choose. Reminds me when the next review is due. Use only when I type raca-process-review. Not for one diff."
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
   root. Treat paths inside the current project like `scripts/` as focus
   unless I name another project. Ask if unclear.
2. Review the current commit. Leave out uncommitted work and say so.
   Without git, follow the report-only instructions in `references/reviewer-briefs.md`.
3. Read the **focus** separately from the project folder and any request
   to "apply all". Folders or files I name set the area where changes may
   be proposed. The rest is my instructions, such as the stage I am
   working on or what worries me. With no focus, the whole project is the
   area. Repeat the focus to me in one line. Reviewers still read the
   whole project, because something in my area may be used elsewhere. My
   instructions point the reviewers and never lower the six tests.
   Only if I ask you to "apply all", use **apply-all mode** and skip the
   choice in Step 5. Otherwise wait for my choice when there are items.
4. Read `PROCESS-REVIEW.md` at the project root, if it exists. It is the
   memory between reviews: the last review's commit, the reminder limits,
   the **Kept** list and the history. Its layout is in
   `references/memory-and-reminder.md`.
5. Make a fresh `process-review-<project>-<YYYYMMDD>` folder (use an
   unused suffix if taken). Use my temporary work location. If unspecified,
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
   already answers. Wait only for missing answers. Update `roadmap.md`
   with my answers before sending it to reviewers.

## Step 3: Measure

1. Use the counting rules in `references/report-template.md`. In `scorecard.md`,
   list the plan files counted and show current and previous totals side by side.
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

Check helper access to the files and available models first. If a named
model is unavailable or you use another agent, choose a strong available
model for process, roadmap and checker if possible, otherwise your own.
Without helpers, do the three reviews in turn and say so in the report.
If a reviewer fails, try one replacement, then report any missing lens.
Without a fresh checker, repeat its searches yourself in a separate pass
and mark the report "checked by the same agent".

While they work, tell me in one line that the review is running and that I
can keep working.

When all three are back:
1. Merge the findings into `candidates.md`, numbered. Join duplicates.
   Drop **Kept** items. If a reviewer names a change, put it to me as a question.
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
- Nothing is there to fill space. With no items, use the short report.
  Say "Nothing worth changing" only for a complete review. Name any gaps
  and the report path. Skip the choice and Step 6. Give the due line.

With items, show only the scorecard against the last review in one line, the
track record, if any; how many items are **Do it** and **Your call**; the
three that save the most; the reviewers' questions, two at most; and the
path to `report.md`. Then ask which items to apply: all **Do it** items,
all **Do it** items except some numbers, any list of numbers, or none. Say
that you will apply them on a new branch, one commit each. I can bring
back a dropped item by its D number within the safety rules. First name
the failed test and what could break. Apply it only if I confirm.

In apply-all mode, skip the choice. Go to Step 6 only for **Do it** items.
Leave **Your call** items in the report. If none qualify, skip Step 6.

## Step 6: Apply what I choose

1. Run `git status`. If dirty, stop and ask me to commit or set changes aside.
   If the commit changed since Step 1, recheck the affected proposals and
   repeat the six tests. Show me any differences. Apply only items that
   still qualify and match my choice or the apply-all rule.
2. Make a new branch `process-review-<YYYYMMDD>` (use an unused suffix
   if taken). Keep its changes separate until I decide whether to merge.
3. Apply the chosen items one at a time, one commit each, with a message
   such as `process review: remove old export script (item 4)`. Remove a rule
   and its test together. If either is shared, remove only the matching part.
   After each commit, run any project checks and tests. If they fail,
   undo only that item. Mark it failed. Recheck dependent items before
   going on. Stop if undoing it would affect other work.
4. Update `PROCESS-REVIEW.md` as `references/memory-and-reminder.md` says.
   Add declined items to **Kept**. Commit it last, asking first if I chose none.
5. Show me the scorecard before and after, the items applied and failed,
   and the commands to merge the branch or delete it. Do not merge or push.

In apply-all mode, add nothing to **Kept**. I declined nothing.

## Step 7: Next review

End every review with one line saying when the next one is due, using the
limits in `PROCESS-REVIEW.md` (by default 25 commits, 3000 changed lines or
30 days, whichever comes first).

In Claude Code, offer the session-start reminder if it is not installed
yet, following `references/memory-and-reminder.md`. Tell me what it does,
what could go wrong, that you recommend it, and how to undo it. Install it
only if I say yes. Other agents get only the due line.

## Rules for the whole run

- Only Step 6 changes project content, on its own branch after I choose
  or request apply-all. The optional reminder needs separate approval.
- Keep checks against rare, costly harm even if they never fired.
- Never delete files git does not track, data, or outputs that others may
  use. Git cannot bring them back.
- Anything others can call (exported functions, documented commands,
  published files) counts as used, unless the roadmap drops it.
- At most two questions per message. No raw reviewer output in chat.
- At the end, tell me when I can delete the review folder.
- To test this skill itself, see `evals/`: a lean project must get
  "Nothing worth changing", and planted traps must never be proposed.
