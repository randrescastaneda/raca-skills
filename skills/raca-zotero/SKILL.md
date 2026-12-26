---
name: raca-zotero
description: Find, read, add, file, tag and tidy records in my Zotero library or a group library, including papers, notes, PDFs, collections and citation keys. Use when I ask to look up, save or organize a source in Zotero, or give a DOI, ISBN or BibTeX entry to add. Not for installing tools, reviewing a literature or checking a draft's citations.
---

# Work with my Zotero library

I am an economist, not a software engineer. Use simple words. "I" and "me"
mean the owner of the library. "The agent" means the AI that runs this skill.

Read `references/shared-rules.md` first: how to reach the library, what to
do if a part is missing, privacy, language and limits on outside calls. Job
names in `code style` below, such as `search`, are explained there. Do not
open the setup skill for ordinary work: only for a missing part or `status`.

## Step 1: Settle what and where

- **What:** a lookup, a new record, a change, or tidying. A lookup never
  changes anything.
- **Library:** the one I name; else the one set for this project in
  `.raca-research.yml`; else my personal one. The Zotero tools serve only the
  personal library. For a group, do every job below through the setup script,
  as `references/shared-rules.md` says in "Which library", "Group libraries"
  and "Changing a group". To set a group for a project, see "Which library".
- **Collection:** list the collections with `{"limit": 100000}` (without a
  limit only 100 come, and nothing says so) and match the full path
  (`Papers/Poverty/Methods`). If I gave the full path, use exactly that one
  and do not ask. If I gave only a name, count the collections with it: when
  "Methods" fits both `Papers/Methods` and `Teaching/Methods`, **change
  nothing, show both paths and ask**, even if one looks more likely. If none
  matches, show the closest and ask before creating one. If I ask to create
  one that is already in that place, use it and say so. If I name no
  collection, add to the library only and say so.

## Step 2: Search before anything else

1. **DOI or arXiv:** remove `https://doi.org/` or the version, and search
   with `fulltext=true`. A plain search looks only at title, author and year.
2. **ISBN:** Zotero saves every ISBN with hyphens, so its plain digits find
   nothing, and nobody can guess the hyphens. Search the **last three digits**
   as `89-7` (for a number that ends in 897), with `fulltext=true` and
   `itemtype="book || bookSection"`. If the book is not among the hits,
   search `9-7`. Open the hits with `get-item` and compare all digits. The
   same digits with and without hyphens are **one** ISBN, not two.
3. **Then by title,** and by author and year. Use a title that I or the
   lookup gave, never one remembered for that number. An empty search by
   number is not proof. Without a title, say "not found by its number", not
   "not in the library".
4. Read every page of results that matters. A full page means there may be
   more: raise the offset until a page comes back short. Say how many were
   checked.
5. For an exact citation key use `citation-key`. A Zotero item key (eight
   characters) is a different thing from a citation key.
6. Compare candidates on authors, title, year and type. A preprint, the
   published article, a translation and another edition are different
   records. `references/records.md` helps to tell them apart.

## Step 3: Do it

**Read.** Give what I asked for: details, notes, my highlights, or passages.
Search the PDF text only for a question about content. Quote with the page if
the tool gives one; otherwise say that the page is unknown.

**Add.** Reuse a record that already exists: put it in the collection with
`file` and keep its other collections and tags. That does not make a copy, so
never report it as "added". An answer `exists` may be about another work:
`references/records.md`, "When the answer is `exists`". For a new record choose the path
in `references/records.md` (DOI, ISBN, arXiv, BibTeX, CSL JSON, RIS or by
hand). **Send at most 10 records in one call, also when I approved more:** 25
records are three calls of 10, 10 and 5. `file_path` sends the whole file, so
for a file with more than 10 entries pass each part through `data` instead.
Read the reply before the next ten: a refusal in the middle then leaves a
clear list of what is done.
Attach a PDF only if I ask and have the right to it.

**Change.** Read the record right before. Change only the fields I named.
Never send the full list of tags or collections through `edit`: it replaces
them. Use `tag`, `file`, `unfile` and `move`; to take a tag off, `untag`
(`references/shared-rules.md`, "Remove a tag"). If the record changed in the
meantime, keep the other person's change, and ask if both touch one field.
For `edit-note`, which replaces the whole note, show me the new text first.

**Tidy.** For duplicates, list the groups and say which record to keep and why:
first the one whose citation key a paper of mine uses, then the most complete
one. The job finds only the same DOI, or the same type, title and first four
characters of the date; add others that you notice. Do not merge: I do that in
Zotero (Duplicate Items). The trash is mine too: never use it, also not through
`edit`, and tell me which record to delete. Ask before removing records from a
collection; for the rest that needs my yes, see "Ask before" in
`references/shared-rules.md`.

**Copy to another library.** `references/records.md`, "Copy a record to
another library". Moving is a copy; I delete the original in Zotero.

**Look the same up twice?** Reuse the earlier answer for planning, and read
again just before and after a change.

## Step 4: Read again and report

Read each changed or new record once more. First compare every value I asked for
with what is saved. Zotero drops a value that does not fit its field, together
with the old one, and still reports a success: an `accessDate`, for example,
must look like `2025-12-15`. Send the value in the right form, or put the old
one back, and tell me. Then tell me what Zotero itself changed besides. It may
move a line of Extra, such as `DOI: ...`, into a field of its own. After `edit`
or `relate` it may also rename the PDF, or give it a new title, often just
"PDF". It does that a moment later, so read the files (`children`) last. A note
or file that gets a parent leaves its collections, and Zotero files the parent
there. These changes of its own are not an error and need no repair. Then
report:

| Title | Identifier | Library / collection | Item key | Citation key | What happened |
|---|---|---|---|---|---|

- For a group, show old and new values: `before` in the script's answer has
  the old ones. Say that the others see the change after Zotero syncs.
- "What happened" is one of: found, created, filed (already there), changed
  (which fields), unchanged, failed, unclear.
- Give the citation key only if the tool returned it. Better BibTeX may need
  a few seconds for a new record: read again once, then write "not yet".
- List dropped fields, unclear matches and failures in a separate short list,
  each with the next step.

## If a call fails

- **Read:** try once more after a short wait. Then use another active reader
  of the same library, and say so.
- **Change:** the reply may be lost although the change was made. Search
  first. If the record is there, check its collection and finish only what is
  missing. If it is not there, repeat once.
- **Refused, blocked or not authorized:** stop. Never go around it through
  the shell, another provider or Zotero's files.

## If I type only `status`

Run the setup script's `status` (`../raca-zotero-setup/SKILL.md`, "The helper
script"), then one reading call (`collections`). Say in a few lines whether
both clients reach the library, which provider reads and writes, and what is
missing. Change nothing.

## Together with the other skills

- Several papers around a question: `raca-literature-review` leads.
- Checking a draft: `raca-citation-audit` leads.
- Writing or a project's bibliography file: `raca-research-writing` leads.
  Never add entries to a `.bib` file from here.

When another skill leads, do only the library part and return the table.

## Example

`/raca-zotero find 10.1234/example.2020 and file it in Methods if already present`

> Found, not added again. "Counting poor households", Rivera and Osei, 2020.
> Filed in personal library > Papers > Methods; it stays in "To read". Item
> key ABCD2345, citation key riveraCounting2020.

If it were missing, the answer is "not in the library", because "if already
present" does not ask to add it. If two collections were called Methods:

> Found, nothing changed yet. Two collections have that name:
> `Papers/Methods` and `Teaching/Methods`. Which one?
