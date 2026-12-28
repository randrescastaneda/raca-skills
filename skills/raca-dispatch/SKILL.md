---
name: raca-dispatch
description: Pick the model and effort for each helper when splitting a task among subagents. Writes a tight brief, chooses the cheapest fit within my model preferences, shows the plan for my OK, reviews against the brief's checks, steps up only on failure, and logs results. Use only when I type raca-dispatch. Not for handing work to another app (use raca-handoff).
disable-model-invocation: true
---

# Dispatch

I am an economist, not a software engineer. Use simple words, and say why
before each step.

The coordinator owns the plan, evidence and verdict. Helpers can plan,
execute, test, review, validate or document within a brief. Use only the
references needed for the current decision. Keep a single approval plan.

## Step 1: Decide whether to dispatch at all

For each role, consider the cost of a mistake (R in Step 3) and the cost
of the whole task (`references/roles.md`). Prefer a local check or the
current worker for small, related steps. Start a helper only for needed
expertise, independence, or a clear saving in reading or time worth the
extra cost. Parallelism alone is insufficient. Keep the brief, checks
and fresh reviewer for R = 2 even on solo work. Split concurrent edits
by file. Helpers never start helpers.

## Step 2: Write a tight brief per part

Use `references/brief.md`. The aim is a brief that leaves almost no
decisions: exact files, steps, limits, a check per step, and when to stop
and report instead of guessing. If you cannot write it, the part is not
ready. Either plan it first yourself (or ask me), or treat it as a
judgement-heavy part in Step 3.

Writing the brief is real cost. Keep it short; point to files instead of
copying them.

Calls to outside services with shared limits (ClickUp, GitHub, paid
APIs) stay with you, reviewers included. Give helpers the data they need
in the brief. Switching between Claude and Codex gives no new allowance
for those services.

## Step 3: Choose model and effort

Always score R (cost of a mistake) with `references/routing.md`, even
for a tested row. Look for the project's **routing table**, a "Models for helpers"
section in AGENTS.md or CLAUDE.md, or a MODEL-GUIDE.md. A row that matches
this kind of work wins within its tested limits. If its "Step up when"
condition applies, take the stated step. If it names only a condition,
use the ladder in `references/routing.md` before starting. For unlisted work,
score the part there and use the default table.

Score what is left **after** the brief, not the task as first described.

The score gives a size class (small, mid, large, top).
`references/models.md` turns it into a model and effort for each
provider (Claude or Codex). Always use a model's newest version, looked
up live, unless I name another. When this session can start helpers from
both, as in T3 Code, choose the provider there too: by default the worker
comes from the provider that is not you, so your own review in Step 5 is
a second company's look at the work. For Copilot candidates, apply
`references/roles.md` and `references/preferences.md`.

Then apply my model preferences, if I have any
(`references/preferences.md`). They can replace the pick, but not the
safety rules listed there.

## Step 4: Show the plan and wait for my OK

Check availability first (`references/platforms.md`), including the
reviewer for R = 2. If that review cannot run, flag the part and hold it
until a fresh reviewer is available.

Show the plan before starting. Wait for approval unless explicitly
waived for this work. For a coordinated task use its approval procedure,
including solo tasks and planning helpers. Otherwise a solo task with
no helper needs just a line. Do not ask twice for the same approval.

Open with two lines: the coordinator (your model and effort) and the
providers that can start helpers now; then the exact version behind each
model name in the plan (`Versions: sol = <full id>`). Then one table:

| Part and stages | Worker | Effort | Why | Check | Review | Flag |

- Worker: `provider:model` or "coordinator". Group compatible stages.
- Effort: the rung and the level sent (`default; medium`).
- Review: who checks the part: you, plus the fresh reviewer for R = 2.
- Flag: empty when nothing needs my attention. Otherwise
  `your rule (skill: <its pick>)`, `<model> advised: <reason>`,
  `untested` (a model outside `references/models.md`), a version flag
  from that file, or `same provider` (no second company checks the part).

List open choices, risks, undo and the reason for each design decision.
For standalone work, end with how to answer (`go` or a change such as
`part 2: astra high`, see `references/preferences.md`).

Show costs and limits from `references/roles.md`, including reserved
reviews. After approval launch only ready assignments within those
limits using `references/platforms.md`. Record tokens, time and tool
calls at completion (unknown if missing). Claude Code can show them
only in the finish notice.

## Step 5: Review against the brief

Run the brief's checks. Check the list of changed files against the brief.
After a fix, repeat the checks and any required review. Inspect the affected logic and any
assumptions a check could miss. Follow evidence into dependencies. Rereading everything would
cost what the helper saved.

**High-risk parts get a second look.** If a part's R score (cost of a
mistake) was 2, checks passing is not enough: a test can pass while the
result is still wrong. Before the verdict, start the fresh reviewer
named in the plan. By default (`references/models.md`, "The R = 2
reviewer") that is the large class at `high`, from the provider that did
not do the work (in Claude Code alone, `opus` at `high`). Its brief:
"Check this change against its brief: <brief>. Check results: <actual
results>. Look for an error that would pass every test and still give a
wrong result. Report what you find, or that you
found nothing." Log it as its own line in `.dispatch/log.tsv`
(`references/routing.md`); it feeds the verdict below but is not itself
a try of the part. It still consumes one approved call. If it cannot finish, hold the verdict and say why.

Judge each part. A Fail takes priority over a Fix.
- **Pass:** all checks pass, nothing outside the allowed files changed,
  and (for R = 2) the reviewer found nothing.
- **Fix:** one small problem you can fix in a few minutes. Fix it yourself.
  That is cheaper than a new helper.
- **Fail:** anything more, or the helper stopped and reported a problem,
  or (for R = 2) the reviewer found a real error.

## Step 6: Step up only on failure

Diagnose the failure before spending more. Repair a wrong brief first.
Repeat affected checks and reviews after a fix. The ladder in
`references/routing.md` limits escalation, never grants permission.
Use only approved attempts and settings within `references/roles.md`.
Otherwise hold and propose the smallest useful next step.

## Step 7: Log and learn

Before logging in git, add `.dispatch/` to the local exclude file
(`git rev-parse --git-path info/exclude`). Verify git ignores the log.
If tracked or still exposed, report the problem and skip the write.
Otherwise append one line per helper to `.dispatch/log.tsv` in the project
(format in `references/routing.md`).

When one kind has 5 or more executor lines, leave out reviews and count
parts at their starting setting, with retries tied to the original try.
Apply the same threshold to each starting setting separately, counting
each provider, model and version on its own:
- all passed at the chosen level: suggest trying one step down;
- two or more failed or needed a step up: suggest one step up.

Propose the change to the routing table and make it only on my OK. If the
evidence is thin, a newer version came out since the table was tested, or
Codex parts still rely on the provisional map in `references/models.md`,
suggest `/raca-model-fit` in Claude Code or `$raca-model-fit` in Codex.
A suggestion below default needs a passing optional lower round there
before it can become a routing row.

## How it starts

Manual activation only. A project agreement or explicit standing
instruction may direct a coordinator to follow this procedure without
changing that setting. The skill remains on trial.

## Typed with no task

If I type the name with nothing else, do only the review part of
Step 7: read the log, summarise it per kind of work (tries, verdicts,
step-ups, tokens), and suggest routing changes. Change nothing without my
OK.

## Report

After the review, tell me in a few lines: what each helper did, which
provider did and reviewed it, the verdict, any step-ups, and usage by provider
(including coordinator, reviews and retries, with unknowns explicit).
If providers disagreed, say on what and how the evidence
settled it; agreement alone does not prove the work is right. Mention
any routing change you suggest. If I changed the plan in a way I have
changed it before, offer to save that as a model preference
(`references/preferences.md`).
