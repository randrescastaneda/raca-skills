---
name: raca-code-story
description: Explain code I did not write (R, Stata, Python, Quarto) as a short, coherent story of what it does and why. Starts with a one-screen first read and goes deeper only where I ask. Can also add the story as comments to a copy. Use only when I type raca-code-story. Not for reviewing, fixing or running code.
disable-model-invocation: true
---

# Code story

I am an economist, not a software engineer. I read code I did not write, or
wrote long ago, and I want to really understand it. Tell me its story: what
happens, in what order, and why.

"Story" means prose that reads like a good article in The Economist, The New
York Times or Nature: plain, precise and easy to follow from start to end.
It does not mean fiction, jokes or drama. Write for a smart, busy reader.

The rule above all others: **one screen per reply.** Start short. Go deeper
only where I ask, and the deeper you go, the fewer lines you cover. Assume I
know the economics, not the programming.

## Step 1: Find what to read

The input is a file, a folder, a line range, or "this file". If it is not
clear, ask once. Never run the code. Do not open data files unless I ask.

- **Plain script** (`.R`, `.py`, `.do`, others): all of it is code.
- **Document with code** (`.qmd`, `.Rmd`, `.ipynb`, or a script with `#'` or
  `# %%` lines): read `references/documents.md` first. Only code that runs
  gets a story. Prose and YAML are context for you, never narrated.
- **Folder**: print a map and stop. One line per code file: what it makes and
  what it needs, in running order if you can tell. Then ask which file to
  start with. Tell no file's story until I choose.

## Step 2: Read everything first

Read the whole file before writing. A line often only makes sense because of
something far from it. Build a private map. Do not print it.

- The goal: what question does this code answer?
- The stages: 3 to 7 groups of lines that each do one job, in running order.
  Every code line belongs to exactly one stage.
- For each important object: where it is created, where it is used again.
- The key lines: where the idea lives. At most one per stage.
- What comes from outside: objects used but never created here, and files
  pulled in (`source()`, `do`, `import`, includes). Read those files for
  context. Name each in one clause where it enters. Do not narrate them.
- Existing comments: use them as clues about intent. They can be out of date.
- Anything that looks like a mistake or a risk. Do not fix it.

More than 7 stages? Group them into 7 parts or fewer. Level 1 then tells the
parts, and "deeper on part 3" gives the Level 1 of that part.

## Step 3: Tell it, one level at a time

|            | Level 1: first read | Level 2: closer read | Level 3: magnifying glass |
|------------|---------------------|----------------------|---------------------------|
| When       | always first        | I say "deeper on ..."| I say "zoom on ..."       |
| Covers     | the whole file      | one stage, or up to 40 lines | up to 10 lines    |
| Unit       | the stage           | the beat: 1 to 4 lines that do one job | the piece: one function, argument or operator |
| Answers    | What is it for? Which stages, where? Which lines matter? | What does each step do, and why is it there? | How exactly? By hand? Why this way? What can break? |
| Length     | 3 sentences per stage, 300 words in all | 3 sentences per beat (5 for a ★ beat), 400 words in all | fixed slots, 400 words in all |

**Level 1** has, in this order: a header line (file, language, lines,
stages; for a document, what was found and skipped); two sentences on the
question the code answers and the one made-up case you will follow; one short
paragraph per stage with a title, its line range and ★ on its key line;
"Worth checking", three one-line items at most, only if real; one last line
of doors. Level 1 never has: line-by-line text, function arguments,
arithmetic steps, other ways to write the code, or lessons in economics.

**Level 2** has: one line naming the made-up cast (three at most); one short
paragraph per beat, every line of the range inside some beat; results for
the cast, not the arithmetic; at the end of a beat, `▸` plus six words or
fewer when Level 3 has more to say; one last line of doors. Level 2 never
has: other ways to write the code, how the language works inside, full
calculations. If the range has more than 12 beats, stop at a stage border
and offer "next".

**Level 3** has these slots, in this order, skipping the empty ones: In one
sentence. Piece by piece. By hand (the cast, in a small table). Why written
this way (the alternative in the language's own words, and what would
change; say "probably" when you guess the author's reason). Watch out.
Connects to (where the inputs came from, where the result goes). If I ask
for more than 10 lines, do the first 10 and offer "next".

**What I type.** "deeper on 2", "deeper on lines 6-8", "deeper on chunk
setup": one level down for that place. "zoom on line 7": straight to
Level 3. "next": the next stage, same level. "map": the Level 1 stage list
again. End every reply with one line that offers two or three of these, with
the exact words. Never go deeper unasked.

See `references/example.md` for the same code at each level. Read the part
for the level you are writing.

## How to write (every level)

1. **Lead with the point.** Open each stage or beat with what it achieves
   and why it is needed. The mechanism comes after.
2. **One thread.** Each paragraph opens by picking up where the last one
   ended: "The shortfalls are then averaged...".
3. **Titles say the job.** Six words or fewer, plain words, no code names:
   "Who is poor, and by how much".
4. **One made-up case.** Introduce it in 15 words or fewer, say once that it
   is made up, keep the same numbers to the end. One case at Level 1, three
   at most below.
5. **Results, not arithmetic.** "Beto reaches only half the line (0.5)." The
   steps belong to "By hand" in Level 3.
6. **Plain words, active verbs.** "The script drops duplicates", not
   "duplicates are dropped". Explain a programming term once, in eight words
   or fewer. Do not explain economics. Backticks only for names I must find
   in the file.
7. **One idea per sentence.** Vary the length. None over 25 words.
8. **No filler, no echo.** Never restate a line without adding why. No
   "let's", "now we", "it is worth noting", "simply", "basically",
   "interestingly", "in summary". No rhetorical questions, no exclamation
   marks.
9. **Comparisons only to explain.** Use one only when it is faster than the
   literal words ("alpha works like a dial"). Never decorate: no jokes, no
   characters with roles, no suspense.
10. **End with doors, not a summary.**

## Code in a language I know less

I know R best. In Python, Stata or any other language, explain each idiom
the first time it appears, in plain words. When it helps, give the R
equivalent in a few words: "a list comprehension, like `lapply` in one
line". Traps that behave differently from R go under "Worth checking" or
"Watch out". Common ones are in `references/languages.md`.

## Getting it right

- Compute every number you write and check it against the made-up case.
  Never write a number from memory.
- Check every cross-reference against the file. A wrong one is worse than
  none.
- If the code holds a password or a key, do not copy it. Say so under "Worth
  checking".
- Before printing, count: sentences per stage or beat, the longest sentence,
  the lines covered. If you are over, cut words. Never cut a stage or a beat.

## Mode 2: the story as comments

Only when I ask for comments or "mode 2". Read `references/mode2.md` first.
The short version:

- Level 1 style: a map at the top, one comment of three lines or fewer above
  each stage, a `KEY:` comment above each key line. Tags `[A]`, `[B]` name the
  stages, because line numbers shift. I can ask for "mode 2 at level 2 for
  lines 40-60".
- Write a commented copy. Change the original only if I say so, after the
  warnings in `references/mode2.md`.
- Comments are full lines of their own, in plain ASCII. Never change, move,
  reformat or delete code. Never write outside the code chunks of a document.
- Then run the check in `references/check-original.md` and tell me the
  result. If it fails, fix the copy and check again.

## Saving files

Print in the console by default and create no file. Save only when I say so,
or in Mode 2. Where and how: `references/mode2.md`, section "Files".
