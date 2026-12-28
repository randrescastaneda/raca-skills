# One task, from question to evidence

## Plan once, refine the next task

At setup, show a short roadmap in the proposal. Link each objective to a
result that would prove it, then to tasks in the existing list. For each
task show its ID, outcome, prerequisites, owner, level and exceptions to
the cycle below. Show what can run together. Mark unknowns as open.
Save only after setup approval. If no plan exists, use the task list.
A roadmap is an order of work. It gives no permission to execute.

Only detail the next ready task. Reuse the current session and records.
Verify the last evidence before resuming at the first unfinished stage.
One task can span sessions. Several stages can share a session or worker.

## Choose the level by what could go wrong

Use the highest applicable risk, including the cost of a mistake in
dispatch. Reassess when a fact changes. Project checks always apply.

- **Light** — obvious, local, reversible. Combine the stages in one line.
  Example: fix a guide typo, read the changed sentence and check the
  rendered page. No behavior to test or separate guide to update.
- **Standard** — normal changes. Use the whole cycle, with coordinator
  review unless an independent check is required or worth its cost.
- **High-risk** — a costly or hard-to-detect error, including dispatch
  risk 2. Require fresh independent review and independent evidence of
  the result. Preserve any required review *before* acting as well.

## The cycle

| Stage | Evidence needed to advance |
|---|---|
| 1 Investigate | Reproduce the issue or establish the starting point. Identify the cause, prior decisions and affected outputs. |
| 2 Plan | Choose the smallest solution, its limits, dependencies and how to undo it. Resolve decisions reserved for the owner. |
| 3 Define success | Set expected results before editing. Name a plausible wrong result each check would catch. Obtain approval below. |
| 4 Execute | Implement and draft affected documentation together. Only parallelize independent assignments with separate files. |
| 5 Test | Check the intended case, boundary cases and behavior that should stay unchanged. For a repair, show the check catches the old error when feasible. |
| 6 Review | Review the whole proposed result, including documentation, against the plan. Look for errors tests miss. Resolve findings with evidence. |
| 7 Validate | Check the original objective against a separate example, calculation or real use. Passing the program's own tests alone cannot establish this. |
| 8 Document | Verify the reviewed drafts cover behavior, examples, limitations and decisions. Any later edit reopens affected checks, review and validation before closure. |
| 9 Re-run | Check the combined result, including documented examples and affected outputs. Apply session section 4 for approved results. |
| 10 Close and learn | Link the proof, remaining uncertainty and cost. Update the task, unlock dependencies, revise priorities and name the next check. |

Account for all ten stages by level plus exceptions. Give one reason for
each inapplicable step. A missing required check means Held, never skipped.
For a failure, return to its cause (objective → owner, assumption → plan,
implementation → execute). Reopen affected tasks. Repeat affected checks,
required reviews and validation on the corrected version. Keep accumulated
attempts and costs. Apply session section 7 and dispatch limits together.
No unresolved required finding may pass. Only the owner confirms the
project objective. The next eligible session takes the next ready task.

## One proposal, one decision

Read the approved agreement first. For new setups use **per task** unless
the owner chooses otherwise. Keep earlier agreements as written. Never
infer permission from a missing line. If unclear, hold and ask.

For an older agreement without an Approval line, apply its actual
Alone, independent-check and Helpers terms. Explicit permission to work
alone or launch without waiting remains valid within those bounds.
Show the plan and count calls. Hold only uncovered work. Offer a change
separately. Never apply the new setup defaults retroactively.

- **Per task:** the coordinator may prepare the proposal within existing
  permissions. Before execution, even for solo work, obtain one decision
  covering the task. A helper needed to prepare it needs a separate
  planning-only decision first. Include that cost in the task total.
- **Per stage:** obtain a decision before each applicable stage. Limit
  proposal preparation to identifying the next stage, cost and check.
- **Per project:** show the same task plan. Proceed without waiting only
  within explicit standing permissions, including helpers and limits.

Where authorized, use dispatch Steps 1–4 to prepare the proposal without
launching. Otherwise propose solo work and hold any mandatory review. Show
the task ID and revision, level, cause, scope, skips, risks, undo, expected
result, and one compact table of stages, owners, models, effort, checks
and dependencies. Include coordinator work, required reviewers, and the
maximum starts by provider, including any approved retries. Reserve
review of the final text as well as any required check before action. Group rows
with the same owner. A solo task can fit in one sentence.

For approval use the existing numbered **decision** (records.md). Include
the exact plan in the fixed question, not a link to a changing plan.
Offer approve or revise. Save with ask, put the task under Held and release
claims while waiting. Follow commands.md for answers. A requested edit
means replace the question and show the revised plan for approval.
Never treat a bare dispatch reply as a stored project decision.

For ANY replacement, including changed facts discovered by an agent,
under the records claim mark the old decision superseded in Approvals,
clear its Uses link, and hold the task before asking again. The new
question names the same task ID, next revision and old question it
replaces regardless of the reply. Retain this link after refusal.
A refusal or withdrawal never restores an earlier approval.

Before each stage or launch, check for later proposals and decisions for
this task in the state file and log. Only the latest applicable revision
can authorize work. If the history conflicts or is incomplete, hold.
For an approval that is required, verify the latest answer against the exact
plan and live facts, current agreement, pause, available models, work
ownership and remaining limits. Reuse that decision across sessions only
for its unchanged scope. A changed scope, method, material risk, model,
effort, required check or extra start needs a revised proposal before
continuing unless explicitly covered. Hold affected work only. A task
decision never grants standing rights or covers one-time actions.

## Keep the cost visible

Before launching, count every planned start, including reviews. Reserve
mandatory reviews first. Under the records claim, recheck the latest approval,
pause, period totals (including finished tasks) and all pending starts.
In the state file record each authorized start or follow-up against the task and any shared project
limit **before** launching. Keep a short period tally in that file until reset if a shared limit
applies. Release records promptly. If counts or ownership are uncertain,
hold instead of assuming zero. Count uncertain
starts until reconciled. Record attempts even when they fail. On resume
check active jobs and previous reservations before spending again.
Never reset a task's count on a new question, day or session. Report
known usage by provider and unknowns separately. No unplanned extra
attempts. When a limit binds, save evidence, mark Held and name what
would allow progress. These are instructions, not a provider spending cap.
