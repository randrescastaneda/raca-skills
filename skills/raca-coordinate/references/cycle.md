# One task, from question to evidence

## Plan once, refine the next task

At setup, show a short roadmap in the proposal. Link each objective to a
result that would prove it, then to tasks in the existing list. For each
task show its ID, outcome, prerequisites, owner, level, shipping choice
and exceptions to the cycle below. Show what can run together. Mark unknowns as open.
Save only after setup approval. If no plan exists, use the task list.
A roadmap is an order of work. It gives no permission to execute.

Only detail the next ready task. Reuse the current session and records.
Verify the last evidence before resuming at the first unfinished stage.
One task can span sessions. Several stages can share a session or worker.
For older records follow the stage name. A previous "10 Close and learn"
means stage 11. Never reopen finished tasks to offer publication. Confirm
the shipping choice for unfinished work if the existing plan is silent.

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
| 2 Plan | Choose the smallest solution, dependencies, limits and undo. Propose local only, ship alone or a named group. Resolve decisions reserved for the owner. |
| 3 Define success | Set expected results before editing. Name a plausible wrong result each check would catch. Obtain approval below. |
| 4 Execute | Implement and draft affected documentation together. Only parallelize independent assignments with separate files. |
| 5 Test | Check the intended case, boundary cases and behavior that should stay unchanged. For a repair, show the check catches the old error when feasible. |
| 6 Review | Review the whole proposed result, including documentation, against the plan. Look for errors tests miss. Resolve findings with evidence. |
| 7 Validate | Check the original objective against a separate example, calculation or real use. Passing the program's own tests alone cannot establish this. |
| 8 Document | Verify the reviewed drafts cover behavior, examples, limitations and decisions. Any later edit reopens affected checks, review and validation before closure. |
| 9 Re-run | Check the combined result, including documented examples and affected outputs. Apply session section 4 for approved results. |
| 10 Prepare and ship | Follow the shipping choice below. When due, prepare the `raca-ship` plan and wait for a separate one-time decision. |
| 11 Close and learn | Verify the planned outcome. Link the proof, remaining uncertainty and cost. Update the roadmap and task list, unlock only satisfied dependencies and name the next check. |

Account for all eleven stages by level plus exceptions. Give one reason for
each inapplicable step. A missing required check means Held, never skipped.
For a failure, return to its cause (objective → owner, assumption → plan,
implementation → execute). Reopen affected tasks. Repeat affected checks,
required reviews and validation on the corrected version. Keep accumulated
attempts and costs. Apply session section 7 and dispatch limits together.
No unresolved required finding may pass. Only the owner confirms the
project objective. The next eligible session takes the next ready task.

## Shipping choice (stages 2, 10 and 11)

Include the choice and reason in the task proposal. Follow the project's
release rules and the owner's instructions. Ask if the intended destination
is unclear. No task, stage or project approval authorizes publication.

Before editing, plan where each change will live. For Git, start each
independent release from the intended published base on its own branch
(a separate line of saved changes). Group members can share that branch.
Follow `records.md` for separate working copies. Keep the project's normal
publishing route. A project requiring work on main can use main for one
release at a time if its outgoing history is clean. Finish or isolate that
release before adding unrelated work. If the agreement or app prevents
isolation, hold the affected edits and ask. Recheck the base and combined
result before shipping, especially after another release lands.

- **Local only** (including work outside Git). Verify the local result and
  record its location. Close locally without a shipping offer. Keep it
  out of any history destined for publication, including project records.
- **Ship alone.** After stage 9 passes, prepare one offer for this task.
- **Group.** Name the member tasks and one release item in the existing
  list. Each verified member can close locally as "ready for group" with
  a link to that item. Keep the release open. When all members are ready,
  recheck their current versions, combined result and required reviews.
  Prepare one offer covering the whole group. A changed member reopens
  its affected checks and invalidates the previous group proposal.

For either offer, the coordinator follows `raca-ship` Steps 1–2 and
`session.md` sections 5–6. Check every outgoing change, including earlier
commits. Hold if unrelated or local-only work would go out. If the skill
is unavailable or a required check is missing, record the blocker.
If preparation requires edits, return to the affected stages and recheck.
Prepare the exact plan after any permitted local commits (session section 8).
Use one numbered `Kind: one action` question for that plan, including the
tasks, destination, risks, undo limits and verification. Reuse an unchanged
open question. A timer can prepare it. Only the owner's explicit go for
that question (for example, "Q7 go") starts the approved steps through
`commands.md` in the answering conversation. Never store that go as a task
decision.

Hold only the shipping item and work that depends on publication. Continue
independent work under the session limits. A refusal closes the offer.
Do not ask again for the same release unless the owner reopens it.
For a changed or partial action, verify what happened before proposing
any remaining work under a new number. Never reuse a previous go.

**Mixed history or a declined release on main.** Keep the originals.
Ask for a separate planning decision to rebuild the intended change on
a clean branch from the published base, or combine eligible releases if
the owner wants both. Exclude declined and local-only work. Never undo
or rewrite history to get around a refusal. If the changes depend on
each other, hold until the dependency is resolved. Recheck the resulting
scope, tests and reviews. The decision grants no publication rights.

After shipping, verify the result against the approved plan with `raca-ship`
Step 6. Record the exact version and evidence for every member. An open
pull request proves submission only. Keep any required merge or release
pending until verified. Never mark a refused, partial or unverified
publication complete. Local proof can unblock local work.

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
