# Safety check for Mode 2

Goal: prove that the commented file differs from the original only by added
comment lines, and that each one sits where it cannot change what the code
or the document does.

Run the script that sits next to this file. It reads the two files. It never
runs them. `-I` keeps Python from loading code from the current folder.

```bash
python3 -I <this skill folder>/references/check_comments.py ORIGINAL COMMENTED
```

It prints PASS or FAIL. It picks the comment rules from the file extension
(`.R`, `.py`, `.jl`, `.sh`, `.do`, `.ado`, `.qmd`, `.Rmd`). For any other
extension it stops and says so. Do not guess: tell me.

## What it tests

1. Every line of the original is still there, in the same order, unchanged
   to the last character, line endings included.
2. Every added line is blank or a plain comment: `# text` for R, Python,
   Julia and shell; `//`, `*` or a one-line `/* */` for Stata. Lines that
   start with `#|`, `#'`, `#+`, `#!` or `# %%` are refused: tools read them
   as instructions.
3. No added line sits above a `#|` option line, above a `#!` first line, or
   inside a statement that continues from the line before (`///`, `\`).
4. Stata: between `#delimit ;` and `#delimit cr`, only one-line `/* */`
   comments are accepted.
5. If the original is plain ASCII, the added lines are too.
6. In a `.qmd` or `.Rmd`: everything outside the chunks that run is
   identical (prose, YAML header, fences, plain blocks, diagrams). Added
   lines are indented at least as much as their chunk.
7. Second lock, for R and Python: both files are parsed (read by the
   language without running anything) and the code must be identical once
   comments are set aside. This catches a comment that landed inside a
   multi-line text. For R it needs `Rscript`. If it is missing, or the
   original itself does not parse, the script says the second lock was
   skipped. Tell me when that happens.

## If it fails

Fix the commented version, never the original, and run it again. The message
names the line and the reason. Do not report success until it prints PASS.

## What it cannot prove

- Stata has no second lock. Rules 3 and 4 cover the known traps.
- It cannot judge whether a comment is true. Check every cross-reference
  yourself.
