---
name: raca-model-fit
description: Test which model fits which kind of task in the current project. Builds realistic test tasks, runs each on several models in separate copies, has blind judges grade them against criteria fixed in advance, and recommends the cheapest model that reliably clears the bar. Costs many tokens. Use only when I type raca-model-fit. Not for general model advice.
disable-model-invocation: true
argument-hint: "[light|standard|deep] [kinds of work] [models] [efforts] [manual | judge <folder>]"
---

# Model fit

I am an economist, not a software engineer. Use simple words and short
sentences, and say why before each step.

I often do not know which model to use for a piece of work in a project. A
model that is too strong wastes tokens, overthinks, and does more than I
asked. A model that is too weak falls short. I barely use Haiku and Sonnet
because I do not know if they are good enough. This skill gives them a fair
test on my own project, so I can trust the answer.

You are the **coordinator**. You design the tasks, start the
**contestants** (one model doing one task in one run), measure them, send
their outputs to blind **judges**, and write the report. You never judge an
output yourself: you know which model made it.

## The rule that decides

The answer is **the cheapest model that clears the bar every time it was
tried** for that kind of work. Quality above the bar earns nothing. Extra
work nobody asked for counts against a model, not for it. This rule exists
because a judge asked "which is best?" picks the strongest, most polished
output almost every time. It answers the wrong question. Read
`references/scoring.md` before judging. It has the bar, the judge brief,
the bias protections and the report template.

## Pick the mode

Type `/raca-model-fit` (Claude Code) or `$raca-model-fit` (Codex), then:
- a size: `light` (3 tasks, 1 run each: a first signal only), `standard`
  (4 to 5 tasks, 2 runs each; the default), `deep` (6 tasks, 3 runs each).
- words that name kinds of work ("R data cleaning and README writing"):
  build tasks only of those kinds.
- models to compare (`haiku sonnet opus fable`): default `haiku sonnet opus`.
- `efforts`: compare effort levels instead of, or as well as, models,
  written as model-effort (`efforts sonnet-low sonnet-high opus`; a model
  alone runs at its normal effort). Use this when the worry is
  overthinking.
- `manual`: for agents that cannot start helpers on a chosen model. Write the
  briefs and tell me how to run them by hand (`references/platforms.md`).
- `judge <folder>`: judge and report on outputs I ran by hand.

## Step 0: Warn about the cost

Before reading anything, say in two lines: this test runs every task on
every model several times, plus one judge per output, so it uses many
tokens and some of my usage limit. A cost estimate comes in Step 2, before
anything runs.

## Step 1: Learn the project

Read the project's rules (AGENTS.md, CLAUDE.md, README) and its structure,
plus the last 20 commits (`git log --oneline -20`). Then ask me, at most two
questions at a time:
1. Which kinds of work I do here most (for example writing R code, fixing
   bugs, writing docs, reviewing, data analysis), unless I named them.
2. Which model and effort I use now, so the report can compare.

## Step 2: Design the test, and lock it

Follow `references/tasks.md`. For each kind of work, design tasks at
different difficulty levels. Give each task a brief, a **checklist** (what
"good enough" means, item by item), its limits, and its checks. Prefer
**replayed commits**: a past change done again from the commit before it,
so a known-good answer exists. Make at least one task hard enough that a
smaller model might fail; easy tasks alone prove little. For a replay,
check that today's project rules do not give the answer away
(`references/platforms.md`, "Hints the contestants inherit").

Write `.model-fit/<date>/plan.md` with the tasks, the checklists, the
contestants, the runs, and the cost estimate (formula in
`references/tasks.md`). Show me a short table: task, kind, level, what it
checks. Then give the estimate. Wait for my OK.

After my OK, the plan is **locked**. Record its fingerprint
(`shasum plan.md`) in `.model-fit/<date>/lock.txt`. Do not change the
bar after seeing outputs. Changing it then would let the results decide
what "good" means. If a checklist turns out to be wrong, fix it for every
output and judge them all again, and say so in the report.

## Step 3: Prepare a fair start

- In a git repository: check `git status`. If there are uncommitted
  changes, tell me and recommend committing first. Add `.model-fit/` to
  `.git/info/exclude`.
- Every contestant gets: the same brief, word for word; the same start;
  its own copy of the project, without git history, so it cannot look up
  a replayed answer (`references/platforms.md`, "Making the copies"); the
  same tools; default effort unless effort is what is tested. It reads and
  writes only inside its copy.
- Not a git repository: use writing and analysis tasks whose output goes in
  a file, or copy the folder per run after warning about its size.

## Step 4: Run the contestants

Follow `references/platforms.md` for this agent. Start all runs in the
background at once when the platform allows it. As each one finishes,
record its tokens, time and number of tool calls in its `meta.json` right
away: in Claude Code these numbers appear only in the finish notice.

A run that stops because of the platform (rate limit, network) is retried
once on the same model and noted. A run where the model gives up or
crashes on its own counts as a fail. That is information about the model.

## Step 5: Measure what needs no judge

For each run, check what a script or command can check (see
`references/scoring.md`, "Measured"): the task's tests, files changed
outside the allowed list, size of the change, the format limits in the
brief. Write the results in the run's `meta.json`. For code tasks, save
the full change, new files included, to `runs/<code>/changes.diff` (in the
copy: `git add -A`, then `git diff --cached HEAD`). Copy the contestant's
note to `runs/<code>/note.md`. Judges read that
file. Judges do not see the numbers for tokens and time. Efficiency is measured, never guessed.

## Step 6: Judge blind

Follow `references/scoring.md`. Every run already has a random code,
different on every output (`references/platforms.md`), so a judge cannot
follow one model across tasks. The code-to-model key is in `key.json`; no
judge reads it. Remove model names and signatures. Start **one fresh judge per output**, with only the task, its
checklist and that one output. A judge grades against the checklist, not
against the other outputs.

Then check each judge's evidence: every failed item must quote something
real in the output. Send an item with no evidence back to a new judge.

## Step 7: Decide and report

Unblind with `key.json`. Apply the rule that decides, per kind of work.
Write `.model-fit/<date>/report.md` from the template in
`references/scoring.md`, and show me its summary table. For every model
that lost, say exactly what it missed, so I can judge whether that gap
matters for my work. Say plainly how much one or two runs can prove.

The main product is the **model guide for helpers** in the report: a short
table, ready to paste, that tells a main session which model and effort to
use for each kind of work when it hands parts of a task to helpers.

Then offer, and wait for my answer:
1. **Spot check:** open one passed output from the cheapest passing model
   for me to read, so I can trust the verdict myself.
2. **Keep the answer:** add the model guide to AGENTS.md, or to
   `MODEL-GUIDE.md` with one line in AGENTS.md pointing to it, only on my
   OK.
3. **Clean up:** give me the copies folder to delete; it is outside the
   project.
