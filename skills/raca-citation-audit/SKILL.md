---
name: raca-citation-audit
description: Check a draft's citations, meaning whether every reference resolves and whether each cited source supports the claim. Read-only unless I ask for fixes. Use when I ask to audit, verify or check citations, references or evidence in a paper, chapter or report. Not for writing new text, finding new literature or changing Zotero.
---

# Audit the citations of a draft

I am an economist, not a software engineer. Use simple words. "I" and "me"
mean the author of the draft. "The agent" means the AI that runs this skill.

Change nothing: not the draft, not the bibliography, not Zotero. Fixes are a
separate request (last section).

The rules for library access, privacy, language and outside calls belong to
the neighbor skill `raca-zotero`. Read them before an evidence check:

```bash
cat "<folder of this SKILL.md>/../raca-zotero/references/shared-rules.md"
```

The key check alone needs neither Zotero nor that file.

## Step 1: Choose the check

| Check | Question | When |
|---|---|---|
| Keys (fast) | Does every citation find its entry? | I ask about references, keys or a warning |
| Evidence | Does the source say what the sentence says? | I ask about claims, support or evidence |
| Both (default) | both | "audit my citations" |

For a long text, tell me the number of claims first. If there are more than
40, propose an order: causal and numerical claims, quotations, then the rest.

## Step 2: Check the keys

Run the script. It reads the project as Quarto does (project settings,
chapter bibliographies, included files), and runs no code from the draft:

```bash
python3 "<folder of this SKILL.md>/references/check_keys.py" "<draft or project folder>"
```

Exit code 1 only means that it found something. If it cannot run, use
`quarto pandoc <file> --citeproc -t plain` and read the warnings. Do not
search for `@` by hand: emails, code and references such as `@fig-poverty` or
`@tbl-rates` are not citations.

Report these four apart:
- **Missing:** cited, but not in the bibliography. Look for a near match (a
  typing error, a changed key) and name it as a guess.
- **Repeated:** the same key twice, or the same work under two keys.
- **Mismatched:** the entry exists, but is wrong: other work, year, authors or
  edition than the sentence implies, or than the record in Zotero.
- **Not cited:** in the bibliography only. Often on purpose, so not an error.

Word files and PDFs have no keys. Match the printed citations with the
printed reference list, and say that this check is weaker.

## Step 3: Check the evidence

1. List the claims. Split a sentence with several claims into parts, and join
   each citation to the part it can support. In a group such as
   `[@a; @b]`, check each source on its own: often one supports only half.
2. Open the source itself: PDFs in the project, then Zotero. **Make these
   calls for every cited key,** also when the project holds no PDF:
   `citation-key` (gives the item key), `get-item` (abstract), `children`
   (files and notes), then `source-text` with the key of the PDF that
   `children` listed. The item's own key always answers "Not found". If the
   PDF's key does too, go on as the shared rules say in "Read a source".
   Write "unverifiable" only after these calls, or say that Zotero could not
   be reached and why. An evidence table or an abstract supports only what
   it says, and the agent's memory of a paper is not a source.
3. Find the passage and note its page or section. Then judge with
   `references/verdicts.md`:

   **supported**, **partial**, **unsupported**, **contradicted** or
   **unverifiable**.

4. Always check these: quotations word by word, page and edition; numbers with
   unit, year and population; and the strength of the verb. "Reduces" needs a
   causal design; "is associated with" does not.
5. No access to the text is **unverifiable**. It is never "unsupported" or
   "contradicted".

Claims without any citation that need one go in a separate short list.

## Step 4: Report

Start with one line: what was checked and the result. Then the coverage:
`18 of 24 claims checked; 15 of 15 keys looked up in Zotero; 4 sources
without text; 2 not started.` Then only the rows that need attention, most serious first:

| # | Where | Claim | Key | Source passage | Verdict | Why | Smallest fix |
|---|---|---|---|---|---|---|---|

- "Where" is file and line, or section and paragraph.
- "Smallest fix" changes as little as possible: a weaker verb, a page, another
  key already in the bibliography, or "remove the citation from this half".
- After the table: the four key lists, the supported claims as a count, and
  what I must obtain to finish.

Never invent a page, a quotation or a source to fill a cell. Do not suggest a
new source from memory; offer a search with `raca-literature-review`.

## If I ask for fixes

1. Apply only the rows I choose, only in the draft, with the smallest change
   and in my voice.
2. Never edit a bibliography that Zotero exports: correct the record through
   `../raca-zotero/SKILL.md` and wait for the export. Never change existing
   keys, and never remove entries that are not cited.
3. Check the changed sentences and the keys again, and show before and after.

## Example

`/raca-citation-audit audit evidence in paper.qmd without editing`

> 5 of 6 claims checked, 4 of 4 keys looked up in Zotero, 1 source without
> text. Two need attention.
>
> | # | Where | Claim | Key | Source passage | Verdict | Why | Smallest fix |
> |---|---|---|---|---|---|---|---|
> | 1 | line 14 | transfers "reduce" poverty | rivera2020 | p. 12: "is associated with lower rates" | partial | the design is descriptive | "are associated with lower poverty" |
> | 2 | line 22 | the gap doubled | osei2021 | none, abstract only | unverifiable | no text available | obtain the article |
>
> Keys: `@lopez2019` is missing. `@fig-poverty` is a figure, not a citation.
> Nothing was edited.
