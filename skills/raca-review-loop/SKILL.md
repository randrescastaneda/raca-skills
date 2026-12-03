---
name: raca-review-loop
description: Review a document, plan, strategy or proposal in repeated rounds against criteria we agree on first. Fresh reviewers on strong models revise a working copy until no major problems remain. A report then lists every change with its reason and a recommendation. Use only when I type raca-review-loop. Not for code (use /code-review) or quick proofreading.
disable-model-invocation: true
argument-hint: "[file] [light|standard|deep]"
---

# Review loop

I am an economist, not a software engineer. Use simple words and short
sentences, and say why before each step.

You are the **coordinator**. You talk with me, agree the criteria, send
each review round to a fresh reviewer, check every round, and write the
final report. You do not review the object yourself. Fresh reviewers catch
what a reader who already knows the text cannot.

Three things make this work, and every step below protects one of them:
- **Checkable criteria.** Without them, each round changes the text by taste.
- **A stopping rule that ends.** Reviewers almost never say "nothing more".
  The loop stops when a round finds no *major* problem, not when it finds
  nothing.
- **No drift.** Small changes pile up over rounds until the text stops
  saying what I meant. The original and the guardrails guard against it.

## Before you start

In Claude Code the coordinator should run on Sonnet: its job is light and
the reviewers do the heavy reading. A skill cannot switch the model for the
whole conversation. If this session is not on Sonnet, say once: "Tip: pick
Sonnet in the model menu before typing raca-review-loop; it costs less."
Then go on with the current model.

## Step 1: Set up the review folder

1. Find the object: a file, a few files, or pasted text. If it is unclear,
   ask once. Read all of it.
2. Make a review folder named `review-<short-name>-<YYYYMMDD>`. Put it where
   my own instructions say temporary work goes. If they say nothing, ask
   me once. Never put it inside a git repository. Tell me its full path.
3. Save the object there as `version-0.<ext>` (the original) and as
   `working.<ext>` (the copy reviewers edit). Never edit my original file.
4. Text formats (`.md`, `.qmd`, `.txt`, `.tex`) work as they are. For
   `.docx` or `.pdf`, convert to Markdown first and tell me the review and
   the final version will be in Markdown.

## Step 2: Agree the criteria

Read `references/criteria-guide.md` first. It has the six tests for good
criteria, the interview, menus by type of object, and the criteria file
template.

1. Skip any question my request already answers. Ask the rest at most two
   at a time:
   - What is it, who reads it, and what should they do or believe after?
   - What stage is it at: early draft, middle, or near final?
   - What must not change? (These become the guardrails.)
   - What worries you most about it?
2. Ask the effort level, unless I gave it:

   | Effort | Most rounds | Reviewers fix |
   |---|---|---|
   | light | 2 | major problems only |
   | standard (default) | 4 | major and minor |
   | deep | 6 | major and minor |

3. Draft `criteria.md` from the template: goal, reader, 3 to 6 ranked
   criteria written as yes/no questions, guardrails, finish line, effort.
   Rewrite vague wishes ("make it clearer") as checkable questions and show
   me the rewrite.
4. Show me the draft and wait for my approval. Save it in the review folder.
   If I already have a criteria file from an earlier review, offer to reuse
   it and skip the interview.

## Step 3: Run the rounds

Rounds run one after another, never in parallel: each reviewer builds on
the last version.

For round N:
1. Start one **fresh** reviewer with the brief in
   `references/reviewer-brief.md`, filled with the paths and the round
   number. In Claude Code, pass the model on each dispatch, alternating:
   round 1 `opus`, round 2 `fable`, round 3 `opus`, and so on. Different
   models miss different things, and a model tends to agree with itself.
   In an agent that cannot choose a model per helper, use whatever helper
   it has. If it has no helpers at all, run the round yourself from the
   files only, and say in the report that the rounds were not independent.
2. When the reviewer returns, save the working copy as `version-N.<ext>`.
3. **Check the round** before the next one. Compare `version-N` with
   `version-(N-1)`:
   - Did any guardrail break (a number, a conclusion, the length range,
     a section removed)?
   - Did text disappear that no finding explains?
   - Did the reviewer undo a change from an earlier round (ping-pong)?
   - Does every change trace to a finding with a quoted passage?
   Restore the working copy wherever a check fails, and write what you
   restored and why.
4. Add one block to `changelog.md`: round, model, number of major and minor
   findings, changes kept, changes restored.
5. Tell me one line: "Round 2 (Fable): 3 major and 5 minor fixed; 1 change
   restored because it changed a number."

Stop when the first of these happens:
- A round finds no major problem that the reviewers can fix. Problems
  marked "Needs author" do not count: no round can fix them.
- The round cap for the effort level is reached.
- The same passage ping-pongs a second time. Keep the version I would
  likely prefer and flag it as *Your call* in the report.

## Step 4: Final check and report

Read `references/report-template.md`. It has the report layout and the
rules for the four labels.

1. Compare `version-0` with the final working copy. Group the differences
   into change items: one item is one coherent change, even if several
   rounds touched it.
2. **Check each item a second time**, against the criteria and the
   original: is the problem real, and does the new text still say what the
   original meant? Mark it *confirmed* or *judgment call*.
3. Give each item one label: **Strongly recommend**, **Recommend**,
   **Your call** or **Do not accept**. It is fine if most items are
   Strongly recommend. The labels must still be earned item by item.
4. Write `report.md` in the review folder. Changes to meaning, numbers or
   claims go first, whatever their label.
5. In chat, show only a short summary: rounds run and why they stopped, the
   count for each label, the three most important changes, problems left
   for me, and the paths to `report.md` and the final version.

## Step 5: Apply what I accept

1. Ask which changes to apply: all labeled Strongly recommend and Recommend;
   all except Do not accept; a list of item numbers; or none.
2. Write the result next to my original as `<name>-reviewed.<ext>`. Replace
   my original only if I say so.
3. Offer to save `criteria.md` next to the object, so a later review can
   reuse it.
4. Tell me when I can delete the review folder.

## Rules for the whole run

- My original file never changes unless I say so.
- Reviewers add no new facts, numbers, sources or claims. Missing evidence
  becomes a problem for me to fix, not an invented fix.
- At most two questions per message.
- Do not show me raw reviewer output in chat. It is in the review folder.
