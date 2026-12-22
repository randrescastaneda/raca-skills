---
name: raca-model-fit
description: Test which model and effort level fit each kind of work in the current project. Runs realistic tasks with detailed briefs on several models and efforts in separate copies, has blind judges grade them against fixed criteria, and writes the routing table raca-dispatch reads. Costs many tokens. Use only when I type raca-model-fit.
disable-model-invocation: true
argument-hint: "[light|standard|deep] [kinds of work] [contestants like haiku-low opus] [manual | judge <folder>]"
---

# Model fit

I am an economist, not a software engineer. Use simple words and short
sentences, and say why before each step.

I often do not know which model and effort fit a piece of work. Too much
wastes tokens and does more than I asked; too little falls short. This
skill gives the cheaper models a fair test on my own project, so I can
trust the answer.

Two dials: the **model** decides whether a helper knows enough; the **effort**
decides how hard it tries (more files read, more checking). With a detailed
brief from a coordinator, a cheap model at low effort may be enough. This test
finds out where that stops being true.

You are the **coordinator**. You design the tasks, start the **contestants**
(one model doing one task in one run), measure them, send their outputs to
blind **judges**, and write the report. You never judge an output yourself: you
know which model made it.

## The rule that decides

The answer is **the cheapest model and effort that clear the bar every time
they were tried** for that kind of work. Quality above the bar earns nothing.
Extra work nobody asked for counts against a model, not for it. This rule
exists because a judge asked "which is best?" picks the strongest, most
polished output almost every time. It answers the wrong question. Read
`references/scoring.md` before judging. It has the bar, the judge brief, the
bias protections and the report template.

## Pick the mode

Type `/raca-model-fit` (Claude Code) or `$raca-model-fit` (Codex), then:
- a size: `light` (3 tasks, 1 run each: a first signal only), `standard`
  (4 to 5 tasks, 2 runs each; the default), `deep` (6 tasks, 3 runs each).
- words that name kinds of work ("R data cleaning and README writing"):
  build tasks only of those kinds.
- contestants, as model or model-effort (`haiku-low sonnet opus-high`; a model
  alone runs at its default effort). A name means its newest version; a full
  id tests another. Without this, use the effort ladder in Step 2. A named `low`
  test shows quality and cost. Only the lower round can qualify it for the table.
- `manual`: for agents that cannot start helpers on a chosen model. Write the
  briefs and tell me how to run them by hand (`references/platforms.md`).
- `judge <folder>`: resume at Step 5 with the locked plan and completed
  runs there. Check the plan against `lock.txt` first. If it is missing or
  changed, stop and tell me. Keep the key and usage records away from judges.

## Step 0: Warn about the cost

Before reading anything, say in two lines: this test runs every task on
every model several times, plus one judge per output, so it uses many
tokens and some of my usage limit. A cost estimate comes in Step 2, before
anything runs.

## Step 1: Learn the project

Read the project's rules (AGENTS.md, CLAUDE.md, README) and its structure,
plus the last 20 commits if available (`git log --oneline -20`). Ask at most two
questions at a time:
1. Which kinds of work I do here most (for example writing R code, fixing
   bugs, writing docs, reviewing, data analysis), unless I named them.
2. Which model and effort I use now, so the report can compare.

If the project has a dispatch log (`.dispatch/log.tsv`, written by
raca-dispatch), read it first. Kinds of work that failed or stepped up
there are the ones most worth testing.

## Step 2: Design the test, and lock it

Follow `references/tasks.md`. If the required mix will not fit the chosen
size, ask me to narrow the kinds or change size before locking the plan.
For each kind, design tasks at different difficulty levels. Give each task
a brief, a **checklist** (what
"good enough" means, item by item), its limits, and its checks. Prefer
**replayed commits**: a past change done again from the commit before it,
so a known-good answer exists. Make at least one task hard enough that a
smaller model might fail; easy tasks alone prove little. For a replay,
check that today's project rules do not give the answer away
(`references/platforms.md`, "Hints the contestants inherit").

Choose the contestants with the **effort ladder**, unless I named them:
- Round 1: the small, mid and large class (`haiku`, `sonnet`, `opus`),
  each at the model's own **default** effort, the floor raca-dispatch
  uses until a kind of work is tested. If this session can also start
  Codex helpers (as in T3 Code), offer the Codex classes; they about
  double the cost (`references/platforms.md`, "Both providers").
- Round 2 (optional "can it go lower" check), after round 1 is judged:
  for each model that passed every task of a kind at default, run that
  kind once more at `low` effort. This is the only way `low` earns a
  place in the routing table, and only for kinds of work it was tried
  on. It adds runs, so offer it in the plan and run it only on my OK.
- Round 3 (step-up, on failure), after round 1 is judged: every model
  that failed a task at default runs that task again at `high` effort.
  Effort goes up before the model does, so this shows whether more
  effort is enough or a bigger model is needed. Skip it when nothing
  failed. A retry of only the failed tasks shows whether effort helped.
  It cannot qualify high effort for a whole kind unless it covered every task.

Use the chosen size's repeat count in each round. First check each model's
newest version and efforts (`references/platforms.md`, "Versions"), and fix
the exact ids in the plan. If a model is missing, offer manual mode or a revised
plan. Record unavailable controls. Avoid duplicate runs. Unverified effort or
version is unknown. Only confirmed settings can earn a routing row.

Before writing in git, exclude `.model-fit/` locally (`git rev-parse --git-path info/exclude`).
Check that git ignores it. Stop if it is tracked or exposed. Use a fresh date
folder. If taken, use an unused suffix throughout.
Write `.model-fit/<date>/plan.md` with the tasks, briefs, checklists, the
contestants, the runs, and the cost estimate (formula in
`references/tasks.md`). Show me a short table: task, kind, level, what it
checks. Then give the estimate. Wait for my OK.

After my OK, the plan is **locked**. Record its fingerprint
(`shasum plan.md`) in `.model-fit/<date>/lock.txt`. Do not change the
bar after seeing outputs. If a checklist is wrong, keep the locked plan
intact. Record the correction separately, judge every affected output
again with it, and note it in the report.

## Step 3: Prepare a fair start

- In a git repository: check `git status`. If there are uncommitted
  changes, tell me and recommend committing first.
- Check task files against the locked plan (`references/scoring.md`, "Protections").
- Every contestant gets the same brief word for word, the same start and
  tools, the effort the plan gives it, and its own copy of the project
  without git history, so it cannot look up a replayed answer
  (`references/platforms.md`, "Making the copies"). It stays in its copy.
- Without git, use writing or analysis tasks with file outputs, or warn
  about size before copying the folder per run. Leave out `.model-fit/`.
  Use the starting copy and file comparison in `references/platforms.md`
  in place of git commands, Step 5 included.

## Step 4: Run the contestants

Follow `references/platforms.md` for this agent. Start this round’s runs in the
background at once when the platform allows it. As each one finishes,
record its tokens, time and number of tool calls in its `meta.json` right
away: in Claude Code these numbers appear only in the finish notice.

A run that stops because of the platform (rate limit, network) is retried
once on the same model from a fresh copy and noted. If that fails too,
mark the test incomplete. A run where the model gives up or crashes on
its own counts as a fail. That is information about the model.

## Step 5: Measure what needs no judge

For each run, save the output before running tests. For code tasks, save the
full change, new files included, to `runs/<code>/changes.diff` (in the copy:
`git add -A`, then `git diff --cached HEAD`). Copy the contestant's note to
`runs/<code>/note.md`. Follow `references/scoring.md`, "Measured", for ignored
files, files outside the allowed list, size and format limits. Then run the
task's tests. Record results in the run's `meta.json`. Judges read the change
and note, never `meta.json`, tokens or time. Efficiency is measured, never
guessed.

## Step 6: Judge blind

Follow `references/scoring.md`. Every run already has a random code, different
on every output (`references/platforms.md`), so a judge cannot follow one model
across tasks. The code-to-model key is in `key.json`; no judge reads it. Remove
model names and signatures. Start **one fresh judge per output** (two in a test
with both providers, one from each) with only the materials in the judge brief.
Each judge grades against the checklist, never against the other outputs.

Then check every failed item against its quote, line or measured fact.
Send an item with no evidence back to a new judge.

After each round, use the verdicts to select the next approved runs
from Step 2. Repeat Steps 3 to 6 for those runs before Step 7. For
`judge <folder>`, follow the manual handoff in `references/platforms.md`.

## Step 7: Decide and report

Unblind with `key.json`. Apply the rule that decides, per kind of work. Write
`.model-fit/<date>/report.md` from the template in `references/scoring.md`, and
show me its summary table. For every model that lost, say exactly what it
missed, so I can judge whether that gap matters for my work. Say plainly how
much one or two runs can prove.

The main product is the **routing table** ("Models for helpers") in the report.
Follow `references/scoring.md` for confirmed settings only. With both
providers, give the cheapest passing setting for each provider. Leave the table
empty if none qualify, including in manual and resumed tests. Report unknown
effort as quality evidence only. Never infer default effort.

Then offer, and wait for my answer:
1. **Spot check:** open one passed output from the cheapest passing model
   for me to read, so I can trust the verdict myself.
2. **Keep the answer:** add the routing table to AGENTS.md, or to
   `MODEL-GUIDE.md` with one line in AGENTS.md pointing to it, only on my
   OK. Only then can raca-dispatch use these results.
3. **Clean up:** give me the copies folder to delete; it is outside the
   project.
