---
name: raca-research-writing
description: Set up a paper or book in Quarto or Pandoc Markdown, then draft, revise, cite and render it from verified evidence. Use when I ask to start a paper, connect it to a Zotero collection, write or revise a section with citations, or render it. Not for broad literature searches or a full citation audit.
---

# Write a paper or book with verified citations

I am an economist, not a software engineer. Use simple words. "I" and "me"
mean the author. "The agent" means the AI that runs this skill.

The rules for library access, privacy, language and outside calls belong to
the neighbor skill `raca-zotero`. Read them first:

```bash
cat "<folder of this SKILL.md>/../raca-zotero/references/shared-rules.md"
```

Writing from an existing bibliography does not need Zotero.

## Step 1: Know the project

Find out, and tell me in a few lines, before the first change:

- **Root:** the folder with `_quarto.yml`, or the single document.
- **What applies:** `quarto inspect <file>` shows the bibliographies, the
  citation style and the chapters that really count. A chapter can add its own.
- **Who owns the bibliography:** an automatic export from Zotero (see
  `.raca-research.yml` if present), another tool, or me by hand. An exported
  file is never edited.
- **Keys:** the form in use. A Zotero item key is not a citation key.
- **Rules:** the project's own instructions, my voice in the existing text,
  and any rule about running code or data.

If several papers could be meant, ask which one.

## Step 2: Do the task I asked for

**My text stays.** Never delete or replace a sentence of mine unless I ask for
exactly that, even if it is wrong or has no evidence. "Draft" means add: put
the new text after what the section already has, and list the old sentences
that look wrong in the report.

**New paper.** Agree on the folder, title, language and collection. Make the
smallest project that renders: `_quarto.yml`, one document, the
bibliography. Then connect the collection as this guide says:

```bash
cat "<folder of this SKILL.md>/../raca-zotero-setup/references/project-export.md"
```

**Existing project.** Change nothing on the first pass. Follow the same
guide, "Look before changing": the present bibliography stays
until the new one has every key that the text cites.

**Book.** Use a Quarto book, with one shared collection and one bibliography
unless the chapters stand alone. Render the chapter being changed, and the
whole book at the end.

**Draft from evidence.** Start from a table with source, finding, page and
access level, such as the one from `raca-literature-review`. Without one, ask
for the sources or offer to make the table. Each factual sentence comes from
a row. Rows read only as abstracts support only careful sentences. Leave
`[EVIDENCE NEEDED: …]` where the table has nothing; do not fill the gap from
memory.

**Revise.** Change only the passage I named. Keep my argument, terms and
voice, and every citation and page that is still right. If new wording makes
a claim stronger, check its source again.

**Render only.** Go to Step 4.

## Step 3: Cite

- Use only keys that exist in the bibliography that applies. Check with
  `python3 "<folder of this SKILL.md>/../raca-citation-audit/references/check_keys.py" <file>`.
- A source that is missing: find or add the record through
  `../raca-zotero/SKILL.md`, file it in the project's collection, wait for the
  export, and use the key from the file. Never type an entry into an exported
  file. Before waiting, make sure that the export reads the collection where the
  record is: a project can change its library later. If the project's files do
  not show it, ask me to look at Zotero > Settings > Better BibTeX > Automatic
  export. If it reads another one, the record never arrives: set up a new export
  first.
- Match the work, the edition and the version, not only the author and year.
- In brackets write `[@key]`, or `[@key, p. 14]` with a page. As part of the
  sentence write `@key finds …`. Never write `(@key)`: it prints the brackets
  twice. `check_keys.py` reports it.
- Keep the existing citation style (`csl`) and the forms of
  `references/citation-forms.md`. Leave `@fig-…`, `@tbl-…`, `@sec-…` and
  `@eq-…` alone: they point inside the document.
- For other Quarto syntax use the `quarto-authoring` skill if it is installed.

## Step 4: Render and look

1. **Is it safe to run?** Rendering a Quarto file runs its code. In my own
   project follow its rules (`execute`, `freeze`, data that must exist). For
   a file from somebody else, or if data is missing, render with
   `--no-execute` and say so.
2. In Codex, ask for approval to render outside its sandbox: Quarto writes its
   cache in the home folder. Then `quarto render <file>`; for plain Pandoc Markdown,
   `quarto pandoc <file> --citeproc --standalone -o <output>`.
3. Read all messages, also when the exit code is 0: a missing key is only a
   warning. Look in the output for `???`, bold keys such as **lopez2019?**,
   raw `[@…]`, an empty reference list and broken figure references.
4. Run `check_keys.py` again.
5. Do not commit the output or change the project's settings to make a
   warning disappear.

## Step 5: Report

- What changed, by file and section, and where the output is.
- Citations added, and the row or page behind each one.
- Open points: evidence needed, abstract-only sources, missing keys.
- What was rendered, with or without running the code, and the warnings left.

For an independent check, offer `raca-citation-audit`. The agent's own check of
keys is not an audit of the evidence: say so.

## If something is missing

- **Zotero is closed or not connected:** draft and render from the
  bibliography in the project. List the checks that are pending. Do not
  replace it with a cloud export.
- **The export does not refresh:** the export guide of Step 2, part 5. Do not edit
  the file in the meantime.
- **Quarto is missing:** draft anyway, and follow the setup path in the
  shared rules if I want it rendered.
- **The render fails:** separate my text, the citation and the code. Report
  the first real error, not the last line.

## Example

`/raca-research-writing draft and render a methods section from the evidence table`

> I drafted "Methods" in `paper.qmd` (three paragraphs) from the four rows of
> the table and rendered `paper.html` without errors.
> Citations: rivera2020 (p. 12), osei2021 (abstract only, so the sentence says
> "report"). Open: `[EVIDENCE NEEDED: response rate of the second survey]`.
> The bibliography was not edited. Next: an audit of the new section?
