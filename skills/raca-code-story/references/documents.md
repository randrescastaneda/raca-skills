# Documents that mix writing and code (.qmd, .Rmd, .ipynb, notebook scripts)

The story is about the code that runs. Read the whole file, because the
prose and the header tell you what the author wanted. Then narrate only the
code.

## What gets a story

| Part of the file | What to do |
|---|---|
| Code chunk that runs: opens with three backticks and a name in braces, like `{r}` or `{python}` | Tell its story. |
| Chunk that is switched off (`eval: false`, or `eval=FALSE` in the opening line) | No story. List it in the header line as "switched off". Narrate it only if I ask. |
| Plain block that never runs: three backticks and `r` with no braces, `{.r}`, `{{r}}`, or no name | No story. Count it in the header line. |
| Diagram chunk (`{mermaid}`, `{dot}`) | No story. Count it in the header line. |
| Chunk in another language (`{sql}`, `{bash}`, `{stata}`, `{ojs}`) | Tell its story and name the language in the stage title. |
| Prose, headings, callouts | Never narrated. Use them to understand the goal and to name stages. |
| YAML header (the settings block between two `---` lines at the top) | Never narrated. See the exception below. |
| Inline code in the prose, like `` `r x` `` or `` `{r} x` `` | Count it in the header line. Narrate one only if it does more than print an object that already exists. |

## The header line

Start Level 1 with one line that says what was found and what was skipped:

`report.qmd · 212 lines · story: 3 R chunks that run (58 lines of code) ·
skipped: 1 chunk switched off (download), 1 plain block, 1 diagram, 4 inline
values, the YAML header and all prose`

For `.qmd` and `.Rmd` only, use this first count if Python is available.
It reads the file without running it.

`python3 -I <this skill folder>/references/check_comments.py --list FILE`

Check the list against the source, including the document settings and
chunk options below. Use those settings when the list says a disabled
chunk runs. If you cannot run the listing, read the source directly.
For comments, the separate safety check in `check-original.md` still applies.

## Names and line numbers

- Use the real line numbers of the file, not numbers inside a chunk.
- Name a chunk by its label (`#| label: setup`, or `{r setup}`). If it has no
  label, say "chunk 3 (lines 40-52)".
- A stage is usually one chunk. Join small chunks that do one job. Split a
  long chunk that does several.

## When the YAML header or a chunk option changes how the code runs

Mention it in one short clause, at the place where it matters. Mention
nothing else from the header or the options.

- `params:` in the header: say where a `params$...` value comes from.
- Check `execute: eval: false` or `enabled: false` in the header before
  calling a chunk runnable. If nothing runs, say so in the header line.
- `eval:` set to a condition: say when the chunk runs.
- `cache: true` or `freeze:`: results may be older than the code. Put it
  under "Worth checking".
- `engine:` or `jupyter:`: which program runs the code.
- `code:` or `file:` on a chunk: the lines shown are not the lines that run.
- `child:` on a chunk, or a line like `{{< include _setup.qmd >}}`: another
  file is pulled in here. Read it for context. Say in one clause what it
  brings ("line 14 pulls in `_setup.qmd`, which loads the survey as `dt`").
  Narrate it only if I ask.

Options that only change how things look (`echo`, `warning`, `message`,
`fig-cap`, `fig-width`, `label`, `include`) are never mentioned. A chunk with
`include: false` or `echo: false` still runs, so it still gets a story.

## Notebooks (.ipynb)

A notebook is a JSON file: a list of cells. Tell the story of the code cells
only. Markdown cells and saved outputs are context.

- There are no file line numbers. Say "code cell 3" (counting code cells from
  the top) and "line 2 of code cell 3".
- A first line that starts with `%%` (a cell magic) changes how the whole
  cell runs. Mention it in one clause.
- If the saved run numbers are out of order, say so under "Worth checking":
  the cells were not last run from top to bottom.
- Mode 2 is not offered for notebooks. Offer to save the story as a file
  instead.

## Scripts written as notebooks

Some `.R` and `.py` scripts carry document marks: `#'` lines (prose), `#|`
lines (options), `#+` lines (chunk starts), `# %%` lines (cell starts). Treat
`#'` text as prose and the `#|` lines as options, with the rules above.

## Mode 2 in these files

Read `references/mode2.md`, section "Documents". In short: comments go only
inside chunks that run, under their `#|` lines, never in the prose or the
YAML header.
