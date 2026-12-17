---
name: raca-dispatch
description: Pick the model and effort for each helper agent when splitting a task among subagents. Writes a tight brief, scores the judgement left over, chooses the cheapest fit, reviews against the brief's checks, steps up only on failure, and logs results. Use only when I type raca-dispatch. Not for handing work to another app (use raca-handoff).
disable-model-invocation: true
---

# Dispatch

I am an economist, not a software engineer. Use simple words, and say why
before each step.

I like big work split among helpers: it keeps the main session's context
clean, and each part can run on the right model. You are the
**coordinator**. You plan, write the briefs, and review. The helpers are
**executors**: they follow a brief and make few decisions of their own.

The idea: a detailed brief moves the thinking to you, so the executor
needs little of it. A cheap model at low effort can then do the work. You
step up only when your review finds a problem. Two dials, two questions:
- **Model** answers "does it know enough?"
- **Effort** answers "will it try hard enough?" (more checking, more files
  read, more verification).

Change effort before model, one step at a time.

## Step 1: Decide whether to dispatch at all

A helper is not free. In Claude Code each one spends about 65,000 to 70,000
tokens loading its instructions before it does any work, on any model.
Dispatch a part only if at least one holds:
- it is bigger than that start-up cost (many files, long reading, long
  output);
- it keeps a lot of reading out of your context;
- it can run in parallel with other parts.

Do small parts yourself. Split the rest into parts that change different
files, so helpers do not overwrite each other.

## Step 2: Write a tight brief per part

Use `references/brief.md`. The aim is a brief that leaves almost no
decisions: exact files, steps, limits, a check per step, and when to stop
and report instead of guessing. If you cannot write it, the part is not
ready. Either plan it first yourself (or ask me), or treat it as a
judgement-heavy part in Step 3.

Writing the brief is real cost. Keep it short; point to files instead of
copying them.

## Step 3: Choose model and effort

First look for the project's **routing table**: a "Models for helpers"
section in AGENTS.md or CLAUDE.md, or a MODEL-GUIDE.md. A row that matches
this kind of work wins: it was tested in this project. Otherwise score the
part with `references/routing.md` and use its default table.

Score what is left **after** the brief, not the task as first described.

## Step 4: Show the plan, then dispatch

Show me one short table, then go on without waiting unless I asked to
approve dispatches:

| Part | Model | Effort | Why (one line) |

Start the helpers as `references/platforms.md` says for this agent. Start
independent parts at once. Record each helper's tokens, time and tool
calls as soon as it finishes; in Claude Code they appear only in the
finish notice.

## Step 5: Review against the brief

Run the brief's checks. Look at the change only where a check or the
helper's report points. Rereading everything would cost what the helper
saved. Judge each part:
- **Pass:** all checks pass and nothing outside the allowed files changed.
- **Fix:** one small problem you can fix in a few minutes. Fix it yourself.
  That is cheaper than a new helper.
- **Fail:** anything more, or the helper stopped and reported a problem.

## Step 6: Step up only on failure

Follow the ladder in `references/routing.md`: first the same model one
effort level up, then the next model at its default effort. At most two
steps. If the brief itself was the problem (the helper stopped because
something did not match), fix the brief first and retry at the same
level. If two steps fail, do the part yourself or ask me.

## Step 7: Log and learn

Append one line per helper to `.dispatch/log.tsv` in the project (format in
`references/routing.md`). In a git repository, add `.dispatch/` to
`.git/info/exclude`.

When the log has 5 or more lines for one kind of work, look at them:
- all passed at the chosen level: suggest trying one step down;
- two or more failed or needed a step up: suggest one step up.

Propose the change to the routing table and make it only on my OK. If the
evidence is thin, or the models changed since the table was tested,
suggest `/raca-model-fit` to test it properly.

## How it starts

Only when I type `/raca-dispatch`, followed by the task to split, or
alone. It is on trial: it runs only on request until a comparison shows it
saves tokens or time.

## Typed with no task

If I type `/raca-dispatch` with nothing else, do only the review part of
Step 7: read the log, summarise it per kind of work (tries, verdicts,
step-ups, tokens), and suggest routing changes. Change nothing without my
OK.

## Report

After the review, tell me in a few lines: what each helper did, the verdict,
any step-ups, and total helper tokens. Mention any routing change you
suggest.
