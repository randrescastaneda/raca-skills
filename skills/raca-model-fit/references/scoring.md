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
| Out-of-scope files | Compare the full list of changes with the allowed list |
| Size of change | `git diff --shortstat HEAD` in the copy; words for writing |
| Format limits | count lines, words, sections against the brief |

Record the contestant’s changes before running checks, so test output
does not count against it. Take the Step 5 snapshot before measuring
lines. Use `git status --porcelain` for the list of files. Compare
ignored files with the starting inputs too. Include any
changes to them in the counts and the record for the judge.
Without git, use the file comparison in `platforms.md` for counts and code.
Leave the required `.model-fit-note.md` and the coordinator’s manual brief
out of the task output. Report a changed brief or missing note separately.

A failed check or an out-of-scope file is a fact. Pass it to the judge as
a fact ("tests: 2 of 14 fail; file R/old.R changed, not allowed"). Do not
let the judge decide whether it happened.

## Protections

- **Bar fixed first.** Before dispatch or judging, compare the task files
  with the locked plan. Only run paths and recorded checklist corrections
  from Step 2 may differ. Resolve any other mismatch from the locked plan.
- **No comparison.** One fresh judge per output. It never sees the other
  outputs, so it cannot rank them.
- **Blind codes.** Each output gets a random code, such as `K7`, different
  on every output, so a judge cannot follow one model across tasks.
- **Clean outputs.** Before judging, remove model names, signatures,
  "Co-Authored-By" lines, and chat about being an AI. Keep everything else
  as is, including the contestant's note.
- **Length is not quality.** The judge brief says so, and scope items make
  extra material a flaw.
- **Evidence for every fail.** A failed item without a quote, line or measured fact
  is sent to a new judge.
- **Judge model.** Use a strong model (Opus in Claude Code) so judges catch
  real errors in small-model work. If the judge's family is the same as a
  contestant's, say so in the report. Checklist items with evidence leave
  little room for taste.
- **Two judges in a test with both providers.** A judge may favour work in
  its own company's style. So each output gets two fresh blind judges: the
  large class of each provider at `high` (raca-dispatch `models.md`). They
  never see each other's answer. An item fails if either judge fails it
  with evidence that the coordinator confirms; an item without evidence
  goes to a new judge from the same provider. Report how often the two
  judges agreed, by contestant provider. A judge that fails the other
  company's work much more often is a bias to name in the limits.

## Judge brief

```
You are grading one output against a fixed checklist. You do not know who
or what produced it, and it does not matter.

Read only the task brief at <path>, the checklist at <path>, the original
task inputs needed to check it at <paths, or none>, the facts the
coordinator measured (<facts>) and the output and note at <paths>. <If a replayed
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

Do not change any file other than your answer, and do not call outside
services (ClickUp, GitHub, web APIs or other MCP servers). Reply with only
the verdict line.
```

## The decision

For each kind of work, first check the evidence of actual effort. An
inherited, omitted or unavailable setting is `unknown` unless the platform
or operator confirms what ran. A planned setting alone proves nothing.
Show such verdicts by task, with effort unknown. Exclude them from ranking,
effort comparisons, follow-up eligibility and model recommendations.
If none qualify, report quality alone, leave the table without data rows
and say what needs confirmation. Keep the original records intact.

For settings with confirmed effort, in this order:
1. Keep the contestants that passed **every** run of **every** task of
   that kind at that same actual effort, with the planned repeats. Exclude
   partial tests from the ranking. "Fix" is not a pass.
2. Among them, recommend the one that uses the least of my usage limit.
   With both providers, do this within each provider: each has its own
   limit and price, so tokens across providers do not compare. Give one
   answer per provider; raca-dispatch chooses between them. Use
   tokens times the model's price per token. Token counts alone mislead,
   because every helper pays the same start-up cost. If two are close
   (within about 20%), prefer the cheaper model. Without comparable token
   counts or prices, report quality only. In that case skip all cost-based
   choices below and list the passing settings instead.
3. If no contestant passed everything, say so. Recommend the one with the
   most passes, and list what each one missed. If every miss was a "Fix",
   say that a quick review is needed whatever the model, and recommend the
   cheapest model plus that review.
4. If every contestant passed every task of a kind, the cheapest model wins,
   but say that harder work of that kind was not tested.

A contestant is a model **and** an effort. Rank them by cost: a model's
`low` (only from the optional round 2) before its own default, before
`high`, and so on, unless the measured tokens say otherwise. When round 3
(step-up) shows that more effort fixed a failure, say so: in the routing
table, "step up" then means effort first, model second.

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
Versions tested: <short name = full id, for each contestant and judge>

## Answer
| Kind of work | Use | Confidence | Instead of | Cost compared |
| ... | Sonnet | Good | Opus | about 1/5 of the usage |
With both providers, one row per provider for each kind of work.

<Two or three sentences in plain words: what to use, and when to step up.>

## Routing table
<The section to paste into AGENTS.md; see below.>

## By task
| Task | Kind | Level | haiku | sonnet | opus | lower | step-up |
| replay-weights-fn | R code | hard | 1 of 2, 1 Fix | 2 of 2 | 2 of 2 | sonnet low: 2 of 2 | haiku high: 2 of 2 |
"haiku", "sonnet" and "opus" are each at their own default effort (round
1); "lower" and "step-up" are blank unless that round ran for this task.
For named contestants, replace those columns with one per actual model
and effort tested. Keep each effort separate.
Tokens per run (average) and time under each cell. Coordinator cost per
task (brief and review), estimated, in a last column.

## What the cheaper models missed
Per lost run: task, the failed item, the judge's evidence, and whether a
quick fix would have saved it.

## Instructions and scope
Per model: instructions broken, out-of-scope files, extra work added.

## Size classes (only with both providers)
Whether the results support the Codex classes in raca-dispatch's
`references/models.md`. If not, the order the evidence suggests, as a
proposed change to that file, made only on my OK.

## Limits of this test
Number of runs, tasks per kind, retried runs, any checklist changed after
the lock, judge family, judge agreement by provider, hints every
contestant inherited, kinds of work where nothing harder was tested. One
or two runs can show a pattern. They cannot prove one.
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
Versions tested: haiku = <full id>; sonnet = <full id>; codex:terra = <full id>.
| Work | Model | Effort | Step up when |
| Small doc edits | haiku | low | the text needs judgement across files |
| Shell and R checks | haiku | low | the change touches more than 2 files |
| Long docs from a spec | sonnet | low | always review; effort to default first |
| Long docs from a spec | codex:terra | default | always review |
Work not listed: score it with raca-dispatch.
Re-test when a newer version comes out or the work changes.
```

Rows name models without a version, so the table keeps working after a
release: raca-dispatch then runs the newest version and flags that the
evidence is about an older one. The "Versions tested" line is what lets it
notice, so never leave it out. If I ask to keep one exact version, say so
in a line under the table.

A model without a provider means Claude. Write Codex models as
`codex:<name>`. A kind of work may have one row per provider.

Each row requires a confirmed version and a confirmed effort of `low`,
`default` or `high`.

List only qualifying rows. Exclude named `low` runs from the table.
Keep partial retries and fallback suggestions
in the report, outside the tested table. If costs cannot be compared,
show the passing choices and ask which to keep. "Step up when" comes from where
the smaller model started to fail; if nothing failed, use the edge of what
was tested.
