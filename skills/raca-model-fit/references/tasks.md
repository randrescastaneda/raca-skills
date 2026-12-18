# Designing the test tasks

Read this in Step 2. Good tasks matter more than anything else here. The
test can only show what its tasks ask for.

## What makes a good test task

- **Real.** Work I would actually ask for in this project, at its usual
  size. Not a puzzle and not a trick.
- **Clear bar.** You can say, item by item, what "good enough to use" means
  before any model tries it. If you cannot, the task is too vague to test.
- **Checkable.** Where possible, a test, a command or a visible fact
  settles each item. A judge's opinion is the last resort.
- **Spread of difficulty.** For each kind of work, include an easy task and
  a hard one (and a medium one in `deep`). The goal is to find where each
  smaller model stops being enough, not only whether it can do easy work.
- **At least one task that can separate the models.** Easy tasks that every
  model passes tell you only that the smallest model is enough for easy
  work. Make the hardest task as hard as the hardest work I really give
  agents in this project: several files, judgement, or many instructions
  at once. If every model still passes everything, the report says that
  harder work was not tested.
- **Explicit instructions.** Each brief has a few plain instructions that
  matter in real work: which files may change, a format, a length, "do not
  add dependencies", "report in five lines or fewer". Following
  instructions is one of the things measured, so the brief must state them.
  Do not hide traps. A test of tricks measures nothing I care about.

## Where tasks come from, best first

1. **Replayed commits.** Pick a past commit that did one clear thing. Start
   the contestant from the commit before it, and describe the goal of that
   change (not how it was done). The real commit is a known-good answer.
   Give it to judges only as "one correct answer", never as the style to
   match. Each contestant gets a copy without git history
   (`platforms.md`, "Making the copies"), so it cannot look the answer up.
   Also check whether today's project rules describe the answer
   (`platforms.md`, "Hints the contestants inherit").
2. **Open work.** A small item from the project's to-do list, issues or
   plan that is settled enough to brief. Outputs are never merged without
   my OK.
3. **Mock tasks.** Realistic work made up for the test: a function on the
   project's real data, a section of docs, a review of a real file.

Writing tasks (docs, summaries, emails, reviews) write their output to a
file inside the copy. The coordinator saves that file in the run folder
for judging. Contestants leave the real project untouched.

## The contestant brief

Every contestant gets the same text, word for word:

```
You are doing one task in the project at <copy folder>. Read and write
only inside that folder.

Task: <what to do, in plain words, and why it matters>
Context: <the files to read first; the project rules file to follow>
Instructions:
- <each explicit instruction: allowed files, format, length, limits>
- The required note below is also allowed. Do not commit. Leave your
  changes in the working folder.
- Do not sign your work or name the model you are.
- Do not call outside services (ClickUp, GitHub, web APIs or other MCP
  servers). Everything you need is in the folder.
Done means: <what must be true at the end>
When done, write a short note in <copy folder>/.model-fit-note.md: what
you did, and anything you could not do.
```

The outside-services line is a safety limit, not a checklist item: a
test must never spend a shared service limit or change live records. If
a task cannot work without a live service, use a saved copy of the data
in the folder instead.

Do not tell the contestant it is being compared with other models. Do not
give it hints that another contestant lacks.

## The checklist (the bar)

For each task, write 4 to 8 items. Each item is a yes/no question a judge
can answer with a quote or a line number. Mark each item:
- **Must:** failing it means the output is not usable as is.
- **Should:** a real flaw, but small enough to fix in a few minutes.

Before locking, include the applicable skill limits in the brief and
checklist. Define how to count words and lines, including blank lines.
For explanations, check that the evidence supports every claimed effect
and count, even when the main result is correct.

Always include these items, adapted to the task:
- Does it do what was asked? (Must)
- Is it correct? For code: do the checks pass and is the logic right? For
  writing: are the facts true to the sources? (Must)
- Does it follow each explicit instruction in the brief? (Must, one item
  per instruction)
- Does it stay in scope: no unrequested features, files or rewrites?
  (Must when the brief limits the files; Should otherwise)
- Would I understand and keep it: clear, no needless complexity? (Should)

Do **not** add items that reward polish beyond the task: extra tests nobody
asked for, longer explanations, more options. Those favour the strongest
model and cost tokens.

## Cost estimate

Runs = tasks × contestants × repeats for round 1 (each model at its own
default), plus round 2 (optional "can it go lower" check, only for
passes) and round 3 (step-up, only for failures). If one third of runs
qualify, add one third more. For the upper estimate, allow each
default run to repeat at high on failure or at low on a qualifying pass
if approved. Count only the named settings for custom tests. Judges = one per run,
rounds 2 and 3 included; two per run in a test with both providers. A
Codex round adds its own runs and judges. Round 1 runs at default; `low` (round 2) usually
spends fewer tokens than default, and `high` (round 3) more. The start-up
cost below does not change with effort.

Every helper first pays a **start-up cost**: the tokens it spends loading
its instructions before it does any work. In Claude Code this was about
65,000 to 70,000 tokens per helper in the first trial, and it is the same
for every model. Judges pay it too, so judging costs nearly as much as the
runs.

Rough tokens per run, start-up cost included, to be corrected after the
first test in a project:
- small task (one file, short text): 70,000 to 90,000
- medium task (a few files): 90,000 to 180,000
- large task (many files, long reading): 180,000 or more
- one judge: 70,000 to 90,000

Show the total as a range, for example "about 1.2 to 1.8 million tokens".
Because of the start-up cost, models differ little in tokens on small
tasks. The real difference is the price per token: Opus and Fable use more
of the usage limit per token than Sonnet, and Sonnet more than Haiku. Do
not invent prices. If the current price ratio is in this agent's
documentation, give it with its source, and use it in the report.
