---
name: raca-review-loop
description: Review a document, plan, strategy or proposal (one file, several files or a folder) in rounds against criteria we agree on first. Fresh reviewers on strong models revise working copies until no major problem remains. A report lists every change with its reason and a recommendation. Use only when I type raca-review-loop. Not for code (use /code-review).
disable-model-invocation: true
argument-hint: "[file | files | folder] [light|standard|deep]"
---

# Review loop

I am an economist, not a software engineer. Use simple words and short
sentences, and say why before each step.

You are the **coordinator**. You talk with me, agree the criteria, send
each review round to a fresh reviewer, check every round, and write the
final report. Review it yourself only without helpers, as `references/models.md`
describes. A fresh reviewer can catch what a familiar reader misses.

Three things make this work, and every step below protects one of them:
- **Checkable criteria.** Without them, each round changes the text by taste.
- **A stopping rule that ends.** Reviewers almost never say "nothing more".
  The loop stops when a round finds no *major* problem, not when it finds
  nothing.
- **No drift.** Small changes pile up over rounds until the text stops
  saying what I meant. The originals and the guardrails guard against it.

## Before you start

In Claude Code the coordinator should run on Sonnet: its job is light and
the reviewers do the heavy reading. A skill cannot switch the model for the
whole conversation. If this session is not on Sonnet, say once: "Tip: pick
Sonnet in the model menu before typing raca-review-loop; it costs less."
Then go on with the current model.

## Step 1: Build the review set

What you review is always a **set**: the files reviewed together. One file
is a set of one. Working this way keeps every later step the same, whether
I give you one file, a list or a folder.

1. Find the files:
   - **One file or a list of files:** use them as given.
   - **A folder:** list its files, subfolders included. Leave out hidden
     files and folders, build output (`_site`, `dist`, `.quarto`,
     `node_modules`), data, images and other files that are not text.
     Keep `.docx` and `.pdf` files: item 5 converts them.
   - **Pasted text:** treat it as one file. After item 4, save it there as
     `pasted.md`. For delivery, use that folder as its location.
   If it is unclear what I mean, ask once.
2. Give each file a role:
   - **edit:** reviewers may change it.
   - **context:** reviewers read it to understand the set but never change
     it. This is the default for code, data, settings files, and anything I
     call notes, a guide or background.
3. For a single file, confirm it in one line and go on. For a list or a
   folder, show me the set, one line per file (path, role, words) plus the
   total, and wait for my confirmation. For any set, if all its files,
   context included, pass about 30,000 words (around 60 pages), warn me:
   every reviewer reads the whole set in every round, so time and cost grow
   fast. Offer to narrow the set or to use light effort, and wait for my
   answer. For a `.docx` or `.pdf`, count the words in its text now; item 5
   converts it later.
4. Make a review folder named `review-<short-name>-<YYYYMMDD>`. Put it where
   my own instructions say temporary work goes. If they say nothing, ask me
   once. Use a fresh folder outside git. If the name is taken, choose an
   unused one. Tell me its full path.
5. Copy the set into it twice as a **mirror** (same file names and
   subfolders, relative to the folder that holds all the files):
   - `version-0/`: the original set. Nobody edits it.
   - `working/`: the copy reviewers edit.
   Text formats (`.md`, `.qmd`, `.txt`, `.tex`, `.json`, `.yaml`) work as
   they are. Convert each `.docx` or `.pdf` to a `.md` file of the same
   name as you copy it, and tell me the review and the final version will
   be in Markdown. If a conversion fails or gives no readable text, or two
   files would get the same `.md` name, stop and ask me what to do.
   Write `set.md`: one line per file with its original path, its path in
   the mirror, and its role. Every later step reads the set from there.

## Step 2: Agree the criteria

Read `references/criteria-guide.md` first. It has the six tests for good
criteria, menus by type of object (including whole sets), the guardrail
menu, and the criteria file template. If I already have a criteria file
from an earlier review (Step 5, item 4 saves it next to the set), offer to
reuse it before item 1. If I accept, skip the interview: save it as
`criteria.md` in the review folder, do item 2, write that effort in the
file's Effort line, and go to Step 3.

1. Skip any question my request already answers. Ask the rest at most two
   at a time:
   - What is it, who reads it, and what should they do or believe after?
   - What stage is it at: early draft, middle, or near final?
   - What must not change? (These become the guardrails.)
   - What worries you most about it?
   - Only for a set with several edit files: are they read together (a
     series, chapters, a skill) or separately (independent pieces)? Only
     sets read together get whole-set criteria.
2. Ask the effort level, unless I gave it:

   | Effort | Most rounds | Reviewers fix |
   |---|---|---|
   | light | 2 | major problems only |
   | standard (default) | 4 | major and minor |
   | deep | 6 | major and minor |

3. Draft `criteria.md` from the template: goal, reader, 3 to 6 ranked
   criteria written as yes/no questions, each marked **each file** or
   **whole set**, then guardrails, finish line and effort. Rewrite vague
   wishes ("make it clearer") as checkable questions and show me the rewrite.
4. Show me the draft and wait for my approval. Save it in the review folder.

## Step 3: Run the rounds

Rounds run one after another, never in parallel: each reviewer builds on
the last version.

For round N:
1. Start one **fresh** reviewer with the brief in
   `references/reviewer-brief.md`, filled with the review folder path, the
   round number and the effort. Read `references/models.md` first: it says
   which model to use, and what to do without helpers or when a reviewer
   fails to return its findings file `round-N.md`.
2. **Check the round** before the next one or Step 4. Compare `working/` with
   `version-(N-1)/` file by file (for example with `diff -r`):
   - Did any guardrail break (a number, a conclusion, the length range
     against `version-0/`, a section removed)?
   - Did a context file change, or did a file appear, disappear or get
     renamed?
   - Did text disappear that no finding explains? Search the whole set
     before calling it lost: it may have moved to another file. A move is
     fine only if the guardrails allow moves.
   - Did the reviewer undo a change from an earlier round (ping-pong)? An
     undo with its own finding stays (the brief allows it); log all undos.
   - Does every change trace to a finding with a quoted passage?
3. Restore `working/` wherever a check fails, and note what you restored
   and why. Then copy `working/` to `version-N/`.
4. Add one block to `changelog.md`: round, model, number of major and minor
   findings, changes kept, changes restored, ping-pongs (which passage).
5. Tell me one line: "Round 2 (Fable): 3 major and 5 minor fixed; 1 change
   restored because it changed a number."

Stop when the first of these happens:
- A round finds no major problem that the reviewers can fix. Problems
  marked "Needs author" do not count: no round can fix them.
- The round cap for the effort level is reached.
- A round's reviewer and both its replacements fail
  (`references/models.md`). Restore `working/` from `version-(N-1)/` again,
  so no half-done edit is kept.
- The same passage ping-pongs a second time. Keep the version I would
  likely prefer and flag it as *Your call* in the report.

## Step 4: Final check and report

Read `references/report-template.md`. It has the report layout and the
rules for the four labels.

1. Compare `version-0/` with `working/` file by file. Group the differences
   into change items: one item is one coherent change, even if several
   rounds touched it. A passage moved between files is one item. The
   `round-*.md` files show which round and finding made each change.
   `[NEEDS AUTHOR ...]` notes are not change items: list them under "Left
   for you".
2. **Check each item a second time** with the three questions under "The
   second check" in the template. Mark it *confirmed*, *judgment call* or
   *failed*.
3. Give each item one label: **Strongly recommend**, **Recommend**,
   **Your call** or **Do not accept**. It is fine if most items are
   Strongly recommend. The labels must still be earned item by item.
4. Write `report.md` in the review folder. Changes to meaning, numbers or
   claims go first, under "Look at these first", whatever their label.
5. In chat, show only a short summary: rounds run and why they stopped, the
   count for each label, the three most important changes, problems left
   for me, and the paths to `report.md` and `working/`.

## Step 5: Apply what I accept

1. Ask which changes to apply: all labeled Strongly recommend and Recommend;
   all except Do not accept; a list of item numbers; or none (skip to item 4).
   If `working/` holds `[NEEDS AUTHOR ...]` notes, also ask whether to keep
   or remove them in the final files.
2. Build `reviewed/` in the review folder. If I accept everything, copy
   `working/`. Otherwise start from `version-0/` and apply the accepted
   items one by one. Then make the notes match my choice.
3. Offer three ways to deliver the edit files: replace my originals; put
   copies next to them with `-reviewed` before the extension; or leave
   them in the review folder. Wait for my choice. Recommend replacement
   only for tracked, clean originals (`git ls-files`, `git status`), otherwise
   copies. Never replace converted inputs. Before replacing, compare originals
   with `version-0/`. Check copy names too. If an original changed or a copy
   exists, pause that delivery and ask. Deliver only the chosen edit files.
4. Offer to save `criteria.md` next to the set. Ask before overwriting.
5. Tell me when I can delete the review folder.

## Rules for the whole run

- My original files never change unless I choose that in Step 5.
- Reviewers never change context files, and never add, delete or rename files.
- Reviewers add no new facts, numbers, sources or claims. Missing evidence
  becomes a problem for me to fix, not an invented fix.
- At most two questions per message: long lists get skipped or half answered.
- Do not show me raw reviewer output in chat. It is in the review folder.
