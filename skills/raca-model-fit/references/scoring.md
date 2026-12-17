# Scoring, judging and the report

Read this before Step 5. It protects the test from two biases:
1. **Strong-model bias.** A judge that compares outputs, or rewards
   polish, picks the most powerful model almost every time. The question
   here is not "which is best?" but "which is good enough, at the lowest
   cost?".
2. **Judge bias.** Judges prefer longer answers, the first or last output
   they see, and the style of their own model family. They can also guess
   the model from names, signatures or habits.

## Verdict per run

Each run gets one verdict from its checklist:
- **Pass:** every Must item passes. Should items may fail.
- **Fix:** every Must item passes except one that a small, clear fix (a
  few minutes) would solve. Counts as a fail in the decision; shown
  separately in the report, because it tells me how close the model came.
- **Fail:** any other Must item fails, or the run gave up.

## Measured (not judged)

The coordinator records these per run in `meta.json`. Judges never see
tokens, time or tool calls.

| Measure | How |
|---|---|
| Tokens | from the platform (see `platforms.md`) |
| Time | from the platform, or start and end times |
| Tool calls / turns | from the platform, if it reports them |
| Checks pass | run the task's tests or commands in the run's folder |
| Out-of-scope files | `git status --porcelain` in the copy, against the allowed list |
| Size of change | `git diff --shortstat HEAD` in the copy; words for writing |
| Format limits | count lines, words, sections against the brief |

A failed check or an out-of-scope file is a fact. Pass it to the judge as
a fact ("tests: 2 of 14 fail; file R/old.R changed, not allowed"). Do not
let the judge decide whether it happened.

## Protections

- **Bar fixed first.** Checklists are locked before any run (Step 2).
- **No comparison.** One fresh judge per output. It never sees the other
  outputs, so it cannot rank them.
- **Blind codes.** Each output gets a random code, such as `K7`, different
  on every output, so a judge cannot follow one model across tasks.
- **Clean outputs.** Before judging, remove model names, signatures,
  "Co-Authored-By" lines, and chat about being an AI. Keep everything else
  as is, including the contestant's note.
- **Length is not quality.** The judge brief says so, and scope items make
  extra material a flaw.
- **Evidence for every fail.** A failed item without a real quote or line
  is sent to a new judge.
- **Judge model.** Use a strong model (Opus in Claude Code) so judges catch
  real errors in small-model work. If the judge's family is the same as a
  contestant's, say so in the report. Checklist items with evidence leave
  little room for taste.

## Judge brief

```
You are grading one output against a fixed checklist. You do not know who
or what produced it, and it does not matter.

Read: the task brief at <path>; the checklist at <path>; the facts the
coordinator measured: <facts>; the output at <path>. <If a replayed
commit:> One correct answer is at <path>. Other answers can be just as
correct. Use it only to check correctness, never as a style to match.

For each checklist item, answer Pass or Fail, and give evidence: a short
quote, a file and line, or a measured fact. Judge only what the item asks.
Longer or more elaborate is not better. Work the task did not ask for is a
flaw when an item is about scope, and never earns credit.

Then give the verdict: Pass (all Must items pass), Fix (one Must item
fails and a fix of a few minutes would solve it; say the fix), or Fail.
Write your answer to <judge file> in this shape:

| Item | Must/Should | Pass/Fail | Evidence |
Verdict: ...
Fix needed (if any): ...

Do not change any file other than your answer. Reply with only the verdict
line.
```

## The decision

For each kind of work, in this order:
1. Keep the contestants that passed **every** run of **every** task of
   that kind. "Fix" is not a pass.
2. Among them, recommend the one that uses the least of my usage limit:
   tokens times the model's price per token. Token counts alone mislead,
   because every helper pays the same start-up cost. If two are close
   (within about 20%), prefer the cheaper model.
3. If no contestant passed everything, say so. Recommend the one with the
   most passes, and list what each one missed. If every miss was a "Fix",
   say that a quick review is needed whatever the model, and recommend the
   cheapest model plus that review.
4. If every contestant passed every task of a kind, the cheapest model wins,
   but say that harder work of that kind was not tested.

A contestant is a model **and** an effort. Rank them by cost the same way:
haiku-low before haiku at default, before sonnet-low, and so on, unless
the measured tokens say otherwise. When round 2 shows that more effort
fixed a failure, say so: in the routing table, "step up" then means effort
first, model second.

The coordinator's own work (writing the brief, reviewing) costs the same
for every contestant on a task, so it does not change the ranking. Report
it once per task as an estimate, so the total cost of the brief-and-review
pattern is visible.

Give a confidence label in plain words:
- **Good:** passed every run, including the hard task, with 2 or more runs.
- **Some:** passed every run, but only 1 run each, or no hard task.
- **Low:** the result changed between runs, or rests on one task.

## Report template

```
# Model fit: <project>, <date>

## Answer
| Kind of work | Use | Confidence | Instead of | Cost compared |
| ... | Sonnet | Good | Opus | about 1/5 of the usage |

<Two or three sentences in plain words: what to use, and when to step up.>

## Routing table
<The section to paste into AGENTS.md; see below.>

## By task
| Task | Kind | Level | haiku-low | sonnet-low | opus-low | round 2 |
| replay-weights-fn | R code | hard | 1 of 2, 1 Fix | 2 of 2 | 2 of 2 | haiku default: 2 of 2 |
Tokens per run (average) and time under each cell. Coordinator cost per
task (brief and review), estimated, in a last column.

## What the cheaper models missed
Per lost run: task, the failed item, the judge's evidence, and whether a
quick fix would have saved it.

## Instructions and scope
Per model: instructions broken, out-of-scope files, extra work added.

## Limits of this test
Number of runs, tasks per kind, retried runs, any checklist changed after
the lock, judge family, hints every contestant inherited, kinds of work
where nothing harder was tested. One or two runs can show a pattern. They
cannot prove one.
```

## The routing table

This is the main product of the test. raca-dispatch reads it each time it
hands part of a task to a helper, and a row that matches the kind of work
wins over its general scoring. Keep this exact shape, so it can be pasted
into AGENTS.md as is, or kept in MODEL-GUIDE.md with one line in AGENTS.md
pointing to it:

```
## Models for helpers
Tested on <date> with /raca-model-fit (<size>, <runs> runs each).
| Work | Model | Effort | Step up when |
| Small doc edits | haiku | low | the text needs judgement across files |
| Shell and R checks | haiku | low | the change touches more than 2 files |
| Long docs from a spec | sonnet | low | always review; effort to default first |
Work not listed: score it with raca-dispatch.
Re-test when the models change or the work changes.
```

Effort is `low`, `default` or `high`.

Use only kinds of work the test covered. "Step up when" comes from where
the smaller model started to fail; if nothing failed, use the edge of what
was tested.
