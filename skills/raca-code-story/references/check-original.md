# Safety check for Mode 2

Check the added lines and their placement. PASS covers the checks below.
Also compare the files yourself, as described under "What it cannot prove".
Compare in memory. Read both files as bytes, keep line endings, and skip
only the lines you added to the copy. The remaining bytes must equal the
original. No scratch files are needed. Keep all writes inside the folder
the user allowed, including any output from comparison tools.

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
   as read by the script. It checks for mixed line endings.
2. Every added line is blank or a plain comment: `# text` for R, Python,
   Julia and shell; `//`, `*` or a one-line `/* */` for Stata. Lines that
   start with `#|`, `#'`, `#+`, `#!` or `# %%` are refused: tools read them
   as instructions.
3. No added line sits above a `#|` option line, above a `#!` first line, or
   inside a statement that continues from the line before (`///`, `\`).
4. Stata: between `#delimit ;` and `#delimit cr`, only one-line `/* */`
   comments are accepted.
5. If the original is plain ASCII, the added lines are too.
6. In a `.qmd` or `.Rmd`: text outside recognized chunk fences is
   identical (prose, YAML header, fences, plain blocks, diagrams). Added
   lines are indented at least as much as their chunk.
7. Second lock, for R and Python: both files are parsed (read by the
   language without running anything) and the code must be identical once
   comments are set aside. This catches a comment that landed inside a
   multi-line text. For R it needs `Rscript`. If it is missing, or the
   original itself does not parse, the script says the second lock was
   skipped. Tell me when that happens.

## If it fails

Before replacement, fix only the commented copy and run the check again.
After replacement, follow the recovery steps in `mode2.md`. The message
names the line and the reason. Do not report success until it prints PASS.

## What it cannot prove

- Check that removing just your added lines restores the original byte for
  byte, including its last newline. Verify that every addition is in a
  permitted place. The script can accept comments in switched-off chunks.
- When there is no second lock, check multiline text yourself. If unsure,
  leave the original alone and report the limit.
- It cannot judge whether a comment is true. Check every cross-reference
  yourself.
