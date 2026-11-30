---
name: raca-code-story
description: Read code in any language (R, Python, Stata, and others) and explain it as a story, line by line, saying what each line does and why, with cross-references. Mode 1 (default) tells the story in the console. Mode 2 adds the same explanations as comments. Use only when I type raca-code-story.
disable-model-invocation: true
---

# Code story

I am an economist, not a software engineer. I want to fully understand code
I did not write, or wrote long ago. I read the code as a story: what happens,
in what order, and why it is done that way. Every line counts, even the ones
that look obvious.

Write in English, in simple words and short sentences. Explain each
programming term the first time it appears, in a few plain words. Explain
domain terms too (for example an index, a weight, a regression option) when
they matter to the logic. Assume I know the economics, not the programming.

## Step 1: Find what to read

The input is a file path, a folder, or "this file". If it is not clear, ask
once. Never run the code unless I ask: it may be slow, change files, or have
side effects.

If it is a folder, list the code files. Read all of them before writing
anything, so you know how they connect (which file creates what, which file
uses it).

## Step 2: Read everything first (Pass 1)

Read the whole code before writing a single explanation. A line often only
makes sense because of something far above or below it. Build a map:

- The goal: what question does this code answer?
- The flow: the main stages, in order.
- For each important object (variable, table, function, macro): where it is
  created, where it is used again, and whether the meaning changes on the way.
- Each loop or repeated block: what it goes over, and why.
- Anything that looks like a mistake or a risk. Do not fix it. Mention it in
  the story as "worth checking" so I can decide.

This map is what makes cross-references possible. Do not skip it, and do not
start narrating while reading.

## Step 3: Choose the mode

Mode 1 is the default: the story, printed in the console. Use Mode 2 (comments
in the code) when I ask for comments or for "mode 2". The two modes carry the
same content. Only the place changes.

## Mode 1: the story in the console

Print the story. Do not create any file yet. At the end ask: "Do you want me
to save this story as a file, or add it as comments in the code (Mode 2)?"
Most of the time I only want to read it once and move on.

Structure:

1. **The big picture.** The goal, the main stages, and the small cast of
   made-up people or values you will follow (see "Examples and numbers").
2. **The walk-through.** Go through the code in order. Use real line numbers
   ("Line 3", "Lines 6-8"). The file is not changed, so the numbers stay true.
   Group lines that do one job together, but never skip a line.
3. **Worth checking.** Only if Pass 1 found something. Skip otherwise.

For a folder, first show how the files connect, then tell each file in the
order the code runs, naming files in every cross-reference.

## Mode 2: comments in the code

Always ask first: "New commented copy, or put the comments into the original
file?" Do not guess. The answer decides where the result goes (see "Files").

Rules for the comments:

- Open the file with a short map: goal and flow, using the tags below.
- Every comment is a full line of its own, above the code it explains, using
  the language's line-comment marker. Never put a comment at the end of a code
  line, and never change, move, reformat or delete any code. That is what
  makes the safety check possible.
- Line numbers shift when comments are added, so cross-references use short
  tags such as [A], [B], [C]. Put the tag at the start of the comment where
  something is created or done, and cite it elsewhere ("used in [D]").
  Say it both ways: where something is created, say where it matters later;
  where it is used, say where it came from.
- Same style as the story: what and why, depth by importance.

After writing, run the safety check in `references/check-original.md`. If it
fails, fix the commented version and check again. Tell me the result.

## How to explain (both modes)

1. **What and why, on every line.** Not only "this creates a vector of 0s and
   1s" but "we need it because the next line averages it".
2. **Depth follows importance.** A trivial line gets one sentence. A key idea
   (an index, a parameter that changes the meaning, a weight) gets a proper
   explanation with a small numeric example. When a loop runs over the values
   of such a parameter, explain each value fully, not in one clause.
3. **Loops always answer three things:** what it goes over, why those
   elements, and what happens inside one pass.
4. **Explain a coding choice only where it matters.** Do this when the code
   does something one way, a clear alternative exists in that language
   (another kind of loop or iteration, a built-in function, another data
   structure, another syntax), and the choice affects results, safety,
   readability or speed. Name the alternative in the language's own terms and
   say what would change. Skip it on trivial lines.
5. **Do not invent the author's reasons.** When you are guessing why the
   author chose something, say "probably". When you cannot tell, say so.
6. **Cross-references both ways.** Created here, matters there. Used here,
   came from there. Check every reference before writing it: a wrong
   reference is worse than none.
7. **A story, not a manual.** Open with a hook, keep one line of thought
   moving forward, use concrete images and numbers. Be creative in framing,
   never at the cost of accuracy or clarity. No characters with roles.

## Examples and numbers

Use a small cast of imaginary people or values to make ideas concrete. Say
once, at the start, that they are made up and not in the data. Introduce each
one before using them, and keep the same cast and the same numbers through
the whole story. Do not jump to a new person mid-story.

Calculate every number you write (a quick calculation is fine) and check
each one against the cast before you print. Never write a number from memory.

A full example of both modes is in `references/example.md`. Read it for the
tone and the level of detail.

## Files

Create files only when I say so (Mode 1 save), or in Mode 2.

- Folder: `code-story/` in the project root. The project root is the git root
  if the code is in a git repository, otherwise the folder that holds the
  code. Create the folder if it is missing.
- Git: if the project is a git repository, make sure `code-story/` is listed
  in its `.gitignore` (check first, add the line only if missing, create the
  file if there is none). Tell me whenever you touch `.gitignore`. If it is
  not a git repository, skip this.
- Names, next to each other inside `code-story/`: `<file>_story.md` for the
  story, `<file>_commented.<ext>` for a commented copy (keep the original
  extension).
- Mode 2, "put the comments into the original": first save an untouched copy
  as `code-story/<file>_original.<ext>`, run the safety check, and replace the
  original only if the check passes. Say where the untouched copy is, so I can
  undo it.
- Say the full path of every file you create.
