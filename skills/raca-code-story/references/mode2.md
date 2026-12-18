# Mode 2: the story as comments

## What to write

Use Level 1 by default. If a story accompanies the copy, apply the full
answer limit in SKILL.md, including the check result. Use one short, unbroken
line such as `PASS — comments only in <copy name>` when both checks pass.
Report any skipped checks. Count the final answer and trim before delivery.
Compare the files in memory. Keep every write inside the allowed folder.

- **Map**, at the top: goal, the stages with their tags, and what the code
  needs from outside. Four lines at most.
- **One comment above each stage**: tag, title, then what the stage makes and
  which stage uses it. Three lines at most.
- **One `KEY:` comment above each key line.** Two lines at most.
- Nothing else. No comment on every line.

If I ask for "mode 2 at level 2 for lines 40-60", add one comment of two
lines or fewer above each beat in that range. Level 3 is never written as
comments. It is too long for a code file.

Line numbers shift when comments are added, so cross-references use the
tags: "feeds [B]", "uses `pline` from [A]". Check each one.

## Where a comment may go

1. On a line of its own, above the code it explains. Never at the end of a
   code line.
2. Start it with the comment marker and one space: `# ` for R, Python, Julia
   and shell. For Stata use `// `.
3. Plain ASCII only: `KEY`, `->`, `--`. No stars, arrows or accents. An old
   file may not be saved as UTF-8, and a new symbol can break it.
4. Never inside a statement that continues over several lines by a marker at
   the end of the line: `///` in Stata, `\` in Python or shell. Put the
   comment above the first line of the statement.
5. Never inside text in quotes that runs over several lines (a SQL query, a
   long message). The comment would become part of the text.
6. Never above a first line that starts with `#!`.
7. Stata, between `#delimit ;` and `#delimit cr`: write the comment as
   `/* ... */` on one line. Other comment styles can misbehave there.
8. If the file already has code-story comments (a `CODE STORY` map, tags like
   `[A]`), stop and ask before adding more.

## Documents (.qmd, .Rmd)

9. Comments go only inside code chunks that run, in a language with a known
   marker (R, Python, Julia, shell, Stata). Nowhere else.
10. Never in the prose. A line that starts with `#` outside a chunk becomes a
    heading, or joins the paragraph as text.
11. Never in the YAML header, and never above it.
12. Never above or between the option lines (`#| label: ...`). Even a blank
    line above them makes the options stop working: a chunk marked
    `eval: false` would run. The first comment goes under the last `#|` line.
13. Never start an added line with `#|`, `#'` or `#+`. Those are instructions,
    not comments.
14. The map goes under the options of the first supported chunk that
    runs. If none qualifies, offer a separate story instead.
15. Leave chunks that are switched off, plain blocks, diagrams and other
    languages untouched.

## Copy or original

If the file holds a password or key, leave it untouched and offer a
separate story without the secret. Do not make a copy.

Check that you can run the checker for this format. If you cannot,
explain why and offer a separate story. Write a commented copy unless I
say otherwise. Before changing an original,
tell me these three things and wait for my yes:

- In a document, the comments will show in the rendered report wherever the
  code is shown.
- Saved results will be thrown away. With `cache: true` or `freeze:`, every
  changed chunk runs again at the next render.
- If the file is tracked by git, the change will show as a difference to
  commit.

Write the commented version as a copy and run the check. Proceed only
after PASS and the manual checks. Stop if the source changed in the meantime.
Save an untouched copy as `<file>_original.<ext>` and replace the original.
Run the check again between the untouched copy and the new original.
Tell me where the untouched copy is. If the last check fails, report it and restore the
backup only if the original still holds your replacement. Otherwise stop
and ask. Never overwrite a later edit.

## Files

- Where: if my own instructions name a folder for temporary files, use a
  subfolder there. If not, use `_code-story/` in the project root (the git
  root if there is one, otherwise the folder that holds the code). The
  underscore matters: Quarto renders every `.qmd` and `.md` it finds in a
  project, except in folders that start with `_`.
- Git: inside a git repository, use the actual output subfolder (by default
  `_code-story/`). Before saving, check that git ignores the copies. If
  needed, add only that subfolder to the local exclude file found with
  `git rev-parse --git-path info/exclude`. If still exposed, stop and
  tell me. Do not edit `.gitignore`.
- Names: keep the path of the source in the name, so two files called
  `utils.R` do not collide: `R__utils_commented.R`, `R__utils_story.md`.
  Keep the original extension on a commented copy.
- Never overwrite an earlier story or copy. Add `_2`, `_3`.
- Say the full path of every file you create, and when I can delete it.
